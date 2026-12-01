# Phản biện mã do AI viết: thống kê chi tiêu theo nhóm lồng nhau

## 1. Các bộ dữ liệu thử

| Bộ | Dữ liệu | Hàm | Kết quả đúng | Kết quả của mã AI | Đúng / Sai | Sau khi sửa |
|---|---|---|---|---|---|---|
| 1 | `[120000, -20000]` | `total_spending` | `100000` | `120000` | Sai | `100000` |
| 2 | `[100000, [30000, -5000], 5000]` | `total_spending` | `130000` | `135000` | Sai | `130000` |
| 3 | `[100, [200, 300]]` | `count_transactions` | `3` | `4` | Sai | `3` |
| 4 | `[[], [100, []], 200]` | `count_transactions` | `2` | `5` | Sai | `2` |
| 5 | `[[1, [2, [3]]], [4]]` | `deepest_level` | `4` | `2` | Sai | `4` |
| 6 | Dữ liệu lồng 5000 cấp | `total_spending_loop` | `100` | `RecursionError` | Sai | `100` |

Mã AI ở bộ 6 bị `RecursionError` vì được gọi đệ quy; sau sửa, tổng lập trình vòng duyệt ngăn xếp cho ra `100`.

## 2. Các lỗi tìm được

| Lỗi | Bộ dữ liệu làm lộ lỗi | Dòng lệnh gây lỗi | Nguyên nhân |
|---|---|---|---|
| 1 | `[120000, -20000]` | `elif item > 0: total += item` | Chỉ cộng số dương, làm mất hoàn tiền và số âm không được trừ vào tổng. |
| 2 | `[100, [200, 300]]` | `count += 1 + count_transactions(item)` | Tăng 1 cho chính list như thể đó là giao dịch; nhóm rỗng và nhóm con cũng bị đếm sai. |
| 3 | `[[1, [2, [3]]], [4]]` | `deepest = deepest_level(item) + 1` | Gán đè kết quả thay vì lấy mức sâu lớn nhất; nhóm lồng sâu ở đầu bị nhóm nông sau ghi đè. |
| 4 | Dữ liệu lồng 5000 cấp | `total_spending(item)` (gọi đệ quy) | Số lần gọi đệ quy vượt giới hạn ngăn xếp của Python. Đây là lỗi về độ sâu, không phải lỗi công thức. |

### Chạy tay lỗi 1

Với `[120000, -20000]`:

1. `item = 120000`: không phải list, `item > 0` đúng, cộng `120000`.
2. `item = -20000`: không phải list, `item > 0` sai, không cộng.
3. Kết quả mã AI: `120000`; kết quả đúng: `120000 + (-20000) = 100000`.

### Chạy tay lỗi 2

Với bộ nhỏ nhất `[100] + [[200]]`:

1. `100` là giao dịch, `count = 1`.
2. `[200]` là một nhóm: mã AI cộng `1`, rồi `count_transactions([200]) = 1`.
3. Kết quả mã AI: `1 + 1 + 1 = 3`, trong khi chỉ có hai số `100` và `200`, nên kết quả đúng là `2`.

Bảng chạy tay lỗi đếm nhóm rỗng `[[]]`:

| Phần tử | Mã AI cộng thêm | Kết quả đúng cộng thêm |
|---|---:|---:|
| `[]` | `1 + count([]) = 1` | `count([]) = 0` |

### Chạy tay lỗi 3

Với `[[1, [2]], [3]]`:

| Vị trí | Chiều sâu trả về cho nhóm | Mã AI gán | Mức lớn nhất đến lúc đó |
|---|---:|---:|---:|
| Nhóm đầu `[1, [2]]` | `deepest([2]) + 1 = 2` | `3` | `3` |
| Nhóm sau `[3]` | `1` | `deepest([3]) + 1 = 2` | Đúng vẫn phải là `3`, nhưng mã AI đổi thành `2` |

### Ba câu hỏi kiểm tra cho hàm chứa lỗi

**`total_spending(items)`**

- Tiêu chí dừng: `items` rỗng hoặc không còn list nào để gọi đệ quy; vòng lặp kết thúc trả `total = 0`.
- Bước thu nhỏ: mỗi lần gặp list, gọi hàm với list con ngắn hơn về khía cạnh độ lồng.
- Ghép kết quả: cộng tổng giao dịch và tổng của từng list con; hiện nay số âm cũng phải được cộng trực tiếp.

**`count_transactions(items)`**

