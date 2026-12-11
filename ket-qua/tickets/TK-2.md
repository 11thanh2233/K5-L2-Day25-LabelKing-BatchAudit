# TK-2 · lo1 mọi box lệch khoảng 0,5 m trên mặt bằng

- **Mã:** TK-2
- **Batch:** lo1
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-XY
- **Hiện tượng:** dịch mọi box (−0,38; +0,34) m làm số điểm LiDAR trong box Car tăng 45%, Cyclist tăng 72%; 5 lô còn lại tăng dưới 10%.
- **Bằng chứng:** `batch_report.json` lo1 `batch_rule_xy`: `best_shift_car` (−0,35; 0,35), `best_shift_cyclist` (−0,40; 0,35). Dò lưới 0,02 m: Pedestrian cũng ra (−0,50; +0,40) nhưng chỉ 9 box. `audit_log.csv` lo1 vòng 2 `s01f29:p2`: camera cam01 thấy box thò ra khỏi xe trắng, BEV điểm dồn về một mép box.
- **Ví dụ:** `s01f29:p2` (Car, 12 m).
- **Tác động:** 220 box, mọi class. Tâm lệch khoảng 0,51 m > ngưỡng 0,3 m nên gần như cả lô tính là phải sửa.
- **Đề nghị:** kiểm ngoại tham số LiDAR của lần xuất lo1; lỗi là một vector chung, không đổi theo score hay khoảng cách.
- **Đã làm:** `lo1_fixed.json` dịch `dx = −0,38`, `dy = +0,34`, xoá thêm 2 box ma `s01f29:p10`, `p13`. Sau sửa phép dịch tốt nhất là (0; 0). Xác minh `s04f15:p22` OK.
