# Pre-label có tiết kiệm công không · Nhóm LabelKing

Frame Day 24 đã đo: `s01f02` (lô L1 của nhóm ở Day 24) · bản CSV sau khi sửa: `local/t1_final.csv` (xuất từ job 76, task `D25-LABELKING-T1-s01f02`) · bản Day 24 v1: `ket-qua/snapshots/r2_L1_K2.csv` của repo Day 24 · lệnh: `python scripts/prelabel.py cost local/t1_pre.csv local/t1_final.csv --frame s01f02`

Pre-label chạy bằng PointPillars của repo Day 14 với `best_config.json` (score_thr 0,5, voxel 0,16): 19 box (17 Car, 1 Cyclist, 1 Pedestrian).

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa | 18 | 1 | 0 | 1 | 1,5 |
| pre-label → Day 24 v1 | 16 | 2 | 1 | 1 | 2,3 |
| bản bạn sửa → Day 24 v1 | 16 | 2 | 2 | 1 | 2,6 |

Vẽ mới toàn bộ tốn 1 × số box, tức 20 cho bản của mình. Sửa pre-label hết 1,5, tiết kiệm khoảng 92%. So với v1 Day 24 thì tiết kiệm 88% (2,3 trên 19).

Mình xử lý 10 box đầu theo `pp_id` (p1–p10): giữ 7, sửa 3, không xoá box nào. Ba box sửa đều là độ cao: p1 hạ 0,20 m, p10 hạ 0,17 m, p9 nâng 0,55 m. Hai box đầu lệch dưới 0,3 m nên `cost` vẫn tính là "giữ", chỉ p9 được tính là sửa. Model bỏ sót một người đi bộ trên vạch qua đường ở (−13,9; 2,1), cách 14 m, camera cam08 thấy rõ; mình thêm một box Pedestrian cao 1,76 m.

Dòng thứ ba lệch 2,6 không có nghĩa bản v1 đúng hơn. V1 nâng p9 lên tận z = −0,30 (đáy −1,06 m) trong khi điểm thấp nhất trong cột của box ở −1,39 m, nghĩa là v1 nâng quá tay. V1 cũng đổi p16 từ Car sang Cyclist, việc này đúng (cam08 thấy xe máy) nhưng p16 nằm ngoài 10 box mình xử lý.

Một lỗi `checks.py` bắt được: p12 bị `R_DAY` (E2), đáy box cao hơn mặt đất 0,35 m; p10 bị `R_SIZE` (E3) vì rộng 1,60 m, hẹp hơn mức 1,7 m của Bảng 4.3. · Một lỗi nó bỏ sót: p9 chìm dưới mặt đất khoảng 0,57 m mà không có cờ nào, và người đi bộ bị bỏ sót (E5) thì `checks.py` không có luật để bắt. Nó còn gắn E1/E6 cho p16 trong khi lỗi thật là sai class (E4).

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---|---|
| s01f02 | p4 | Car | 0,90 | 8,9 m, 1 551 điểm trong box, đáy cách mặt đất 0,10 m, dịch XY không làm tăng điểm |
| s01f02 | p7 | Car | 0,87 | 23 m nhưng vẫn 479 điểm, kích thước 4,14 × 1,73 × 1,58 nằm trong Bảng 4.3 |
| s01f02 | p8 | Car | 0,85 | 491 điểm, đáy lệch 0,13 m, camera thấy xe đỗ đúng làn |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---|---|
| s01f02 | p9 | Car | 0,83 | Điểm cao vẫn đúng chỗ nhưng đáy chìm, điểm thấp nhất trong cột ở −1,39 m còn đáy box ở −1,96 m |
| s01f02 | p16 | Car | 0,58 | Camera cam08 là xe máy có người lái, box dài 3,83 m |
| s01f02 | p19 | Car | 0,51 | 31,9 m, chỉ 8 điểm trong box, dịch 1 m vẫn không ôm được cụm điểm nào |

Tôi tin model ở Car gần (dưới 25 m) và có điểm cao vì cả 8 Car trong p1–p10 ở khoảng đó đều đúng vị trí, chỉ lệch độ cao 0,2 m. Tôi không tin nó ở vật nhỏ và vật xa: người đi bộ 14 m bị bỏ sót, xe máy bị gọi là Car, và box xa có score 0,5 chỉ có 8 điểm.
