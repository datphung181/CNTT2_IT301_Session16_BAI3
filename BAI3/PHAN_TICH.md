# Phân tích và thiết kế: đơn thuốc An Khang

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Tạo đơn** | `phone_text` (`str`: 10 chữ số, bắt đầu bằng `0`, bỏ khoảng trắng); `items_text` (`str`: các dòng `MÃ xSỐ LƯỢNG` cách nhau dấu phẩy, mã 2–8 ký tự chữ/số, số lượng 1–10) | `Đã tạo đơn DTxxxx.` | - SĐT sai: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`<br>- Dòng thuốc sai dạng (thiếu `x`, số lượng `< 1` hoặc `> 10`, mã sai độ dài/ký tự lạ, dòng rỗng): `Lỗi: Dòng thuốc sai dạng: <phần sai>`<br>- Thuốc lặp (không phân biệt hoa/thường): `Lỗi: Thuốc lặp trong đơn: <MÃ>` |
| **2. Tra cứu theo khách** | `phone_text` (`str`); lựa chọn phụ `1` (danh sách đơn) hoặc `2` (thuốc mua nhiều nhất) | - Chọn `1`: `Các đơn: DTxxxx, ...`<br>- Chọn `2`: `Mua nhiều nhất: <MÃ> (<tổng>)` (bằng nhau lấy thuốc xuất hiện trước) | - SĐT sai: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`<br>- Khách chưa có đơn (hoặc đã hủy hết): `Lỗi: Khách <số> chưa có đơn`<br>- Chọn menu phụ sai: `Lựa chọn không hợp lệ.` |
| **3. Hủy đơn** | `order_text` (`str`: mã đơn `DTxxxx`) | `Đã hủy đơn của khách <số>.` | - Không có đơn (hoặc đã hủy trước đó): `Lỗi: Không có đơn <MÃ>` |
| **4. Thoát** | Lựa chọn `4` (`str`) | `Đang lưu <n> đơn. Tạm biệt!` | - Lựa chọn menu chính ngoài `1-4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình

1. Khởi tạo `book = make_book()` gồm 3 đơn mẫu (`DT0001`, `DT0002`, `DT0003`) và `next = 4`.
2. Lặp vô hạn:
   - In menu chính (`1. Tạo đơn`, `2. Tra cứu theo khách`, `3. Hủy đơn`, `4. Thoát`).
   - Đọc lựa chọn `choice`:
     - `1`: Nhập SĐT và chuỗi thuốc -> gọi `add_order(book, phone, items)` -> in `Đã tạo đơn DTxxxx.`. Nếu `ValueError`, in `Lỗi: <thông báo>`.
     - `2`: Nhập SĐT, in menu phụ (`1. Danh sách đơn  2. Thuốc mua nhiều nhất`), đọc `sub`:
       - `1`: Gọi `orders_of(book, phone)` -> in `Các đơn: ...`.
       - `2`: Gọi `top_medicine(book, phone)` -> in `Mua nhiều nhất: ...`.
       - Khác: In `Lựa chọn không hợp lệ.`.
       - Nếu `ValueError`, in `Lỗi: <thông báo>`.
     - `3`: Nhập mã đơn -> gọi `cancel_order(book, order_id)` -> in `Đã hủy đơn của khách <số>.`. Nếu `ValueError`, in `Lỗi: <thông báo>`.
     - `4`: In `Đang lưu <số đơn> đơn. Tạm biệt!` và thoát vòng lặp.
     - Khác: In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`.

## 3. Hai dict sau từng thao tác

| Thao tác | `orders` | `by_phone` |
|---|---|---|
| **Khởi tạo (`make_book()`)** | `{"DT0001": {"phone": "0912345678", "items": [("PARA", 2), ("VITC", 1)]}, "DT0002": {"phone": "0987654321", "items": [("AMOX", 1)]}, "DT0003": {"phone": "0912345678", "items": [("VITC", 3)]}}` | `{"0912345678": ["DT0001", "DT0003"], "0987654321": ["DT0002"]}` |
| **Chọn `2`, SĐT `0912345678`, chọn `1`** | Không đổi | Không đổi (trả về `DT0001, DT0003`) |
| **Chọn `2`, SĐT `0912345678`, chọn `2`** | Không đổi | Không đổi (trả về `VITC (4)`) |
| **Chọn `1`, SĐT `0987654321`, thuốc `PARA x1, VITC x2, para x3`** | Không đổi (lỗi thuốc lặp `PARA`, `next` vẫn là `4`) | Không đổi |
| **Chọn `1`, SĐT `0987654321`, thuốc `AMOX 2`** | Không đổi (lỗi sai dạng `AMOX 2`, `next` vẫn là `4`) | Không đổi |

## 4. Thời điểm tạo mã đơn; Big-O tra theo khách

- **Vì sao tạo mã đơn sau khi kiểm tra xong dữ liệu:** Nếu cấp mã đơn và tăng `book["next"]` trước khi kiểm tra SĐT và dòng thuốc, khi đơn bị lỗi sẽ làm mã đơn bị nhảy cóc (ví dụ từ `DT0003` nhảy lên `DT0005`), vi phạm tính liên tục của mã đơn. Kiểm tra hợp lệ toàn bộ trước rồi mới gán `DT{next:04d}` và tăng `next` đảm bảo đơn lỗi không làm mất số thứ tự.
- **Big-O tra đơn theo khách:**
  - Dùng `by_phone` (dict ánh xạ `phone -> list mã đơn`): tra cứu `orders_of` chỉ mất **$O(1)$** để tìm danh sách đơn của khách (hoặc $O(k)$ với $k$ là số đơn của riêng khách đó để sao chép danh sách), hoàn toàn không phụ thuộc tổng số đơn $N$ của toàn chuỗi nhà thuốc.
  - So với cách cũ duyệt toàn bộ list $N$ đơn: mất **$O(N)$** cho mỗi lần tra cứu; với $N = 30.000$ đơn và $3.000$ lần tra sẽ tốn khoảng $9 \times 10^7$ phép duyệt, chậm hơn rất nhiều so với tra trực tiếp qua dict.
