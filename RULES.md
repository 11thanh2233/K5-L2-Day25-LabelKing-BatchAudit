# Quy định làm bài · Day 25

- Dữ liệu VF nằm trong gói chung `d25-lots.enc` trên GitHub Release (6 lô gồm LiDAR, ảnh camera, calib, pre-label). Mở gói vào `data/` theo hướng dẫn trong [README](README.md). **Không commit** BIN/PCD, ảnh camera, ảnh nhìn từ trên (BEV) hay mật khẩu CVAT lên fork. Bài nộp đặt trong `ket-qua/`, code trong `src/`, báo cáo trong `report/team/`, bản nháp trong `local/`.
- Fork nộp bài phải public. Chỉ đưa lên số liệu nhãn (tọa độ, kích thước, mã lỗi) và văn bản. PDF trong `ket-qua/` chỉ dùng bảng, biểu đồ, sơ đồ; không chèn ảnh camera, ảnh chụp CVAT hay ảnh BEV.
- Mỗi người chạy CVAT trên máy mình (`http://localhost:8080`), không có server chung. Nhóm chia 6 lô cho các máy (nhóm 3 người: mỗi máy 2). Mỗi lô có một task gốc trên máy được giao; ai làm lô đó thì ngồi máy đó. Một máy chung giữ đủ 6 lô để chạy script và QC.
- Ngân sách 40 lượt soi cho cả nhóm. Mỗi lần mở ghi một dòng `audit_log.csv` với `opened=Y` và mã vai ở cột `reviewer`. Tính cả box mở ở T1 (nếu thuộc 6 lô) và box mở lại để xác minh ở T4. Chạy script không tốn lượt. QC ở T6 không tính.
- Push `audit_plan.md` trước 15:00. Coach lấy giờ push trên GitHub, không lấy giờ commit. Sửa kế hoạch sau đó thì thêm dòng "thay đổi" kèm giờ và lý do; bản gốc vẫn được chấm.
- Khi mô tả lỗi, ghi mã vai, không ghi tên thật. Kết luận nào cũng phải có số.
- Khi Coach cho phép dùng AI: chỉ đưa số liệu nhãn hoặc tài liệu được chia sẻ, không đưa ảnh hay dữ liệu VF. Ghi cách nhóm kiểm lại quy tắc do AI gợi ý.
- Mỗi người tự nộp URL fork public lên LMS đúng hạn. Soát bài theo [SUBMISSION](SUBMISSION.md).
