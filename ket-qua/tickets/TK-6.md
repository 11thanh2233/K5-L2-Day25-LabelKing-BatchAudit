# TK-6 · lo2 xe con bị gọi là Truck

- **Mã:** TK-6
- **Batch:** lo2
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** E4
- **Hiện tượng:** 4/8 Truck của lo2 dài 3,92–4,68 m, cao 1,55–1,68 m, đúng kích thước xe con; một Bus (`s05f28:p9`) chỉ dài 6,35 m.
- **Bằng chứng:** `audit_log.csv` lo2 vòng 2 `s04f12:p17`: camera cam08 là SUV xanh 4,35 × 1,89 × 1,68 m. Kích thước các box còn lại đọc từ `data/lo2/prelabel.json`, chưa mở camera.
- **Ví dụ:** `s04f12:p17`, `s05f28:p15`, `s03f33:p3`.
- **Tác động:** 4–5 box; không đủ để là lỗi cả lô (lo2 chỉ có 10 Truck/Bus) nhưng sai class tính là phải sửa.
- **Đề nghị:** nguồn pre-label của lo2 cần ngưỡng chiều cao cho Truck (ví dụ ≥ 2,0 m) hoặc đổi về Car khi kích thước nằm trong Bảng 4.3 của Car.
- **Đã làm:** chưa sửa (`fix_lot.py` không đổi class). Ghi vào báo cáo lỗi model mục "chưa xem".
