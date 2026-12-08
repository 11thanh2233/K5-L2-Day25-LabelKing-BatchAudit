# Hồ sơ làm bài · Day 25

Trang này là sổ tay lệnh cho từng chặng. Giờ chặng nằm ở [đồng hồ](../docs/lab/timer-lab-25.html), chia lượt ở [TEAM](../TEAM.md), điểm ở [RUBRIC](../RUBRIC.md). Chép mẫu từ `templates/` vào `ket-qua/` rồi điền. Thay `<NHOM>`, `<n>`, `<id>` và đường dẫn theo máy của mình.

Các lệnh Python và Git bên dưới chạy được trong Bash và PowerShell khi đã kích hoạt venv. Thay các giá trị mẫu như DATA_VF, TAI_KHOAN, N03, ID task và ID job bằng giá trị của nhóm.

```sh
python -c "from pathlib import Path; Path('ket-qua/tickets').mkdir(parents=True, exist_ok=True); Path('local').mkdir(exist_ok=True)"
python check_setup.py --data data --cvat-url http://localhost:8080
```

Chạy bước kiểm gói đủ sáu lô trước khi chia máy. Máy chỉ giữ một phần gói dùng thêm `--lots lo1 lo2` với tên lô được giao. Mỗi lô có một máy giữ task CVAT gốc. Máy chạy script và QC giữ một bản gói đầy đủ và nhận các JSON bản sửa cuối.

## T1 · Đường cơ sở pre-label (14:10–14:40)

