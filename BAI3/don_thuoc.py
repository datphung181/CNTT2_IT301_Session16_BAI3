"""Gom đơn thuốc theo khách cho Nhà thuốc An Khang: tạo đơn, tra đơn của khách, thuốc mua nhiều nhất, hủy đơn."""
import re

_ITEM_PATTERN = re.compile(r"^([A-Za-z0-9]{2,8})\s+[xX]\s*(\d+)$")


def _validate_phone(phone_text):
    """Chuẩn hóa và kiểm tra số điện thoại: 10 chữ số, bắt đầu bằng 0."""
    phone = "".join(phone_text.split())
    if len(phone) != 10 or not phone.isdigit() or not phone.startswith("0"):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    return phone


def make_book():
    """Có sẵn. Sổ đơn mẫu: 3 đơn của 2 khách."""
    book = {"orders": {}, "by_phone": {}, "next": 1}
    for phone, items in (("0912345678", "PARA x2, VITC x1"), ("0987654321", "AMOX x1"), ("0912345678", "VITC x3")):
        add_order(book, phone, items)
    return book


def parse_items(text):
    """List (mã thuốc, số lượng) từ chuỗi kiểu "PARA x2, VITC x1"."""
    parts = text.split(",")
    items = []
    seen = set()
    for raw_part in parts:
        part = raw_part.strip()
        match = _ITEM_PATTERN.match(part)
        if not match:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")
        code = match.group(1).upper()
        qty = int(match.group(2))
        if qty < 1 or qty > 10:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")
        if code in seen:
            raise ValueError(f"Thuốc lặp trong đơn: {code}")
        seen.add(code)
        items.append((code, qty))
    return items


def add_order(book, phone_text, items_text):
    """Tạo đơn mới; trả mã đơn DTxxxx."""
    phone = _validate_phone(phone_text)
    items = parse_items(items_text)

    # Chỉ cấp mã đơn sau khi toàn bộ dữ liệu đã hợp lệ
    order_id = f"DT{book['next']:04d}"
    book["next"] += 1
    book["orders"][order_id] = {"phone": phone, "items": items}
    book["by_phone"].setdefault(phone, []).append(order_id)
    return order_id


def orders_of(book, phone_text):
    """List mã đơn của khách theo thứ tự tạo."""
    phone = _validate_phone(phone_text)
    order_ids = book["by_phone"].get(phone, [])
    if not order_ids:
        raise ValueError(f"Khách {phone} chưa có đơn")
    return list(order_ids)


def top_medicine(book, phone_text):
    """(mã thuốc, tổng số lượng) khách mua nhiều nhất; bằng nhau thì thuốc xuất hiện trước."""
    phone = _validate_phone(phone_text)
    order_ids = book["by_phone"].get(phone, [])
    if not order_ids:
        raise ValueError(f"Khách {phone} chưa có đơn")

    totals = {}
    for order_id in order_ids:
        for code, qty in book["orders"][order_id]["items"]:
            totals[code] = totals.get(code, 0) + qty

    best_code = None
    best_qty = -1
    for code, qty in totals.items():
        if qty > best_qty:
            best_code = code
            best_qty = qty
    return (best_code, best_qty)


def cancel_order(book, order_text):
    """Hủy đơn; trả số điện thoại của đơn."""
    order_id = order_text.strip().upper()
    if order_id not in book["orders"]:
        raise ValueError(f"Không có đơn {order_id}")

    order = book["orders"].pop(order_id)
    phone = order["phone"]
    phone_orders = book["by_phone"].get(phone, [])
    if order_id in phone_orders:
        phone_orders.remove(order_id)
    if not phone_orders and phone in book["by_phone"]:
        del book["by_phone"][phone]
    return phone
