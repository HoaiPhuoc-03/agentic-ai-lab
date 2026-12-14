import argparse
import os
import platform

import pydantic
from openai import APIError

from .agent import DEFAULT_MAX_STEPS, run_agent
from .config import MODEL_NAME, create_client


def main() -> None:
    parser = argparse.ArgumentParser(description="Helpdesk Agent cho Mộc Bàn")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check-model", action="store_true", help="Gửi một câu hỏi thử tới model")
    mode.add_argument("--ask", metavar="CAU_HOI", help="Gửi một câu hỏi hỗ trợ cho agent")
    parser.add_argument(
        "--max-steps", type=int, default=DEFAULT_MAX_STEPS, help="Số lần gọi model tối đa cho --ask"
    )
    args = parser.parse_args()

    if args.ask is not None:
        if not args.ask.strip() or args.max_steps < 1:
            parser.error("--ask cần câu hỏi có nội dung và --max-steps phải ít nhất là 1")
        try:
            with create_client() as client:
                result = run_agent(args.ask, client, max_steps=args.max_steps)
        except ValueError as error:
            raise SystemExit(str(error)) from error
        print(f"Phản hồi: {result.answer}")
        tool_summary = ", ".join(result.tools_used) or "(chưa gọi)"
        print(f"Tool đã chạy: {tool_summary}")
        print(f"Bước model: {result.steps}/{args.max_steps} | Kết thúc: {result.stop_reason}")
        if result.stop_reason not in {"answered", "needs_info", "policy_referral"}:
            raise SystemExit(1)
        return

    print(f"Python {platform.python_version()} | Pydantic {pydantic.__version__}")
    print(f"Model đã chọn: {MODEL_NAME}")
    if not args.check_model:
        has_key = bool(os.getenv("OPENAI_API_KEY", "").strip())
        print("API key đã được cấu hình." if has_key else "Chưa cấu hình API key.")
        return

    try:
        with create_client() as client:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "user", "content": "Chỉ trả lời bằng từ OK."}],
            )
    except ValueError as error:
        raise SystemExit(str(error)) from error
    except APIError as error:
        raise SystemExit(f"Lỗi gọi model ({type(error).__name__}). Kiểm tra kết nối và .env.") from error

    if not response.choices or not response.choices[0].message.content:
        raise SystemExit("Model trả về nội dung trống.")
    print(f"Phản hồi: {response.choices[0].message.content}")


if __name__ == "__main__":
    main()
