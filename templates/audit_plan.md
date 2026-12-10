# Kế hoạch kiểm định · Nhóm <mã>

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- H1: <batch nào / class nào / kiểu lỗi nào> vì <lý do>. Bác bỏ nếu <số>.
- H2:
- H3:

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box (z − h/2) | Car, Truck, … | đáy tham chiếu trong README | |
| | | | | |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | | | | | |
| lo2 | | | | | |
| lo3 | | | | | |
| lo4 | | | | | |
| lo5 | | | | | |
| lo6 | | | | | |
| **Cộng** | | | | | **40** |

Cách rút box: <vd: 3 box bị cảnh báo nặng nhất + 2 box ngẫu nhiên (có seed) mỗi batch>

## 4. Khi nào dừng, khi nào kết luận

- Script cảnh báo một batch: mở tối đa <n> box, xem góc nhìn bên và camera để xác nhận trước khi sửa cả batch.
- Coi batch không có lỗi hàng loạt khi <điều kiện>; vẫn mở ngẫu nhiên <n> box để tránh bỏ sót.
- Kết luận là lỗi hàng loạt khi <điều kiện>.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

-
