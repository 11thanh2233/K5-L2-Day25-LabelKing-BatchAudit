# Cách chấm · Day 25

| Tiêu chí | Điểm | Bằng chứng |
| --- | ---: | --- |
| Kế hoạch và ngân sách | 8 | `audit_plan.md` đủ phần, có giả thuyết bác bỏ được, đã push trước 15:00 theo ghi nhận của Coach (4); tổng lượt soi `opened=Y` trong `audit_log.csv` ≤ 40, vượt mỗi 5 lượt trừ 1, và mọi thay đổi so với kế hoạch đều có dòng "thay đổi" (4) |
| Script cấp lô | 15 | `batch_checks.py` chạy được trên 6 lô và xuất `batch_report.json` (3); mỗi lô coach cài lỗi hệ thống được cờ đúng kiểu được 3 điểm, tối đa 9 (9); `script_note.md` nêu đúng điều script bỏ lọt và cờ nhầm (3) |
| Chẩn đoán từng lô | 27 | 4,5 điểm mỗi lô: đúng kiểu `L-*` (2,5) và bằng chứng (2): có số, có so sánh với lô khác hoặc Bảng 4.3, có xác nhận view bên hoặc camera khi cần. Mỗi lần báo lỗi cả lô ở một lô không có lỗi hệ thống: lô đó 0 điểm phần chẩn đoán và trừ thêm 1 điểm chung (cả mục không âm) |
| Sửa và công sửa còn lại | 12 | Phần công sửa giảm được so với mức có thể cải thiện, trung bình các lô đủ dư địa (6), theo công thức bên dưới. Mỗi lô cài lỗi hệ thống có tham số nằm trong dung sai được 0,75, tối đa 3; `fix_log.csv` đủ lý do, phạm vi, số trước/sau (3) |
| Hồ sơ lỗi model và phiếu lỗi | 13 | `model_defect_report.md`: bảng lớp × khoảng cách × lô có số (3), đối chiếu đúng ít nhất hai điểm yếu của nhóm ở Day 24 (2), nguyên nhân gốc hợp lý (2); ≥ 3 phiếu đủ trường (3) và bằng chứng khớp lần kiểm lại của coach (3) |
| Phán quyết và QC | 12 | Phán quyết 6 lô chấm theo ma trận hậu quả bên dưới, tối đa 9, thấp nhất 0; lô có phán quyết cuối Hold/Rework mà thiếu hoặc ghi sai `root_cause` chỉ nhận nửa điểm ô của chính lô đó. Bộ tự kiểm cảnh báo và vẫn cho khóa, nộp nếu hồ sơ hợp lệ (9); QC kiểm ≥ 60 box hợp lệ, không trùng và thuộc file cuối; ≥ 8 mỗi lô; seed ghi trong `decision.md`; `qc.csv` đủ cột. Mỗi điều đạt được 0,75, phần QC bằng 0 nếu chưa có box hợp lệ. Lô không đủ box có thể nộp Hold theo guide, điểm QC vẫn theo mốc 60 và 8 (3) |
| Phản biện và slide | 8 | 5 slide đúng khuôn, có số cụ thể và "điều tôi bỏ sót" (4); khi bị chất vấn: trả lời có số (2), nhận đúng chỗ "chưa kiểm" (1), dùng số liệu để giải thích vì sao giữ hoặc đổi phán quyết (1) |
| Exit ticket | 5 | 3 câu trong báo cáo cá nhân. Mỗi câu đầu 2 điểm, câu cuối 1 điểm. Đối chiếu với đáp án Coach cuối buổi |

Tổng 100 điểm, chấm theo nhóm. Coach có thể cộng hoặc trừ điểm cá nhân theo quan sát.

**Ma trận hậu quả.** "Hỏng" nghĩa là sau khi nhóm sửa, lô vẫn còn lỗi cả lô: một kiểu `L-*` lặp trên cả một lớp, lệch rõ so với các lô khác của cùng model. Lô cũng tính là hỏng nếu công sửa trên file cuối vượt 1,2 lần lô gốc. Lỗi lẻ từng box mà model nào cũng có không làm lô hỏng; ghi chúng vào phiếu lỗi và hồ sơ lỗi model.

| Lô thật sau sửa | Release | Hold | Rework |
| --- | ---: | ---: | ---: |
| còn hỏng | −1,5 | +0,75 | +1,5 |
| tốt | +1,5 | +0,75 | 0 |

Vì vậy lô bạn đã sửa xong mà vẫn ghi Rework được 0 điểm. Lô sửa đúng thì ghi Release.

Sửa phán quyết sau phiên phản biện bằng một `verdict_revised.json`, có thể đổi nhiều lô. Chỉ trừ 1 điểm khỏi mục Phán quyết và QC khi có đổi phán quyết. Điểm giải thích giữ hoặc đổi được chấm riêng ở mục Phản biện và slide. Phán quyết ban đầu nằm ở `lock-d25`; slide và bản sửa được chấm ở `submit-d25`. Soi lô thật trong T1 tính vào ngân sách 40. Công cụ tự kiểm của repo chỉ soát hồ sơ.

## Công sửa và dung sai

Xét box trong bán kính ngang 50 m. Ghép một-một bằng IoU nhìn từ trên ≥ 0,5. Một cặp tính là sửa nếu khác lớp, tâm 3D lệch > 0,3 m, yaw lệch > 10° trên cả vòng hoặc có kích thước lệch > 0,2 m. Công sửa = 0,3·xóa + 1·thêm + 0,5·sửa.

Coach tính phần cải thiện bằng **(công gốc − công file cuối) / (công gốc − công tham chiếu)** và giới hạn kết quả trong [0, 1]. Bản tham chiếu là bản đã gỡ lỗi hệ thống cần sửa, giữ phần sai số tự nhiên của model. Lô có dư địa dưới 0,5 công sửa được bỏ khỏi trung bình. Điểm phần này bằng 6 nhân trung bình trên các lô được tính. Dung sai cho các lô cài lỗi là ±10° với yaw, ±0,05 với hệ số kích thước, ±0,1 m với Z và 0,15 m theo khoảng cách véc-tơ với dịch XY.
