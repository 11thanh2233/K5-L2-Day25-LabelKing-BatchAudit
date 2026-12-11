# Báo cáo cá nhân · Nguyễn Minh Hiếu (P4)

Vai: phụ trách QC. Tôi rút mẫu 60 box, gom kết quả, viết `decision.md` và `diagnosis.json`. Lô tôi giữ: lo5 (vòng 1), lo4 (vòng 2), lo3 (vòng 3).

## Phần việc

- Rút mẫu bằng `qc_sample.py draw` với seed `LabelKing` sau khi đã có đủ 5 tệp `_fixed.json`: lo1 9, lo2 10, lo3 9, lo4 9, lo5 11, lo6 12. Chia cho người giữ từng lô.
- Gom 60 dòng: 26 OK, 31 E6, 1 E4, 2 E7. Không dòng nào `nang`.
- Viết `decision.md`: 6 lô Release, kèm lý do không theo gợi ý Rework của `qc_sample.py summary`.
- Viết `diagnosis.json` đủ 6 lô, `final_file` khớp tệp đã dùng để rút mẫu.

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | `checks.py` Day 24 bắt 2 lỗi, sót 2 | Bắt `p12` (E2), `p10` (E3); sót `p9` chìm 0,57 m và người đi bộ | QC phải xem camera, không chỉ đọc cờ |
| Lô của tôi ở vòng 1 | lo5 có thể không phải lỗi cả lô | Cờ chỉ trên Pedestrian, n = 10; khe đáy từ −0,45 tới +1,06 m, quá phân tán để là một phép dịch | Nhờ P5 mở 3 Pedestrian |
| Lô của tôi ở vòng 2 | lo4 L-SIZE, sửa Car ×1,17 | `s05f09:p13`, `s02f27:p7`: đuôi xe thò ra ngoài box | View bên cho thấy cả chiều cao cũng thấp, nên giãn đủ 3 cạnh |
| Lô của tôi ở vòng 3 | lo3 sau xoay ổn, còn một box lệch | `s04f59:p9` mũi tên cùng hướng người đạp xe; `s03f45:p17` xe máy nằm cạnh box | `p17` ghi E7, không do phép xoay |
| Một cảnh báo của script mà tôi cho là nhầm | Gợi ý Rework của `qc_sample.py summary` cho 5 lô | Mã lặp là E6, có ở mọi lô PointPillars | Theo README: lỗi model, Release |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | `lo1 s03f49:p34` | Tôi định ghi OK vì box đứng đúng chỗ có vật; nhìn kỹ là xe máy sau rào, không phải Car | Ghi E4 |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: tôi chưa thoải mái với việc cả 6 lô cùng Release. lo1 và lo3 có 6/9 box trong mẫu là box ma. Lý lẽ "lô nào cũng vậy" chỉ đứng được nếu tỉ lệ E6 của hai lô này không khác hẳn các lô còn lại. Với 9 box một lô, tôi không phân biệt được 67% và 44%. Nếu có thêm thời gian, tôi sẽ rút thêm 10 box cho lo1 và lo3 trước khi tin hẳn.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào?** Box ma ở lo5 là lỗi box: mỗi box một chỗ, khe đáy từ −0,45 tới +1,06 m, không có một phép dịch nào sửa được tất cả. Lỗi cả lô thì một con số đặc trưng cho cả class. Ví dụ L-YAW ở lo3: 7/10 Cyclist ngược hướng Car gần nhất, các lô khác 0,00–0,48. Người khác kiểm bằng `flip_share_cyclist` và `n_parallel_cyclist` của lo3 trong `batch_report.json`. Tôi cũng ghi rằng 10 cặp là ít.
2. **Bằng chứng giữ hay hoàn tác?** Với lo3, tỉ lệ ngược giảm từ 0,70 xuống 0,30, ngang lo4 (0,27). Nếu phép xoay sai, tỉ lệ sẽ nhảy lên gần 1. Xác minh trên box khác: tôi mở `s04f59:p9` (khác frame với 3 box dùng để quyết), mũi tên cùng chiều người đạp xe. Trong QC lo3 không có E1 nào.
3. **Lô sau sửa chỉ còn 7 box đủ điều kiện QC?** Xem hết 7 box, chọn Hold, ghi `qc_shortfall` trong `diagnosis.json` (ví dụ "Còn 7 box trong bán kính 50 m sau sửa") và `root_cause`, ghi lý do vào `decision.md`. 7 box không đủ để Release dù cả 7 đều OK, và `labkit` không cho đổi lô đó trong `verdict_revised.json`.
