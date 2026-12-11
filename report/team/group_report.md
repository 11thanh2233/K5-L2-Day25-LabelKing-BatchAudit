# Báo cáo nhóm · Day 25

- **Mã nhóm và level:** LabelKing · K5-L2
- **Phân công:** [TEAM.md](../../TEAM.md). P1 Trần Quang Nam (hướng dẫn, trưởng nhóm), P2 Võ Duy Thành (script), P3 Bùi Anh Dũng (nhật ký, báo cáo lỗi model), P4 Nguyễn Minh Hiếu (QC, quyết định), P5 Lê Vĩnh Khải (T1, giờ, slide). Chia vòng theo bảng 5 người.
- **Tag:** `lock-d25` khoá T1–T6; `submit-d25` thêm slide và báo cáo này.

## Bảng 6 batch

| Lô | Chẩn đoán ban đầu (script) | Phép sửa giữ lại | Kết quả QC (lỗi `nang`+`chinh` / mẫu) | Quyết định | Gốc |
|---|---|---|---|---|---|
| lo1 | L-XY: Car và Cyclist cùng muốn dịch (−0,38; +0,35), điểm +45% / +72% | `dx −0,38`, `dy +0,34` cả lô; xoá 2 box ma | 7/9 (6 E6, 1 E4), 0 E7 | Release | cảm biến |
| lo2 | L-NONE; Car 0,99 / 1,02 / 1,01 lần Car điển hình | không sửa | 2/10 (2 E6) | Release | – |
| lo3 | L-YAW: 7/10 Cyclist ngược Car gần nhất | Cyclist `dyaw π` | 6/9 (6 E6), 0 E1 | Release | model |
| lo4 | L-SIZE: Car 0,80 / 0,83 / 0,82, 0% trong Bảng 4.3 | Car ×1,17 ba cạnh, giữ đáy | 4/9 (4 E6), 0 E3 | Release | quy trình |
| lo5 | Bản đầu: L-Z, L-SIZE trên Pedestrian (n = 10); bản cuối: L-NONE | xoá 5 box ma | 5/11 (5 E6) + 3 `nhe` | Release | – |
| lo6 | L-Z: khe đáy Car 0,52 m, Cyclist 0,56 m | `dz −0,45` cả lô | 7/12 (6 E6, 1 E7), 0 E2 | Release | cảm biến |

Sau sửa, `batch_report_sau_sua.json` không còn cờ ở lô nào. Ngân sách dùng 28/40 lượt mở.

## Dẫn chứng

| Chặng | Tệp |
|---|---|
| T1 | [prelabel_report.md](../../ket-qua/prelabel_report.md): công sửa 1,5 trên 20 box, tiết kiệm 92% |
| T2 | [audit_plan.md](../../ket-qua/audit_plan.md), 4 dòng "thay đổi" ở mục 5 |
| T3 | [batch_checks.py](../../src/batch_checks.py), [batch_report.json](../../ket-qua/batch_report.json), [flags.csv](../../ket-qua/flags.csv), [script_note.md](../../ket-qua/script_note.md) |
| T4 | [audit_log.csv](../../ket-qua/audit_log.csv), [fix_log.csv](../../ket-qua/fix_log.csv), [batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json), `lo1/3/4/5/6_fixed.json` |
| T5 | [model_defect_report.md](../../ket-qua/model_defect_report.md), [tickets/TK-1 … TK-6](../../ket-qua/tickets/) |
| T6 | [qc.csv](../../ket-qua/qc.csv), [decision.md](../../ket-qua/decision.md), [diagnosis.json](../../ket-qua/diagnosis.json) |
| T7–T8 | [present.pdf](../../ket-qua/present.pdf) |

## Kết luận sau phản biện và điều nhóm bỏ sót

Nhóm giữ nguyên 6 quyết định, không có `verdict_revised.json`. Câu hỏi khó nhất là vì sao Release lo1 và lo3 khi `qc_sample.py summary` gợi ý Rework (6/9 E6). Câu trả lời của nhóm dựa trên hai số: mã lặp là E6 chứ không phải mã của lỗi cả lô đã sửa (0 E7 ở lo1, 0 E1 ở lo3), và E6 lặp ở cả 5 lô PointPillars (44–78%) trong khi lo2, nguồn khác, chỉ 20%. Theo bảng quyết định trong README, lỗi lặp ở mọi lô của cùng model là lỗi model và lô vẫn Release.

Điều nhóm bỏ sót hoặc chưa kiểm:

1. Pedestrian không được quy tắc lô nào xét (5–14 box mỗi lô). Nếu một lô có lỗi cả lô chỉ trên Pedestrian, script không thấy.
2. lo3 dựa trên 10 cặp Cyclist–Car và 2 box đọc rõ hướng. Box thứ 3 không đọc được.
3. lo6: ba cách đo mức nổi cho 0,37 / 0,44 / 0,47 m. Nhóm chọn 0,45; nếu mức thật là 0,35 m thì phép sửa nằm sát mép dung sai.
4. Không đếm được box thiếu (E5) trong 6 lô; T1 cho thấy model bỏ sót người đi bộ.
5. Bản script đầu cảnh báo nhầm lo5. Nhóm chỉ phát hiện vì mở box, không phải vì script tự biết.
