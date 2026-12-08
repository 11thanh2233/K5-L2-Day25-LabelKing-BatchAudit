# Quy định làm bài · Day 25

- Dữ liệu VF đến từ file zip của coach (6 lô: LiDAR, ảnh camera, calib, pre-label). Giải nén vào `data/` (đã bị bỏ qua) hoặc ra ngoài repo. Không commit BIN/PCD, ảnh camera, ảnh BEV hay thông tin đăng nhập CVAT lên fork. Hồ sơ bằng chứng đặt trong `ket-qua/`, code trong `src/`, báo cáo trong `report/team/` và bản nháp trong `local/`.
- Fork dùng để nộp phải public. Hồ sơ chỉ chứa số liệu nhãn (tọa độ, kích thước, mã lỗi) và văn bản. PDF trong `ket-qua/` chỉ dùng bảng, biểu đồ và sơ đồ, không chèn ảnh camera, ảnh chụp CVAT hay ảnh BEV.
- Mỗi người chạy CVAT local tại `http://localhost:8080` như Day 12–13, không có CVAT server chung. Nhóm chia 6 lô `lo1` … `lo6` cho máy các thành viên (nhóm 3 người: mỗi máy 2 lô). Mỗi lô có một task CVAT gốc trên máy được phân công. Người soi dùng máy giữ task đó. Máy chạy script và QC giữ một bản dữ liệu đủ sáu lô, tập hợp các JSON bản sửa cuối để chạy lại báo cáo và rút mẫu.
- Ngân sách 40 lượt soi tính cho cả nhóm. Mỗi lần mở một box trong CVAT, ghi một dòng vào `audit_log.csv` với `opened=Y` và mã người soi ở cột `reviewer`. Tính cả box của lô thật mở ở T1 và box mở lại để xác nhận ở T4. Chạy script không tốn lượt. Mẫu QC đã kiểm ở T6 dùng ngân sách riêng.
- Push `audit_plan.md` lên fork trước 15:00. Coach đối chiếu giờ push trên GitHub, không dựa vào giờ commit. Sửa kế hoạch sau đó thì thêm dòng "thay đổi" có giờ và lý do; kế hoạch gốc vẫn được chấm.
- Ghi mã vai hoặc bí danh khi mô tả lỗi. Kết luận nào cũng có số.
- Khi coach cho phép dùng AI, chỉ đưa số liệu nhãn hoặc tài liệu được phép chia sẻ, không đưa ảnh hay dữ liệu VF. Ghi cách nhóm kiểm lại luật do AI gợi ý.
- Mỗi thành viên tự nộp URL fork public lên LMS trước hạn trong SUBMISSION. Dùng [SUBMISSION](SUBMISSION.md) để soát hồ sơ trước khi nộp.
