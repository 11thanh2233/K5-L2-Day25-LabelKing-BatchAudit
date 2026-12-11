# TK-1 · lo6 cả lô nổi khoảng 0,45 m trên mặt đất

- **Mã:** TK-1
- **Batch:** lo6
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-Z
- **Hiện tượng:** trung vị (đáy box − mặt đất quanh box) là 0,52 m với Car (n = 117) và 0,56 m với Cyclist (n = 56); 5 lô còn lại chỉ 0,03–0,21 m.
- **Bằng chứng:** `batch_report.json` lo6 `batch_rule_base`: `median_base_minus_ground_car` 0,518, Q25 0,337; `median_base_cyclist` −0,89 so với đáy tham chiếu −1,56. `audit_log.csv` dòng lo6 vòng 2 `s01f56:p35`: camera cam01 thấy box nằm trên nóc xe, view bên thấy điểm của xe nằm dưới đáy box.
- **Ví dụ:** `s01f56:p35` (Car, 21 m), `s03f57:p33` (Car).
- **Tác động:** 192 box (128 Car, 59 Cyclist, 5 Pedestrian). Release bản gốc thì gần như mọi box lệch tâm > 0,3 m, tính là phải sửa.
- **Đề nghị:** kiểm độ cao lắp LiDAR trong calib của lần xuất lo6; thêm bước so đáy box với mặt đất trước khi giao lô.
- **Đã làm:** `lo6_fixed.json` dịch `dz = −0,45` cho cả lô. Sau sửa khe đáy Car 0,07 m, Cyclist 0,11 m, script không còn cờ. Xác minh `s05f41:p5` và `s03f57:p23`: độ cao hợp lý, còn lỗi lẻ E4 và E6 có từ trước.
