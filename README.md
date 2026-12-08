<h1 align="center">Day 25 · Truy lỗi cả lô</h1>

<p align="center">
  <img alt="CVAT 3D" src="https://img.shields.io/badge/CVAT-3D-1a3355?style=flat-square">
  <img alt="6 lô" src="https://img.shields.io/badge/Pre--label-6%20l%C3%B4-2e548a?style=flat-square">
  <img alt="40 lượt soi" src="https://img.shields.io/badge/Ng%C3%A2n%20s%C3%A1ch-40%20l%C6%B0%E1%BB%A3t%20soi-b54708?style=flat-square">
  <img alt="240 phút" src="https://img.shields.io/badge/Bu%E1%BB%95i-240%20ph%C3%BAt-2f8f5b?style=flat-square">
</p>

<h3 align="center">Sáu lô pre-label, mỗi lô có hàng trăm hộp, mà nhóm có 40 lượt soi để chẩn đoán.<br><em>Bạn chọn mở hộp nào để biết lô nào hỏng cả loạt?</em></h3>

---

## Bắt đầu ở đây

| Bạn muốn làm gì? | Mở gì trước? | Bạn làm ra gì? |
| --- | --- | --- |
| **Làm thực hành theo nhóm** | [Lệnh từng chặng](ngay-25/lab-25.md) · [Tự kiểm từng chặng](CHECKPOINTS.md) · [Đồng hồ](docs/lab/timer-lab-25.html) | Kế hoạch kiểm, script cấp lô, lô đã sửa và phán quyết cho 6 lô |
| **Ghi lại phần của mình** | [Phiếu cá nhân](ngay-25/phieu-ca-nhan.md) · [Chia lượt](TEAM.md) | Kết luận, dấu hiệu và việc cần kiểm thêm ở từng lô bạn giữ |

**Chưa quen code?** Bắt đầu bằng việc soi hộp và ghi nhật ký. Khi script báo cờ, lấy các hộp bạn đã soi để biết cờ đó đúng hay nhầm.

Day 14 bạn tạo pre-label bằng PointPillars. Day 24 bạn sửa từng hộp qua hai người kiểm. Hôm nay, model gửi về 6 lô, mỗi lô có thể mang một lỗi hệ thống lặp lại trên nhiều hộp. Soi từng hộp thì không đủ thời gian. Nhóm phải đo cả lô bằng script, chỉ mở những hộp có lý do, sửa cả lô bằng một phép biến đổi khi có bằng chứng, rồi ra phán quyết **Release**, **Hold** hoặc **Rework** cho từng lô.

**Sau buổi này, bạn làm được:**

- Đo công sửa pre-label và nói được model đáng tin ở đâu, không đáng tin ở đâu.
- Lập kế hoạch kiểm có giả thuyết bác bỏ được và chia ngân sách soi trước khi nhìn dữ liệu.
- Viết luật cấp lô so trung vị với Bảng 4.3, với vật lý và với các lô khác.
- Sửa cả lô bằng tham số đo được, kiểm lại rồi mới giữ, và hoàn tác khi chỉ số xấu đi.
- Viết phiếu lỗi cho đội model với số liệu và ví dụ frame/box.

## Chuẩn bị

1. **Fork và clone.** Một bạn tạo fork public theo [quy ước tên repo](SUBMISSION.md) và thêm các bạn cùng nhóm làm collaborator. Mỗi người clone fork, mở terminal ở thư mục repo rồi tạo venv bằng `python -m venv .venv` và chọn Python của venv trong terminal. Dùng `.venv\Scripts\Activate.ps1` với PowerShell hoặc `source .venv/bin/activate` với Bash, rồi chạy:

   ```sh
   python -m pip install -r requirements.txt
   python check_setup.py
   ```

