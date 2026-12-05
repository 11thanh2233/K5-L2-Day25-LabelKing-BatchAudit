# Chặng và điểm tự kiểm · Day 25

Bảng dưới theo lịch thực hành của nhóm. Ba mốc cứng là 15:00, 16:45 và 17:25. Lô nào chưa kiểm đến mốc cuối thì ghi "chưa kiểm" và chọn **Hold**.

| Khi nào | Bằng chứng cần có | Tự kiểm |
| --- | --- | --- |
| 14:10 · Nhận lô | Mã nhóm, vai trong [TEAM](TEAM.md), 6 lô đã giải nén và mỗi lô có task CVAT `D25-<NHOM>-lo<n>` | `python check_setup.py --data data --cvat-url http://localhost:8080` |
| 14:40 · Hoàn tất T1 | `prelabel_report.md`: số giữ / sửa / xóa / thêm, chi phí sửa và 3 box tin, 3 box không tin | Đối chiếu số với kết quả `prelabel.py cost` |
| 15:00 · Khóa kế hoạch | `audit_plan.md` đã push, ngân sách cộng đúng 40 | `python -m labkit --checkpoint plan`, rồi xem giờ push trên GitHub |
| 15:50 · Xong script | `batch_checks.py`, `batch_report.json` đủ 6 lô, `script_note.md` | `python -m labkit --checkpoint script` |
| 16:45 · Xong ba lượt | `audit_log.csv`, `fix_log.csv`, các `lo<n>_fixed.json`, số lượt soi đã dùng | `python -m labkit --checkpoint audit` và `python scripts/audit_report.py ket-qua/audit_log.csv` |
| 17:10 · Hồ sơ lỗi model | `model_defect_report.md`, ít nhất 3 phiếu `tickets/TK-*.md` | Mỗi phiếu có số và ví dụ frame/box |
| 17:25 · Khóa bài | `qc.csv` ≥ 60 box (≥ 8 mỗi lô), `decision.md`, `diagnosis.json`, tag `lock-d25` | `python -m labkit --checkpoint submit` và [hướng dẫn nộp](SUBMISSION.md) |
| 17:55 · Phản biện | `present.pdf` 5 slide, slide 4 có "điều tôi bỏ sót" | Mỗi kết luận trên slide trỏ được về một dòng trong tệp của nhóm |

`labkit` chỉ kiểm tên tệp, cột CSV, cấu trúc JSON, cỡ mẫu QC và tệp dữ liệu lọt vào Git. Coach xác nhận kiểu lỗi, tham số sửa, phán quyết và bằng chứng.
