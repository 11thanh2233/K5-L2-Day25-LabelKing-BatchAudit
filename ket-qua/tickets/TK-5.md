# TK-5 · Box ma trong bụi cây, gốc cây, rào ở mọi lô PointPillars

- **Mã:** TK-5
- **Batch:** lo1, lo3, lo4, lo5, lo6
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** E6
- **Hiện tượng:** QC thấy E6 ở 6/9 box lo1, 6/9 lo3, 4/9 lo4, 7/11 lo5 (2 ca chưa chắc), 6/12 lo6; lo2 (nguồn khác) chỉ 2/10.
- **Bằng chứng:** `qc.csv` 31 dòng E6; `audit_log.csv` 12 lượt mở thấy E6, ví dụ lo5 `s01f18:p21` (thân cây), `s02f33:p18` (cột). `rule_points` của script không bắt được vì box ma trong bụi cây vẫn có hàng trăm điểm.
- **Ví dụ:** `lo5 s01f40:p29` (Pedestrian trên thân cây, 7 m), `lo6 s03f57:p3` (Cyclist trên cột biển chỉ đường), `lo1 s03f21:p20` (Car trên vạch qua đường có cọc tiêu).
- **Tác động:** khoảng một nửa số Cyclist và Pedestrian dọc dải cây giữa đường. Release vẫn được vì lỗi đều ở mọi lô cùng model; người gán phải xoá tay.
- **Đề nghị:** thêm mẫu âm (bụi cây, thân cây, cột) khi huấn luyện; nâng ngưỡng score riêng cho Cyclist/Pedestrian.
- **Đã làm:** xoá 7 box ma đã mở (2 ở lo1, 5 ở lo5). Không xoá box ma mà nhóm chưa mở.
