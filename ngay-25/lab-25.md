# Hồ sơ làm bài · Day 25

Trang này là sổ tay lệnh cho từng chặng. Giờ chặng nằm ở [đồng hồ](../docs/lab/timer-lab-25.html), chia lượt ở [TEAM](../TEAM.md), điểm ở [RUBRIC](../RUBRIC.md). Chép mẫu từ `templates/` vào `ket-qua/` rồi điền. Thay `<NHOM>`, `<n>`, `<id>` và đường dẫn theo máy của mình.

```sh
mkdir -p ket-qua/tickets local
python check_setup.py --data data --cvat-url http://localhost:8080
```

## T1 · Đường cơ sở pre-label (14:10–14:40)

Chọn 1 frame của chính nhóm trong gói Day 24. Chạy `pp_prelabel.py` của repo Day 14 (`VinUni-AI20k/K5-L23-Day14-PointPillars-Prelabel`) trên frame đó với `best_config.json` của nhóm, ghi ra `local/t1_pp.json`. Bản v1 Day 24 của frame này là đáp án tham chiếu. Tạo task 3D trống `D25-<NHOM>-t1` từ frame đó như Day 24, rồi đẩy pre-label và lấy snapshot:

```sh
python scripts/prelabel.py push local/t1_pp.json --host http://localhost:8080 --user <tài-khoản> --task <id>
python scripts/prelabel.py to-csv local/t1_pp.json --out local/t1_pre.csv
```

Trong CVAT, xử lý 10 box đầu theo ID: nhận, sửa hoặc xóa, và ghi box model bỏ sót. Xuất job sau khi sửa, lọc cả hai file về đúng frame, rồi đo công:

```sh
python scripts/quality_3d.py fetch-job --host http://localhost:8080 --user <tài-khoản> --job <id> --out local/t1_final.csv
grep -E '^(frame|<frame>),' local/t1_pre.csv > local/t1_pre_1f.csv
grep -E '^(frame|<frame>),' local/t1_final.csv > local/t1_final_1f.csv
python scripts/prelabel.py cost local/t1_pre_1f.csv local/t1_final_1f.csv
```

Chạy lại `checks.py` Day 24 của nhóm trên `local/t1_pre.csv` và đếm số box bị cờ. Điền [`prelabel_report.md`](../templates/prelabel_report.md): 4 số nhận/sửa/xóa/thêm, công sửa (0,3·xóa + 1·thêm + 0,5·sửa), 3 box tin và 3 box không tin kèm score, câu "tôi tin model ở … vì …, không tin ở … vì …". Xong khi có ít nhất 1 mã E mà `checks.py` bắt được và 1 mã nó bỏ lọt.

Mở box của lô thật trong T1 vẫn tính vào ngân sách 40.

## T2 · Kế hoạch và ngân sách (14:40–15:00)

Chỉ xem số box, tên lớp và danh sách frame. Chưa mở lô nào trong CVAT.

```sh
python - <<'EOF'
import json, collections, pathlib
for p in sorted(pathlib.Path("data").glob("lo*/prelabel.json")):
    frames = json.loads(p.read_text())["frames"]
    count = collections.Counter(b["label"] for boxes in frames.values() for b in boxes)
    print(p.parent.name, len(frames), "frame", dict(count))
EOF
```

Chép [`audit_plan.md`](../templates/audit_plan.md) vào `ket-qua/`. Ghi giả thuyết bác bỏ được, chỉ số sẽ tính, cách rút box, ngân sách chia theo lô và theo lượt (tổng đúng 40), tiêu chí nghi lỗi cả lô, điều kiện dừng. Commit, ghi hash vào dòng đầu, rồi push trước 15:00:

```sh
python -m labkit --checkpoint plan
git add ket-qua/audit_plan.md && git commit -m "docs: audit plan" && git push
```

Đổi kế hoạch sau 15:00 thì thêm dòng `thay đổi <hh:mm>: <gì> vì <lý do>`. Kế hoạch gốc vẫn được chấm.

## T3 · Sprint script cấp lô (15:00–15:50)

```sh
cp scripts/batch_checks_starter.py ket-qua/batch_checks.py
python ket-qua/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
```

Starter có 3 luật box từ Day 24 và 1 luật lô (trung vị đáy hộp theo lớp). Thêm các hàm `batch_rule_*` cho từng lớp × lô:

- trung vị l/w/h và tỉ lệ box nằm trong Bảng 4.3;
- trung vị đáy hộp và khoảng cách tới mặt đất cục bộ (`ctx.ground_z`);
- độ lệch tâm hộp so với tâm các điểm bên trong, nhìn BEV (`ctx.points_in`);
- chênh yaw giữa mỗi Cyclist và Car gần nhất trong 8 m (`ctx.neighbors`), tỉ lệ chênh > 135°;
- tỉ lệ box bị cờ theo từng mã E.

"Chuẩn" là Bảng 4.3, vật lý (đáy hộp chạm đường) và so sánh giữa các lô. Một Cyclist ngược hướng Car chưa đủ bằng chứng; cần ít nhất 2 lần kiểm camera. Viết `script_note.md` 3 dòng: script bắt gì, bỏ lọt gì, vì sao.

```sh
python -m labkit --checkpoint script
```

## T4 · Ba lượt soi và sửa (15:50–16:45)

