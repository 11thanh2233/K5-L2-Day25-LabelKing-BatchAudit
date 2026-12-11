# Báo cáo cá nhân · Bùi Anh Dũng (P3)

Vai: phụ trách nhật ký. Tôi giữ `audit_log.csv`, `fix_log.csv`, ngân sách 40 lượt, báo cáo lỗi model và 6 phiếu lỗi. Lô tôi giữ: lo4 (vòng 1), lo3 (vòng 2), lo1 và lo2 (vòng 3).

## Phần việc

- Ghi 34 dòng `audit_log.csv`: 6 dòng vòng 1 (đọc báo cáo, `opened=N`) và 28 dòng mở box (`opened=Y`). Theo `audit_report.py`: 28/40 lượt, lo1 5, lo2 3, lo3 5, lo4 5, lo5 5, lo6 5.
- Ghi 6 dòng `fix_log.csv`, mỗi dòng có lý do, số box, chỉ số trước và sau, box xác minh.
- Viết `model_defect_report.md`: bảng 6 lô × class × 3 khoảng cách, bảng nguyên nhân gốc, đối chiếu với báo cáo điểm yếu v1 Day 24 mà tôi tổng hợp hôm đó.
- Viết TK-1 tới TK-6. Phiếu nào cũng dẫn được dòng nhật ký hoặc khoá trong `batch_report.json`.

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Dạng lỗi trùng Day 24: đáy box và vật nhỏ bị sót | Pre-label → v1 Day 24 cần sửa 2, xoá 1, thêm 1 | So với bảng điểm yếu v1 |
| Lô của tôi ở vòng 1 | lo4 có L-SIZE trên Car | 0/135 Car trong Bảng 4.3; trung vị 3,54 × 1,49 × 1,27 m | Xem view bên để biết đáy có bị đổi không |
| Lô của tôi ở vòng 2 | lo3 L-YAW, sửa Cyclist 180° | `s03f45:p2` xe máy hướng sang trái, mũi tên box chỉ sang phải; `p10` cùng nhóm | `p34` xe đạp không đọc được hướng, ghi mã trống |
| Lô của tôi ở vòng 3 | lo1 sau dịch đúng | `s04f15:p22` box ôm đúng xe; `s03f49:p36` là box ma có sẵn | Phép dịch không tạo lỗi mới |
| Một cảnh báo của script mà tôi cho là nhầm | 90 cờ E2 của lo1 (luật box) | Box lệch 0,5 m làm vòng đất quanh box rơi vào bồn cây | Không dùng E2 của lo1 làm bằng chứng L-Z |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | `lo3 s03f45:p10` | Nhìn riêng thì tôi tưởng đúng; xếp cạnh `p2` mới thấy cả nhóm đi một chiều | Được xoay theo cả class |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: lúc đầu tôi định viết nguyên nhân gốc của lo3 là "cảm biến" như lo1 và lo6. Đọc lại số thì chỉ Cyclist bị quay, Car và Pedestrian trong cùng lô vẫn đúng. Một lỗi cảm biến sẽ không chọn class, nên tôi đổi thành "model". Tôi vẫn chưa chắc lắm, vì cũng có thể là một bước hậu xử lý chỉ áp cho Cyclist.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào?** Lỗi một box là chuyện của box đó. Ví dụ `lo5 s01f18:p21` là box ma trên thân cây, xoá nó thì các box khác không đổi. Lỗi cả lô thì cùng một độ lệch có trên gần như mọi box của một class. Ví dụ L-SIZE ở lo4: 0/135 Car nằm trong Bảng 4.3 trong khi các lô khác 51–69%; trung vị Car bằng 0,80 / 0,83 / 0,82 lần Car điển hình. Người khác kiểm lại được bằng khoá `inside_4_3_car` và `ratio_to_typical_car` của lo4 trong `batch_report.json`.
2. **Bằng chứng giữ hay hoàn tác?** Với lo4, trước sửa 0% Car trong Bảng 4.3, sau khi nhân 1,17 có 61%; tỉ lệ so với Car điển hình thành 0,94 / 0,97 / 0,96, nằm cạnh lo3 (0,91 / 0,97 / 0,97). Khe đáy vẫn 0,09 m nên giữ đáy là đúng. Xác minh trên box khác: P5 mở `s05f09:p6` (box ôm đủ xe) và `s02f27:p9` (box dài quá đuôi khoảng 1 m, nhưng lệch này có từ trước khi giãn). Nếu box xác minh thò ra ngoài xe ở cả hai đầu, tôi sẽ đề nghị hoàn tác và thử hệ số nhỏ hơn.
3. **Lô sau sửa chỉ còn 7 box đủ điều kiện QC?** Chọn Hold. Ghi `qc_shortfall` trong `diagnosis.json`, ví dụ "Còn 7 box trong bán kính 50 m sau sửa", và điền `root_cause`. Ghi seed và số box thực tế vào `decision.md`. Giữ Hold tới lúc nộp.
