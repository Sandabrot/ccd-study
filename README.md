# CCD Study · Cung cấp điện (Chương 1 – 11)

Ứng dụng web mã nguồn mở giúp ôn tập trắc nghiệm môn **Cung cấp điện** (theo tài liệu & đề cương trắc nghiệm Chương 1 – Chương 11), thiết kế gọn nhẹ, hỗ trợ chế độ Sáng/Tối, công thức toán học KaTeX, sơ đồ mạch SVG và ảnh thiết bị thực tế.

🌐 **Truy cập học trực tiếp:** https://sandabrot.github.io/ccd-study/

## Nội dung hiện có (625 câu hỏi · 11 chương)

| Chương | Chủ đề | Số câu |
|---|---|---:|
| Chương 1 | Tổng quan về hệ thống cung cấp điện | 36 |
| Chương 2 | Đánh giá kinh tế kỹ thuật trong thiết kế | 12 |
| Chương 3 | Xác định nhu cầu điện *(sơ đồ SVG + Sổ tay tra bảng C3)* | 42 |
| Chương 4 | Tính toán điện mạng phân phối *(sơ đồ SVG + Sổ tay công thức C4)* | 42 |
| Chương 5 | Mạng phân phối điện | 51 |
| Chương 6 | Trạm biến áp *(41 lý thuyết + 7 bài tập)* | 48 |
| Chương 7 | Tính toán ngắn mạch | 30 |
| Chương 8 | Lựa chọn dây dẫn và cáp trung, hạ thế | 44 |
| Chương 9 | Thiết bị đóng cắt trung hạ áp *(kèm hình ảnh)* | 146 |
| Chương 10 | Thiết kế chiếu sáng *(kèm hình ảnh)* | 90 |
| Chương 11 | Bù công suất phản kháng và lọc hài *(kèm hình ảnh)* | 84 |

## Tính năng chính
- **Tổng quan & Tiến độ**: Theo dõi số câu đã học, câu đúng/sai theo từng chương và bộ **127 câu bài tập tính toán** (tổng hợp Chương 3, 4, 6, 7, 8, 9, 10 & 11).
- **Ôn thông minh**: Tự động ưu tiên câu từng làm sai và câu chưa học (20 câu/lượt).
- **Flashcard**: Lật thẻ xem đáp án & giải thích chi tiết, tự đánh dấu Đã nhớ / Chưa nhớ.
- **Thi thử**: Bấm giờ đếm ngược (1 phút/câu), chấm điểm thang 10, lưu lịch sử làm bài và cho phép làm lại câu sai/bỏ trống.
- **Ngân hàng câu hỏi, Ôn câu sai & Câu đã lưu**: Tìm kiếm nhanh theo từ khóa, lọc theo chương, đánh dấu câu quan trọng.
- **Ghi nhớ lý thuyết & Sổ tay tra bảng**: Tóm tắt trọng tâm 11 chương, kèm sổ tay tra nhanh hệ số $K_u, K_s$, QCVN 01:2021 và công thức sụt áp/tổn thất.
- **Lưu tiến độ cục bộ**: Toàn bộ tiến độ lưu tự động trên trình duyệt (`localStorage`), hỗ trợ xuất/nhập file sao lưu `.json`. Khi web cập nhật thêm chương mới, bạn chỉ cần tải lại trang mà không mất tiến độ cũ.

## Cập nhật dữ liệu
Khi có thêm chương mới (Chương 12, 13…), thêm file nguồn vào `CHAPTER_SPECS` trong `build_data.py` và chạy:

```bash
python build_data.py
```

## Giấy phép
Phát hành theo giấy phép [MIT](LICENSE).
