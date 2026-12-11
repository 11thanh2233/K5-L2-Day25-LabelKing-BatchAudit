# Báo cáo cá nhân · Võ Duy Thành (P2)

Vai: phụ trách script. Tôi viết `src/batch_checks.py` và chạy `fix_lot.py` cho 5 lô. Lô tôi giữ: lo3 (vòng 1), lo1 + lo2 (vòng 2), lo6 (vòng 3).

## Phần việc

- Thêm 4 hàm `batch_rule_*` vào starter: `batch_rule_base` (L-Z), `batch_rule_size` (L-SIZE), `batch_rule_xy` (L-XY), `batch_rule_yaw` (L-YAW). Thêm `batch_rule_codes`, hàm này chỉ ghi tỉ lệ E2/E3/E6 vào evidence và không bao giờ cờ.
- Sửa `run()` để lô không có cờ vẫn giữ evidence của mọi quy tắc. Bản starter trả `evidence: {}` cho lô sạch, như vậy không có số để so lô này với lô khác.
- `batch_rule_xy` dò lưới 25 × 25 bước 0,05 m, đếm điểm LiDAR nằm trong footprint, chỉ lấy điểm cao hơn đáy box 0,25 m. Chạy cả 6 lô hết khoảng 35 s.
- Đổi ngưỡng một lần sau khi P5 mở box lo5 (xem dòng "thay đổi" trong kế hoạch).
- Chạy `fix_lot.py` tạo `lo1/3/4/5/6_fixed.json` rồi chạy lại script ra `batch_report_sau_sua.json`.

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Model Day 14 của tôi tốt với Car gần, yếu ở vật nhỏ | 19 box, 3 sửa đáy, sót 1 người đi bộ ở 14 m | Không có luật script nào bắt E5 |
| Lô của tôi ở vòng 1 | lo3 có thể là L-YAW | `flip_share_cyclist` 0,70 trên 10 cặp; lo1 0,45, lo6 0,48 | 10 cặp là ít, cần camera |
| Lô của tôi ở vòng 2 | lo1 L-XY, lo2 sạch | lo1 `s01f29:p2`: BEV điểm dồn về một mép box. lo2 `s04f12:p17`: "Truck" là SUV | Dò lưới mịn 0,02 m: Car (−0,38; +0,32), Cyclist (−0,40; +0,34) |
| Lô của tôi ở vòng 3 | Phép `dz` của lo6 đúng hướng | `s05f41:p5` và `s03f57:p23` hết lơ lửng; cả hai vẫn là lỗi lẻ (E4, E6) | Không |
| Một cảnh báo của script mà tôi cho là nhầm | lo4 Car "muốn" dịch (−0,40; −0,10), +22% điểm | Car bị co 15% nên dịch về phía cụm điểm là ôm thêm điểm | Đã chặn bằng điều kiện hai class cùng hướng |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | `lo1 s01f29:p10` | Tôi tưởng chỉ là một Car lệch XY như cả lô; camera là bồn cây đỏ | Xoá bằng `--drop` |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: `batch_rule_yaw` chỉ so Cyclist với Car. Nếu cả Car của một lô cùng quay 180° thì tỉ lệ tương đối không đổi, script không thấy. Tôi đã đếm tay Car theo phía đường và không lô nào bị đảo, nhưng phép đếm này chưa vào script vì trục đường đổi theo frame.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào?** Lỗi một box thì tham số sửa khác nhau giữa các box. Lỗi cả lô thì một bộ tham số dùng được cho cả class. Ví dụ L-XY ở lo1: `batch_rule_xy` tìm thấy phép dịch (−0,35; +0,35) cho Car làm điểm trong box tăng 45%, và (−0,40; +0,35) cho Cyclist làm tăng 72%. Hai class độc lập ra cùng một vector. Kiểm lại bằng `python src/batch_checks.py data --out x.json`, đọc `best_shift_*` của lo1.
2. **Bằng chứng giữ hay hoàn tác?** Với lo1, trước sửa `best_shift_car` là (−0,35; 0,35), `points_gain_car` 0,45. Sau sửa là (0; 0) và 0,0. Nếu phép dịch sai hướng thì sau sửa vẫn còn một phép dịch khác 0, và lúc đó tôi hoàn tác. Xác minh trên box khác: P3 mở `s04f15:p22`, box ôm đúng xe; box này không nằm trong 3 box dùng để chọn tham số.
3. **Lô sau sửa chỉ còn 7 box đủ điều kiện QC?** `qc_sample.py draw` lấy cả 7 box và bù từ lô khác cho đủ 60. Nhóm xem hết 7 box, chọn Hold, ghi `qc_shortfall` trong `diagnosis.json` và `root_cause`, ghi số thực tế vào `decision.md`. `labkit` kiểm điều này qua `require_sparse_hold`, nên không đổi được trong `verdict_revised.json`.