- Tiêu chí dừng: list rỗng, vòng lặp không chạy và trả `0`.
- Bước thu nhỏ: gọi đệ quy cho từng list con thay vì tính chính list đó là giao dịch.
- Ghép kết quả: chỉ cộng `1` khi phần tử là số; cộng kết quả đếm của mỗi list con, không cộng thêm `1` cho list.

**`deepest_level(items)`**

- Tiêu chí dừng: list không có list con thì trả `1`.
- Bước thu nhỏ: gọi hàm cho từng list con.
- Ghép kết quả: cấp hiện tại bằng `1 +` chiều sâu lớn nhất của các list con; dùng `max`, không gán kết quả cuối cùng của vòng lặp.

## 3. Độ sâu call stack

Dữ liệu lồng `d` cấp cần tối thiểu `d + 1` lần vào hàm đệ quy khi tính tổng (`d` lời gọi cho các list con và lời gọi gốc). Mỗi lời gọi chiếm một frame trong call stack.

Thử trên Python 3.14.5 64-bit, giới hạn đệ quy mặc định `1000`, với cấu trúc list lồng nhau:

- Dữ liệu lồng 999 cấp: `total_spending` chạy được.
- Dữ liệu lồng 1000 cấp: `total_spending` báo `RecursionError`.
- Với luồng kiểm tra của `kiem_tra.py`, `threading.stack_size(64 * 1024 * 1024)` làm vùng nhớ stack lớn hơn nhưng vẫn không thay giới hạn đệ quy mặc định 1000 của Python.

Ngưỡng cụ thể có thể khác nhẹ theo phiên bản Python, implementation và số frame khác của chương trình. Đây là kết quả đã thử trong môi trường hiện tại.

## 4. Nhật ký giữ – sửa – loại bỏ

| Phần trong mã của AI | Quyết định (giữ / sửa / loại bỏ) | Lý do |
|---|---|---|
| Cách nhận biết nhóm con `type(item) == list` | Giữ | Phù hợp kiểu dữ liệu bài toán: list là nhóm, số nguyên là giao dịch. |
| `elif item > 0` trong `total_spending` | Sửa | Đổi thành cộng mọi số để số âm được trừ. |
| `count += 1 + count_transactions(item)` | Sửa | Chỉ đếm số giao dịch, bỏ `1` đại diện cho nhóm. |
| `deepest = deepest_level(item) + 1` | Sửa | Dùng `max` để không làm mất chiều sâu lớn nhất. |
| Lời giải thích "xử lý được mọi độ sâu" | Loại bỏ | Python có giới hạn call stack; đệ quy không xử lý được vô hạn độ sâu. |

## 5. Giải pháp thứ hai

Ý tưởng:

Giữ một danh sách `pending` chứa các list cần duyệt. Lấy từng list ra khỏi danh sách, duyệt phần tử:

- Nếu phần tử là số: cộng trực tiếp vào `total`.
- Nếu phần tử là list: đưa list đó vào `pending`, không gọi hàm đệ quy.

Mã giả:

```text
total = 0
pending = [items]
while pending không rỗng:
    current = pending.pop()
    for item in current:
        if item là list:
            pending.append(item)
        else:
            total = total + item
return total
```

| Tiêu chí | total_spending (đệ quy, đã sửa) | total_spending_loop |
|---|---|---|
| Thời gian (Big-O) | O(n), n là tổng số phần tử và list con | O(n), mỗi phần tử được duyệt đúng một lần |
| Bộ nhớ phụ (Big-O) | O(d), call stack theo độ sâu | O(w), ngăn xếp chứa list chờ; trường hợp lồng thẳng là O(d) |
| Độ sâu dữ liệu chịu được | Khoảng 999 cấp trong môi trường đã thử | Chạy được dữ liệu 5000 cấp đã thử |
| Dễ đọc | Dễ hiểu, gần mô tả bài toán | Rõ ràng, chỉ thêm vòng lặp và ngăn xếp |
| Phù hợp với dữ liệu thường / dữ liệu lỗi | Phù hợp 2–3 cấp; không xử lý dữ liệu lỗi sâu | Phù hợp cả dữ liệu thường và dữ liệu lỗi 5000 cấp |

Giải pháp chọn cho màn hình và lý do:

Chọn `total_spending_loop` làm giải pháp chính cho màn hình: dữ liệu thường vẫn được xử lý nhanh và cách xử lý không phụ thuộc giới hạn đệ quy của Python. Giữ `total_spending` đệ quy đã sửa để đáp ứng yêu cầu Lesson 03 và minh họa cách truy xuất tổng theo cấu trúc lồng; giải pháp vòng lặp là hàng rào khi dữ liệu từ ứng dụng cũ lồng sâu bất thường.