Lượt 1 chạy script và đọc `batch_report.json`, không mở box. Lượt 2 soi và sửa, lượt 3 kiểm lại; mỗi lượt đổi lô theo [TEAM](../TEAM.md). Với mỗi lô:

1. Đọc báo cáo và kế hoạch đã khóa. Chỉ mở box có lý do.
2. Mỗi box mở là một dòng trong `audit_log.csv` với `opened=Y`.
3. Nghi lỗi cả lô thì soi thêm tối đa 3 box (view bên và camera).
4. Sửa cả lô bằng `fix_lot.py`, hoặc sửa từng box trong CVAT (tốn lượt).

```sh
python scripts/fix_lot.py data/lo<n>/prelabel.json --out ket-qua/lo<n>_fixed.json --dz <giá-trị-đo-được>
python ket-qua/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json
python scripts/prelabel.py push ket-qua/lo<n>_fixed.json --host http://localhost:8080 --user <tài-khoản> --task <id-task-D25-NHOM-lo<n>-sua>
```

`fix_lot.py -h` liệt kê các cờ khác: `--class` để giới hạn một lớp, `--dx --dy --dyaw`, `--scale-l --scale-w --scale-h`, `--keep-base`, `--only` và `--drop` theo `FRAME:pN`. Giá trị lấy từ số đo của nhóm, không đoán. Ghi mỗi lần sửa cả lô vào `fix_log.csv`: tham số, lý do, số box, chỉ số trước/sau, box đã kiểm lại.

Sửa cả lô chỉ được giữ khi kiểm lại ít nhất 2 box độc lập (tốn lượt) và chạy lại `--fixed ket-qua` thấy chỉ số của lô về gần các lô khác. Tệ hơn thì hoàn tác.

```sh
python scripts/audit_report.py ket-qua/audit_log.csv
python -m labkit --checkpoint audit
```

## T5 · Hồ sơ lỗi model (16:45–17:10)

Điền [`model_defect_report.md`](../templates/model_defect_report.md): bảng lớp × khoảng cách × lô, nguyên nhân gốc (nhãn, model, cảm biến hoặc quy trình) và đối chiếu với điểm yếu của nhóm ở Day 24. Viết ít nhất 3 phiếu từ [`ticket.md`](../templates/ticket.md) vào `ket-qua/tickets/TK-1.md` …, mỗi phiếu một vấn đề, có số và ví dụ frame/box. Coach gắn nhãn từng phiếu: tiếp nhận, cần thêm bằng chứng hoặc từ chối.

## T6 · Phán quyết và QC (17:10–17:25)

QC không tính vào 40 lượt. Rút mẫu với seed là mã nhóm, ≥ 60 box và ≥ 8 box mỗi lô:

```sh
python scripts/qc_sample.py draw data --group <NHOM> --fixed ket-qua --out ket-qua/qc.csv
python scripts/qc_sample.py summary ket-qua/qc.csv
```

Phán quyết từng lô: sau sửa còn lỗi cả lô (`batch_report_sau_sua.json` vẫn cờ trên một lớp có đủ box và lệch rõ hơn các lô khác của cùng model, hoặc QC thấy cùng một lỗi lặp trên nhiều box) → Rework; cờ chỉ dựa trên vài box, bằng chứng mơ hồ hoặc mẫu quá nhỏ → Hold; còn lại → Release. Đọc `evidence` của cờ: lô nào của cùng model cũng lệch y như vậy là lỗi của model, ghi vào hồ sơ lỗi model, không phải lý do để Rework. Lỗi lẻ từng box không làm lô hỏng, ghi vào phiếu lỗi. Phán quyết xét lô **sau khi sửa** (file `final_file`), không phải pre-label gốc. Lô đã sửa xong và QC đạt ngưỡng thì chọn Release, đừng chọn Rework chỉ vì lô gốc từng hỏng. Ghi lý do và seed vào `decision.md`. Chép [`diagnosis.example.json`](../templates/diagnosis.example.json) thành `ket-qua/diagnosis.json` và điền đủ 6 lô; Hold và Rework cần `root_cause`.

```sh
python -m labkit --checkpoint submit
git add ket-qua && git commit -m "docs: lock day 25 audit" && git push
git tag lock-d25 && git push origin lock-d25
```

## T7 · Mở hồ sơ (17:25–17:40)

Coach công bố lỗi thật của từng lô. Mỗi nhóm có 1 phút ghi "điều tôi bỏ sót" vào slide 4.

## T8 · Phản biện (17:40–17:55)

Nhóm A trình bày 3 phút, nhóm B đóng vai đội model chất vấn 4 phút, rồi đổi vai. Lớp lẻ nhóm thì có một vòng 3 nhóm, mỗi lượt 3 + 2 phút. Tối đa 4 câu hỏi, ít nhất 2 câu dẫn số từ `audit_log.csv`, `batch_report.json` hoặc `qc.csv`. Trả lời "chưa kiểm" là hợp lệ. Sửa phán quyết được một lần và mất 1 điểm.

`present.pdf` gồm 5 slide:

1. Lô hỏng và số liệu.
2. Ngân sách đã tiêu.
3. Script cờ đúng và cờ nhầm.
4. Phán quyết, nguyên nhân gốc, "điều tôi bỏ sót".
5. Một bài học về việc tin máy.
