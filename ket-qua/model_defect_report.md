# Báo cáo lỗi model · Nhóm LabelKing

Người tổng hợp: P3. Nguồn số: `batch_report.json` (trước sửa), `batch_report_sau_sua.json`, cờ box của `src/batch_checks.py` chạy trên tệp cuối, `audit_log.csv` (28 lượt mở), `qc.csv` (60 box).

## 1. Tóm tắt

Bốn lô có lỗi cả lô, mỗi lô một kiểu: lo1 lệch vị trí (L-XY, mọi box lệch khoảng 0,5 m), lo3 Cyclist quay ngược (L-YAW), lo4 Car bị co còn khoảng 0,82 lần (L-SIZE), lo6 cả lô nổi lên khoảng 0,45 m (L-Z). Cả bốn lỗi là một phép biến đổi giống nhau cho mọi box, nên nhóm sửa bằng một phép `fix_lot.py` cho mỗi lô và chạy lại script: cả 6 lô về L-NONE. lo2 và lo5 không có lỗi cả lô. Lỗi còn lại sau sửa là lỗi chung của model PointPillars: box ma trong bụi cây, gốc cây, rào (E6 chiếm 44–67% mẫu QC ở 5 lô PointPillars) và sai class giữa xe máy, xe con, xe tải.

## 2. Lỗi theo class × khoảng cách × batch

Ô ghi `cờ/box`: số box có ít nhất một cờ E2, E3 hoặc E6 của luật box trên **tệp cuối** / số box trong khoảng đó. Dòng QC ghi `lỗi/box` trong mẫu QC (mọi class).

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 | Car | 11/29 | 21/54 | 22/58 | cờ box, `lo1_fixed.json` |
| lo1 | Cyclist | 7/8 | 23/34 | 8/26 | cờ box |
| lo1 | Pedestrian | 0/1 | 2/3 | 3/5 | cờ box |
| lo1 | QC (mọi class) | 0/1 | 6/7 | 1/1 | `qc.csv` |
| lo2 | Car | 1/17 | 3/17 | 4/27 | cờ box, `prelabel.json` |
| lo2 | Cyclist | 0/3 | 5/16 | 4/11 | cờ box |
| lo2 | Pedestrian | 1/3 | 0/5 | 1/5 | cờ box |
| lo2 | Truck | 0/3 | 1/3 | 0/2 | cờ box |
| lo2 | QC (mọi class) | 0/3 | 1/3 | 1/4 | `qc.csv` |
| lo3 | Car | 4/31 | 6/43 | 23/64 | cờ box, `lo3_fixed.json` |
| lo3 | Cyclist | 4/9 | 5/15 | 6/14 | cờ box |
| lo3 | QC (mọi class) | 0/1 | 3/5 | 3/3 | `qc.csv` |
| lo4 | Car | 11/28 | 15/51 | 13/56 | cờ box, `lo4_fixed.json` |
| lo4 | Cyclist | 3/4 | 10/16 | 1/10 | cờ box |
| lo4 | QC (mọi class) | 2/3 | 2/4 | 0/2 | `qc.csv` |
| lo5 | Car | 8/29 | 17/36 | 16/58 | cờ box, `lo5_fixed.json` |
| lo5 | Cyclist | 2/2 | 9/24 | 6/21 | cờ box |
| lo5 | QC (mọi class) | 1/2 | 2/3 | 5/6 | `qc.csv` |
| lo6 | Car | 8/32 | 17/51 | 14/45 | cờ box, `lo6_fixed.json` |
| lo6 | Cyclist | 5/9 | 21/31 | 8/19 | cờ box |
| lo6 | QC (mọi class) | 1/3 | 5/6 | 1/3 | `qc.csv` |

Đọc bảng:

- Cyclist bị cờ nhiều hơn Car ở mọi lô PointPillars: 15–30 m là 9/24 (lo5) tới 23/34 (lo1), còn Car cùng khoảng là 6/43 tới 21/54. Mở camera thì phần lớn Cyclist bị cờ là box ma trên bụi cây, thân cây, rào.
- Car xa 30–50 m của lo3 có 23/64 cờ, gấp đôi lo3 dưới 30 m (10/74). Đa số là E2: mặt đất xa thưa điểm nên `ground_z` kém tin.
- lo2 có tỉ lệ cờ thấp nhất ở Car (8/61) và QC chỉ 2/10 lỗi. lo2 không có `pp_score` và có Truck/Bus, nên nhóm coi là nguồn pre-label khác; không so lo2 với lo khác "cùng model".
- Pedestrian chỉ có 1–5 box mỗi khoảng, không đủ để nói theo khoảng cách.

