# TK-3 · lo4 Car bị co còn khoảng 0,82 lần

- **Mã:** TK-3
- **Batch:** lo4
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-SIZE
- **Hiện tượng:** trung vị Car lo4 là 3,54 × 1,49 × 1,27 m, bằng 0,80 / 0,83 / 0,82 lần Car điển hình; 0/135 Car nằm trong Bảng 4.3, các lô khác 51–69%.
- **Bằng chứng:** `batch_report.json` lo4 `batch_rule_size`: `inside_4_3_car` 0,0, `ratio_to_typical_car` [0,801; 0,826; 0,822]. So phân vị với lo3/lo5/lo6: dài 0,85–0,88, rộng 0,85–0,87, cao 0,85 lần. Khe đáy Car 0,09 m như các lô khác nên đáy không đổi. `audit_log.csv` lo4 vòng 2 `s05f09:p13`, `s02f27:p7`: đuôi xe thò ra ngoài box.
- **Ví dụ:** `s05f09:p13`, `s02f27:p7`.
- **Tác động:** 135 Car. Cạnh dài hụt khoảng 0,5–0,7 m, vượt ngưỡng 0,2 m, nên gần như mọi Car phải sửa. Cyclist của lo4 bình thường (97% trong bảng).
- **Đề nghị:** tìm bước hậu xử lý kích thước của lần xuất lo4 (một hệ số chung, giữ đáy).
- **Đã làm:** `lo4_fixed.json` nhân 1,17 cả ba cạnh Car, `--keep-base`. Sau sửa trung vị 4,14 × 1,74 × 1,49 m, 61% trong bảng. Xác minh `s05f09:p6` OK.
