"""Vòng lặp tra cứu của Helpdesk Agent Mộc Bàn."""

import json
import re
from collections import Counter
from dataclasses import dataclass
from typing import Any

from openai import APIError, OpenAI
from openai.types.chat import (
    ChatCompletionMessage,
    ChatCompletionMessageParam,
    ChatCompletionToolParam,
    ChatCompletionUserMessageParam,
)
from pydantic import ValidationError

from .config import MODEL_NAME
from .schemas import IntentClassification
from .tools import lookup_order, lookup_stock


DEFAULT_MAX_STEPS = 6
MAX_IDENTICAL_CALLS = 2

LOOKUPS = {
    "order_status": (lookup_order, "order_id", "Tra trạng thái theo mã đơn hàng."),
    "stock_lookup": (lookup_stock, "sku", "Tra tên và số lượng tồn theo mã sản phẩm."),
}

CLASSIFICATION_PROMPT = (
    "Phân loại yêu cầu của khách hàng cửa hàng Mộc Bàn. "
    "order_status: theo dõi một đơn cụ thể. stock_lookup: hỏi sản phẩm còn hàng. "
    "shipping_policy: hỏi phí hoặc thời gian giao hàng chung. "
    "return_exchange: hỏi về đổi hoặc trả hàng. warranty_policy: hỏi về bảo hành. "
    "Ưu tiên hành động khách yêu cầu, kể cả khi câu hỏi có mã đơn. "
    "Chỉ trích xuất mã đơn và số điện thoại xuất hiện trong câu hỏi. Dùng null khi thiếu."
)

LOOKUP_PROMPT = (
    "Bạn là nhân viên hỗ trợ của Mộc Bàn. Tra cứu bằng tool được cấp khi khách đã nêu mã. "
    "Dùng nguyên mã đơn hoặc mã sản phẩm khách cung cấp. Khi thiếu mã, hãy hỏi lại. "
    "Trả lời ngắn bằng tiếng Việt dựa trên kết quả tool. "
    "Nếu đã nhận kết quả cho mã đó, hãy trả lời ngay. "
    "Số lượng 0 nghĩa là hết hàng. Mã không tìm thấy và dữ liệu không đọc được "
    "là hai tình trạng riêng, hãy báo đúng theo mã lỗi tool."
)

ASK_ORDER = "Bạn cho mình xin mã đơn hàng để tra trạng thái nhé."
ASK_SKU = "Bạn cho mình xin mã sản phẩm để kiểm tra tồn kho nhé."


@dataclass(frozen=True)
class AgentResult:
    answer: str
    stop_reason: str
    steps: int
    tools_used: tuple[str, ...]


class InvalidModelResponse(Exception):
    """Model trả về phản hồi trống hoặc chưa hoàn chỉnh."""


