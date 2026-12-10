# Mốc tự soát · Day 25

| Mốc | Đạt khi | Cách tự soát |
| --- | --- | --- |
| 14:10 · Nhận batch | Giải nén đủ 6 batch trên máy chung, task CVAT đã chia, `TEAM.md` đã điền | `python check_setup.py --data data --cvat-url http://localhost:8080` (sau khi chia máy thêm `--lots`) |
| 14:40 · Xong T1 | `prelabel_report.md` có số giữ/sửa/xóa/thêm, công sửa và ví dụ | Đối chiếu với `prelabel.py cost` |
| 15:00 · Kế hoạch | `audit_plan.md` đã push, tổng 40 lần mở box | `python -m labkit --checkpoint plan`, xem lại bản trên GitHub |
| 15:50 · Script | `batch_checks.py`, `batch_report.json` đủ 6 batch, `script_note.md` | `python -m labkit --checkpoint script` |
| 16:45 · Xong T4 | Nhật ký mở box và sửa, tệp đã sửa, báo cáo sau sửa | `python -m labkit --checkpoint audit` và `python scripts/audit_report.py ket-qua/audit_log.csv` |
| 17:10 · Báo cáo lỗi | Báo cáo lỗi model và ít nhất 3 phiếu | Mỗi phiếu có số và frame/box |
| 17:25 · Khóa bài | QC ≥ 60 box và ≥ 8 mỗi batch (thiếu box thì ghi `qc_shortfall`), có quyết định, đã push tag `lock-d25` | `git add` rồi `python -m labkit --checkpoint lock` |
| Sau phản biện · Nộp | `present.pdf`, báo cáo nhóm và từng người, bản đổi quyết định nếu có, tag `submit-d25` | `git add` rồi `python -m labkit --checkpoint submit`, làm theo [hướng dẫn nộp](SUBMISSION.md) |

`labkit` chỉ soát đủ tệp và đúng định dạng. Coach mới là người chấm nội dung.
