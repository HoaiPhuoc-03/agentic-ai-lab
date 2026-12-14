"""Tra cứu đơn hàng và tồn kho của Mộc Bàn từ dữ liệu JSON giả."""

import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent / "data"


def lookup_order(order_id: str | None) -> dict[str, object]:
    """Tra trạng thái của một đơn hàng theo mã đơn."""
    return _lookup(order_id, "orders.json", "order_id", "order_not_found")


def lookup_stock(sku: str | None) -> dict[str, object]:
    """Tra tên và số lượng tồn kho của một sản phẩm theo SKU."""
    return _lookup(sku, "inventory.json", "sku", "sku_not_found")


def _lookup(
    code: str | None,
    filename: str,
    code_field: str,
    not_found_error: str,
) -> dict[str, object]:
    normalized_code = code.strip().upper() if isinstance(code, str) else ""
    if not normalized_code:
        return {"ok": False, "error": f"missing_{code_field}"}

    try:
        records = json.loads((DATA_DIR / filename).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return {"ok": False, "error": "data_unavailable"}

    if not isinstance(records, list) or any(
        not isinstance(record, dict) or not isinstance(record.get(code_field), str)
        for record in records
    ):
        return {"ok": False, "error": "data_unavailable"}

    for record in records:
        if record[code_field] == normalized_code:
            return {"ok": True, "data": record}

    return {"ok": False, "error": not_found_error}
