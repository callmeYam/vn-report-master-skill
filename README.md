# vn-report-master

Bộ skill viết báo cáo tiếng Việt **Zero-AI**, chuẩn hóa gạch đầu dòng theo Nghị định 30/2020/NĐ-CP và quy trình xuất/kiểm định file Word (`.docx`) tự động, được đúc kết từ thực chiến viết báo cáo đồ án, bài lab kỹ thuật và báo cáo kiểm thử phần mềm (QA/Pentest).

> **English summary:** An opinionated Vietnamese technical & academic report-writing Agent Skill suite (v2.0) that eliminates AI-writing tells, bans AI-disclosure blurbs, enforces official Vietnamese dash-bullet formatting (`- ` / `  + `), provides 3 default report profiles (`academic`, `lab`, `qa`), adds an **opt-in** screenshot callout annotation module, builds clean Times New Roman `#000000` `.docx`/`.pdf` files from Markdown, and audits both `.md` and `.docx` outputs automatically.

---

## Tính năng chính

1. **Triệt tiêu văn phong AI (`SKILL.md` & `references/banned-patterns.md`):**
   - Cấm mở bài sáo rỗng (*"Trong bối cảnh..."*, *"Trong thời đại..."*).
   - Loại bỏ từ vựng & từ nối đặc trưng của AI (*Ngoài ra*, *Hơn nữa*, *Tóm lại*, *Đóng vai trò như là*, *Không chỉ... mà còn...*).
   - Cấm tuyệt đối dấu gạch ngang dài (`—`, `–`) và kiểm soát chặt dấu ngoặc đơn `()` theo quy tắc **1 lần duy nhất** cho từ viết tắt.
   - Rút gọn Heading 2 & 3 dưới 8 từ để mục lục tự động không bị rớt dòng.
2. **Chuẩn hóa gạch đầu dòng tiếng Việt:**
   - Thay toàn bộ `•` và `*` thành `- ` (cấp 1) và `  + ` (cấp 2), kết thúc `;` và `.` đúng thể thức văn bản hành chính/học thuật.
3. **3 Hồ sơ báo cáo mặc định (`profiles/`) + 1 Module tùy chọn (opt-in):**
   - [academic-thesis.md](./profiles/academic-thesis.md): Đồ án, đề cương, khóa luận (Section break La Mã/Ả Rập, 1 đoạn mở bài/cảm ơn, chống tách bảng, checklist final PDF).
   - [lab-practical.md](./profiles/lab-practical.md): Báo cáo Lab kỹ thuật (bám sát rubric/template, chống lặp bảng–văn, ảnh gốc full-res, duyệt trước khi nén `.zip`).
   - [qa-pentest.md](./profiles/qa-pentest.md): Báo cáo kiểm thử UI/Pentest (tách bạch phạm vi UI và Pentest, ghi rõ thiết bị/tester, backup bản cũ).
   - [annotated-evidence.md](./profiles/annotated-evidence.md) *(Opt-in, mặc định TẮT)*: Chỉ gọi khi người dùng yêu cầu khoanh khung đỏ đánh số `(1), (2)...` trên ảnh minh chứng (bài malware / reverse engineering).
4. **Công cụ chuyển đổi, chú thích tùy chọn & kiểm định tự động (`scripts/`):**
   - `scripts/md2docx.py`: Xuất `.docx` (tùy chọn `--pdf` qua Word COM) từ Markdown, Times New Roman đủ 4 slot font XML, màu đen `#000000`, gạch đầu dòng `- ` / `+ `, ảnh full-res (`--image-width`), tự fallback tên file khi đang mở khóa, bảng bật `tblHeader` + `cantSplit`.
   - `scripts/report_audit.py`: Quét tự động file `.md` hoặc `.docx` để bắt lỗi từ cấm AI, mục khai báo AI, `•`, `()`, placeholder `(Điền...)`, lỗi nhãn `Hình 2. 1.` / `..`, sai font/màu, bảng thiếu `tblHeader`/`cantSplit`, kiểm tra ảnh full-res (`--check-images-dir`) và khớp số 1-1 khi bật annotation (`--annotations-json`).
   - `scripts/annotate_images.py` *(Opt-in)*: Khoanh khung đỏ `#D40000` đánh số tự co giãn theo độ phân giải ảnh từ file `annotations.json`.

---

## Cấu trúc thư mục

```text
vn-report-master-skill/
├── SKILL.md                          # File hướng dẫn chính cho AI Agent
├── references/
│   └── banned-patterns.md            # Bảng từ cấm & cấu trúc ngữ pháp lỗi
├── profiles/
│   ├── academic-thesis.md            # Hồ sơ 1: Đồ án / Đề cương học thuật
│   ├── lab-practical.md              # Hồ sơ 2: Bài Lab thực hành kỹ thuật
│   ├── qa-pentest.md                 # Hồ sơ 3: Báo cáo Kiểm thử / Pentest
│   └── annotated-evidence.md         # Module tùy chọn (opt-in): Khoanh số trên ảnh
├── examples/
│   └── report-transformation.md      # Ví dụ Trước & Sau khi chuẩn hóa
├── scripts/
│   ├── md2docx.py                    # CLI xuất Markdown -> DOCX (tùy chọn --pdf)
│   ├── report_audit.py               # CLI kiểm định file .md / .docx
│   └── annotate_images.py            # CLI tùy chọn khoanh khung đỏ trên ảnh
└── tests/                            # Bộ unit & integration tests (pytest)
```

---

## Cài đặt & Sử dụng

### 1. Cài đặt thư viện Python

```bash
pip install -r requirements.txt
```

### 2. Dùng làm Skill cho AI Agent (Antigravity / Claude / Cursor / Gemini)

Copy thư mục repo (hoặc symlink) vào thư mục skills của agent, ví dụ:

- Antigravity: `~/.gemini/config/skills/vn-report-master/`
- Claude Code / Cursor: `.claude/skills/vn-report-master/` hoặc `.cursor/skills/vn-report-master/`

### 3. Xuất báo cáo Word từ Markdown

```bash
python scripts/md2docx.py --input bao_cao.md --output bao_cao.docx --profile academic --footer "Báo cáo kỹ thuật"
```

### 4. Kiểm định chất lượng trước khi nộp

```bash
python scripts/report_audit.py bao_cao.md
python scripts/report_audit.py bao_cao.docx --check-images-dir ./raw_imgs
```

### 5. Module tùy chọn: Khoanh khung đỏ chú thích trên ảnh (chỉ dùng khi cần)

```bash
python scripts/annotate_images.py --config annotations.json --raw-dir ./raw_imgs --out-dir ./annotated_imgs
python scripts/report_audit.py bao_cao.docx --check-images-dir ./annotated_imgs --annotations-json annotations.json
```

### 6. Chạy bộ kiểm thử

```bash
python -m pytest -v
```
