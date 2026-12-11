# Báo cáo cá nhân · Trần Quang Nam (P1)

Vai: phụ trách hướng dẫn và trưởng nhóm. Tôi viết kế hoạch, chốt ngưỡng cho từng mã L-*, giữ luật quyết định và nguyên nhân gốc. Lô tôi giữ: lo1, lo2 (vòng 1), lo6 (vòng 2), lo5 (vòng 3).

## Phần việc

- Viết `audit_plan.md` trước khi xem số đo: 5 giả thuyết, mỗi cái có ngưỡng bác bỏ. Chia 40 lượt: 18 cho vòng 2, 12 cho vòng 3, 10 dự phòng.
- Đọc báo cáo script cho lo1 và lo2, sau đó mở 3 box lo6 và quyết phép sửa `dz −0,45`.
- Ghi 4 dòng "thay đổi" vào kế hoạch khi script đổi ngưỡng và khi lo5 cần thêm lượt.
- Chốt nguyên nhân gốc cho 4 lô bị lỗi. Tiêu chí của tôi: lỗi chung cho mọi class là cảm biến; lỗi riêng một class là model; một hệ số đều và giữ đáy là quy trình.

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Pre-label tiết kiệm 92% công trên `s01f02` | Công sửa 1,5 trên 20 box; v1 Day 24 nâng `p9` quá tay | Không cần thêm |
| Lô của tôi ở vòng 1 | lo1 có L-XY; lo2 sạch | lo1: Car và Cyclist cùng muốn dịch (−0,38; +0,35). lo2: Car 0,99 / 1,02 / 1,01 | Mở 3 box lo1 để chắc không phải box ma |
| Lô của tôi ở vòng 2 | lo6 có L-Z cho cả lô | `s01f56:p35` nằm trên nóc xe; khe đáy Car 0,52 m, Cyclist 0,56 m | Hạ `dz −0,45`, chạy lại script |
| Lô của tôi ở vòng 3 | lo5 không cần xác minh phép sửa | lo5 chỉ xoá 5 box ma, không có phép sửa cả lô | Ghi vào kế hoạch là không mở vòng 3 |
| Một cảnh báo của script mà tôi cho là nhầm | lo5 L-Z trên Pedestrian (bản đầu) | n = 10, Q25 là −0,20 m: chỉ vài box cao, không phải cả class | Thêm điều kiện Q25 cho L-Z |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | `lo6 s03f57:p33` | Tôi định chỉ hạ độ cao, camera cho thấy bụi cây sau rào | Ghi E6, đưa vào TK-5 |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: tôi vẫn phân vân về lo6. Ba cách đo cho 0,37, 0,44 và 0,47 m. Tôi chọn 0,45 vì hai trong ba cách nằm quanh đó. Sau sửa, cột điểm dưới đáy Cyclist lo6 thấp hơn đáy 0,21 m, các lô khác khoảng 0,11 m, nên có thể tôi hạ hơi nhiều.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào?** Lỗi một box nằm ở một chỗ, nguyên nhân là box đó. Lỗi cả lô là cùng một sai lệch lặp trên cả class. Ví dụ L-Z ở lo6: trung vị (đáy box − mặt đất) của 117 Car là 0,52 m và phân vị 25% là 0,34 m, trong khi 5 lô còn lại chỉ 0,05–0,14 m. Ai chạy `batch_checks.py` trên lo6 cũng ra số này.
2. **Bằng chứng giữ hay hoàn tác?** Tôi giữ phép `dz −0,45` vì khe đáy Car giảm từ 0,52 m xuống 0,07 m, nằm trong khoảng của lô khác, và script hết cờ. Xác minh trên box khác: P2 mở `s05f41:p5` và `s03f57:p23`, hai box không bị dùng để chọn tham số. Độ cao cả hai hợp lý. Nếu khe đáy đổi dấu, ví dụ thành −0,3 m, tôi hoàn tác.
3. **Lô sau sửa chỉ còn 7 box đủ điều kiện QC?** Xem hết 7 box, chọn Hold và ghi `qc_shortfall` trong `diagnosis.json`, ví dụ "Còn 7 box trong bán kính 50 m sau sửa", kèm `root_cause`. Ghi lý do vào `decision.md`. Giữ Hold tới lúc nộp, không đổi trong `verdict_revised.json`.
