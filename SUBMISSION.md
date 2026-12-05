# Nộp bài · Day 25

Cả nhóm dùng chung một fork. Giữ hồ sơ trong `ket-qua/` của fork, commit và push lên fork. Lúc 17:25 tạo tag `lock-d25` và push tag:

```sh
git tag lock-d25
git push origin lock-d25
```

Coach chấm commit mà tag `lock-d25` trỏ tới; commit sau tag không được chấm. Coach đối chiếu giờ push của `audit_plan.md` và của tag trên GitHub. Sau đó mỗi thành viên nộp link fork lên LMS.

Không commit dữ liệu trong file zip của coach (BIN/PCD, ảnh camera, calib, pre-label gốc) và ảnh BEV; `.gitignore` đã bỏ qua các loại tệp này. Fork sẽ công khai khi repo gốc mở public, nên hồ sơ chỉ chứa số liệu nhãn và văn bản. Trong `present.pdf`, dùng bảng, biểu đồ và sơ đồ; không chèn ảnh camera, ảnh chụp màn hình CVAT hay ảnh BEV. Cần minh họa một ca thì mở CVAT local khi trình bày. Nhãn chuẩn và đáp án của coach không bao giờ nằm trong fork.

| Task | Tệp trong `ket-qua/` | Người giữ |
| --- | --- | --- |
| T1 | `prelabel_report.md` | cả nhóm |
| T2 | `audit_plan.md` (push trước 15:00) | Guideline owner |
| T3 | `batch_checks.py`, `batch_report.json`, `script_note.md` | Script lead |
| T4 | `audit_log.csv`, `fix_log.csv`, `fix_lot.py` (nếu có), `lo<n>_fixed.json` | Audit lead |
| T5 | `model_defect_report.md`, `tickets/TK-*.md` | Audit lead |
| T6 | `qc.csv`, `decision.md`, `diagnosis.json` | QA lead |
| T8 | `present.pdf` | cả nhóm |

Exit ticket nộp cá nhân theo phiếu của coach.
