# Quy định làm bài · Day 25

- Dữ liệu VF đến từ file zip của coach (6 lô: LiDAR, ảnh camera, calib, pre-label). Giải nén vào `data/` (đã bị bỏ qua) hoặc ra ngoài repo. Không commit BIN/PCD, ảnh camera, ảnh BEV hay thông tin đăng nhập CVAT lên fork. Hồ sơ nộp đặt trong `ket-qua/`; bản nháp riêng đặt trong `local/`.
- Fork sẽ công khai khi repo gốc mở public. Hồ sơ chỉ chứa số liệu nhãn (tọa độ, kích thước, mã lỗi) và văn bản. PDF trong `ket-qua/` chỉ dùng bảng, biểu đồ và sơ đồ, không chèn ảnh camera, ảnh chụp CVAT hay ảnh BEV.
- Mỗi người chạy CVAT local tại `http://localhost:8080` như Day 12–13, không có CVAT server chung. Nhóm chia 6 lô `lo1` … `lo6` cho máy các thành viên (nhóm 3 người: mỗi máy 2 lô). Một lô chỉ nằm trên một máy; ai soi box của lô nào thì sang máy đó, không chuyển task sang máy khác.
- Ngân sách 40 lượt soi tính cho cả nhóm. Mỗi lần mở một box trong CVAT, ghi một dòng vào `audit_log.csv` với `opened=Y` và mã người soi ở cột `reviewer`. Chạy script trên file xuất không tốn lượt.
- Push `audit_plan.md` lên fork trước 15:00. Coach đối chiếu giờ push trên GitHub, không dựa vào giờ commit. Sửa kế hoạch sau đó thì thêm dòng "thay đổi" có giờ và lý do; kế hoạch gốc vẫn được chấm.
- Ghi mã vai hoặc bí danh khi mô tả lỗi. Kết luận nào cũng có số.
- Khi coach cho phép dùng AI, chỉ đưa số liệu nhãn hoặc tài liệu được phép chia sẻ, không đưa ảnh hay dữ liệu VF. Ghi cách nhóm kiểm lại luật do AI gợi ý.
- Nộp link fork của nhóm lên LMS trước hạn coach công bố. Dùng [SUBMISSION](SUBMISSION.md) để soát hồ sơ trước khi nộp.
