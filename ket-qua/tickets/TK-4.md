# TK-4 · lo3 Cyclist quay ngược 180°

- **Mã:** TK-4
- **Batch:** lo3
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** L-YAW
- **Hiện tượng:** 7/10 Cyclist song song với Car gần nhất (≤ 8 m) lại ngược hướng Car đó (0,70); các lô khác 0,00–0,48.
- **Bằng chứng:** `batch_report.json` lo3 `batch_rule_yaw`: `flip_share_cyclist` 0,7, `n_parallel_cyclist` 10. Đếm theo phía đường: 17 Cyclist lo3 đi ngược chiều luồng xe bên đó, chỉ 3 thuận chiều (lo2 22 thuận/2 ngược). `audit_log.csv` lo3 vòng 2 `s03f45:p2`: camera cam08 thấy xe máy hướng sang trái, mũi tên box chỉ sang phải.
- **Ví dụ:** `s03f45:p2`, `s03f45:p10`.
- **Tác động:** 38 Cyclist. Lệch yaw 180° vượt ngưỡng 10° nên mỗi box là một box phải sửa; ảnh hưởng dự đoán hướng đi của xe hai bánh.
- **Đề nghị:** kiểm nhánh dự đoán hướng của model cho xe hai bánh; Car và Pedestrian cùng lô không bị.
- **Đã làm:** `lo3_fixed.json` xoay Cyclist `dyaw = π`. Sau sửa tỉ lệ ngược còn 0,30. Bằng chứng chỉ dựa trên 10 cặp và 2 box đọc rõ hướng; box thứ 3 (`s03f45:p34`) không đọc được.
