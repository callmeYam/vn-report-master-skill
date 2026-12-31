# MODULE TÙY CHỌN (OPT-IN): KHOANH SỐ CHÚ THÍCH TRÊN ẢNH (`annotated-evidence`)

> **TRẠNG THÁI: MẶC ĐỊNH TẮT (OPT-IN).**
> Chỉ kích hoạt module này khi người dùng yêu cầu rõ ràng việc khoanh khung đỏ đánh số chú thích trên ảnh minh chứng (ví dụ: báo cáo phân tích tĩnh/động mã độc, reverse engineering nhiều bước). Mọi báo cáo bình thường giữ nguyên quy trình chuẩn v1, KHÔNG tự động vẽ khung lên ảnh.

---

## 1. QUY CHUẨN KHUNG ĐÁNH SỐ (`#D40000`)

- **Viền khung:** Hình chữ nhật màu đỏ `#D40000` (`RGB(212, 0, 0)`), nét mặc định `3px`, ôm gọn vùng cần chứng minh (dòng lệnh, mã băm, API, địa chỉ hàm, khóa Registry).
- **Nhãn số (Badge):** Ô vuông nền đỏ `#D40000` đặt cạnh khung theo hướng `right`, `left`, `top` hoặc `bottom` (tự kẹp biên tránh cắt mất nhãn), chứa số trắng `#FFFFFF` in đậm `1, 2, 3...`.
- **Tự co giãn theo độ phân giải:** Kích thước badge tự tỷ lệ theo chiều lớn nhất của ảnh (ảnh `>= 2400px` dùng badge tối thiểu `32px`; ảnh `<= 1000px` dùng `20–26px`) để khi chèn vào Word vẫn rõ nét.
- **Bảo toàn ảnh gốc:** Luôn lưu ảnh đã khoanh sang thư mục đầu ra riêng (`annotated_imgs/`), tuyệt đối không ghi đè thư mục ảnh gốc (`raw_imgs/`).

---

## 2. ĐỊNH DẠNG FILE CẤU HÌNH JSON (`annotations.json`)

```json
{
  "img_01.png": [
    {"x0": 120, "y0": 80, "x1": 620, "y1": 130, "num": 1, "badge_side": "right"},
    {"x0": 120, "y0": 160, "x1": 840, "y1": 210, "num": 2, "badge_side": "right"}
  ],
  "img_02.png": [
    {"x0": 40, "y0": 50, "x1": 500, "y1": 100, "num": 1, "badge_side": "bottom"}
  ]
}
```

Hoặc dạng rút gọn mảng 6 phần tử: `[x0, y0, x1, y1, num, "right"]`.

---

## 3. LỆNH CHẠY VÀ KIỂM KHỚP 1-1

### Bước 1: Tạo ảnh đã khoanh chú thích
```bash
python scripts/annotate_images.py --config annotations.json --raw-dir ./raw_imgs --out-dir ./annotated_imgs
```

### Bước 2: Quy tắc chú thích trong báo cáo Word/Markdown
Ngay dưới mỗi hình ảnh đã khoanh số, ghi danh sách gạch đầu dòng khớp chính xác từng số:

```markdown
![Hình 1.1. Kết quả kiểm tra băm tệp](annotated_imgs/img_01.png)
- (1) Câu lệnh tính giá trị băm SHA-256 trên dòng lệnh;
- (2) Chuỗi giá trị băm thực tế trả về của tệp mẫu.
```

### Bước 3: Kiểm định tự động độ phân giải gốc & khớp số 1-1
```bash
python scripts/report_audit.py report.docx --check-images-dir ./annotated_imgs --annotations-json annotations.json
```

Script sẽ báo lỗi `DOCX_IMAGE_RES_MISMATCH` nếu ảnh nhúng bị nén mất độ phân giải gốc và báo `DOCX_ANNOTATION_MISMATCH` nếu số khung trên ảnh lệch với số gạch đầu dòng `- (N)` dưới hình.
