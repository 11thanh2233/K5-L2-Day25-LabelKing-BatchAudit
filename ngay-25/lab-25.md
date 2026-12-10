# Lệnh từng chặng · Day 25

Giờ từng chặng xem ở [đồng hồ](../docs/lab/timer-lab-25.html), chia việc ở [TEAM](../TEAM.md), điểm ở [RUBRIC](../RUBRIC.md). Thay `<NHOM>`, `<n>`, `<id>`, `TAI_KHOAN`, `N03`, số task, số job và đường dẫn bằng giá trị của nhóm.

Lệnh chạy được trong Bash và PowerShell khi đã kích hoạt venv. Chạy một lần trước khi bắt đầu:

```sh
python -c "from pathlib import Path; Path('ket-qua/tickets').mkdir(parents=True, exist_ok=True); Path('local').mkdir(exist_ok=True)"
python check_setup.py --data data --cvat-url http://localhost:8080
```

Kiểm đủ 6 lô trước khi chia máy. Máy chỉ giữ một phần thì thêm `--lots lo1 lo2`. Mỗi lô có đúng một task CVAT gốc, trên một máy. Một máy ("máy chung") giữ dữ liệu đủ 6 lô để chạy script, QC và nhận các tệp JSON đã sửa.

**Chép mẫu vào `ket-qua/`:** chép tệp `.md` và `.csv` giữ nguyên tên. Ba ngoại lệ: `diagnosis.example.json` và `verdict_revised.example.json` bỏ đoạn `.example`; `ticket.md` chép thành `ket-qua/tickets/TK-1.md`, `TK-2.md`…; `cvat_labels.json` chỉ để dán vào CVAT.

## T1 · Đo mốc đối chiếu (14:10–14:40)

Mục đích: đo xem sửa pre-label tốn bao nhiêu công, trên **một frame Day 24 của nhóm** (không phải 6 lô hôm nay).

Cần có: frame đó, và bản CSV Day 24 v1 mà Coach chỉ định, lưu thành `local/day24_v1.csv`.

