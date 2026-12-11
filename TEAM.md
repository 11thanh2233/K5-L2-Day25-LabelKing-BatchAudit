# TEAM · Day 25

- Mã nhóm: LabelKing
- Lớp: K5-L2
- Trưởng nhóm: Trần Quang Nam
- Task CVAT: `D25-LABELKING-lo1` … `lo6` (task 66–71), task T1 `D25-LABELKING-T1-s01f02` (task 72)

Mỗi người có một mã vai `P1` … `P5`; dùng đúng mã này trong mọi nhật ký. T4 có 3 vòng, sau mỗi vòng lô chuyển sang người kế tiếp, nên mỗi lô qua 3 người. `lo1` … `lo6` trong bảng là 6 lô; số lô trong ô là lô bạn phụ trách ở vòng đó.

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV vì `labkit` đối chiếu cột này với tên tệp báo cáo cá nhân.

| MSSV | Họ và tên | Mã vai | Phần việc |
| --- | --- | --- | --- |
| 03118 | Trần Quang Nam | P1 | Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc; giữ lo1, lo2 |
| 03211 | Võ Duy Thành | P2 | Phụ trách script: `batch_checks.py`, chạy `fix_lot.py`; giữ lo3 |
| 03033 | Bùi Anh Dũng | P3 | Phụ trách nhật ký: `audit_log.csv`, `fix_log.csv`, ngân sách, báo cáo lỗi model, phiếu lỗi; giữ lo4 |
| 03169 | Nguyễn Minh Hiếu | P4 | Phụ trách QC: rút mẫu 60 box, `qc.csv`, `decision.md`, `diagnosis.json`; giữ lo5 |
| 03322 | Lê Vĩnh Khải | P5 | Thành viên thứ 5: T1, nhắc giờ, đổi vòng, tên tệp, slide; giữ lo6 |

Cột MSSV ghi 5 số cuối của MSHV (MSHV đầy đủ: 2A202603118, 2A202603211, 2A202603033, 2A202603169, 2A202603322) vì `labkit` chỉ nhận MSSV toàn chữ số.

## Chia vòng

**Nhóm 3 người**

| Vòng | P1 | P2 | P3 |
| --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5, lo6 |
| 2 · Mở box và sửa | lo5, lo6 | lo1, lo2 | lo3, lo4 |
| 3 · Xác minh sau sửa | lo3, lo4 | lo5, lo6 | lo1, lo2 |

**Nhóm 4 người**

| Vòng | P1 | P2 | P3 | P4 |
| --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3, lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3, lo4 |

**Nhóm 5 người**

| Vòng | P1 | P2 | P3 | P4 | P5 |
| --- | --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3 | lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3 | lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3 | lo4 |

| Vai trò | Thành viên |
| --- | --- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | Trần Quang Nam (P1) |
| Phụ trách script: `batch_checks.py`, `fix_lot.py` | Võ Duy Thành (P2) |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi | Bùi Anh Dũng (P3) |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md` | Nguyễn Minh Hiếu (P4) |
| Thành viên thứ 5: nhắc giờ, đổi vòng, tên tệp, slide | Lê Vĩnh Khải (P5) |

Nhóm 5 người, dùng bảng chia vòng **Nhóm 5 người** ở trên.

Làm lô nào thì ngồi máy giữ task của lô đó; máy chung giữ đủ 6 lô (xem [RULES](RULES.md)). Mỗi người ghi một quyết định mình đã đổi sau khi mở box, đưa vào slide 4.

| Mã vai | Quyết định đã đổi sau khi mở box |
| --- | --- |
| P1 | lo6: định chỉ hạ Car, mở `s01f56:p35` thấy box nằm trên nóc xe và số đo Cyclist lệch 0,55 m giống Car (0,52 m) nên dùng một `dz = −0,45` cho cả lô |
| P2 | lo1: định chỉ dịch cả lô, mở box thấy `s01f29:p10` và `p13` là box ma trong bồn cây nên xoá thêm 2 box này |
| P3 | lo3: định coi cờ L-YAW là cảnh báo nhầm vì chỉ có 10 cặp, xem camera thấy xe máy ở `s03f45:p2` quay ngược nên xoay Cyclist 180° |
| P4 | lo4: định chỉ giãn chiều dài Car, view bên `s05f09:p13` cho thấy cả chiều cao cũng thấp nên giãn đủ 3 cạnh, giữ đáy |
| P5 | lo5: script bản đầu cảnh báo L-Z trên Pedestrian, mở 3 box đều là thân cây/cột nên không sửa cả lô, chỉ xoá box ma |
