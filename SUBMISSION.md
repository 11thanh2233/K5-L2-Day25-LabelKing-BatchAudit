# Nộp bài · Day 25

Bài nhóm dùng một fork public từ repo Student. Một thành viên fork, đặt tên, mời các bạn làm collaborator và gửi URL để cả nhóm clone. Dùng `K5-<Level>-DAY25-<TenNhom>-Batch-Audit`, thay Level bằng level/lớp Coach công bố. Ví dụ `K5-L3-DAY25-N03-Batch-Audit`.

## Ba hạn Git

1. **15:00**: hạn push `ket-qua/audit_plan.md`. Coach ghi lại thời điểm thấy trên GitHub. Sau đó giữ nguyên kế hoạch gốc, thay đổi nào thì ghi ở mục cuối của tệp.
2. **17:25**: khóa bài T1–T6. Chạy lần lượt các lệnh dưới. Coach ghi lại tag trước khi công bố đáp án.

```sh
git add TEAM.md src ket-qua
python -m labkit --checkpoint lock
git commit -m "Lock Day 25 audit"
git tag lock-d25
git push --atomic origin HEAD refs/tags/lock-d25
```

3. **Sau T8**: thêm slide, báo cáo và bản đổi quyết định nếu có. Không sửa các tệp đã khóa. Mỗi tag chỉ đặt một lần.

```sh
git add ket-qua report/team
python -m labkit --checkpoint submit
git commit -m "Submit Day 25"
git tag submit-d25
git push --atomic origin HEAD refs/tags/submit-d25
```

Chỉ chạy lệnh tiếp theo khi lệnh trước thành công. Sửa tệp sau khi đã `git add` thì chạy lại `git add` và `labkit`. Coach chấm commit ở `submit-d25` và so với `lock-d25`. Mỗi thành viên tự nộp URL fork public bằng tài khoản LMS cá nhân. Nếu buổi học theo ca chiều 14:00–18:00, hạn LMS mặc định là **11:59 GMT+7 ngày hôm sau**, trừ khi Coach công bố hạn khác. 17:25 là giờ khóa bài tại lớp.

## Tệp cần nộp

| Vị trí | Nội dung |
| --- | --- |
| `TEAM.md` | Thông tin nhóm, bảng MSSV của tất cả thành viên và phân công |
| `src/batch_checks.py` | Script nhóm viết dựa trên starter |
| `src/fix_lot.py` | Chỉ nộp nếu nhóm chỉnh công cụ sửa lô: chép bản đã chỉnh của `scripts/fix_lot.py` vào đây |
| `report/team/group_report.md` | Tổng hợp kết quả nhóm, dẫn tới bằng chứng |
| `report/team/<MSSV>_<HoTen>.md` | Một báo cáo cho mỗi MSSV trong `TEAM.md`, gồm phần việc và ba câu exit ticket theo [phiếu cá nhân](ngay-25/phieu-ca-nhan.md) |
| `ket-qua/` | Các đầu ra trong bảng dưới |

| Chặng | Tệp bằng chứng trong `ket-qua/` |
| --- | --- |
| T1 | `prelabel_report.md` |
| T2 | `audit_plan.md` |
| T3 | `batch_report.json`, `script_note.md`, và `flags.csv` nếu xuất |
| T4 | `audit_log.csv`, `fix_log.csv`, `batch_report_sau_sua.json`, `lo<n>_fixed.json` cho từng lô đã sửa |
| T5 | `model_defect_report.md` và ít nhất 3 `tickets/TK-*.md` |
| T6 | `qc.csv`, `decision.md`, `diagnosis.json` với quyết định ban đầu |
| T7–T8 | `present.pdf` có số liệu giải thích vì sao giữ hoặc đổi quyết định. Thêm `verdict_revised.json` nếu đổi sau phản biện |

Mỗi người điền exit ticket trong báo cáo cá nhân ở `report/team/`. Cả nhóm đưa các báo cáo vào `submit-d25`, rồi mỗi người nộp URL fork qua LMS cùng hạn của bài nhóm. Trước mỗi lần push, soát các tệp đã stage. Fork chỉ chứa văn bản, code và số liệu nhãn. Giữ ZIP, LiDAR, ảnh camera, calib, pre-label gốc, nhãn chuẩn và mật khẩu ở máy. Slide chỉ dùng bảng, biểu đồ, sơ đồ; muốn minh họa một trường hợp thì mở CVAT trên máy.

Ở `lock-d25`, thiếu hoặc sai `root_cause` chỉ tạo cảnh báo. Coach tính điểm theo phán quyết cuối của từng lô ở `submit-d25`. Với lô có mục sửa trong `ket-qua/verdict_revised.json`, điền `root_cause` ngay trong mục sửa nếu quyết định cuối là Hold hoặc Rework. Một phán quyết cuối Hold hoặc Rework thiếu hoặc sai trường này nhận nửa số điểm quyết định lô mà phán quyết đó đạt được.