Chọn một frame thuộc chính nhóm ở Day 24. Dùng snapshot Day 24 v1 đã được Coach chỉ định làm tham chiếu. Giữ snapshot đó ở `local/day24_v1.csv` của Day 25. Chạy lệnh ở repo [Day 14](https://github.com/VinUni-AI20k/K5-L23-Day14-PointPillars-Prelabel), bằng môi trường đã dùng cho PointPillars:

```sh
python scripts/pp_prelabel.py --data "DATA_VF" --frames s01f02 --out day25_t1_pp.json
```

Thêm `--config best_config.json` nếu nhóm có cấu hình Day 14 và tệp nằm ở thư mục hiện tại. Nếu thiếu đám mây điểm, snapshot v1, model hoặc cấu hình chưa chuẩn bị kịp, báo Coach để nhận một frame kèm pre-label và snapshot tham chiếu. Chép kết quả Day 14 thành `local/t1_pp.json` trong repo Day 25. Tạo task 3D trống chỉ có frame đó theo cách Day 24. Tên frame của file PCD trong task phải là `sSSfII.pcd` theo frame đã chọn. Sau đó chạy ở repo Day 25:

```sh
python scripts/prelabel.py push local/t1_pp.json --host http://localhost:8080 --user TAI_KHOAN --task 123
python scripts/prelabel.py to-csv local/t1_pp.json --out local/t1_pre.csv
```

Trong CVAT, xử lý 10 box đầu theo ID: giữ, sửa hoặc xóa. Ghi vật có thật mà model bỏ sót. Lưu annotation, xuất job với ID của job, rồi đo riêng frame đã chọn. So với snapshot đã sửa để đo công của lượt T1. So pre-label với v1 để có đường cơ sở. So snapshot đã sửa với v1 để đo phần sai sót còn lại.

```sh
python scripts/quality_3d.py fetch-job --host http://localhost:8080 --user TAI_KHOAN --job 456 --out local/t1_final.csv
python scripts/prelabel.py cost local/t1_pre.csv local/t1_final.csv --frame s01f02
python scripts/prelabel.py cost local/t1_pre.csv local/day24_v1.csv --frame s01f02
python scripts/prelabel.py cost local/t1_final.csv local/day24_v1.csv --frame s01f02
```

Chạy lại `checks.py` của Day 24 từ repo Day 24, theo lệnh trong guide ngày đó, với đường dẫn tới `local/t1_pre.csv` của Day 25 và `--data-vf` trỏ dữ liệu Day 24. Điền [mẫu T1](../templates/prelabel_report.md) với số giữ/sửa/xóa/thêm, chi phí, 3 box tin và 3 box chưa tin kèm score, một lỗi script bắt được và một lỗi bỏ lọt. Chi phí dùng cùng cách so hình học với [rubric](../RUBRIC.md#công-sửa-và-dung-sai). Nếu mở box của sáu lô thật trong T1, ghi mỗi lượt vào `audit_log.csv` và trừ vào ngân sách 40.

## T2 · Kế hoạch và ngân sách (14:40–15:00)

Chỉ xem số box theo lớp và danh sách frame. Trên máy giữ gói đầy đủ, chạy:

```sh
python check_setup.py --data data --counts
```

Chép [mẫu kế hoạch](../templates/audit_plan.md). Ghi giả thuyết bác bỏ được, chỉ số, cách chọn box, điều kiện dừng và ngân sách theo lô. Tính cả lượt đã dùng ở T1. Nếu nhóm mở box ở T3, ghi lượt và cập nhật phần còn lại cho T4. Tổng kế hoạch là 40 lượt cho cả nhóm.

```sh
python -m labkit --checkpoint plan
git add ket-qua/audit_plan.md
git commit -m "Lock Day 25 audit plan"
git push
```

Push trước 15:00. Coach ghi nhận SHA và thời điểm trên GitHub. Nếu đổi kế hoạch sau 15:00, thêm dòng `thay đổi <hh:mm>: <gì> vì <lý do>` vào mục cuối.

## T3 · Sprint script cấp lô (15:00–15:50)

```sh
python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
```

Script `src/batch_checks.py` có sẵn ba luật từng box và một luật cấp lô. Thêm các hàm `batch_rule_*` theo từng lớp và lô:

- Trung vị dài, rộng, cao và tỉ lệ box nằm trong Bảng 4.3.
- Trung vị đáy hộp và độ lệch so mặt đất cục bộ (`ctx.ground_z`).
- Độ lệch tâm hộp so với tâm các điểm bên trong (`ctx.points_in`).
- Tỉ lệ Cyclist lệch yaw > 135° so với Car gần nhất trong 8 m (`ctx.neighbors`).
- Tỉ lệ cờ theo mã E. So với vật lý, Bảng 4.3 và các lô khác.

Cyclist ngược hướng Car chỉ là tín hiệu ban đầu. Cần ít nhất hai lần kiểm camera để xác nhận. Ghi `script_note.md` rồi chạy `python -m labkit --checkpoint script`.

## T4 · Ba lượt soi và sửa (15:50–16:45)

Lượt 1 đọc báo cáo, lượt 2 soi và sửa, lượt 3 kiểm lại. Chuyền người theo [TEAM](../TEAM.md). Mở box khi có lý do và ghi một dòng `opened=Y` mỗi lần mở. Nếu nghi lỗi hệ thống, soi thêm tối đa ba box. Sau sửa, mở lại ít nhất hai box độc lập và ghi lượt vào cùng nhật ký.

Dùng công cụ sửa cả lô với tham số đo được. Ví dụ bên dưới dùng lô `lo3` và một giá trị minh họa; nhóm phải thay bằng số đo của mình.

```sh
python scripts/fix_lot.py data/lo3/prelabel.json --out ket-qua/lo3_fixed.json --dz -0.4
python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json
python scripts/prelabel.py push ket-qua/lo3_fixed.json --host http://localhost:8080 --user TAI_KHOAN --task 789
```

Tạo task trống từ cùng CVAT ZIP trước khi push file đã sửa. `fix_lot.py -h` liệt kê dịch, xoay, co giãn và xóa. Nếu nhóm sửa tay trong CVAT, lưu job và xuất toàn bộ lô từ một job có đủ frame. Giữ CSV snapshot ở local và dùng file JSON xuất ra làm bản chính thức. Khi cần thay một bản sửa cũ, xuất sang đường dẫn mới, đối chiếu rồi mới thay tệp chuẩn bằng bản được giữ.

```sh
python scripts/quality_3d.py fetch-job --host http://localhost:8080 --user TAI_KHOAN --job 456 --out local/lo3_manual.csv --from-lot data/lo3/prelabel.json --out-lot-json ket-qua/lo3_fixed.json
```

Ghi tham số, lý do, phạm vi, số box, chỉ số trước/sau và box kiểm lại vào `fix_log.csv`. Nếu chỉ số xấu đi, hoàn tác và đưa bản thử ra khỏi `ket-qua/`. Chạy lại báo cáo sau sửa trên các file nhóm thật sự giữ. Chuyển đúng các JSON bản sửa tới máy giữ gói đầy đủ để làm QC.

```sh
python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json
python scripts/audit_report.py ket-qua/audit_log.csv
python -m labkit --checkpoint audit
```

## T5 · Hồ sơ lỗi model (16:45–17:10)

Điền [`model_defect_report.md`](../templates/model_defect_report.md): bảng lớp × khoảng cách × lô, nguyên nhân gốc (nhãn, model, cảm biến hoặc quy trình) và đối chiếu với điểm yếu của nhóm ở Day 24. Viết ít nhất 3 phiếu từ [`ticket.md`](../templates/ticket.md) vào `ket-qua/tickets/TK-1.md` …, mỗi phiếu một vấn đề, có số và ví dụ frame/box. Coach gắn nhãn từng phiếu: tiếp nhận, cần thêm bằng chứng hoặc từ chối.

## T6 · Phán quyết và QC (17:10–17:25)

QC là một lượt kiểm riêng sau chẩn đoán. Cần ít nhất 60 box đã xem, ít nhất 8 box mỗi lô. Rút mẫu theo seed mã nhóm trên máy có đủ sáu lô và file sửa đã chốt. Chia danh sách cho người giữ từng task, rồi xem box trên đúng phiên bản cuối của lô. Công cụ lấy box trong bán kính ngang 50 m.

Nếu một lô có dưới 8 box đủ điều kiện, lệnh rút mẫu lấy toàn bộ box của lô đó và bổ sung từ các lô khác tới tổng 60 nếu đủ. Kiểm hết box đã rút ở lô thưa, chọn **Hold** và ghi một dòng giải thích trong trường `qc_shortfall` của lô trong `diagnosis.json`. Ví dụ `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"`. Giữ Hold qua mốc nộp cuối vì mẫu QC đã khóa. Nếu tổng số box đủ điều kiện dưới 60, kiểm toàn bộ và ghi số thực tế vào `decision.md`. Bộ tự kiểm cho khóa các trường hợp này, còn điểm vẫn theo ngưỡng của rubric.

```sh
python scripts/qc_sample.py draw data --group N03 --fixed ket-qua --out ket-qua/qc.csv
```

Mỗi dòng phải có bí danh `reviewer`. Box đúng ghi `OK` và để trống `level`. Box sai ghi mã E1–E8 và mức `nang`, `chinh` hoặc `nhe`. Dùng cặp `frame + box_id`: `p7` là phần tử thứ 7 ở frame đó trong JSON cuối. Tra `pp_id` ở phần tử đó để tìm box trong CVAT. Giữ nguyên cột `lot_sha256` do lệnh rút mẫu tạo để bộ chấm đối chiếu phiên bản lô. Nếu bản sửa thay đổi, rút mẫu lại từ bản mới vào file khác và kiểm lại trước khi thay `qc.csv`. Sau khi điền xong mới chạy tổng hợp:

```sh
python scripts/qc_sample.py summary ket-qua/qc.csv --data data --fixed ket-qua
```

Còn lỗi hệ thống sau sửa → **Rework**. Cờ chỉ dựa trên vài box hoặc bằng chứng mơ hồ → **Hold**. Nếu QC đạt và chỉ còn sai sót lẻ hoặc lệch chung của model, ghi bằng chứng vào hồ sơ lỗi rồi chọn **Release**. Ghi seed và lý do vào `decision.md`. Điền [mẫu chẩn đoán](../templates/diagnosis.example.json) cho đủ sáu lô. Nếu có file `lo<n>_fixed.json`, `final_file` phải đúng tên đó. Dùng chuỗi rỗng khi giữ nguyên pre-label gốc. Với Hold hoặc Rework, ghi `root_cause` là một trong `nhãn`, `model`, `cảm biến` hoặc `quy trình`. Ở mốc khóa `lock-d25`, bộ tự kiểm cảnh báo nếu thiếu hoặc sai `root_cause` và vẫn cho khóa nếu hồ sơ hợp lệ. Coach tính điểm theo phán quyết cuối tại `submit-d25`. Lô có phán quyết cuối Hold hoặc Rework mà thiếu hoặc sai `root_cause` chỉ nhận nửa điểm ô phán quyết của lô đó.

Lúc 17:25, làm bước **khóa** trong [hướng dẫn nộp](../SUBMISSION.md) và push `lock-d25`. T6 chỉ khóa hồ sơ và phán quyết ban đầu.

## T7 · Mở hồ sơ (17:25–17:40)

Coach công bố lỗi thật của từng lô. Mỗi nhóm có 1 phút ghi "điều tôi bỏ sót" vào slide 4.

## T8 · Phản biện (17:40–17:55)

Nhóm A trình bày 3 phút, nhóm B đóng vai đội model chất vấn 4 phút, rồi đổi vai. Lớp lẻ nhóm thì có một vòng 3 nhóm, mỗi lượt 3 + 2 phút. Tối đa 4 câu hỏi, ít nhất 2 câu dẫn số từ `audit_log.csv`, `batch_report.json` hoặc `qc.csv`. Trả lời "chưa kiểm" là hợp lệ. Giải thích trên slide 4 vì sao nhóm giữ hoặc đổi phán quyết và dẫn số liệu. Cả hai trường hợp đều có thể nhận 1 điểm giải thích ở mục phản biện. Nếu đổi phán quyết, dùng một [bản sửa](../templates/verdict_revised.example.json) tại `ket-qua/verdict_revised.json`. Bản sửa có thể chứa nhiều lô. Ghi phán quyết và bằng chứng mới cho từng lô, kèm `root_cause` nếu chọn Hold hoặc Rework. Lần đổi này bị trừ 1 điểm ở mục Phán quyết và QC. Giữ nguyên `diagnosis.json` ở mốc khóa.

`present.pdf` gồm 5 slide:

1. Lô hỏng và số liệu.
2. Ngân sách đã tiêu.
3. Script cờ đúng và cờ nhầm.
4. Phán quyết, nguyên nhân gốc, "điều tôi bỏ sót" và số liệu giải thích vì sao giữ hoặc đổi.
5. Một bài học về việc tin máy.

Sau phản biện, xuất slide thành `ket-qua/present.pdf`. Hoàn tất báo cáo nhóm và báo cáo từng người. Điền ba câu exit ticket vào báo cáo cá nhân trước khi nộp URL fork theo [hướng dẫn nộp](../SUBMISSION.md). Stage tệp rồi kiểm `submit`, push `submit-d25` và mỗi người tự nộp URL public lên LMS.
