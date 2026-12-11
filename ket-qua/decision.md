# Quyết định cho 6 batch · Nhóm LabelKing

Seed QC: `random.seed("LabelKing")` · lệnh: `python scripts/qc_sample.py draw data --group LabelKing --fixed ket-qua --out ket-qua/qc.csv` · số box: 60 (lo1 9, lo2 10, lo3 9, lo4 9, lo5 11, lo6 12), rút trên tệp cuối sau khi đã có đủ 5 tệp `_fixed.json`.

| Batch | Quyết định | Lỗi hàng loạt | Số lỗi `chinh` trong mẫu | Số lỗi `nang` | Nguyên nhân gốc | Số liệu |
|---|---|---|---|---:|---|---|
| lo1 | Release | L-XY, đã sửa `dx −0,38`, `dy +0,34` | 7/9 (6 E6, 1 E4) | 0 | cảm biến | trước: dịch tốt nhất (−0,35; +0,35), điểm +45%; sau: (0; 0), +0%. QC không có E7. |
| lo2 | Release | L-NONE | 2/10 (2 E6) | 0 | – | Car 0,99 / 1,02 / 1,01 lần Car điển hình, khe đáy 0,08 m, dịch tốt nhất ≤ 0,2 m. |
| lo3 | Release | L-YAW Cyclist, đã xoay 180° | 6/9 (6 E6) | 0 | model | Cyclist ngược Car gần nhất 0,70 → 0,30; QC không có E1. |
| lo4 | Release | L-SIZE Car, đã giãn 1,17 giữ đáy | 4/9 (4 E6) | 0 | quy trình | Car 0% → 61% trong Bảng 4.3; tỉ lệ 0,80/0,83/0,82 → 0,94/0,97/0,96. QC không có E3. |
| lo5 | Release | L-NONE, chỉ xoá 5 box ma | 5/11 (5 E6), thêm 2 E6 `nhe`, 1 E7 `nhe` | 0 | – | khe đáy Car 0,14 m, Cyclist 0,03 m; cờ Pedestrian bản đầu là box ma (3/3 box mở). |
| lo6 | Release | L-Z, đã hạ `dz −0,45` | 7/12 (6 E6, 1 E7) | 0 | cảm biến | khe đáy Car 0,52 → 0,07 m, Cyclist 0,56 → 0,11 m; QC không có E2. |

Tóm tắt `qc_sample.py summary`: lo1 0,778 · lo2 0,2 · lo3 0,667 · lo4 0,444 · lo5 0,455 · lo6 0,583 (tỉ lệ lỗi `nang` + `chinh`). Gợi ý của script là Rework cho lo1, lo3, lo4, lo5, lo6 vì E6 lặp > 30% mẫu.

Luật quyết định nhóm dùng: giữ bảng trong README, **không theo gợi ý Rework của `qc_sample.py`**. Lý do:

1. Mã lặp trong QC là E6 (box ma trên bụi cây, gốc cây, rào), không phải mã của lỗi cả lô đã sửa. Không lô nào còn E1, E2, E3 hay E7 lặp lại: E7 chỉ có 1 box ở lo6 và 1 box `nhe` ở lo5.
2. E6 lặp ở cả 5 lô PointPillars với mức gần nhau (44–78%), lô nào cũng có dải cây giữa đường. README ghi: các lô khác của cùng model cũng lệch như vậy thì là lỗi model, ghi vào báo cáo lỗi model, lô vẫn Release. Đã ghi ở TK-5.
3. `batch_report_sau_sua.json` không cảnh báo lô nào; mọi chỉ số đã về khoảng của các lô khác.

Chỗ tôi chưa chắc:

- lo3: bằng chứng hướng chỉ có 10 cặp Cyclist–Car và 2 box đọc rõ hướng trên camera. Nếu Coach hỏi, số đếm theo phía đường (17 ngược / 3 thuận) là bằng chứng thứ hai, nhưng cũng chưa xác nhận bằng camera từng box.
- lo6: ba cách đo cho ra mức nổi khác nhau, 0,37 m (điểm thấp nhất trong cột box), 0,44 m (vòng đất quanh box) và 0,47 m (đáy thô so với lô khác). Nhóm chọn 0,45. Nếu mức cài thật là 0,35 m thì phép sửa nằm sát mép dung sai ±0,1 m.
- lo1 và lo3 có tỉ lệ lỗi QC cao nhất (6/9 E6). Nếu Coach coi E6 của hai lô này là kiểu lặp khác (L-OTHER) thì Release sẽ sai; nhóm không có số nào cho thấy E6 ở hai lô này khác lô khác ngoài mẫu 9 box.
