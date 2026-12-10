<h1 align="center">Day 25 · Tìm lỗi cả lô trong pre-label</h1>

<p align="center">
  <img alt="CVAT 3D" src="https://img.shields.io/badge/CVAT-3D-1a3355?style=flat-square">
  <img alt="6 batch" src="https://img.shields.io/badge/Pre--label-6%20batch-2e548a?style=flat-square">
  <img alt="40 lần mở box" src="https://img.shields.io/badge/Ng%C3%A2n%20s%C3%A1ch-40%20l%E1%BA%A7n%20m%E1%BB%9F%20box-b54708?style=flat-square">
  <img alt="240 phút" src="https://img.shields.io/badge/Bu%E1%BB%95i-240%20ph%C3%BAt-2f8f5b?style=flat-square">
</p>

<h3 align="center">Sáu lô, mỗi lô hàng trăm box 3D, cả nhóm chỉ được mở xem 40 box.<br><em>Bạn mở box nào để biết lô nào bị lỗi cả lô?</em></h3>

---

## Bài này làm gì

Day 14 bạn tạo **pre-label** (box 3D do model PointPillars vẽ sẵn). Day 24 bạn sửa từng box. Hôm nay nhóm nhận 6 **lô** pre-label. Mỗi lô có thể mắc một **lỗi cả lô**: cùng một lỗi lặp trên rất nhiều box, ví dụ mọi box đều bay cao hơn mặt đường.

Mở từng box thì không kịp. Nhóm dùng script đo cả lô, chỉ mở những box đáng ngờ, sửa cả lô bằng một phép dịch, xoay hoặc co giãn, rồi quyết định cho từng lô:

| Quyết định | Nghĩa |
| --- | --- |
| **Release** | Chấp nhận, lô dùng được |
| **Hold** | Tạm giữ, chưa đủ bằng chứng |
| **Rework** | Trả về, nhóm không sửa được |

**Sau buổi này, bạn làm được:** đo chi phí sửa pre-label; lập kế hoạch kiểm định trước khi xem dữ liệu; viết quy tắc đo cả lô; sửa cả lô rồi xác minh lại; viết phiếu lỗi cho đội model.

## Pre-label sai thế nào

Trong tên thư mục, lệnh và thông báo của script, `lo`/`lot` chính là lô (`lo1` … `lo6`).

![Bốn kiểu lỗi cả lô: sai độ cao, sai kích thước, lệch vị trí, ngược hướng](docs/images/loi-hang-loat.svg)

Lỗi cả lô làm hỏng cả lô, nhưng thường sửa được bằng một phép biến đổi cho mọi box.

![Hai kiểu lỗi lẻ: box ma và thiếu box](docs/images/loi-le.svg)

Lỗi lẻ xuất hiện ở model nào cũng có. Ghi vào phiếu lỗi, đừng vội kết luận cả lô hỏng.

## Luật chơi

- **Ngân sách 40 lượt soi** cho cả nhóm. Mỗi lần mở ghi một dòng `opened=Y` trong `audit_log.csv`. Chạy script không tốn lượt.
- Kết luận sai rằng một lô bị lỗi cả lô thì **bị trừ điểm**, nên mọi cảnh báo cần bằng chứng.
- **Ba hạn Git:** push kế hoạch trước **15:00**, tag `lock-d25` lúc **17:25**, tag `submit-d25` sau phản biện.
- **Chưa quen code?** Bạn nhận phần mở box trong CVAT, ghi nhật ký, chạy QC và viết phiếu lỗi. Bạn quen code lo `batch_checks.py`.

## Chuẩn bị trước giờ lab

1. **Fork và clone.** Một bạn tạo fork public theo [quy ước tên repo](SUBMISSION.md) và mời cả nhóm làm collaborator. Mỗi người clone fork, mở terminal ở thư mục repo, tạo venv bằng `python -m venv .venv`, kích hoạt (`.venv\Scripts\Activate.ps1` với PowerShell, `source .venv/bin/activate` với Bash), rồi chạy:

   ```sh
   python -m pip install -r requirements.txt
   python check_setup.py
   ```