Trước khi sửa, bốn lỗi cả lô làm lệch các số này: lo1 có 90 cờ E2 (vòng đất quanh box lệch rơi vào bồn cây), lo4 có 49 cờ E3 (Car co), lo6 có 135 cờ E2 (cả lô nổi). Sau sửa, E3 của lo4 còn ở mức các lô khác và E2 của lo6 hết dồn về một phía (khe đáy Car từ 0,52 m về 0,07 m).

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo1 | cảm biến | Mọi class cùng lệch một vector (−0,38; +0,34) m, độc lập với score và khoảng cách: Car và Cyclist cùng muốn một phép dịch, điểm trong box tăng 45% và 72%. Một vector chung cho cả lô giống lệch ngoại tham số LiDAR khi chiếu box, không giống lỗi của mạng. |
| lo3 | model | Chỉ Cyclist bị xoay 180° (7/10 cặp ngược Car gần nhất, các lô khác 0,0–0,48); Car và Pedestrian của lo3 bình thường. Lỗi theo class là dấu hiệu nhánh hướng của model nhầm đầu/đuôi xe hai bánh. |
| lo4 | quy trình | Car co đều ba cạnh (0,80 / 0,83 / 0,82 lần Car điển hình) nhưng đáy giữ nguyên (khe đáy 0,09 m, như các lô khác). Co đều theo một hệ số và giữ đáy là dấu hiệu một bước hậu xử lý kích thước, không phải model đoán sai từng box. |
| lo6 | cảm biến | Mọi class nổi cùng mức: Car 0,52 m, Cyclist 0,56 m, Pedestrian 0,87 m trên mặt đất; Q25 của Car là 0,34 m, tức gần như không box nào chạm đất. Lệch đều theo trục z khớp với sai độ cao lắp LiDAR trong calib. |
| mọi lô PointPillars | model | Box ma E6 trong thảm thực vật và cạnh rào: 6/9 (lo1), 6/9 (lo3), 4/9 (lo4), 5/11 (lo5, thêm 2 ca chưa chắc), 6/12 (lo6) trong QC; lo2 chỉ 2/10. Lặp ở mọi lô của cùng model nên là lỗi model, không phải lỗi lô. |
| lo2 | nhãn | 4/8 Truck dài 3,92–4,68 m, cao 1,55–1,68 m (ví dụ `s04f12:p17` là SUV), một Bus dài 6,35 m. Nhầm class lặp ở nguồn pre-label của lo2, chưa đủ box để thành lỗi cả lô. |

## 4. So với Day 24

Ở Day 24, nhóm sửa pre-label từ cùng model PointPillars. Báo cáo điểm yếu v1 Day 24 ghi hai dạng lỗi chính còn lại sau lượt tác giả: **E2 ở 30–50 m (28 dòng, vì tác giả chỉ hạ đáy trong 30 m)** và **E6 trên bụi cây (21 dòng)**. Lượt tác giả thì bỏ sót vật (10 dòng, đều là E5).

- Giống nhau: E6 trên bụi cây vẫn là lỗi lớn nhất sau khi gỡ lỗi cả lô. Hôm nay QC thấy 31 box E6 trong 60 box, tập trung ở 15–30 m dọc dải cây giữa đường. Day 24 nhóm phải xoá tay; hôm nay nhóm chỉ xoá 7 box đã mở, phần còn lại đi vào phiếu TK-5.
- Giống nhau: E2 ở xa. Day 24 người gán bỏ qua đáy box ngoài 30 m; hôm nay lo3 Car 30–50 m có 23/64 cờ, cao hơn hẳn trong 30 m. Đây là điểm yếu của cả model lẫn cách đo mặt đất bằng phân vị 5% khi điểm thưa.
- Giống nhau: thiếu vật nhỏ. T1 hôm nay model bỏ sót một người đi bộ 14 m (E5), đúng dạng lỗi Day 24 ghi cho lượt tác giả.
- Khác nhau: lỗi Day 24 là lỗi của người, rải rác theo người gán (L1 còn 22 lỗi PL, L2 còn 8). Lỗi cả lô hôm nay là một phép biến đổi áp cho mọi box; một box nhìn riêng có thể chỉ lệch 0,5 m nhưng cả lô thì lệch cùng hướng. Kiểm từng box như Day 24 sẽ phải mở hơn 1 000 box của 6 lô, nên nhóm đo cả lô bằng script trước.
- Khác nhau: Day 24 v1 nâng box `s01f02:p9` lên quá tay (đáy −1,06 m trong khi điểm thấp nhất ở −1,39 m). Hôm nay mọi phép sửa độ cao đều chạy lại script để kiểm khe đáy trước và sau.

## 5. Chưa xem

- Pedestrian ở mọi lô (5–14 box mỗi lô): script không xét vì dưới 10 box. Nhóm mới mở 3 Pedestrian ở lo5 và thấy cả 3 là box ma. Chưa biết Pedestrian ở lo1, lo3, lo6 có bị lỗi cả lô hay không.
- Truck và Bus của lo2: chỉ mở 1 box (`s04f12:p17`). 4/8 Truck có kích thước của xe con, chưa xem camera từng box.
- Box thiếu (E5) trong 6 lô: nhóm không có cách đếm vật bị bỏ sót, chưa ước lượng.
- L-YAW trên Car: script chỉ so Cyclist với Car; nhóm đếm tay Car thuận/ngược chiều theo phía đường, chưa có camera xác nhận.
- Box 30–50 m: QC chỉ có 19/60 box ở khoảng này, và camera ở 40–50 m thường không đọc được (2 box lo5 ghi E6 `nhe` là "chưa chắc").
