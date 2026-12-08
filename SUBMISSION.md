# Nộp bài · Day 25

Bài nhóm dùng một fork public từ repo Student. Một thành viên fork, đặt tên, mời các bạn làm collaborator và gửi URL để cả nhóm clone. Dùng `K5-<Level>-DAY25-<TenNhom>-Batch-Audit`, thay Level bằng level/lớp Coach công bố. Ví dụ `K5-L3-DAY25-N03-Batch-Audit`.

## Hai mốc Git

1. **15:00** là hạn push `ket-qua/audit_plan.md`. Coach ghi SHA và thời điểm quan sát trên GitHub. Sau mốc này, giữ nội dung kế hoạch gốc và ghi từng thay đổi ở mục cuối của tệp.
2. **17:25** khóa hồ sơ T1–T6. Stage bài, kiểm cấu trúc, commit rồi push cả nhánh và tag. Coach ghi SHA tag trước khi mở đáp án ở T7.

```sh
git add TEAM.md src ket-qua
python -m labkit --checkpoint lock
git commit -m "Lock Day 25 audit"
git tag lock-d25
git push --atomic origin HEAD refs/tags/lock-d25
```

3. **Sau T8**, bổ sung slide, báo cáo theo skeleton và bản sửa phán quyết nếu có. Giữ nguyên các tệp đã khóa. Sau khi stage, chạy tự kiểm, commit và push tag nộp cuối. Chỉ dùng mỗi tag một lần.

```sh
git add ket-qua report/team
python -m labkit --checkpoint submit
git commit -m "Submit Day 25"
git tag submit-d25
git push --atomic origin HEAD refs/tags/submit-d25
```

Chạy lần lượt các lệnh và chỉ tiếp tục sau khi bước trước thành công. Nếu lưu hoặc bổ sung tệp sau khi stage, chạy lại `git add` và bộ tự kiểm trước khi commit. Coach chấm commit ở `submit-d25` và đối chiếu với `lock-d25`. Mỗi thành viên tự nộp URL fork public bằng tài khoản LMS cá nhân. Nếu buổi học theo ca chiều 14:00–18:00, hạn LMS mặc định là **11:59 GMT+7 ngày hôm sau**, trừ khi Coach công bố hạn khác. Mốc 17:25 là giờ khóa bằng chứng tại lớp.

## Tệp cần nộp

| Vị trí | Nội dung |
| --- | --- |
| `TEAM.md` | Thông tin nhóm, bảng MSSV của tất cả thành viên và phân công |
| `src/batch_checks.py` | Script nhóm viết dựa trên starter |
| `src/fix_lot.py` | Nộp nếu nhóm chỉnh công cụ sửa lô |
| `report/team/group_report.md` | Tổng hợp kết quả nhóm và dẫn tới bằng chứng |
| `report/team/<MSSV>_<HoTen>.md` | Một báo cáo cho mỗi MSSV trong `TEAM.md`, gồm phần việc và ba câu exit ticket theo [phiếu cá nhân](ngay-25/phieu-ca-nhan.md) |
| `ket-qua/` | Các đầu ra trong bảng dưới |

| Chặng | Tệp bằng chứng trong `ket-qua/` |
| --- | --- |
| T1 | `prelabel_report.md` |
| T2 | `audit_plan.md` |
| T3 | `batch_report.json`, `script_note.md`, và `flags.csv` nếu xuất |
| T4 | `audit_log.csv`, `fix_log.csv`, `batch_report_sau_sua.json`, `lo<n>_fixed.json` cho từng lô đã giữ bản sửa |
| T5 | `model_defect_report.md` và ít nhất 3 `tickets/TK-*.md` |
| T6 | `qc.csv`, `decision.md`, `diagnosis.json` với phán quyết ban đầu |
| T7–T8 | `present.pdf` có số liệu giải thích vì sao giữ hoặc đổi phán quyết. Thêm `verdict_revised.json` nếu nhóm đổi phán quyết sau phản biện |

Mỗi người điền exit ticket trong báo cáo cá nhân ở `report/team/`. Cả nhóm đưa các báo cáo vào `submit-d25`, rồi mỗi người nộp URL fork qua LMS cùng hạn của bài nhóm. Trước mỗi lần push, soát các tệp đã stage. Nếu phán quyết cuối Hold/Rework thiếu hoặc sai `root_cause`, bộ tự kiểm cảnh báo và phần chấm tính nửa điểm ô của lô đó. Fork chỉ chứa văn bản, code và số liệu nhãn được quy định. Giữ ZIP, LiDAR, ảnh camera, calib, pre-label gốc, nhãn chuẩn và thông tin đăng nhập ở máy local. Slide PDF dùng bảng, biểu đồ, sơ đồ. Cần minh họa ca cụ thể thì mở CVAT local.
