# Phân tích và thiết kế: lượt dùng mã khuyến mãi

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add_code(code, max_uses)` | `code`: `str`; `max_uses`: `int` | Chuỗi `Đã thêm mã X (N lượt)`; lưu số lượt ban đầu | Mã đã tồn tại (kể cả khác hoa/thường hoặc thừa khoảng trắng): `Mã đã tồn tại: X`; `max_uses < 1`: `Số lượt không hợp lệ: N`. Không ghi đè mã cũ |
| `use(customer, code)` | `customer`: `str`; `code`: `str` | Chuỗi `Áp dụng X cho KH (còn N lượt)`; đồng thời trừ một lượt và ghi nhận cặp đã dùng | Mã không tồn tại: `Mã không tồn tại: X`; khách đã dùng cặp này: `KH đã dùng mã X`; mã hết lượt: `Mã X đã hết lượt`. Từ chối không thay đổi dữ liệu |
| `remaining(code)` | `code`: `str` | Số nguyên lượt còn lại, kể cả `0` khi hết | Mã không tồn tại: `-1` |

Tất cả mã và khách được chuẩn hóa bằng `normalize()` trước khi tra cứu.

## 2. Chạy tay use của kịch bản

Trong kịch bản có sẵn ở cuối tệp là **5 lệnh `use`** (không phải 6). Bảng dưới đây ghi đủ cả 5 lệnh thực tế, không tự thêm lệnh vào kịch bản.

| Lệnh | Lượt còn lại XANH50 | Các cặp (khách, mã) đã dùng | Thông báo |
|---|---:|---|---|
| Ban đầu, sau `add_code("XANH50", 2)` | 2 | `{}` | — |
| `use("KH001", "XANH50")` | 1 | `{("KH001", "XANH50")}` | `Áp dụng XANH50 cho KH001 (còn 1 lượt)` |
| `use("kh001 ", " xanh50")` | 1 | `{("KH001", "XANH50")}` | `KH001 đã dùng mã XANH50` |
| `use("KH002", "XANH50")` | 0 | `{("KH001", "XANH50"), ("KH002", "XANH50")}` | `Áp dụng XANH50 cho KH002 (còn 0 lượt)` |
| `use("KH003", "XANH50")` | 0 | Không đổi | `Mã XANH50 đã hết lượt` |
| `use("KH003", "TET2026")` | 0 | Không đổi | `Mã không tồn tại: TET2026` |

### Kịch bản riêng: ba khách dùng mã TET có 2 lượt, xen kẽ khách dùng lại

Dự đoán trước khi chạy: KH001 thành công, KH002 thành công làm mã hết lượt; KH001 dùng lại phải nhận thông báo đã dùng (vì kiểm tra trùng trước hết lượt); KH003 là khách mới nên nhận thông báo hết lượt.

| Lệnh | Kết quả dự đoán | Kết quả chạy thật |
|---|---|---|
| `use("KH001", "TET")` | `Áp dụng TET cho KH001 (còn 1 lượt)` | `Áp dụng TET cho KH001 (còn 1 lượt)` |
| `use("KH002", "TET")` | `Áp dụng TET cho KH002 (còn 0 lượt)` | `Áp dụng TET cho KH002 (còn 0 lượt)` |
| `use("KH001", "TET")` | `KH001 đã dùng mã TET` | `KH001 đã dùng mã TET` |
| `use("KH003", "TET")` | `Mã TET đã hết lượt` | `Mã TET đã hết lượt` |

Sau bốn lệnh: `remaining("TET") == 0`; tập đã dùng là `{("KH001", "TET"), ("KH002", "TET")}`. Kết quả chạy thật khớp dự đoán.

## 3. Thiết kế dữ liệu, khóa tuple

Dùng hai cấu trúc:
- `codes`: `dict` ánh xạ `mã khuyến mãi -> số lượt còn lại`. Ví dụ `{"XANH50": 2}`. Tra cứu và cập nhật số lượt trung bình O(1).
- `used_pairs`: `set` chứa các tuple `(mã khách, mã khuyến mãi)` đã áp dụng thành công. Ví dụ `{("KH001", "XANH50")}`. Kiểm tra khách đã dùng mã trung bình O(1).

Dùng tuple vì cần xem **cặp khách và mã** là một khóa duy nhất, có thứ tự và không thay đổi. Tuple chứa hai chuỗi bất biến nên hash được và dùng làm phần tử của set. Nếu chỉ lưu khách thì sẽ chặn khách dùng mã khác; nếu chỉ lưu mã thì sẽ chặn tất cả khách dùng mã đó.

Một lần áp dụng thành công phải cập nhật cả hai: giảm `codes[code]` đi 1 và thêm `(customer, code)` vào `used_pairs`. Chỉ thực hiện sau khi vượt qua toàn bộ kiểm tra.

## 4. Thứ tự kiểm tra

Trong `use`, kiểm tra theo đúng thứ tự:
1. Mã có tồn tại không.
2. Cặp `(customer, code)` đã dùng chưa.
3. Mã còn lượt không.

Thứ tự này quyết định thông báo khi nhiều điều kiện cùng sai. Ví dụ: mã `A` có 1 lượt; khách `KH1` đã dùng `A`, nên lượt còn lại là 0. Nếu `KH1` gọi `use("KH1", "A")` lần nữa:
- Kiểm tra “đã dùng” trước “hết lượt” → `KH1 đã dùng mã A` (đúng đặc tả).
- Kiểm tra “hết lượt” trước “đã dùng” → `Mã A đã hết lượt` (sai thông báo theo thứ tự yêu cầu).

## 5. Chi phí nếu dùng list

Nếu lưu khách đã dùng bằng list cho mỗi mã, mỗi lần kiểm tra `customer in list` có thể phải so sánh lần lượt O(k), với k là số khách đã dùng mã đó. Trong kịch bản 100.000 yêu cầu:
- 60.000 yêu cầu đầu tiên thành công, lần lượt kiểm tra danh sách có độ dài từ 0 đến 59.999: tổng `0 + 1 + ... + 59.999 = 1.799.970.000` phép so sánh.
- 20.000 yêu cầu tiếp theo là khách mới (KH060000 đến KH079999), nhưng mã đã hết lượt. Do phải kiểm tra “đã dùng” trước “hết lượt”, mỗi yêu cầu quét danh sách 60.000 khách: `20.000 × 60.000 = 1.200.000.000`.
- 20.000 yêu cầu cuối là khách KH000000 đến KH019999 đã dùng; tìm thấy lần lượt ở các vị trí đầu danh sách: `1 + 2 + ... + 20.000 = 200.010.000`.

Tổng cộng khoảng **3.199.980.000 phép so sánh** trong trường hợp danh sách lưu theo thứ tự thêm và tìm tuyến tính. Set giúp kiểm tra trung bình O(1), phù hợp với tải lớn.

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Thêm `("XANH50", 2)` | `Đã thêm mã XANH50 (2 lượt)`; còn 2 | `Đã thêm mã XANH50 (2 lượt)`; còn 2 |
| Thêm lại `(" xanh50 ", 9)` | `Mã đã tồn tại: XANH50`; lượt vẫn 2 | `Mã đã tồn tại: XANH50`; lượt vẫn 2 |
| Thêm `("SANBAY", 0)` | `Số lượt không hợp lệ: 0`; `remaining("SANBAY") == -1` | `Số lượt không hợp lệ: 0`; trả -1 |
| `use("kh001", "xanh50")` sau khi thêm XANH50 có 2 lượt | `Áp dụng XANH50 cho KH001 (còn 1 lượt)` | `Áp dụng XANH50 cho KH001 (còn 1 lượt)` |
| Khách KH001 dùng lại `xanh50` sau lần thành công | `KH001 đã dùng mã XANH50`; lượt không đổi | `KH001 đã dùng mã XANH50`; lượt không đổi |
| Mã A có 1 lượt; KH1 dùng A thành công rồi dùng A lần nữa | Lần hai trả `KH1 đã dùng mã A`, không báo hết lượt | `KH1 đã dùng mã A` |
| Mã A có 1 lượt; KH2 dùng sau khi KH1 dùng hết | `Mã A đã hết lượt`; lượt còn 0 | `Mã A đã hết lượt`; lượt còn 0 |
| Mã C chưa tồn tại; KH1 gọi `use("KH1", "C")` | `Mã không tồn tại: C` | `Mã không tồn tại: C` |
| KH1 dùng A rồi dùng B, cả hai còn lượt | Cả hai lần đều áp dụng thành công | Cả hai lần đều áp dụng thành công |
| 100.000 yêu cầu: 80.000 khách, mã TET có 60.000 lượt | 60.000 thành công; còn 0; yêu cầu cuối báo KH019999 đã dùng TET | 60.000 thành công; còn 0; yêu cầu cuối báo KH019999 đã dùng mã TET |

## 7. Độ phức tạp

Gọi `c` là số mã đã đăng ký và `u` là số cặp khách-mã đã dùng thành công.

| Hàm | Thời gian trung bình | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| `normalize(text)` | O(L) | O(L) cho chuỗi chuẩn hóa | Phải đọc và tạo chuỗi sau `strip().upper()`; L là độ dài chuỗi |
| `PromoBook.__init__()` | O(1) | O(1) ban đầu | Khởi tạo dict và set rỗng |
| `add_code(code, max_uses)` | O(L) trung bình | O(1) mỗi mã mới | Chuẩn hóa chuỗi O(L); tra dict trung bình O(1); thêm một cặp khóa-giá trị |
| `use(customer, code)` | O(C + L) trung bình | O(1) mỗi lần thành công | Chuẩn hóa hai chuỗi; tra dict và set trung bình O(1); thêm tuple vào set khi thành công |
| `remaining(code)` | O(L) trung bình | O(1) | Chuẩn hóa mã rồi tra dict trung bình O(1) |

Trong đó L/C là độ dài chuỗi đầu vào. Tổng bộ nhớ lưu trữ của sổ là **O(c + u)**: dict có tối đa c mã và set có tối đa u cặp khách-mã đã áp dụng thành công. Các phép tra cứu dict/set có độ phức tạp trung bình O(1).
