# Chặng và điểm tự kiểm · Day 25

| Mốc | Bằng chứng | Tự kiểm |
| --- | --- | --- |
| 14:10 · Nhận lô | Sáu lô giải nén trên máy giữ gói đầy đủ, task CVAT đã chia và `TEAM.md` đã điền | `python check_setup.py --data data --cvat-url http://localhost:8080`; sau khi chia máy, thêm `--lots` và tên lô được giao |
| 14:40 · Xong T1 | `prelabel_report.md` có số giữ/sửa/xóa/thêm, chi phí và ví dụ | Đối chiếu với `prelabel.py cost` |
| 15:00 · Kế hoạch | `audit_plan.md` đã push, tổng 40 lượt soi chẩn đoán | `python -m labkit --checkpoint plan`, xem lại bản đã push |
| 15:50 · Script | `src/batch_checks.py`, `batch_report.json` đủ sáu lô, `script_note.md` | `python -m labkit --checkpoint script` |
| 16:45 · Xong ba lượt | Nhật ký soi và sửa, bản sửa giữ lại, báo cáo sau sửa | `python -m labkit --checkpoint audit` và `python scripts/audit_report.py ket-qua/audit_log.csv` |
| 17:10 · Hồ sơ lỗi | Hồ sơ lỗi model và ít nhất ba phiếu | Mỗi phiếu có số và frame/box |
| 17:25 · Khóa bài | QC đã kiểm ≥ 60 box và ≥ 8 mỗi lô, hoặc xử lý thiếu box theo guide, cùng phán quyết ban đầu, tag `lock-d25` đã push | `python -m labkit --checkpoint lock` sau khi stage. Bằng chứng mơ hồ thì chọn Hold |
| Sau phản biện · Nộp cuối | `present.pdf`, báo cáo nhóm và từng người, bản sửa phán quyết nếu có, tag `submit-d25` | `python -m labkit --checkpoint submit` sau khi stage rồi làm theo [hướng dẫn nộp](SUBMISSION.md) |

`labkit` soát cấu trúc và hồ sơ đã stage. Coach đối chiếu mốc push, loại lỗi, tham số sửa, phán quyết và bằng chứng.
