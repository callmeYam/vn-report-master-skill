---
name: vn-report-master
description: >-
  Bộ tiêu chuẩn và công cụ viết báo cáo tiếng Việt không mùi AI (Zero-AI Writing),
  chuẩn hóa gạch đầu dòng theo Nghị định 30/2020/NĐ-CP, hỗ trợ 3 hồ sơ báo cáo
  (Đồ án/Đề cương học thuật, Lab thực hành kỹ thuật, Kiểm thử UI/Pentest),
  tích hợp công cụ chuyển Markdown sang Word (.docx) và kiểm định tự động đầu ra.
---

# VN-REPORT-MASTER: BỘ SKILL VIẾT BÁO CÁO CHUẨN CON NGƯỜI

Skill này chuẩn hóa toàn bộ quy trình từ lập dàn ý, soạn thảo văn phong học thuật/kỹ thuật tiếng Việt sạch bóng dấu vết AI, định dạng tài liệu Word (`.docx`) chuẩn mực đến bước kiểm định tự động trước khi xuất bản.

---

## 1. CHỌN HỒ SƠ BÁO CÁO (REPORT PROFILE) TRƯỚC KHI VIẾT

Trước khi viết bất kỳ dòng nào, xác định đúng loại báo cáo và đọc file hồ sơ tương ứng trong thư mục `profiles/`:

- **Đề cương, khóa luận, báo cáo đồ án học thuật:** Đọc [academic-thesis.md](./profiles/academic-thesis.md)
- **Báo cáo bài tập thực hành / Lab kỹ thuật:** Đọc [lab-practical.md](./profiles/lab-practical.md)
- **Báo cáo kiểm thử UI, kiểm thử chức năng, Pentest:** Đọc [qa-pentest.md](./profiles/qa-pentest.md)

---

## 2. NGUYÊN TẮC CỐT LÕI (ZERO-AI PRINCIPLES)

1. **Sự thật và số liệu thay cho tính từ cảm thán:** Không ca ngợi chung chung, không dùng tính từ đánh giá cảm tính; chỉ trình bày sự kiện, thông số kỹ thuật, kết quả đo đạc và bằng chứng thực tế.
2. **Nhịp điệu câu tự nhiên:** Xen kẽ câu ngắn khẳng định với câu dài phân tích nguyên nhân hoặc dẫn chứng, tránh chuỗi câu có độ dài đều đặn kiểu máy móc.
3. **Văn xuôi liền mạch:** Không chêm phụ chú rườm rà trong ngoặc đơn `()` làm gãy cấu trúc câu.
4. **Trực diện và dứt khoát:** Bỏ hoàn toàn lời rào đón, thanh minh, nịnh bợ hoặc lời thoại trợ lý AI.

---

## 3. BỘ ĐIỀU LUẬT BẮT BUỘC (STRICT CODEX)

### Điều 1: Từ vựng và từ nối bị cấm
Chi tiết đầy đủ xem tại [banned-patterns.md](./references/banned-patterns.md). Các nhóm cấm tuyệt đối:
- **Mở đầu bằng "Trong...":** Cấm mở đầu Lời mở đầu hoặc đoạn văn dẫn nhập bằng *"Trong bối cảnh..."*, *"Trong kỷ nguyên..."*, *"Trong thời đại..."*, *"Trong những năm gần đây..."*.
- **Từ vựng đặc trưng AI:** *Đi sâu vào (delve), tấm thảm / bức tranh đa sắc (tapestry), bối cảnh / cảnh quan nghĩa bóng (landscape), then chốt / tối quan trọng (crucial, pivotal), minh chứng sống (testament), thúc đẩy / nuôi dưỡng (foster), làm nổi bật / nhấn mạnh (underscore, highlight), phong phú / sống động (vibrant), tỉ mỉ (meticulously), kiên định (unwavering)*.
- **Từ nối công thức đầu câu:** *Ngoài ra (Additionally), Hơn nữa (Furthermore, Moreover), Đáng chú ý là (Notably), Quan trọng là (Importantly), Tóm lại (In conclusion, Overall, Ultimately), Kết quả là (Consequently)*.
- **Tô hồng (Puffery):** *Tọa lạc tại trái tim của, mang tính đột phá, tự hào sở hữu, tiêu chuẩn vàng, vượt trội, hoàn thành trọn vẹn 100%*.

### Điều 2: Cú pháp và ngữ pháp
- **Động từ nối giản dị:** Dùng **là** hoặc **có** thay cho *đóng vai trò như là*, *đứng vững như*, *đại diện cho*, *sở hữu*.
- **Cấm phủ định song hành:** Không dùng *"Không chỉ X mà còn Y"*, *"Không phải X mà là Y"*.
- **Cấm cụm ba máy móc:** Không ép nội dung thành chùm 3 tính từ hoặc 3 vế song song lặp đi lặp lại.
- **Cấm vế phân từ đuôi câu:** Không gắn đuôi *", qua đó góp phần khẳng định..."* hoặc *", tạo tiền đề cho..."* vào cuối câu.

