# Báo cáo cá nhân · Lê Vĩnh Khải (P5)

Vai: thành viên thứ 5. Mình làm T1, giữ giờ và đổi vòng, kiểm tên tệp, làm slide. Lô mình giữ: lo6 (vòng 1), lo5 (vòng 2), lo4 (vòng 3).

## Phần việc

- T1: chạy PointPillars Day 14 với `best_config.json` trên `s01f02` ra 19 box. Mình tạo task CVAT 1 frame, xử lý 10 box đầu, thêm 1 người đi bộ bị sót, rồi đo 3 lệnh `cost`.
- Mở 5 box lo5 ở vòng 2 (3 Pedestrian + 2 Cyclist dự phòng), cả 5 là box ma.
- Kiểm tên tệp trước khi khoá: `lo<n>_fixed.json`, `tickets/TK-*.md`, tên báo cáo theo MSSV.
- Làm `present.pdf`: 5 slide, chỉ có bảng và biểu đồ.

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Sửa pre-label rẻ hơn vẽ lại, tiết kiệm 92% | Công 1,5 trên 20 box. Hai lần hạ đáy 0,2 m không tính vào công vì dưới ngưỡng 0,3 m | Box xa, score 0,5 vẫn cần xem |
| Lô của tôi ở vòng 1 | lo6 nổi cả lô | Khe đáy Car 0,52 m, Cyclist 0,56 m, Pedestrian 0,87 m | Đưa P1 mở box trước khi sửa |
| Lô của tôi ở vòng 2 | lo5 không có lỗi cả lô | 3 Pedestrian là thân cây/cột; `s05f19:p23`, `p27` là mép làn và dải cây | Chỉ xoá 5 box ma |
| Lô của tôi ở vòng 3 | lo4 sau giãn ổn | `s05f09:p6` ôm đủ xe, đáy chạm đường | `s02f27:p9` dài quá đuôi, nhưng lệch có từ trước |
| Một cảnh báo của script mà tôi cho là nhầm | lo5 L-SIZE Pedestrian (bản đầu) | 20% trong Bảng 4.3 vì box ma trên thân cây có kích thước lạ | Script nâng ngưỡng L-SIZE lên 15 box |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | `lo5 s01f40:p29` | Ở 7 m, 353 điểm, mình tưởng là người thật; camera là thân cây, người đạp xe đứng ở bên phải box | Xoá |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: mình định chỉ xem camera, nhưng ở `s01f40` camera gần nhất bị thân xe che. Hai box lo5 ở 40–49 m trong QC cũng vậy, mình chỉ ghi được E6 `nhe` kèm "chưa chắc". Lần sau mình sẽ xem view bên LiDAR trước rồi mới tới camera.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào?** Lỗi một box như `s01f40:p29` thì sửa box đó là xong. Lỗi cả lô thì cả class lệch cùng một kiểu. Ví dụ L-Z ở lo6: khe đáy Car 0,52 m, Cyclist 0,56 m, trong khi lô khác chỉ 0,03–0,21 m. Ai chạy script cũng đọc được `median_base_minus_ground_car` của lo6.
2. **Bằng chứng giữ hay hoàn tác?** Mình xác minh lo4: trước sửa Car chỉ 0,80 / 0,83 / 0,82 lần Car điển hình, sau sửa là 0,94 / 0,97 / 0,96, khe đáy vẫn 0,09 m. Mình mở 2 box khác 3 box dùng để quyết (`s05f09:p6`, `s02f27:p9`). Box đầu ôm đủ xe; box sau dài hơn xe nhưng lệch về một phía, không phải do giãn. Giữ. Nếu cả hai box đều thò quá hai đầu xe thì hoàn tác.
3. **Lô sau sửa chỉ còn 7 box đủ điều kiện QC?** Chọn Hold, xem hết 7 box, ghi `qc_shortfall` trong `diagnosis.json` (ví dụ "Còn 7 box trong bán kính 50 m sau sửa") cùng `root_cause`, và ghi vào `decision.md`. Không đổi sau phản biện.