2. **Bật CVAT và tải gói lô.** Dùng CVAT cài trên máy từ Day 12–13 (`http://localhost:8080`); lớp không có server chung. Máy không chạy được Docker thì ngồi cặp. Cả lớp dùng **một gói chung** gồm 6 lô. Tải `d25-lots.enc` (164 MB) từ [Release `d25-lots-v1`](https://github.com/VinUni-AI20k/K5-L23-Day25-Batch-Audit-Student/releases/tag/d25-lots-v1) của repo gốc về thư mục repo của nhóm. Bạn có thể tải bằng trình duyệt hoặc chạy lệnh phù hợp với terminal đang dùng.

   Windows PowerShell

   ```powershell
   curl.exe -fL -o d25-lots.enc https://github.com/VinUni-AI20k/K5-L23-Day25-Batch-Audit-Student/releases/download/d25-lots-v1/d25-lots.enc
   ```

   macOS, Linux hoặc Git Bash

   ```sh
   curl -fL -o d25-lots.enc https://github.com/VinUni-AI20k/K5-L23-Day25-Batch-Audit-Student/releases/download/d25-lots-v1/d25-lots.enc
   ```

   Gói đã khoá: tải trước giờ lab được nhưng **chưa mở được** cho tới khi coach công bố mật khẩu trên lớp. Git bỏ qua `*.enc`, đừng commit file này.

3. **Khi coach công bố mật khẩu: mở gói, tạo task.** Mở gói vào `data/` (Git bỏ qua thư mục này):

   ```sh
   python -m labkit.vault unlock d25-lots.enc --out data
   python check_setup.py --data data --cvat-url http://localhost:8080
   ```

   Rồi một lệnh tạo task 3D `D25-<NHOM>-lo<n>` cho từng lô, gắn nhãn từ [`templates/cvat_labels.json`](templates/cvat_labels.json), tải `cvat.zip` và đẩy pre-label:

   ```sh
   python scripts/prelabel.py create --group <NHOM> --lot 1 --lot 2 --host http://localhost:8080 --user <tài-khoản>
   ```

   Chỉ ghi `--lot` của những lô máy này được giao; bỏ `--lot` thì tạo đủ 6. Mật khẩu CVAT nhập khi script hỏi hoặc qua biến `CVAT_PASSWORD`; không ghi mật khẩu vào tệp. Nếu lệnh bị gián đoạn, chạy lại trên máy được giao lô. Lệnh dùng lại task cùng tên, tải ZIP nếu task chưa có frame, đẩy pre-label nếu task còn trống và giữ nguyên task đã có annotation.

4. **Điền [TEAM](TEAM.md):** mã nhóm, thành viên kèm MSSV, mã vai, ai giữ lô nào.

<details>
<summary>Chi tiết kỹ thuật (mở khi gặp lỗi)</summary>

- Mỗi box có 3 thuộc tính trong CVAT: `pp_id` (số định danh), `pp_score` (độ tin cậy của model) và `warn`. Có lô để trống `pp_score`, đó là bình thường.
- Bài lab mặc định dùng CVAT và `cvat-sdk` 2.83. Nếu CVAT của bạn là bản 2.x mới hơn, chạy đúng lệnh cài SDK mà `check_setup.py` in ra.
- CVAT 2.83 hiện 7 ảnh camera cạnh point cloud để xem đầu xe và vật bị che. Từ 2.84, CVAT chiếu được box lên ảnh nếu task có calibration (không bắt buộc).
- `Sai mật khẩu, hoặc file tải về bị hỏng`: gõ lại mật khẩu đúng như coach đọc (phân biệt hoa thường). Vẫn lỗi thì tải lại file; file đủ là 163 952 712 byte.
- `data đã có lo1 …`: gói đã được mở rồi. Muốn mở lại thì xoá hoặc đổi tên `data/lo<n>` trước.
- Nếu CVAT vẫn đang xử lý ZIP thì đợi xử lý xong rồi chạy lại `create`. Nếu lệnh báo nhiều task cùng tên, đối chiếu các ID trên CVAT rồi đổi tên task dư trước khi chạy lại. Nếu task trống thiếu frame hoặc nhãn, kiểm tra task đã dùng đúng ZIP và bộ nhãn của lô.
- Tạo task bằng tay vẫn được: tab **Raw** ở phần nhãn dán `templates/cvat_labels.json`, tải `data/lo<n>/cvat.zip`, rồi `python scripts/prelabel.py push data/lo<n>/prelabel.json --host … --user … --task <id>`.
- Máy chỉ giữ một phần dữ liệu thì thêm `--lots lo1 lo2` (đúng tên lô được giao) khi chạy `check_setup.py`.

</details>

## Lịch 240 phút

| Giờ | Chặng | Mở hướng dẫn | Cần có khi xong |
| --- | --- | --- | --- |
| 14:00–14:10 | Nhận lô, chia vai | [TEAM](TEAM.md) | 6 task CVAT có pre-label, `TEAM.md` |
| 14:10–14:40 | [T1 · Đo mốc đối chiếu](ngay-25/lab-25.md#t1--đo-mốc-đối-chiếu-14101440) | [mẫu](templates/prelabel_report.md) | `prelabel_report.md` |
| 14:40–15:00 | [T2 · Kế hoạch](ngay-25/lab-25.md#t2--kế-hoạch-và-ngân-sách-14401500) | [mẫu](templates/audit_plan.md) | `audit_plan.md` đã push |
| 15:00–15:50 | [T3 · Viết script](ngay-25/lab-25.md#t3--viết-script-đo-cả-batch-15001550) | [file code mẫu](src/batch_checks.py), [mẫu ghi chú](templates/script_note.md) | `batch_checks.py`, `batch_report.json`, `script_note.md` |
| 15:50–16:45 | [T4 · Mở box, sửa, xác minh](ngay-25/lab-25.md#t4--mở-box-sửa-và-xác-minh-15501645) | [mẫu nhật ký](templates/audit_log.csv), [mẫu nhật ký sửa](templates/fix_log.csv) | `audit_log.csv`, `fix_log.csv`, `lo<n>_fixed.json` |
| 16:45–17:10 | [T5 · Báo cáo lỗi model](ngay-25/lab-25.md#t5--báo-cáo-lỗi-model-16451710) | [mẫu báo cáo](templates/model_defect_report.md), [mẫu phiếu](templates/ticket.md) | `model_defect_report.md`, ít nhất 3 phiếu |
| 17:10–17:25 | [T6 · QC và quyết định](ngay-25/lab-25.md#t6--qc-và-quyết-định-17101725) | [mẫu QC](templates/qc.csv), [mẫu quyết định](templates/decision.md), [mẫu diagnosis](templates/diagnosis.example.json) | `qc.csv`, `decision.md`, `diagnosis.json`, tag `lock-d25` |
| 17:25–18:00 | [T7–T8 · Công bố đáp án, phản biện](ngay-25/lab-25.md#t7--công-bố-đáp-án-17251740) | [SUBMISSION](SUBMISSION.md) | Slide, báo cáo, tag `submit-d25` |

Có [đồng hồ buổi lab](docs/lab/timer-lab-25.html). Tự soát đủ tệp ở từng mốc bằng `python -m labkit --checkpoint <mốc>`, với `<mốc>` là `plan`, `script`, `audit`, `lock` hoặc `submit`.

## Tra cứu nhanh

![Trục tọa độ VF nhìn từ trên xuống: đầu xe quay sang phải, x sang trái, y ra sau, z lên trên; góc dưới là phép đổi sang trục KITTI](docs/assets/vf_axes_kitti.jpg)

**Trục tọa độ.** x sang trái, y ra sau, z lên trên; đầu xe thu dữ liệu nằm phía −y. Yaw từ 0 đến 2π, ngược chiều kim đồng hồ tính từ +x. Mặt đường ở khoảng z ≈ −1,7 m.

**Độ cao đáy box tham chiếu** (z − h/2, trung vị trên nhãn chuẩn VF, m): Car −1,74 · Truck −1,65 · Bus −1,73 · Cyclist −1,56 · Pedestrian −1,46. Car điển hình dài × rộng × cao là 4,42 × 1,80 × 1,55 m.

**Bảng 4.3 · Khoảng kích thước hợp lý (m)**

| Class | Dài | Rộng | Cao |
| --- | --- | --- | --- |
| Car | 3,8–5,3 | 1,7–2,1 | 1,4–2,1 |
| Truck | 2–16 | 1,5–2,6 | 0,8–4,1 |
| Bus | 10–18,5 | 2,5–3,1 | 3,0–3,5 |
| Cyclist | 1,6–3,5 | 0,5–1,5 | 1,4–2,0 |
| Pedestrian | 0,3–0,9 | 0,3–0,9 | 0,9–1,95 |

**Lỗi của một box**

| Mã | Lỗi |
| --- | --- |
| E1 | Ngược hướng, lệch yaw > 90° |
| E2 | Đáy box lệch mặt đất > 0,3 m |
| E3 | Kích thước lệch > 15% hoặc ra ngoài Bảng 4.3 |
| E4 | Sai class |
| E5 | Thiếu box cho vật có thật |
| E6 | Box ma, không có vật |
| E7 | Tâm lệch > 0,3 m |
| E8 | Đánh dấu bị che (occluded) sai |

Mức lỗi ghi bằng mã `nang` (nặng), `chinh` (đáng kể) hoặc `nhe` (nhỏ).

**Lỗi cả lô của một lô**

| Mã | Lỗi lặp trên cả class |
| --- | --- |
| `L-YAW` | Ngược hướng |
| `L-SIZE` | Sai kích thước |
| `L-Z` | Sai độ cao |
| `L-XY` | Lệch vị trí trên mặt bằng |
| `L-OTHER` | Kiểu lặp khác |
| `L-NONE` | Không có lỗi cả lô |

Nguyên nhân gốc là một trong `nhãn`, `model`, `cảm biến`, `quy trình`.

**Chọn Release, Hold hay Rework.** Quyết định áp cho lô **sau khi bạn sửa** (tệp ghi ở `final_file`), không phải pre-label gốc. Xét lần lượt:

| Tình huống sau khi sửa | Chọn |
| --- | --- |
| Phép sửa làm lô tệ hơn | Hoàn tác, rồi xét lại |
| Cảnh báo chỉ dựa trên vài box, bằng chứng mơ hồ hoặc mẫu quá nhỏ | **Hold** |
| Các lô khác của cùng model cũng lệch y như vậy | Đó là lỗi của model: ghi vào báo cáo lỗi model, lô vẫn **Release** |
| Vẫn còn lỗi cả lô | **Rework** |
| Còn lại, kể cả còn vài lỗi lẻ (ghi vào phiếu lỗi) | **Release** |

"Vẫn còn lỗi cả lô" nghĩa là `batch_report_sau_sua.json` vẫn cảnh báo lô đó trên một class có đủ box (hoặc QC thấy cùng một lỗi lặp trên nhiều box), và độ lệch rõ hơn hẳn các lô khác. Đọc phần `evidence` của cảnh báo trước khi quyết. Lô đã sửa xong thì chọn Release, đừng chọn Rework chỉ vì bản gốc từng hỏng. Hold và Rework cần ghi nguyên nhân gốc.

## Chấm điểm và nộp bài

[Thang điểm 100](RUBRIC.md) · [Nộp bài](SUBMISSION.md) · [Mốc tự soát](CHECKPOINTS.md) · [Quy định](RULES.md) · [Phiếu cá nhân](ngay-25/phieu-ca-nhan.md)

## Trong repo

| Vị trí | Nội dung |
| --- | --- |
| `ngay-25/` | Lệnh từng chặng và phiếu cá nhân |
| `scripts/` | Công cụ đẩy pre-label, đo chi phí sửa, sửa cả lô, rút mẫu QC, đếm ngân sách |
| `src/` | Code nhóm viết |
| `templates/` | Mẫu để chép vào `ket-qua/` |
| `ket-qua/` | Bài nộp của nhóm |
| `report/team/` | Báo cáo nhóm và từng người |
| `labkit/`, `check_setup.py` | Tự soát môi trường và tệp nộp |
| `data/`, `local/` | Dữ liệu và bản nháp, không commit |

## Góp ý bài lab

Chọn **L3 · Day25** trên form K5. Để trống Track nếu lớp học lab chung theo phân công của Coach.

[Góp ý bài lab](https://docs.google.com/forms/d/e/1FAIpQLSd8Mh7YkGEn-hnaePgbli4KqJ8-rkzCrFOIjr3YyCcrDs1UHA/viewform)
