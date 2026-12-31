# HỒ SƠ 2: BÁO CÁO BÀI LAB THỰC HÀNH KỸ THUẬT (`lab`)

Áp dụng cho: Báo cáo thực hành môn học, phân tích tĩnh/động, bài tập về nhà kỹ thuật và lab an toàn thông tin.

---

## 1. NGUYÊN TẮC BÁM SÁT ĐỀ BÀI VÀ TEMPLATE

- Nếu giảng viên cung cấp file `.docx` mẫu hoặc đề bài PDF, **bắt buộc dùng file đó làm bộ khung hoặc bám đúng thứ tự câu hỏi/mục tiêu** (ví dụ: Câu 1, Câu 2, Mẫu F1..F15).
- Không tự ý sáng tạo thêm các chương lý thuyết lan man không nằm trong yêu cầu chấm điểm.

---

## 2. NGUYÊN TẮC BẰNG CHỨNG THỰC TẾ (EVIDENCE-FIRST)

Mọi kết luận kỹ thuật trong báo cáo lab phải đi kèm ít nhất một trong các bằng chứng sau:
- **Giá trị băm và định danh mẫu:** Tên file, kích thước, MD5/SHA256, định dạng tệp;
- **Câu lệnh và kết quả thực thi thực tế:** Ghi nguyên văn lệnh đã chạy trên máy ảo hoặc môi trường cô lập cùng phần đầu ra quan trọng trong khối code;
- **Ảnh chụp màn hình minh chứng:** Gắn chú thích rõ ràng ngay bên dưới ảnh, chỉ rõ chi tiết đang chứng minh (địa chỉ hàm, chuỗi nghi vấn, rule khớp mẫu);
- **Quy tắc phát hiện / Mã kiểm thử đính kèm:** Chèn nội dung rule (ví dụ YARA, Sigma, script kiểm chứng) gọn gàng và kiểm thử khớp đúng thực tế.

---

## 3. CHỐNG LẶP BẢNG, ẢNH GỐC VÀ ĐÓNG GÓI NỘP BÀI

- **Font & màu sắc:** `Times New Roman` cỡ `12pt` (hoặc theo template giảng viên), mã nguồn `Consolas` `8.5–9pt`, toàn bộ màu `#000000`.
- **Chống lặp giữa bảng và đoạn văn:** Khi trình bày bảng Flag hoặc IOC (phân nhóm Tệp tin, Mạng, Hệ thống), mỗi dòng gồm giá trị đo được, giải thích ngắn đúng 1 dòng và tên công cụ. Không viết lại bằng đoạn văn những gì đã ghi rõ trong bảng.
- **Ảnh chụp gốc chống mờ:** Luôn sao chép ảnh PNG gốc nguyên bản từ thư mục chụp màn hình (`shutil.copy2`) thay vì ảnh tải qua khung chat bị nén; chèn độ rộng `~15.5 cm` (`6.1–6.5 inch`). Có thể chạy `report_audit.py --check-images-dir` để xác nhận ảnh nhúng giữ nguyên kích thước gốc.
- **Bảng tổng hợp:** Dùng bảng cho các bộ kết quả nhiều mẫu (từ 4 hàng trở lên), bật `tblHeader` và `cantSplit`.
- **Xuất PDF & cổng duyệt trước khi nén `.zip`:** Có thể xuất PDF bằng Word COM (`md2docx.py --pdf`, tự fallback tên file nếu PDF cũ đang mở). Chỉ nén tệp `.zip` nộp bài sau khi người dùng đã xem duyệt bản Word/PDF; tuyệt đối không nén nhầm mẫu độc hại sống nếu đề bài không yêu cầu (hoặc đặt mật khẩu theo đúng quy định môn học).
- **Khoanh số chú thích trên ảnh (Tùy chọn):** Mặc định không vẽ khung đỏ lên ảnh. Chỉ nạp [annotated-evidence.md](./annotated-evidence.md) khi người dùng yêu cầu rõ việc khoanh số chú thích trên ảnh.
