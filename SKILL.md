---
name: vn-report-master
description: >-
  Bộ tiêu chuẩn và công cụ viết báo cáo tiếng Việt không mùi AI (Zero-AI Writing v2),
  chuẩn hóa gạch đầu dòng theo Nghị định 30/2020/NĐ-CP, hỗ trợ 3 hồ sơ báo cáo mặc định
  (Đồ án/Đề cương học thuật, Lab thực hành kỹ thuật, Kiểm thử UI/Pentest), cộng module
  tùy chọn khoanh số chú thích ảnh (chỉ kích hoạt khi người dùng yêu cầu), công cụ xuất
  Markdown sang Word (.docx/.pdf) và kiểm định tự động đầu ra.
---

# VN-REPORT-MASTER: BỘ SKILL VIẾT BÁO CÁO CHUẨN CON NGƯỜI

Skill này chuẩn hóa toàn bộ quy trình từ lập dàn ý, soạn thảo văn phong học thuật/kỹ thuật tiếng Việt sạch bóng dấu vết AI, định dạng tài liệu Word (`.docx`) chuẩn mực đến bước kiểm định tự động trước khi xuất bản.

---

## 1. CHỌN HỒ SƠ BÁO CÁO (REPORT PROFILE) TRƯỚC KHI VIẾT

Trước khi viết bất kỳ dòng nào, xác định đúng loại báo cáo và đọc file hồ sơ tương ứng trong thư mục `profiles/`:

- **Đề cương, khóa luận, báo cáo đồ án học thuật (mặc định v1):** Đọc [academic-thesis.md](./profiles/academic-thesis.md)
- **Báo cáo bài tập thực hành / Lab kỹ thuật (mặc định v1):** Đọc [lab-practical.md](./profiles/lab-practical.md)
- **Báo cáo kiểm thử UI, kiểm thử chức năng, Pentest (mặc định v1):** Đọc [qa-pentest.md](./profiles/qa-pentest.md)

### Module tùy chọn (OPT-IN — mặc định TẮT)
- **Khoanh khung đỏ đánh số chú thích trên ảnh (`(1), (2)...`):** Đọc [annotated-evidence.md](./profiles/annotated-evidence.md). **Chỉ kích hoạt** khi người dùng yêu cầu rõ ràng việc khoanh số/chú thích trực tiếp trên ảnh chụp màn hình (ví dụ: walkthrough phân tích mã độc hoặc reverse engineering). Mọi báo cáo bình thường giữ nguyên quy trình chuẩn v1, KHÔNG tự động vẽ khung đỏ lên ảnh.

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
- **Từ vựng đặc trưng AI:** *Đi sâu vào (delve), tấm thảm / bức tranh đa sắc (tapestry), bối cảnh / cảnh quan nghĩa bóng (landscape), then chốt / tối quan trọng (crucial, pivotal), minh chứng sống (testament), minh chứng rõ nét, có thể thấy rằng, một cách toàn diện, vai trò quan trọng, qua đó cho thấy, nhằm mục đích, thúc đẩy / nuôi dưỡng (foster), làm nổi bật / nhấn mạnh (underscore, highlight), phong phú / sống động (vibrant), tỉ mỉ (meticulously), kiên định (unwavering)*.
- **Từ nối công thức đầu câu:** *Ngoài ra (Additionally), Bên cạnh đó, Hơn nữa (Furthermore, Moreover), Đáng chú ý là (Notably), Quan trọng là (Importantly), Tóm lại (In conclusion, Overall, Ultimately), Kết luận lại, Kết quả là (Consequently)*.
- **Tô hồng (Puffery):** *Tọa lạc tại trái tim của, mang tính đột phá, tự hào sở hữu, tiêu chuẩn vàng, vượt trội, hoàn thành trọn vẹn 100%*.
- **Cấm khai báo AI trong báo cáo nộp (Zero AI Disclosure):** Tuyệt đối không chèn mục *"Khai báo công cụ trí tuệ nhân tạo"* hay bất kỳ câu nào nhắc đến việc AI hỗ trợ viết báo cáo.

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
  + Không để dư khoảng trắng trong nhãn hình/bảng (dùng `Hình 2.1.`, `Bảng 2.1.`, không dùng `Hình 2. 1.`) và không để dấu chấm đôi `..` cuối câu;
  + Không lặp lại nguyên văn nội dung bảng trong đoạn văn; mỗi dòng bảng giải thích gọn 1 dòng kèm tên công cụ;
  + Không bỏ sót placeholder chưa điền như `(Điền tên...)`, `[TODO]`, `TBD`;
  + Không để sót ký tự lẻ (`.`, `[`) hoặc chữ bị cắt cụt do copy-paste;
  + Đối chiếu chéo số liệu, tài khoản, IP và tên chiến dịch giữa phần chữ và ảnh chụp màn hình để khớp 100%.

