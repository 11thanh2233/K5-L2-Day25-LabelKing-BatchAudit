# Cách chấm · Day 25

| Tiêu chí | Điểm | Bằng chứng |
| --- | ---: | --- |
| Kế hoạch và ngân sách | 8 | `audit_plan.md` đủ phần, có giả thuyết bác bỏ được, commit trước 15:00 (4); tổng lượt soi `opened=Y` trong `audit_log.csv` ≤ 40, vượt mỗi 5 lượt trừ 1, và mọi thay đổi so với kế hoạch đều có dòng "thay đổi" (4) |
| Script cấp lô | 15 | `batch_checks.py` chạy được trên 6 lô và xuất `batch_report.json` (3); mỗi kiểu lỗi cả lô được cờ đúng lô và đúng kiểu được 3 điểm, tối đa 9 (9); `script_note.md` nêu đúng điều script bỏ lọt và cờ nhầm (3) |
| Chẩn đoán từng lô | 27 | 4,5 điểm mỗi lô: đúng kiểu `L-*` (2,5) và bằng chứng (2): có số, có so sánh với lô khác hoặc Bảng 4.3, có xác nhận view bên hoặc camera khi cần. Mỗi lần báo lỗi cả lô ở một lô không có lỗi hệ thống: lô đó 0 điểm phần chẩn đoán và trừ thêm 1 điểm chung (cả mục không âm) |
| Sửa và công sửa còn lại | 12 | Công sửa còn lại (0,3·xóa + 1·thêm + 0,5·sửa) giảm so với pre-label gốc, trung bình 6 lô; lô sau sửa tệ hơn trước thì 0 (6); tham số sửa cả lô nằm trong dung sai coach đặt (3); `fix_log.csv` đủ lý do, phạm vi, số trước/sau (3) |
| Hồ sơ lỗi model và phiếu lỗi | 13 | `model_defect_report.md`: bảng lớp × khoảng cách × lô có số (3), đối chiếu đúng ít nhất hai điểm yếu của nhóm ở Day 24 (2), nguyên nhân gốc hợp lý (2); ≥ 3 phiếu đủ trường (3) và bằng chứng khớp lần kiểm lại của coach (3) |
| Phán quyết và QC | 12 | Phán quyết 6 lô chấm theo ma trận hậu quả bên dưới, tối đa 9, thấp nhất 0; thiếu `root_cause` ở lô Hold/Rework thì phần này nhân 0,5 (9); QC ≥ 60 box, ≥ 8 mỗi lô, seed ghi trong `decision.md`, `qc.csv` đủ cột (3) |
| Phản biện và slide | 8 | 5 slide đúng khuôn, có số cụ thể và "điều tôi bỏ sót" (4); khi bị chất vấn: trả lời có số (2), nhận đúng chỗ "chưa kiểm" (1), lần sửa phán quyết (nếu có) kèm số liệu mới (1) |
| Exit ticket | 5 | 3 câu cá nhân, tự chấm theo đáp án coach phát cuối buổi |

Tổng 100 điểm, chấm theo nhóm. Coach có thể cộng hoặc trừ điểm cá nhân theo quan sát.

**Ma trận hậu quả.** "Hỏng" nghĩa là sau khi nhóm sửa, lô vẫn còn lỗi cả lô: một kiểu `L-*` lặp trên cả một lớp, lệch rõ so với các lô khác của cùng model. Phép sửa làm lô tệ hơn pre-label gốc cũng tính là hỏng. Lỗi lẻ từng box mà model nào cũng có không làm lô hỏng; ghi chúng vào phiếu lỗi và hồ sơ lỗi model.

| Lô thật sau sửa | Release | Hold | Rework |
| --- | ---: | ---: | ---: |
| còn hỏng | −1,5 | +0,75 | +1,5 |
| tốt | +1,5 | +0,75 | 0 |

Vì vậy lô bạn đã sửa xong mà vẫn ghi Rework được 0 điểm. Lô sửa đúng thì ghi Release.

Sửa phán quyết sau phiên phản biện được một lần (đổi được nhiều lô trong lần đó) và trừ 1 điểm khỏi mục Phán quyết và QC. Soi lô thật trong T1 tính vào ngân sách 40. Công cụ tự kiểm của repo chỉ soát hồ sơ.
