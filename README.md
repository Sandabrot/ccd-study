# CCD Study · Cung cấp điện (Chương 1 – 14)

Ứng dụng web mã nguồn mở giúp ôn tập trắc nghiệm môn **Cung cấp điện** (đầy đủ Chương 1 – Chương 14 theo tài liệu giảng dạy, slide bài giảng và giáo trình Cung cấp điện), thiết kế gọn nhẹ, hỗ trợ chế độ Sáng/Tối, công thức toán học KaTeX, sơ đồ mạch SVG và ảnh thiết bị/sơ đồ thực tế.

🌐 **Truy cập học trực tiếp:** https://sandabrot.github.io/ccd-study/

## Nội dung hiện có (719 câu hỏi · 14 chương lý thuyết + Bộ đề bài tập riêng)

- **592 câu lý thuyết** phân theo **14 chương** (không trùng lặp với bộ bài tập)
- **127 câu bài tập tính toán** tách riêng thành **Bộ đề bài tập** (tổng hợp từ Chương 3, 4, 6, 7, 8, 9, 10 & 11)

| Chương | Chủ đề | Lý thuyết | Bài tập tách riêng |
|---|---|---:|---:|
| Chương 1 | Tổng quan về hệ thống cung cấp điện | 36 | — |
| Chương 2 | Đánh giá kinh tế kỹ thuật trong thiết kế | 12 | — |
| Chương 3 | Xác định nhu cầu điện *(sơ đồ SVG + Sổ tay tra bảng C3)* | 22 | 20 |
| Chương 4 | Tính toán điện mạng phân phối *(sơ đồ SVG + Sổ tay công thức C4)* | 24 | 18 |
| Chương 5 | Mạng phân phối điện | 51 | — |
| Chương 6 | Trạm biến áp | 41 | 7 |
| Chương 7 | Tính toán ngắn mạch | 25 | 5 |
| Chương 8 | Lựa chọn dây dẫn và cáp trung, hạ thế | 39 | 5 |
| Chương 9 | Thiết bị đóng cắt trung hạ áp *(kèm hình ảnh)* | 117 | 29 |
| Chương 10 | Thiết kế chiếu sáng *(kèm hình ảnh)* | 82 | 8 |
| Chương 11 | Bù công suất phản kháng và lọc hài *(kèm hình ảnh)* | 49 | 35 |
| Chương 12 | An toàn điện, công cụ và sơ cứu người bị điện giật | 20 | — |
| Chương 13 | Các biện pháp bảo vệ an toàn cho người và thiết bị | 18 | — |
| Chương 14 | Hệ thống nối đất và chống sét *(kèm 5 sơ đồ nối đất)* | 56 | — |
| **Tổng** | **14 chương lý thuyết + 1 bộ đề bài tập** | **592** | **127** |

## Tính năng chính
- **Tổng quan & Tiến độ**: Theo dõi số câu đã học, câu đúng/sai theo từng chương lý thuyết và **Bộ 127 câu bài tập tính toán** tách riêng hoàn toàn.
- **Ôn thông minh**: Tự động ưu tiên câu từng làm sai và câu chưa học (20 câu/lượt).
- **Flashcard**: Lật thẻ xem đáp án & giải thích chi tiết, tự đánh dấu Đã nhớ / Chưa nhớ.
- **Thi thử**: Bấm giờ đếm ngược (1 phút/câu), chấm điểm thang 10, lưu lịch sử làm bài và cho phép làm lại câu sai/bỏ trống.
- **Ngân hàng câu hỏi, Ôn câu sai & Câu đã lưu**: Tìm kiếm nhanh theo từ khóa, lọc theo chương hoặc bộ bài tập, đánh dấu câu quan trọng.
- **Ghi nhớ lý thuyết & Sổ tay tra bảng**: Tóm tắt trọng tâm 14 chương, kèm sổ tay tra nhanh hệ số $K_u, K_s$, QCVN 01:2021 và công thức sụt áp/tổn thất.
- **Lưu tiến độ cục bộ**: Toàn bộ tiến độ lưu tự động trên trình duyệt (`localStorage`), hỗ trợ xuất/nhập file sao lưu `.json`. Khi web cập nhật thêm nội dung, người dùng chỉ cần tải lại trang mà không mất tiến độ cũ.

## Cập nhật dữ liệu
Chỉnh sửa nguồn câu hỏi trong `build_data.py` hoặc `data/ch12_14.json` và chạy:

```bash
python build_data.py
```

## Giấy phép
Phát hành theo giấy phép [MIT](LICENSE).
