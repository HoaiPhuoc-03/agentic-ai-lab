from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class IntentClassification(BaseModel):
    """Kết quả phân loại một yêu cầu của khách hàng Mộc Bàn."""

    model_config = ConfigDict(extra="forbid", strict=True)

    intent: Literal[
        "order_status",
        "stock_lookup",
        "shipping_policy",
        "return_exchange",
        "warranty_policy",
    ]
    order_id: str | None = Field(description="Mã đơn có trong câu hỏi, hoặc null.")
    phone: str | None = Field(description="Số điện thoại có trong câu hỏi, hoặc null.")
