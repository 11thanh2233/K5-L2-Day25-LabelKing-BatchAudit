# Ghi chú script · Nhóm LabelKing

Lệnh: `python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv` (khoảng 35 s cho 6 lô, phần lâu nhất là dò phép dịch XY). Mọi quy tắc lô chỉ xét class có ≥ 10 box trong bán kính 50 m; riêng L-SIZE cần ≥ 15.

## 1. Quy tắc đo cả batch bắt được gì, với ngưỡng nào

| Quy tắc | Đo gì | Ngưỡng cờ | Lô bị cờ | Số của lô bị cờ | Các lô còn lại |
|---|---|---|---|---|---|
| `batch_rule_xy` → L-XY | phép dịch (dx, dy) trên lưới −0,6…0,6 m, bước 0,05 m, làm nhiều điểm LiDAR rơi vào box nhất | ≥ 0,25 m, tăng ≥ 15% điểm, **hai class cùng muốn** một phép dịch (lệch nhau ≤ 0,2 m) | lo1 | Car (−0,35; +0,35) tăng 45%; Cyclist (−0,40; +0,35) tăng 72% | dịch tốt nhất ≤ 0,2 m, tăng ≤ 9% (trừ lo4 Car, xem mục 2) |
| `batch_rule_yaw` → L-YAW | tỉ lệ Cyclist lệch > 135° so với Car gần nhất trong 8 m, chỉ tính cặp song song | > 0,6 với ≥ 8 cặp | lo3 | 0,70 (7/10 cặp) | lo1 0,45 · lo2 0,00 · lo4 0,27 · lo5 0,23 · lo6 0,48 |
| `batch_rule_size` → L-SIZE | tỉ lệ box trong Bảng 4.3; trung vị l/w/h của Car chia cho Car điển hình 4,42 × 1,80 × 1,55 | < 30% trong bảng, hoặc Car có cạnh ngoài 0,88–1,15 lần | lo4 | Car 0% trong bảng; tỉ lệ 0,80 / 0,83 / 0,82 | Car 51–69% trong bảng; tỉ lệ dài 0,91–0,99 |
| `batch_rule_base` → L-Z | trung vị (đáy box − `ctx.ground_z`) | > 0,30 m **và** phân vị 25% > 0,15 m (hoặc đối xứng phía âm) | lo6 | Car 0,52 m (Q25 0,34); Cyclist 0,56 m (Q25 0,23) | Car 0,05–0,14 m; Cyclist 0,03–0,21 m |
| `batch_rule_codes` | tỉ lệ E2/E3/E6 theo class từ ba luật box | không cờ, chỉ để đối chiếu | – | – | – |

Script còn ghi gợi ý tham số sửa: lo1 `suggest_dxdy` (−0,38; +0,35), lo6 `suggest_dz` −0,44 (Car) và −0,48 (Cyclist). Dò lại trên lưới 0,02 m cho lo1 ra Car (−0,38; +0,32), Cyclist (−0,40; +0,34), nhóm dùng (−0,38; +0,34).

Chạy lại trên tệp đã sửa (`batch_report_sau_sua.json`): cả 6 lô về L-NONE. lo1 dịch tốt nhất còn (0; 0), lo3 tỉ lệ ngược còn 0,30, lo4 tỉ lệ Car 0,94 / 0,97 / 0,96, lo6 khe đáy Car còn 0,07 m.

## 2. Cảnh báo nhầm đã thấy (batch nào, vì sao)

- **lo5, bản script đầu tiên.** Khi L-Z chỉ dùng trung vị và L-SIZE chỉ cần 10 box, lo5 bị cờ cả L-Z và L-SIZE trên Pedestrian: khe đáy trung vị 0,49 m (n = 10), chỉ 20% trong Bảng 4.3. P5 mở 3 box (`s01f18:p21`, `s01f40:p29`, `s02f33:p18`), cả 3 là thân cây hoặc cột, không có người. Khe đáy cao vì box ma đứng trên bồn cây; phân vị 25% là −0,20 m, tức không phải cả class bị nâng. Đã thêm điều kiện phân vị 25% cho L-Z và nâng ngưỡng L-SIZE lên 15 box. Sau sửa, lo5 không còn cờ, còn lo6 vẫn bị cờ vì Q25 của Car là 0,34 m.
- **lo4 Car "muốn" dịch (−0,40; −0,10), tăng 22% điểm.** Box bị co 15% nên dịch về phía cụm điểm thì ôm thêm được điểm. Đây là lý do L-XY đòi hai class cùng hướng: Cyclist của lo4 không muốn dịch (0,05; 0), nên lo4 không bị cờ L-XY.
- **Luật box E2 ở lo1:** 90 cờ E2, phần lớn trên Cyclist. Sau khi box lệch 0,5 m, vòng đất quanh box rơi vào bồn cây và vỉa hè nên mặt đất ước lượng sai. Không dùng số E2 của lo1 làm bằng chứng L-Z.
- **Ngưỡng L-YAW sát:** lo1 0,45 và lo6 0,48 không xa ngưỡng 0,6, trong khi lo3 chỉ có 10 cặp. Một mình con số 0,70 chưa đủ; P3 phải xem camera `s03f45:p2` (xe máy hướng sang trái, mũi tên box chỉ sang phải) mới sửa.

## 3. Thứ script không bắt được và cách nhóm bù bằng cách mở box

- **Box ma (E6) trong bụi cây, gốc cây, rào.** `rule_points` chỉ cờ box < 5 điểm, nhưng box ma trong bụi cây có hàng trăm điểm. QC thấy E6 chiếm 44–67% mẫu ở cả 5 lô PointPillars. Bù bằng xem camera khi mở box và khi QC.
- **Sai class.** Script không có luật nào cho E4: "Truck" ở lo2 dài 4,35 m, cao 1,55–1,68 m là xe con hoặc SUV (`s04f12:p17`); `lo1 s03f49:p34` "Car" là xe máy. Chỉ thấy khi mở camera.
- **L-YAW trên Car.** Luật so Cyclist với Car, nên nếu cả Car của một lô bị xoay 180° thì tỉ lệ tương đối vẫn bình thường. Nhóm đếm tay Car theo phía đường (thuận chiều/ngược chiều) cho cả 6 lô, không lô nào đảo chiều, nhưng chưa đưa phép đếm này vào script vì trục đường đổi theo frame.
- **Class ít box.** Pedestrian chỉ có 5–14 box mỗi lô, Truck/Bus chỉ có ở lo2 (8 và 2 trong 50 m). Không luật lô nào xét được; dựa vào QC và phiếu lỗi.
- **Box thiếu (E5).** Script chỉ đọc box đã có. Ở T1 model bỏ sót một người đi bộ 14 m; trong 6 lô nhóm chưa có cách đếm vật bị bỏ sót.