def run_agent(
    question: str,
    client: OpenAI,
    *,
    model: str = MODEL_NAME,
    max_steps: int = DEFAULT_MAX_STEPS,
) -> AgentResult:
    """Xử lý một câu hỏi với giới hạn số lần gọi model."""
    question = question.strip()
    if not question:
        raise ValueError("Câu hỏi cần có nội dung.")
    if max_steps < 1:
        raise ValueError("Ngân sách phải ít nhất 1 bước.")

    steps = 0
    tools_used: list[str] = []

    def finish(answer: str, reason: str) -> AgentResult:
        return AgentResult(answer, reason, steps, tuple(tools_used))

    def ask_model(
        messages: list[ChatCompletionMessageParam], **options: Any
    ) -> ChatCompletionMessage:
        nonlocal steps
        steps += 1
        response = client.chat.completions.create(
            model=model, messages=messages, temperature=0, **options
        )
        if not response.choices or response.choices[0].finish_reason in {
            "length",
            "content_filter",
        }:
            raise InvalidModelResponse
        return response.choices[0].message

    user_message: ChatCompletionUserMessageParam = {"role": "user", "content": question}
    mentioned_codes = set(re.findall(r"\w+(?:-\w+)*", question.upper()))

    try:
        intent_reply = ask_model(
            [{"role": "system", "content": CLASSIFICATION_PROMPT}, user_message],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "intent_classification",
                    "strict": True,
                    "schema": IntentClassification.model_json_schema(),
                },
            },
        )
        classification = IntentClassification.model_validate_json(intent_reply.content or "")
        lookup = LOOKUPS.get(classification.intent)
        if lookup is None:
            return finish(
                "Bạn vui lòng liên hệ bộ phận hỗ trợ Mộc Bàn để xác nhận chính sách áp dụng.",
                "policy_referral",
            )

        order_id = (classification.order_id or "").strip().upper()
        if classification.intent == "order_status" and order_id not in mentioned_codes:
            return finish(ASK_ORDER, "needs_info")

        tool, argument, description = lookup
        tool_name = tool.__name__
        definition: ChatCompletionToolParam = {
            "type": "function",
            "function": {
                "name": tool_name,
                "description": description,
                "parameters": {
                    "type": "object",
                    "properties": {argument: {"type": "string"}},
                    "required": [argument],
                    "additionalProperties": False,
                },
            },
        }
        messages: list[ChatCompletionMessageParam] = [
            {"role": "system", "content": LOOKUP_PROMPT},
            user_message,
        ]
        seen: Counter[tuple[str, str]] = Counter()

        while steps < max_steps:
            reply = ask_model(messages, tools=[definition])
            calls = reply.tool_calls or []
            if not calls:
                answer = (reply.content or "").strip()
                if not answer:
                    raise InvalidModelResponse
                if tools_used:
                    return finish(answer, "answered")
                if classification.intent == "stock_lookup" and not tools_used:
                    return finish(ASK_SKU, "needs_info")
                raise InvalidModelResponse

            if len(calls) != 1 or calls[0].type != "function":
                return finish("Model cần đề xuất đúng một lời gọi tool.", "invalid_tool_call")
            call = calls[0]
            if call.function.name != tool_name or not call.id:
                return finish("Model đề xuất tool không hợp lệ cho yêu cầu này.", "invalid_tool_call")

            try:
                arguments = json.loads(call.function.arguments)
            except (TypeError, json.JSONDecodeError):
                arguments = None
            if (
                not isinstance(arguments, dict)
                or arguments.keys() != {argument}
                or not isinstance(arguments[argument], str)
            ):
                return finish("Model gửi tham số tra cứu không hợp lệ.", "invalid_tool_call")

            code = arguments[argument].strip().upper()
            if not code:
                return finish(ASK_ORDER if argument == "order_id" else ASK_SKU, "needs_info")
            if code not in mentioned_codes or (argument == "order_id" and code != order_id):
                return finish("Mã tra cứu không khớp thông tin khách cung cấp.", "invalid_tool_call")

            signature = (tool_name, code)
            if seen[signature] >= MAX_IDENTICAL_CALLS:
                return finish(
                    f"Đã dừng vì model tiếp tục lặp tra cứu mã {code}.",
                    "loop_detected",
                )
            seen[signature] += 1
            result = tool(code)
            tools_used.append(tool_name)
            messages.extend([
                {
                    "role": "assistant",
                    "content": reply.content,
                    "tool_calls": [{
                        "id": call.id,
                        "type": "function",
                        "function": {
                            "name": tool_name,
                            "arguments": call.function.arguments,
                        },
                    }],
                },
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(result, ensure_ascii=False),
                },
            ])
    except ValidationError:
        return finish("Model trả kết quả phân loại sai schema.", "invalid_response")
    except InvalidModelResponse:
        return finish("Model chưa trả về kết quả đầy đủ.", "invalid_response")
    except APIError as error:
        return finish(f"Lỗi gọi FIT-AI ({type(error).__name__}).", "api_error")

    return finish(f"Đã dùng hết ngân sách {max_steps} bước của agent.", "step_limit")
