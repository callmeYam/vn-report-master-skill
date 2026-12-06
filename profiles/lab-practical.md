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

## 3. ĐỊNH DẠNG VÀ ĐÓNG GÓI NỘP BÀI

- **Font & màu sắc:** `Times New Roman` cỡ `12pt` (hoặc theo template giảng viên), mã nguồn `Consolas` `8.5–9pt`, toàn bộ màu `#000000`.
- **Bảng tổng hợp:** Dùng bảng cho các bộ kết quả nhiều mẫu (từ 4 hàng trở lên), bật `tblHeader` và `cantSplit`.
- **Đóng gói thư mục nộp:** Kiểm tra đủ các thành phần bắt buộc trước khi nén `.zip`: file báo cáo `.docx` / `.pdf`, file rule/script sạch và thư mục ảnh minh chứng (tuyệt đối không nén nhầm file mẫu độc hại sống nếu đề bài không yêu cầu, hoặc khóa mật khẩu theo đúng quy định môn học).