**1. Ở repo [Day 14](https://github.com/VinUni-AI20k/K5-L23-Day14-PointPillars-Prelabel)** (venv đã dùng cho PointPillars), tạo pre-label cho frame đã chọn:

```sh
python scripts/pp_prelabel.py --data "DATA_VF" --frames s01f02 --out day25_t1_pp.json
```

Thêm `--config best_config.json` nếu nhóm có cấu hình Day 14. Chép kết quả sang repo Day 25 thành `local/t1_pp.json`. Thiếu point cloud, bản v1, model hoặc cấu hình thì báo Coach để nhận một frame có sẵn.

**2. Ở repo Day 25**, tạo một task 3D chỉ có frame đó (theo cách Day 24; tên tệp PCD phải là `sSSfII.pcd`), rồi:

```sh
python scripts/prelabel.py push local/t1_pp.json --host http://localhost:8080 --user TAI_KHOAN --task 123
python scripts/prelabel.py to-csv local/t1_pp.json --out local/t1_pre.csv
```

**3. Trong CVAT**, xử lý 10 box đầu theo `pp_id`: giữ, sửa hoặc xóa. Ghi lại vật có thật mà model bỏ sót. Lưu.

**4. Xuất job và đo:**

```sh
python scripts/quality_3d.py fetch-job --host http://localhost:8080 --user TAI_KHOAN --job 456 --out local/t1_final.csv
python scripts/prelabel.py cost local/t1_pre.csv local/t1_final.csv --frame s01f02
python scripts/prelabel.py cost local/t1_pre.csv local/day24_v1.csv --frame s01f02
python scripts/prelabel.py cost local/t1_final.csv local/day24_v1.csv --frame s01f02
```

Ba lệnh `cost` trả lời ba câu: (1) bạn vừa tốn bao nhiêu công; (2) pre-label cách nhãn Day 24 bao xa; (3) sau khi sửa còn lệch bao nhiêu.

**5.** Chạy thêm `checks.py` của Day 24 (ở repo Day 24, theo hướng dẫn ngày đó) trên `local/t1_pre.csv`, với `--data-vf` trỏ dữ liệu Day 24. Điền [mẫu T1](../templates/prelabel_report.md).

Nếu trong T1 bạn mở box của 6 lô hôm nay, ghi vào `audit_log.csv` và trừ vào ngân sách 40.

## T2 · Kế hoạch và ngân sách (14:40–15:00)

Lúc này chỉ được xem số box theo class và danh sách frame. Trên máy chung:

```sh
python check_setup.py --data data --counts
```

Điền [mẫu kế hoạch](../templates/audit_plan.md): giả thuyết có thể bị bác bỏ bằng số, chỉ số sẽ đo, cách chọn box, khi nào dừng, và chia 40 lượt soi cho từng lô (tính cả lượt đã dùng ở T1).

```sh
python -m labkit --checkpoint plan
git add ket-qua/audit_plan.md
git commit -m "Lock Day 25 audit plan"
git push
```

Push **trước 15:00**. Đổi kế hoạch sau đó thì thêm dòng `thay đổi <hh:mm>: <gì> vì <lý do>` ở mục cuối.

## T3 · Viết script đo cả lô (15:00–15:50)

`src/batch_checks.py` có sẵn ba quy tắc cho từng box và một quy tắc cho cả lô:

```sh
python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
```

Viết thêm các hàm `batch_rule_*`, tính theo từng class trong từng lô:

- Trung vị dài, rộng, cao và tỉ lệ box nằm trong Bảng 4.3.
- Trung vị độ cao đáy box, và độ lệch so với mặt đất quanh box (`ctx.ground_z`).
- Độ lệch giữa tâm box và tâm các điểm bên trong box (`ctx.points_in`).
- Tỉ lệ Cyclist quay ngược (lệch yaw > 135°) so với Car gần nhất trong 8 m (`ctx.neighbors`). Đây mới là dấu hiệu, cần xem ảnh camera ít nhất 2 lần để xác nhận.
- Tỉ lệ box bị cảnh báo theo từng mã E.

Đối chiếu mỗi chỉ số với mặt đất và điểm LiDAR, với Bảng 4.3, và với các lô còn lại. Ghi [`script_note.md`](../templates/script_note.md), rồi chạy `python -m labkit --checkpoint script`.

## T4 · Mở box, sửa và xác minh (15:50–16:45)

Chia 3 vòng, đổi người giữ lô sau mỗi vòng theo [TEAM](../TEAM.md): **vòng 1** đọc báo cáo của script, **vòng 2** mở box và sửa, **vòng 3** xác minh sau sửa. Khi đổi vòng, bạn sang ngồi máy đang giữ task của lô đó; không tạo lại task.

- Mở box khi có lý do. Mỗi lần mở ghi một dòng `opened=Y` trong `audit_log.csv`.
- Nghi lỗi cả lô thì mở thêm tối đa 3 box để xác nhận.
- Sau khi sửa, mở lại ít nhất 2 box khác để xác minh, ghi cùng nhật ký.

**Sửa cả lô** bằng tham số bạn đo được (số dưới đây chỉ là ví dụ):

```sh
python scripts/fix_lot.py data/lo3/prelabel.json --out ket-qua/lo3_fixed.json --dz -0.4
python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json
```

Lô không có tệp `_fixed.json` thì script tự dùng pre-label gốc. `python scripts/fix_lot.py -h` liệt kê các phép dịch, xoay, co giãn, xóa. Muốn xem bản đã sửa trong CVAT, tạo một task trống từ cùng `cvat.zip` rồi đẩy vào:

```sh
python scripts/prelabel.py push ket-qua/lo3_fixed.json --host http://localhost:8080 --user TAI_KHOAN --task 789
```

**Nếu sửa tay trong CVAT**, lưu job (job phải có đủ mọi frame của lô) rồi xuất:

```sh
python scripts/quality_3d.py fetch-job --host http://localhost:8080 --user TAI_KHOAN --job 456 --out local/lo3_manual.csv --from-lot data/lo3/prelabel.json --out-lot-json ket-qua/lo3_fixed.json
```

Muốn thử cách sửa khác khi đã có `lo3_fixed.json`, xuất ra tệp tạm trong `local/`, thấy tốt hơn mới thay tệp trong `ket-qua/`. Chỉ số xấu đi thì hoàn tác và đưa bản thử ra khỏi `ket-qua/`.

Mỗi phép sửa ghi một dòng `fix_log.csv`: tham số, lý do, phạm vi, số box, chỉ số trước và sau, box đã xác minh. Cuối chặng, chuyển các tệp `_fixed.json` sang máy chung rồi chạy:

```sh
python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json
python scripts/audit_report.py ket-qua/audit_log.csv
python -m labkit --checkpoint audit
```

## T5 · Báo cáo lỗi model (16:45–17:10)

Điền [`model_defect_report.md`](../templates/model_defect_report.md): bảng class × khoảng cách × lô, nguyên nhân gốc, so với điểm yếu của nhóm ở Day 24. Viết ít nhất 3 phiếu lỗi theo [`ticket.md`](../templates/ticket.md) trong `ket-qua/tickets/`, mỗi phiếu một vấn đề, có số và ví dụ frame/box.

## T6 · QC và quyết định (17:10–17:25)

QC là lượt xem riêng, sau khi sửa xong: ít nhất **60 box**, mỗi lô ít nhất 8, trong bán kính ngang 50 m. Rút mẫu trên máy chung, dùng mã nhóm làm seed (để ai rút lại cũng ra cùng danh sách):

```sh
python scripts/qc_sample.py draw data --group N03 --fixed ket-qua --out ket-qua/qc.csv
```

Chia danh sách cho người giữ từng task. Tìm box theo cặp `frame` + `box_id`: `p7` là box thứ 7 (đếm từ 1) của frame đó trong tệp JSON cuối của lô. Mở tệp JSON, lấy `pp_id` của box này, rồi tìm box cùng `pp_id` trong CVAT.

Mỗi dòng điền `reviewer` (mã vai). Box đúng ghi `OK`, để trống `level`. Box sai ghi mã E1–E8 và mức `nang`, `chinh` hoặc `nhe`. Không sửa cột `lot_sha256`: bộ chấm dùng nó để biết bạn đã xem đúng phiên bản. Nếu lô được sửa lại sau khi rút mẫu, rút mẫu mới ra tệp khác, xem lại rồi mới thay `qc.csv`. Điền xong thì tổng hợp:

```sh
python scripts/qc_sample.py summary ket-qua/qc.csv --data data --fixed ket-qua
```

**Lô có dưới 8 box:** lệnh rút mẫu lấy hết box của lô đó và bù từ lô khác cho đủ 60. Xem hết, chọn **Hold**, và ghi `qc_shortfall` trong `diagnosis.json`, ví dụ `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"`. Giữ Hold đến lúc nộp. Cả 6 lô cộng lại chưa tới 60 thì xem hết và ghi số thực tế vào `decision.md`.

**Quyết định** theo [bảng Release / Hold / Rework](../README.md#tra-cứu-nhanh). Ghi seed và lý do vào `decision.md`. Điền [`diagnosis.json`](../templates/diagnosis.example.json) đủ 6 lô: `final_file` là đúng tên `lo<n>_fixed.json` nếu có sửa, để chuỗi rỗng nếu giữ pre-label gốc; Hold hoặc Rework cần `root_cause` (`nhãn`, `model`, `cảm biến` hoặc `quy trình`). Ở `lock-d25`, thiếu hoặc sai `root_cause` chỉ tạo cảnh báo. Coach tính điểm theo phán quyết cuối ở `submit-d25`. Nếu phán quyết cuối vẫn là Hold hoặc Rework và thiếu hoặc sai `root_cause`, lô nhận nửa số điểm quyết định mà phán quyết đó đạt được.

Lúc **17:25**, khóa bài và push `lock-d25` theo [hướng dẫn nộp](../SUBMISSION.md).

## T7 · Công bố đáp án (17:25–17:40)

Coach công bố lỗi thật của từng lô. Mỗi nhóm có 1 phút ghi "điều tôi bỏ sót" vào slide 4.

## T8 · Phản biện (17:40–18:00)

Nhóm A trình bày 3 phút, nhóm B đóng vai đội model chất vấn 4 phút, rồi đổi vai. Lớp lẻ nhóm thì có một vòng 3 nhóm, mỗi lượt 3 + 2 phút. Tối đa 4 câu hỏi, ít nhất 2 câu dẫn số từ `audit_log.csv`, `batch_report.json` hoặc `qc.csv`. Trả lời "chưa kiểm" là hợp lệ.

Nếu đổi quyết định sau phản biện, ghi phán quyết mới và bằng chứng vào `ket-qua/verdict_revised.json` ([mẫu](../templates/verdict_revised.example.json)). Nếu phán quyết mới là Hold hoặc Rework, điền `root_cause` ngay trong mục sửa vì Coach sẽ chấm mục đó. Đổi quyết định thì bị trừ 1 điểm, nhưng giải thích giữ hay đổi bằng số liệu được cộng 1 điểm. Không sửa `diagnosis.json` đã khóa.

`ket-qua/present.pdf` gồm 5 slide:

1. Lô hỏng và số liệu.
2. Ngân sách đã dùng.
3. Script cảnh báo đúng và nhầm chỗ nào.
4. Quyết định, nguyên nhân gốc, "điều tôi bỏ sót", số liệu giải thích vì sao giữ hoặc đổi.
5. Một bài học về việc tin kết quả của model.

Hoàn tất báo cáo nhóm và báo cáo từng người (kèm 3 câu exit ticket), rồi push `submit-d25` theo [hướng dẫn nộp](../SUBMISSION.md). Mỗi người tự nộp URL fork lên LMS.
