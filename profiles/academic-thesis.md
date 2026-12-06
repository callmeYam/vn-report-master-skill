# HỒ SƠ 1: ĐỀ CƯƠNG VÀ BÁO CÁO ĐỒ ÁN HỌC THUẬT (`academic`)

Áp dụng cho: Đề cương đồ án, báo cáo đồ án chuyên ngành, khóa luận tốt nghiệp và báo cáo nghiên cứu khoa học.

---

## 1. CẤU TRÚC PHÂN ĐOẠN VÀ ĐÁNH SỐ TRANG (SECTION BREAKS)

1. **Section 1 (Trang bìa chính và bìa phụ):** Không hiển thị số trang.
2. **Section 2 (Phần đầu):** Lời mở đầu, Lời cảm ơn, Mục lục, Danh mục hình ảnh, Danh mục bảng biểu. Đánh số trang bằng chữ số La Mã thường (`i, ii, iii, iv...`).
3. **Section 3 (Thân bài):** Bắt đầu từ **CHƯƠNG 1** cho đến hết phần Tài liệu tham khảo và Phụ lục. Đánh số trang bằng chữ số Ả Rập (`1, 2, 3...`), bắt buộc thiết lập bắt đầu lại từ trang số `1`.

---

## 2. QUY TẮC NỘI DUNG ĐẶC THÙ

- **Lời mở đầu:** Viết gói gọn trong **đúng 1 đoạn văn duy nhất**. Cấm mở đầu bằng *"Trong bối cảnh..."* hoặc bất kỳ cụm từ nào bắt đầu bằng *"Trong..."*. Đi thẳng vào bài toán kỹ thuật, hạn chế của giải pháp hiện có và phạm vi thực hiện của đề tài.
- **Lời cảm ơn:** Viết gói gọn trong **đúng 1 đoạn văn duy nhất**. Ghi rõ học hàm, học vị và họ tên giảng viên hướng dẫn, nêu cụ thể vấn đề chuyên môn đã được hỗ trợ. Không dùng câu từ sáo rỗng, nịnh bợ hoặc xin lỗi dài dòng.
- **Tài liệu tham khảo:** Trình bày đồng nhất theo một chuẩn duy nhất (IEEE hoặc APA), đánh số thứ tự liên tục, không trộn lẫn định dạng giữa các mục.

---

## 3. ĐỊNH DẠNG WORD BẮT BUỘC

- **Font và lề:** `Times New Roman`, cỡ chữ thân bài `13pt`, giãn dòng `1.25–1.5`, căn đều hai bên (`Justified`), thụt đầu dòng đoạn văn `1.27 cm`.
- **Màu sắc:** Đen tuyệt đối `#000000` cho toàn bộ nội dung, tiêu đề và bảng biểu.
- **Tiêu đề (Headings):**
  + `Heading 1`: Căn giữa, in đậm, viết HOA toàn bộ;
  + `Heading 2` và `Heading 3`: Dưới 8 từ, không viết câu miêu tả dài để mục lục tự động hiển thị trên 1 dòng.
- **Chú thích hình và bảng:**
  + Hình ảnh: Đặt dưới hình, căn giữa, in nghiêng (`Hình [Chương].[Thứ tự]. [Tên ngắn gọn]`);
  + Bảng biểu: Đặt trên bảng, căn giữa, in nghiêng (`Bảng [Chương].[Thứ tự]. [Tên ngắn gọn]`).
- **Chống vỡ bảng (Table Integrity):**
  + Hàng tiêu đề đầu tiên của bảng phải bật `tblHeader` (lặp lại tiêu đề nếu bảng sang trang);
  + Mọi hàng của bảng phải bật `cantSplit` để không bị cắt ngang giữa hai trang.
- **Cập nhật mục lục trong Word trước khi xuất PDF:** Nhấn `Ctrl + A`, nhấn `F9`, chọn `Update entire table`.