2. **CVAT local và dữ liệu.** Bật CVAT local đã cài ở Day 12–13 tại `http://localhost:8080`; lớp không có server chung. Máy không chạy được Docker thì ngồi cặp như Day 13. Coach gửi file zip chứa 6 lô của nhóm, mỗi lô một thư mục `lo1` … `lo6` gồm LiDAR, ảnh camera, `calib.json`, `prelabel.json` và `cvat.zip`. Giải nén vào `data/` (Git bỏ qua thư mục này) rồi kiểm lại:

   ```sh
   python check_setup.py --data data --cvat-url http://localhost:8080
   ```

   Lab mặc định CVAT và SDK cùng nhánh 2.83. Nếu server là bản 2.x mới hơn, cài SDK cùng major/minor theo dòng lệnh mà `check_setup.py` in ra. Máy giữ gói đầy đủ kiểm cả sáu lô trước khi chia. Sau khi chia, mỗi máy có thể kiểm lô được giao bằng `--lots lo1 lo2` (thay tên lô cho đúng). Bật CVAT và cài phụ thuộc trước giờ lab.

   Mỗi lô có một máy giữ task CVAT gốc. Máy chạy script và rút mẫu QC giữ một bản dữ liệu đủ sáu lô. Chia lượt theo [RULES](RULES.md).

3. **Tạo task và đẩy pre-label.** Trên máy giữ lô, mỗi lô một task 3D tên `D25-<NHOM>-lo<n>` (ví dụ `D25-N3-lo2`). Ở bước tạo task, mở tab **Raw** của phần nhãn, dán [`templates/cvat_labels.json`](templates/cvat_labels.json) (5 lớp cuboid, thuộc tính `pp_id`, `pp_score`, `warn`), rồi tải `data/lo<n>/cvat.zip` lên. Sau đó đẩy pre-label vào task trống:

   ```sh
   python scripts/prelabel.py push data/lo<n>/prelabel.json --host http://localhost:8080 --user <tài-khoản> --task <id>
   ```

   Mật khẩu CVAT nhập qua biến `CVAT_PASSWORD` hoặc lời nhắc của script, không ghi vào tệp. `pp_id`, `score`, `warn` của từng hộp hiện ở thuộc tính `pp_id`, `pp_score`, `warn`; hộp có `score` rỗng thì ô `pp_score` để trống. CVAT 2.83 hiện 7 ảnh camera cạnh đám mây điểm để xem đầu xe và vật bị che. CVAT từ 2.84 chiếu được cuboid lên ảnh nếu task có calibration; phần này không bắt buộc.

4. Điền [TEAM](TEAM.md): mã nhóm, danh sách thành viên kèm MSSV, mã vai và bảng chuyền lô qua ba lượt.

## Lịch buổi thực hành · 240 phút

```mermaid
flowchart LR
    T1["14:10 · Đường cơ sở"] --> T2["14:40 · Kế hoạch"]
    T2 --> T3["15:00 · Script cấp lô"]
    T3 --> T4["15:50 · Ba lượt soi và sửa"]
    T4 --> T5["16:45 · Hồ sơ lỗi model"]
    T5 --> T6["17:10 · Phán quyết"]
    T6 --> T7["17:25 · Mở hồ sơ và phản biện"]
```

| Giờ | Chặng | Nhóm cần có khi xong |
| --- | --- | --- |
| 14:00–14:10 | Nhận lô và chia vai | 6 task CVAT có pre-label, TEAM.md |
| 14:10–14:40 | T1 · Đường cơ sở trên 1 frame Day 24 | `prelabel_report.md` |
| 14:40–15:00 | T2 · Kế hoạch và ngân sách | `audit_plan.md` đã push, tổng ngân sách 40 |
| 15:00–15:50 | T3 · Sprint script cấp lô | `src/batch_checks.py`, `batch_report.json`, `script_note.md` |
| 15:50–16:45 | T4 · Ba lượt: chạy script, soi và sửa, kiểm lại | `audit_log.csv`, `fix_log.csv`, `lo<n>_fixed.json` |
| 16:45–17:10 | T5 · Hồ sơ lỗi model | `model_defect_report.md`, ≥ 3 phiếu |
| 17:10–17:25 | T6 · Phán quyết và QC, tag `lock-d25` | `qc.csv`, `decision.md`, `diagnosis.json` |
| 17:25–18:00 | T7–T8 · Mở hồ sơ, phản biện, exit ticket | Slide, báo cáo và bản sửa phán quyết nếu có, rồi tag `submit-d25` |

## Làm lab · Mở đúng công cụ ở từng chặng

