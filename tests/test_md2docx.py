"""Tests for scripts/md2docx.py."""

import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.md2docx import convert_markdown_to_docx
from scripts.report_audit import audit_docx


SAMPLE_MARKDOWN = """# BÁO CÁO PHÂN TÍCH HỆ THỐNG

## 1. Tổng quan kiến trúc

Hệ thống ngăn chặn xâm nhập (IPS) phân tích gói tin trực tiếp tại tầng mạng.
Sau khi kích hoạt, IPS giảm 94% lưu lượng bất thường trong môi trường thử nghiệm.

- Tầng thu thập: đọc gói tin qua hàng đợi NFQUEUE;
  + Hàng đợi 0 xử lý lưu lượng TCP;
  + Hàng đợi 1 xử lý lưu lượng UDP;
- Tầng giám sát: cập nhật nhật ký mỗi 2 giây.

## 2. Kết quả đo đạc

| Thành phần | Độ trễ trung bình | Tỷ lệ chặn |
| :--- | :--- | :--- |
| Bộ lọc gói tin | 0,4 ms | 98,5% |
| Máy chủ ghi nhận | 1,2 ms | 100% |

```bash
sudo iptables -A INPUT -j NFQUEUE --queue-num 0
```
"""


def _has_tr_pr(row, tag_suffix: str) -> bool:
    trPr = row._tr.trPr
    return trPr is not None and any(c.tag.endswith(tag_suffix) for c in trPr)


def test_convert_markdown_to_docx_typography_and_tables(tmp_path: Path):
    out_docx = tmp_path / "report.docx"
    convert_markdown_to_docx(
        markdown_texts=[SAMPLE_MARKDOWN],
        output_path=out_docx,
        profile="academic",
        footer_text="Báo cáo kỹ thuật mẫu",
    )

    assert out_docx.exists()
    doc = Document(str(out_docx))

    # Normal style and heading styles use Times New Roman across XML font slots
    normal_fonts = doc.styles["Normal"].element.rPr.rFonts
    assert normal_fonts.get(qn("w:ascii")) == "Times New Roman"
    assert normal_fonts.get(qn("w:eastAsia")) == "Times New Roman"
    assert normal_fonts.get(qn("w:hAnsi")) == "Times New Roman"
    assert normal_fonts.get(qn("w:cs")) == "Times New Roman"

    # Dash bullets must be literal '- ' and '+ ', never Word's List Bullet style
    para_texts = [p.text for p in doc.paragraphs if p.text.strip()]
    assert any(t.startswith("- Tầng thu thập:") for t in para_texts)
    assert any(t.startswith("+ Hàng đợi 0") for t in para_texts)
    assert all(p.style.name != "List Bullet" for p in doc.paragraphs)

    # All non-code runs are black #000000
    for p in doc.paragraphs:
        for r in p.runs:
            if r.text.strip() and r.font.color and r.font.color.rgb is not None:
                assert str(r.font.color.rgb).upper() == "000000"

    # Table has tblHeader on row 0 and cantSplit on every row
    assert len(doc.tables) == 1
    tbl = doc.tables[0]
    assert _has_tr_pr(tbl.rows[0], "tblHeader")
    assert all(_has_tr_pr(row, "cantSplit") for row in tbl.rows)


def test_generated_docx_passes_report_audit_cleanly(tmp_path: Path):
    out_docx = tmp_path / "clean_report.docx"
    convert_markdown_to_docx(
        markdown_texts=[SAMPLE_MARKDOWN],
        output_path=out_docx,
        profile="lab",
    )
    assert audit_docx(out_docx) == []


def test_supports_optional_template_and_cli(tmp_path: Path):
    tpl = Document()
    tpl.add_paragraph("Template marker")
    tpl_path = tmp_path / "template.docx"
    tpl.save(str(tpl_path))

    md_path = tmp_path / "input.md"
    md_path.write_text(SAMPLE_MARKDOWN, encoding="utf-8")
    out_path = tmp_path / "cli_out.docx"

    res = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "md2docx.py"),
            "--input",
            str(md_path),
            "--output",
            str(out_path),
            "--profile",
            "qa",
            "--template",
            str(tpl_path),
            "--font-size",
            "12",
        ],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, res.stderr
    assert out_path.exists()
    assert audit_docx(out_path) == []


def test_custom_image_width_and_full_res_png_embedding(tmp_path: Path):
    from PIL import Image

    img_dir = tmp_path / "raw_imgs"
    img_dir.mkdir()
    img_path = img_dir / "sample.png"
    Image.new("RGB", (1800, 1000), (240, 240, 240)).save(str(img_path), format="PNG")

    md = (
        "# BÁO CÁO LAB\n\n"
        "Kết quả kiểm tra được minh họa dưới đây.\n\n"
        f"![Hình 1.1. Ảnh mẫu]({img_path.as_posix()})\n"
    )
    out_path = tmp_path / "with_img.docx"
    convert_markdown_to_docx(
        markdown_texts=[md],
        output_path=out_path,
        profile="lab",
        image_width_cm=15.5,
        base_dir=tmp_path,
    )
    assert out_path.exists()
    assert audit_docx(out_path, expected_images_dir=img_dir) == []


def test_save_with_fallback_when_locked(tmp_path: Path, monkeypatch):
    from scripts.md2docx import save_docx_with_fallback

    doc = Document()
    doc.add_paragraph("Nội dung thử.")
    target = tmp_path / "locked.docx"

    doc_cls = type(doc)
    original_save = doc_cls.save
    calls: list[str] = []

    def flaky_save(self, path_or_stream):
        calls.append(str(path_or_stream))
        if Path(path_or_stream) == target:
            raise PermissionError("File is open in Word")
        return original_save(self, path_or_stream)

    monkeypatch.setattr(doc_cls, "save", flaky_save)
    saved_path = save_docx_with_fallback(doc, target)
    assert saved_path != target
    assert saved_path.exists()
    assert saved_path.name == "locked_v2.docx"

