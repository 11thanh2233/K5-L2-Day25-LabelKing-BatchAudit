# TEAM · Day 25

- Mã nhóm:
- Lớp:

Dùng bí danh hoặc mã vai (P1 … P5). Mỗi lượt T4, các lô chuyển sang người kế bên: P1 → P2 → … → PN → P1. Sau ba lượt, mỗi lô đã qua ba người khác nhau. Ghi bí danh thật của nhóm vào ô tương ứng.

**Nhóm 4 người**

| Lượt | P1 | P2 | P3 | P4 |
| --- | --- | --- | --- | --- |
| 1 · Chạy script | lo1, lo2 | lo3, lo4 | lo5 | lo6 |
| 2 · Soi và sửa | lo6 | lo1, lo2 | lo3, lo4 | lo5 |
| 3 · Kiểm lại | lo5 | lo6 | lo1, lo2 | lo3, lo4 |

**Nhóm 5 người**

| Lượt | P1 | P2 | P3 | P4 | P5 |
| --- | --- | --- | --- | --- | --- |
| 1 · Chạy script | lo1, lo2 | lo3 | lo4 | lo5 | lo6 |
| 2 · Soi và sửa | lo6 | lo1, lo2 | lo3 | lo4 | lo5 |
| 3 · Kiểm lại | lo5 | lo6 | lo1, lo2 | lo3 | lo4 |

| Bí danh | P1 | P2 | P3 | P4 | P5 |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

| Trách nhiệm | Thành viên |
| --- | --- |
| Guideline owner: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | |
| Script lead: `batch_checks.py`, `fix_lot.py` | |
| Audit lead: nhật ký soi, nhật ký sửa, hồ sơ lỗi model, phiếu lỗi, sổ ngân sách | |
| QA lead: QC ≥ 60 box theo seed, `qc.csv`, `decision.md` | |
| Thành viên thứ 5: lịch chuyền, đồng hồ, tên tệp, slide | |

Mỗi lô nằm trên máy của một người (xem [RULES](RULES.md)). Ai soi lô nào thì sang máy giữ lô đó. Mỗi người ghi một quyết định mình đã đổi sau khi soi và đưa vào slide 4.