---

## 4. QUY CHUẨN ĐỊNH DẠNG WORD (`.docx`)

Khi xuất tài liệu Word bằng `scripts/md2docx.py` hoặc chỉnh sửa file `.docx`:
- **Font chữ:** Thống nhất `Times New Roman` trên cả 4 thuộc tính XML (`w:ascii`, `w:hAnsi`, `w:eastAsia`, `w:cs`); riêng khối mã nguồn dùng `Consolas`.
- **Màu sắc:** Toàn bộ văn bản, tiêu đề, danh sách và chữ trong bảng phải dùng màu đen tuyệt đối `#000000`.
- **Bảng biểu:** Bắt buộc bật `w:tblHeader` cho hàng tiêu đề đầu tiên và `w:cantSplit` cho mọi hàng trong bảng để bảng không bị xé ngang qua trang mới.
- **Ảnh minh chứng độ phân giải gốc (Full-res Anti-blur):** Luôn sao chép ảnh PNG gốc từ thư mục nguồn (`shutil.copy2`) thay vì dùng ảnh bị nén qua khung chat; chèn ảnh rộng khoảng `15.5 cm` (`~6.1–6.5 inch`) và kiểm tra kích thước PNG nhúng trong `word/media/`.
- **An toàn khi lưu file và xuất PDF:** Khi file `.docx`/`.pdf` đích đang bị khóa mở, script tự chuyển sang tên file dự phòng (`_v2`) thay vì ghi lỗi đè hỏng file.
- **Số trang & Phân đoạn:** Thực hiện đúng quy tắc Section Break theo từng hồ sơ trong `profiles/`.

---

## 5. QUY TRÌNH THỰC THI 4 BƯỚC KÈM KIỂM ĐỊNH TỰ ĐỘNG

1. **Bước 1 — Chọn hồ sơ & thu thập bằng chứng:** Xác định 1 trong 3 hồ sơ mặc định ở mục 1 (chỉ nạp thêm `profiles/annotated-evidence.md` khi người dùng yêu cầu khoanh số trên ảnh); liệt kê số liệu, mốc thời gian, câu lệnh, ảnh gốc và trích nguồn chính xác.
2. **Bước 2 — Soạn thảo Markdown sạch:** Viết nội dung vào file `.md` theo đúng quy chuẩn văn phong Zero-AI và gạch đầu dòng `- ` / `  + `.
3. **Bước 3 — Chuyển sang `.docx` (và tùy chọn `.pdf` trên Windows có Microsoft Word):**
   ```bash
   python scripts/md2docx.py --input report.md --output report.docx --profile academic --image-width 15.5
   # Tùy chọn xuất PDF qua Word COM:
   python scripts/md2docx.py --input report.md --output report.docx --profile lab --pdf
   ```
4. **Bước 4 — Chạy kiểm định tự động & chờ người dùng duyệt trước khi đóng gói `.zip`:**
   ```bash
   python scripts/report_audit.py report.md
   python scripts/report_audit.py report.docx --check-images-dir ./raw_imgs
   # Chỉ thêm cờ dưới khi bật module khoanh số tùy chọn:
   python scripts/report_audit.py report.docx --check-images-dir ./annotated_imgs --annotations-json annotations.json
   ```
   Chỉ bàn giao khi `report_audit.py` trả về mã thoát `0`, và **chỉ nén file `.zip` nộp bài sau khi người dùng đã xem duyệt bản Word/PDF**.