### Điều 3: Dấu câu và danh sách (Nghị định 30/2020/NĐ-CP)
- **Cấm tuyệt đối gạch ngang dài:** Không dùng em dash (`—`) hoặc en dash (`–`). Thay bằng dấu phẩy `,`, dấu hai chấm `:`, hoặc tách câu bằng dấu chấm `.`.
- **Quy tắc thép về dấu ngoặc đơn `()`:**
  + Chỉ được xuất hiện **đúng 1 lần duy nhất** cho mỗi thuật ngữ viết tắt khi giới thiệu lần đầu (ví dụ: *Hệ thống ngăn chặn xâm nhập (IPS)*); từ lần thứ hai dùng thẳng `IPS`, cấm mở lại `()`;
  + Cấm dùng `()` để dịch từ tiếng Anh tương đương sau từ tiếng Việt;
  + Cấm dùng `()` để chêm lời bình phẩm, giải thích phụ hoặc liệt kê ví dụ kiểu *(ví dụ: A, B)* hay *(chẳng hạn như X, Y)*.
- **Quy chuẩn gạch đầu dòng:**
  + Cấm dùng chấm tròn `•`, dấu sao `*`, ô vuông `▪`, mũi tên `➤` hoặc emoji;
  + Cấp 1 bắt buộc dùng dấu gạch ngang kèm khoảng trắng `- `;
  + Cấp 2 thụt 2 khoảng trắng và dùng dấu cộng `  + `;
  + Với danh sách các vế ngắn: kết thúc mỗi ý bằng dấu chấm phẩy `;` và ý cuối bằng dấu chấm `.`;
  + Với danh sách gồm các câu hoàn chỉnh: viết hoa đầu dòng và kết thúc mỗi ý bằng dấu chấm `.`.

### Điều 4: Quy chuẩn đặc biệt cho Lời mở đầu, Lời cảm ơn và Tiêu đề
- **Lời mở đầu & Lời cảm ơn:** Nếu hồ sơ yêu cầu có phần này, mỗi phần phải gói gọn trong **đúng 1 đoạn văn duy nhất**, không xuống dòng tách đoạn.
- **Tiêu đề mục (Heading 2 & 3):** Phải ngắn gọn (thường dưới 8 từ) để khi tạo Mục lục tự động trong Word không bị rớt xuống 2 dòng.
- **Nhất quán trước khi nộp (Pre-submission Sanity):**
  + Dùng thống nhất 1 kiểu đánh số mục xuyên suốt toàn bài (ví dụ `1.1.`, `2.1.` đều có dấu chấm, không trộn `1.1` với `2.1.`);
  + Không bỏ sót placeholder chưa điền như `(Điền tên...)`, `[TODO]`, `TBD`;
  + Không để sót ký tự lẻ (`.`, `[`) hoặc chữ bị cắt cụt do copy-paste;
  + Đối chiếu chéo số liệu, tài khoản, IP và tên chiến dịch giữa phần chữ và ảnh chụp màn hình để khớp 100%.

---

## 4. QUY CHUẨN ĐỊNH DẠNG WORD (`.docx`)

Khi xuất tài liệu Word bằng `scripts/md2docx.py` hoặc chỉnh sửa file `.docx`:
- **Font chữ:** Thống nhất `Times New Roman` trên cả 4 thuộc tính XML (`w:ascii`, `w:hAnsi`, `w:eastAsia`, `w:cs`); riêng khối mã nguồn dùng `Consolas`.
- **Màu sắc:** Toàn bộ văn bản, tiêu đề, danh sách và chữ trong bảng phải dùng màu đen tuyệt đối `#000000`.
- **Bảng biểu:** Bắt buộc bật `w:tblHeader` cho hàng tiêu đề đầu tiên và `w:cantSplit` cho mọi hàng trong bảng để bảng không bị xé ngang qua trang mới.
- **Số trang & Phân đoạn:** Thực hiện đúng quy tắc Section Break theo từng hồ sơ trong `profiles/`.

---

## 5. QUY TRÌNH THỰC THI 4 BƯỚC KÈM KIỂM ĐỊNH TỰ ĐỘNG

1. **Bước 1 — Chọn hồ sơ & thu thập bằng chứng:** Xác định 1 trong 3 hồ sơ ở mục 1; liệt kê số liệu, mốc thời gian, câu lệnh, ảnh minh chứng và trích nguồn chính xác.
2. **Bước 2 — Soạn thảo Markdown sạch:** Viết nội dung vào file `.md` theo đúng quy chuẩn văn phong Zero-AI và gạch đầu dòng `- ` / `  + `.
3. **Bước 3 — Chuyển sang `.docx` (nếu cần nộp Word):**
   ```bash
   python scripts/md2docx.py --input report.md --output report.docx --profile academic
   ```
4. **Bước 4 — Chạy kiểm định tự động trước khi bàn giao:**
   ```bash
   python scripts/report_audit.py report.md
   python scripts/report_audit.py report.docx
   ```
   Chỉ bàn giao khi `report_audit.py` trả về mã thoát `0` (không còn lỗi văn phong AI, lỗi ngoặc đơn, lỗi bullet `•`, sai font hoặc bảng thiếu `cantSplit`).
