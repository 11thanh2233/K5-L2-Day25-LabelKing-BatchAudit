# Kế hoạch kiểm định · Nhóm LabelKing

Viết lúc chỉ có số box theo class và danh sách frame (`python check_setup.py --data data --counts`):

| Lô | Frame | Car | Cyclist | Pedestrian | Truck | Bus | Ghi chú |
|---|---|---:|---:|---:|---:|---:|---|
| lo1 | 6 | 142 | 69 | 9 | 0 | 0 | Cyclist nhiều nhất trong 6 lô |
| lo2 | 6 | 82 | 34 | 14 | 11 | 4 | Không có `pp_score`, `pp_id`; duy nhất có Truck/Bus |
| lo3 | 6 | 138 | 38 | 7 | 0 | 0 | |
| lo4 | 6 | 135 | 30 | 5 | 0 | 0 | |
| lo5 | 6 | 123 | 49 | 10 | 0 | 0 | |
| lo6 | 6 | 128 | 59 | 5 | 0 | 0 | |

lo2 có cấu trúc khác 5 lô kia (không điểm tin cậy, có Truck/Bus) nên nhóm coi lo2 có thể là nguồn pre-label khác. Mọi so sánh "lô khác cùng model" sẽ dùng lo1, lo3, lo4, lo5, lo6; lo2 so riêng với Bảng 4.3.

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- H1 (L-Z): ít nhất một lô có cả class Car hoặc Cyclist nằm lệch mặt đất, vì lỗi độ cao lặp lại là kiểu lỗi cả lô dễ xảy ra nhất khi xuất pre-label. Bác bỏ nếu ở mọi lô, trung vị (đáy box − mặt đất quanh box) của mỗi class có ≥ 10 box nằm trong ±0,30 m.
- H2 (L-SIZE): ít nhất một lô có Car bị co hoặc giãn đều. Bác bỏ nếu ở mọi lô, trung vị dài/rộng/cao của Car nằm trong 0,88–1,15 lần Car điển hình (4,42 × 1,80 × 1,55 m) và ≥ 30% Car nằm trong Bảng 4.3.
- H3 (L-YAW): ít nhất một lô có Cyclist bị quay ngược. Bác bỏ nếu ở mọi lô, tỉ lệ Cyclist lệch > 135° so với Car gần nhất trong 8 m (chỉ tính cặp song song) ≤ 0,6, hoặc 3 box Cyclist mở trên camera đều đúng hướng.
- H4 (L-XY): ít nhất một lô có box lệch đều trên mặt bằng. Bác bỏ nếu không lô nào có hai class cùng "muốn" một phép dịch ≥ 0,25 m làm số điểm LiDAR trong box tăng ≥ 15%.
- H5 (lo2 sạch): lo2 không có lỗi cả lô. Bác bỏ nếu một chỉ số ở H1–H4 vượt ngưỡng trên lo2, hoặc QC thấy một mã lỗi lặp > 30% mẫu lo2 mà các lô khác không có.

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box (z − h/2) | Car, Cyclist, Pedestrian, Truck | đáy tham chiếu trong README | chỉ để đối chiếu |
| Trung vị (đáy box − `ctx.ground_z`) | class có ≥ 10 box | 0 m và các lô khác | > 0,30 m hoặc < −0,30 m |
| Tỉ lệ box trong Bảng 4.3, trung vị l/w/h | class có ≥ 10 box | Bảng 4.3, Car điển hình | < 30% trong bảng; Car lệch ngoài 0,88–1,15 lần |
| Phép dịch (dx, dy) làm nhiều điểm rơi vào box nhất | class có ≥ 10 box | (0, 0) | ≥ 0,25 m, tăng ≥ 15% điểm, hai class cùng hướng |
| Tỉ lệ Cyclist ngược Car gần nhất (≤ 8 m) | Cyclist | các lô khác | > 0,6 với ≥ 8 cặp |
| Tỉ lệ box theo mã E2/E3/E6 | mọi class | các lô khác | chỉ để đối chiếu, không cảnh báo lô |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 3 | 2 | 2 | 7 |
| lo2 | 0 | 3 | 2 | 1 | 6 |
| lo3 | 0 | 3 | 2 | 2 | 7 |
| lo4 | 0 | 3 | 2 | 2 | 7 |
| lo5 | 0 | 3 | 2 | 1 | 6 |
| lo6 | 0 | 3 | 2 | 2 | 7 |
| **Cộng** | 0 | 18 | 12 | 10 | **40** |

T1 làm trên frame Day 24 `s01f02`, không thuộc 6 lô nên không trừ ngân sách.

Cách rút box: lô bị script cảnh báo thì mở 3 box có số đo lệch rõ nhất của class bị cảnh báo, ở 6–22 m để camera đủ rõ. Lô không bị cảnh báo thì rút 3 box ngẫu nhiên trong 6–22 m bằng `random.Random("LabelKing")`. Vòng 3 rút 2 box khác (seed `"LabelKing-v3"`) trên tệp đã sửa.

## 4. Khi nào dừng, khi nào kết luận

- Script cảnh báo một batch: mở tối đa 3 box, xem view bên, BEV và camera để xác nhận trước khi sửa cả batch.
- Coi batch không có lỗi hàng loạt khi không chỉ số nào ở mục 2 vượt ngưỡng; vẫn mở 3 box ngẫu nhiên để tránh bỏ sót.
- Kết luận là lỗi hàng loạt khi chỉ số vượt ngưỡng trên class có ≥ 10 box, lệch rõ so với các lô còn lại, và ít nhất 2/3 box mở ra thấy cùng lỗi.
- Một mã lỗi lặp trên mọi lô của cùng model (ví dụ box ma) là lỗi model: ghi phiếu, không tính là lỗi cả lô.
- Sau khi sửa: chạy lại script, chỉ giữ phép sửa nếu cờ biến mất và 2 box xác minh không xấu đi; ngược lại hoàn tác.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- thay đổi 11:55: ngưỡng L-Z thêm điều kiện phân vị 25% (đáy − mặt đất) > 0,15 m, L-SIZE cần ≥ 15 box/class, vì bản đầu cảnh báo lo5 Pedestrian (n = 10) và 3 box mở ra đều là thân cây/cột.
- thay đổi 11:55: lo5 vòng 2 mở 5 box thay vì 3 (lấy 2 lượt dự phòng của lo5 và lo2) vì 3 box Pedestrian đầu đều là box ma, cần xem thêm 2 Cyclist ở `s05f19` để biết có phải lỗi cả lô không.
- thay đổi 11:55: lo2 và lo5 không mở vòng 3 vì lo2 không sửa và lo5 chỉ xoá box ma, không có phép sửa cả lô để xác minh. Tổng dùng 28/40 lượt, dư 12.
- thay đổi 11:55: L-XY và L-YAW không dùng tham số "mở tối đa 3 box rồi sửa" cho lo3: box thứ 3 (`s03f45:p34`) không đọc được hướng, nhóm vẫn sửa vì 2/3 box rõ hướng đều ngược và chỉ số về 0,30 sau sửa.