| Khi cần | Dùng |
| --- | --- |
| Đo công sửa pre-label | [Lệnh T1](ngay-25/lab-25.md#t1--đường-cơ-sở-pre-label-14101440), `scripts/prelabel.py to-csv` và `cost`, `scripts/quality_3d.py fetch-job`, [mẫu báo cáo](templates/prelabel_report.md) |
| Lập kế hoạch kiểm | [Lệnh T2](ngay-25/lab-25.md#t2--kế-hoạch-và-ngân-sách-14401500), [mẫu kế hoạch](templates/audit_plan.md) |
| Đo cả lô | [Lệnh T3](ngay-25/lab-25.md#t3--sprint-script-cấp-lô-15001550), [starter](src/batch_checks.py), [mẫu ghi chú script](templates/script_note.md) |
| Soi, sửa cả lô, kiểm lại | [Lệnh T4](ngay-25/lab-25.md#t4--ba-lượt-soi-và-sửa-15501645), `scripts/fix_lot.py`, `scripts/audit_report.py`, [mẫu nhật ký](templates/audit_log.csv), [mẫu nhật ký sửa](templates/fix_log.csv) |
| Báo lỗi cho đội model | [mẫu hồ sơ](templates/model_defect_report.md), [mẫu phiếu](templates/ticket.md) |
| Rút mẫu QC và ra phán quyết | `scripts/qc_sample.py`, [mẫu QC](templates/qc.csv), [mẫu phán quyết](templates/decision.md), [mẫu diagnosis.json](templates/diagnosis.example.json) |
| Soát đủ tệp | `python -m labkit --checkpoint plan`, `script`, `audit` hoặc `submit` |

> [!IMPORTANT]
> Ngân sách là **40 lượt mở hộp** trong CVAT cho cả nhóm, gộp T3 và T4, kể cả hộp của lô thật mở trong T1. Mỗi lượt mở là một dòng `opened=Y` trong `audit_log.csv`. Chạy script không tốn lượt. QC sau sửa là một mẫu kiểm riêng, gồm ít nhất 60 box đã kiểm và ít nhất 8 mỗi lô. Lượt QC T6 nằm ngoài ngân sách chẩn đoán. Nếu file cuối thiếu box đủ điều kiện, làm theo [quy tắc lô thưa](ngay-25/lab-25.md#t6--phán-quyết-và-qc-17101725). Kế hoạch đổi sau 15:00 thì ghi dòng "thay đổi" kèm giờ và lý do.

## Số tham chiếu

**Trục.** x sang trái, y ra sau, z lên trên; đầu xe nằm phía −y. Yaw từ 0 đến 2π, ngược chiều kim đồng hồ tính từ +x. Mặt đường ở khoảng z ≈ −1,7 m.

**Đáy hộp tham chiếu** (z − h/2, trung vị trên nhãn chuẩn VF, m): Car −1,74 · Truck −1,65 · Bus −1,73 · Cyclist −1,56 · Pedestrian −1,46. Car trung vị dài × rộng × cao là 4,42 × 1,80 × 1,55 m.

**Bảng 4.3 · Khoảng kích thước hợp lý (m)**

| Lớp | Dài | Rộng | Cao |
| --- | --- | --- | --- |
| Car | 3,8–5,3 | 1,7–2,1 | 1,4–2,1 |
| Truck | 2–16 | 1,5–2,6 | 0,8–4,1 |
| Bus | 10–18,5 | 2,5–3,1 | 3,0–3,5 |
| Cyclist | 1,6–3,5 | 0,5–1,5 | 1,4–2,0 |
| Pedestrian | 0,3–0,9 | 0,3–0,9 | 0,9–1,95 |

**Mã lỗi hộp**

| Mã | Lỗi |
| --- | --- |
| E1 | Lật hướng, lệch yaw > 90° |
| E2 | Đáy hộp lệch mặt đất > 0,3 m |
| E3 | Kích thước lệch > 15% hoặc ra ngoài Bảng 4.3 |
| E4 | Sai lớp |
| E5 | Thiếu hộp cho vật có thật |
| E6 | Hộp ma, không có vật |
| E7 | Tâm lệch > 0,3 m |
| E8 | Sai cờ bị che |

Mức lỗi ghi `nang`, `chinh` hoặc `nhe`. Kiểu lỗi cả lô ghi `L-YAW`, `L-SIZE`, `L-Z`, `L-XY`, `L-OTHER` hoặc `L-NONE`. Nguyên nhân gốc là một trong `nhãn`, `model`, `cảm biến`, `quy trình`.

**Luật phán quyết.** Sau khi sửa, lô còn lỗi cả lô → Rework. Còn lỗi cả lô nghĩa là `batch_report_sau_sua.json` vẫn cờ lô đó trên một lớp có đủ box (hoặc QC thấy cùng một lỗi lặp trên nhiều box), và độ lệch rõ hơn hẳn các lô khác của cùng model. Đọc `evidence` của cờ trước khi quyết. Cờ chỉ dựa trên vài box → Hold. Các lô khác của cùng model cũng lệch y như vậy → đó là lỗi của model, không phải của lô: ghi vào hồ sơ lỗi model, lô vẫn Release. Phép sửa làm lô tệ hơn → hoàn tác, rồi xét lại. Bằng chứng mơ hồ hoặc mẫu quá nhỏ → Hold. Còn lại → Release. Lỗi lẻ từng box không làm lô hỏng; ghi vào phiếu lỗi. Lô Hold hoặc Rework cần nguyên nhân gốc.

Phán quyết dành cho lô **sau khi bạn sửa**, tức file trong `final_file`, không phải pre-label gốc. Nếu phép sửa cả lô đã gỡ hết lỗi hệ thống và QC trên file đã sửa đạt ngưỡng thì chọn **Release**. Đừng chọn Rework chỉ vì lô gốc từng hỏng. Rework nghĩa là trả lô về vì nhóm chưa sửa được.

## Chấm điểm và nộp bài

[Rubric](RUBRIC.md) chia 100 điểm cho kế hoạch, script, chẩn đoán từng lô, sửa, hồ sơ lỗi model, phán quyết và QC, phản biện và exit ticket. Báo lỗi cả lô ở lô không có lỗi đó bị trừ điểm, nên mỗi cờ cần bằng chứng.

Lúc 17:25, khóa hồ sơ T1–T6 bằng `lock-d25`. Sau phản biện, bổ sung slide, báo cáo và bản sửa phán quyết nếu có rồi push `submit-d25`. Mỗi thành viên tự nộp URL fork public lên LMS. Xem lệnh, cấu trúc và hạn nộp trong [SUBMISSION](SUBMISSION.md).

## Bản đồ repo

| Vị trí | Nội dung |
| --- | --- |
| [`ngay-25/`](ngay-25/) | Sổ tay lệnh theo chặng và phiếu cá nhân |
| [`docs/lab/`](docs/lab/) | Đồng hồ buổi lab |
| [`scripts/prelabel.py`](scripts/prelabel.py) | Đẩy pre-label vào CVAT, chuyển sang snapshot, đo công sửa |
| [`scripts/quality_3d.py`](scripts/quality_3d.py) | Xuất một job CVAT ra snapshot, so hai snapshot |
| [`src/batch_checks.py`](src/batch_checks.py) | Starter luật hộp và luật cấp lô |
| [`scripts/fix_lot.py`](scripts/fix_lot.py) | Sửa cả lô bằng dịch, xoay, co giãn, xóa hộp |
| [`scripts/qc_sample.py`](scripts/qc_sample.py) | Rút mẫu QC theo seed nhóm và tóm tắt kết quả |
| [`scripts/audit_report.py`](scripts/audit_report.py) | Đếm lượt soi, mã lỗi và ngân sách từ nhật ký |
| [`labkit/`](labkit/), [`check_setup.py`](check_setup.py) | Tự kiểm môi trường và hồ sơ theo chặng |
| [`templates/`](templates/) | Mẫu kế hoạch, nhật ký, báo cáo, phiếu lỗi, phán quyết, nhãn CVAT |
| [`RULES.md`](RULES.md), [`TEAM.md`](TEAM.md), [`RUBRIC.md`](RUBRIC.md), [`CHECKPOINTS.md`](CHECKPOINTS.md), [`SUBMISSION.md`](SUBMISSION.md) | Quy định, chia vai, cách chấm, mốc tự kiểm, nộp bài |
| `src/`, `report/team/` | Code nhóm viết, báo cáo nhóm và từng thành viên |
| `ket-qua/` | Hồ sơ bằng chứng T1–T8, commit lên fork để nộp |
| `data/`, `local/` | Dữ liệu từ zip và bản nháp riêng, không commit |

## Góp ý bài lab

Chọn **L3 · Day25** trên form K5. Để trống Track nếu lớp học lab chung theo phân công của Coach.

[Góp ý bài lab](https://docs.google.com/forms/d/e/1FAIpQLSd8Mh7YkGEn-hnaePgbli4KqJ8-rkzCrFOIjr3YyCcrDs1UHA/viewform)
