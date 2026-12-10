# Cách chấm · Day 25

| Tiêu chí | Điểm | Bằng chứng |
| --- | ---: | --- |
| Kế hoạch và ngân sách | 8 | `audit_plan.md` đủ phần, giả thuyết bác bỏ được, đã push trước 15:00 theo ghi nhận của Coach (4); tổng `opened=Y` trong `audit_log.csv` ≤ 40, vượt mỗi 5 lượt trừ 1, và mọi thay đổi so với kế hoạch có dòng "thay đổi" (4) |
| Script đo cả lô | 15 | `batch_checks.py` chạy được trên 6 lô và xuất `batch_report.json` (3); mỗi lô bị Coach cài lỗi cả lô được cảnh báo đúng mã được 3 điểm, tối đa 9 (9); `script_note.md` nêu đúng chỗ script bỏ sót và cảnh báo nhầm (3) |
| Chẩn đoán từng lô | 27 | 4,5 điểm mỗi lô: đúng mã `L-*` (2,5) và bằng chứng (2): có số, có so với lô khác hoặc Bảng 4.3, có xem view bên hoặc camera khi cần. Mỗi lần báo lỗi cả lô ở một lô không có lỗi: lô đó 0 điểm chẩn đoán và trừ thêm 1 điểm (mục này không âm) |
| Sửa và công sửa còn lại | 12 | Mức giảm công sửa so với mức có thể giảm, tính trung bình các lô còn nhiều chỗ cải thiện (6), xem công thức bên dưới. Mỗi lô bị cài lỗi mà tham số sửa nằm trong dung sai được 0,75, tối đa 3; `fix_log.csv` đủ lý do, phạm vi, số trước/sau (3) |
| Báo cáo lỗi model và phiếu lỗi | 13 | `model_defect_report.md`: bảng class × khoảng cách × lô có số (3), đối chiếu đúng ít nhất hai điểm yếu của nhóm ở Day 24 (2), nguyên nhân gốc hợp lý (2); ≥ 3 phiếu đủ trường (3) và bằng chứng khớp khi Coach xem lại (3) |
| Quyết định và QC | 12 | Quyết định 6 lô chấm theo bảng điểm bên dưới, tối đa 9, thấp nhất 0 (9). QC (3), mỗi ý 0,75: xem ≥ 60 box hợp lệ, không trùng, thuộc tệp cuối; ≥ 8 mỗi lô; seed ghi trong `decision.md`; `qc.csv` đủ cột. Không có box hợp lệ thì phần QC bằng 0 |
| Phản biện và slide | 8 | 5 slide đúng khuôn, có số cụ thể và "điều tôi bỏ sót" (4); khi bị chất vấn: trả lời có số (2), nhận đúng chỗ "chưa kiểm" (1), dùng số liệu giải thích vì sao giữ hoặc đổi quyết định (1) |
| Exit ticket | 5 | 3 câu trong báo cáo cá nhân: câu 1 và 2 mỗi câu 2 điểm, câu 3 là 1 điểm |

Tổng 100 điểm, chấm theo nhóm. Coach có thể cộng hoặc trừ điểm cá nhân theo quan sát.

**Bảng điểm quyết định (mỗi lô).** Lô "còn hỏng" nghĩa là sau khi nhóm sửa vẫn còn lỗi cả lô: một mã `L-*` lặp trên cả một class, lệch rõ so với các lô khác của cùng model. Lô cũng tính là hỏng nếu công sửa trên tệp cuối vượt 1,2 lần lô gốc. Lỗi lẻ mà model nào cũng có không làm lô hỏng; ghi vào phiếu lỗi.

| Thực tế sau khi sửa | Release | Hold | Rework |
| --- | ---: | ---: | ---: |
| còn hỏng | −1,5 | +0,75 | +1,5 |
| tốt | +1,5 | +0,75 | 0 |

Lô đã sửa tốt mà ghi Rework được 0 điểm. Ở `lock-d25`, `labkit` chỉ cảnh báo nếu Hold hoặc Rework thiếu hoặc sai `root_cause`. Coach tính điểm theo phán quyết cuối ở `submit-d25`. Nếu lô có trong `ket-qua/verdict_revised.json`, dùng mục sửa của lô đó, gồm cả `root_cause`. Các lô còn lại dùng `ket-qua/diagnosis.json`. Hold hoặc Rework cuối thiếu hoặc sai `root_cause` nhận nửa số điểm quyết định lô mà phán quyết đó đạt được.

Đổi quyết định sau phản biện bằng `verdict_revised.json` (đổi được nhiều lô), trừ 1 điểm ở mục Quyết định và QC. Điểm giải thích giữ hay đổi chấm riêng ở mục Phản biện. Quyết định ban đầu lấy ở `lock-d25`; slide và bản sửa chấm ở `submit-d25`. Box mở trong T1 thuộc 6 lô tính vào ngân sách 40.

## Công sửa và dung sai

Chỉ xét box trong bán kính ngang 50 m. Ghép từng box của bạn với một box chuẩn khi nhìn từ trên xuống chúng chồng nhau ít nhất một nửa (IoU BEV ≥ 0,5). Một cặp tính là **phải sửa** nếu khác class, tâm 3D lệch > 0,3 m, yaw lệch > 10° (tính cả đầu–đuôi, 0–360°), hoặc một cạnh lệch > 0,2 m.

**Công sửa = 0,3 × số box xóa + 1 × số box thêm + 0,5 × số box sửa.**

Mức cải thiện = **(công gốc − công tệp cuối) / (công gốc − công tham chiếu)**, giới hạn trong [0, 1]. "Công tham chiếu" là công sửa của bản đã gỡ đúng lỗi cả lô, vẫn còn sai số tự nhiên của model. Lô có mức có thể giảm (công gốc − công tham chiếu) dưới 0,5 không tính vào trung bình. Điểm phần này = 6 × trung bình.

Dung sai cho lô bị cài lỗi: ±10° với yaw, ±0,05 với hệ số kích thước, ±0,1 m với độ cao, 0,15 m (khoảng cách thẳng) với dịch ngang.
