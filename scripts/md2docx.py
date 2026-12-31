"""Convert clean Zero-AI Markdown reports into formatted Vietnamese DOCX documents.

Usage:
    python scripts/md2docx.py --input report.md --output report.docx --profile academic
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Sequence

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BLACK = RGBColor(0x00, 0x00, 0x00)
INLINE_RE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`)")
IMAGE_RE = re.compile(r"!\[(.*?)\]\((.+?)\)")
NUMBERED_RE = re.compile(r"^(\d+)[.)]\s+(.*)$")
LEVEL1_DASH_RE = re.compile(r"^-\s+(.*)$")
LEVEL2_PLUS_RE = re.compile(r"^\s{2,}\+\s+(.*)$|^\+\s+(.*)$")

PROFILE_DEFAULTS = {
    "academic": {"font_size": 13.0, "line_spacing": 1.35, "first_line_cm": 1.27, "left_cm": 3.0},
    "lab": {"font_size": 12.0, "line_spacing": 1.20, "first_line_cm": 0.0, "left_cm": 2.0},
    "qa": {"font_size": 11.5, "line_spacing": 1.15, "first_line_cm": 0.0, "left_cm": 2.0},
}


def _set_xml_fonts(rPr, font_name: str) -> None:
    rFonts = rPr.get_or_add_rFonts()
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), font_name)


def _style_run(
    run,
    font_name: str = "Times New Roman",
    size_pt: float = 13.0,
    bold: bool = False,
    italic: bool = False,
) -> None:
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = BLACK
    rPr = run._r.get_or_add_rPr()
    _set_xml_fonts(rPr, font_name)


def _setup_document(
    document: Document,
    profile: str,
    font_size: float | None = None,
) -> float:
    cfg = PROFILE_DEFAULTS[profile]
    body_size = font_size if font_size is not None else cfg["font_size"]

    if document.sections:
        section = document.sections[0]
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.left_margin = Cm(cfg["left_cm"])
        section.right_margin = Cm(2.0)
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)

    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(body_size)
    normal.font.color.rgb = BLACK
    _set_xml_fonts(normal.element.get_or_add_rPr(), "Times New Roman")
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = cfg["line_spacing"]

    heading_sizes = {
        "Heading 1": body_size + 2.0,
        "Heading 2": body_size + 1.0,
        "Heading 3": body_size,
    }
    for name, size in heading_sizes.items():
        if name in document.styles:
            st = document.styles[name]
            st.font.name = "Times New Roman"
            st.font.size = Pt(size)
            st.font.bold = True
            st.font.color.rgb = BLACK
            _set_xml_fonts(st.element.get_or_add_rPr(), "Times New Roman")
            st.paragraph_format.space_before = Pt(12)
            st.paragraph_format.space_after = Pt(6)
            st.paragraph_format.keep_with_next = True

    return body_size


def _add_footer(document: Document, footer_text: str) -> None:
    footer = document.sections[0].footer
    para = footer.paragraphs[0]
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run(f"{footer_text}  |  Trang ")
    _style_run(run, size_pt=9.0)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    para._p.append(fld)


def _add_inline_runs(paragraph, text: str, size_pt: float, bold: bool = False) -> None:
    for piece in INLINE_RE.split(text):
        if not piece:
            continue
        if piece.startswith("**") and piece.endswith("**") and len(piece) > 4:
            _add_inline_runs(paragraph, piece[2:-2], size_pt=size_pt, bold=True)
        elif piece.startswith("`") and piece.endswith("`") and len(piece) > 2:
            run = paragraph.add_run(piece[1:-1])
            _style_run(run, font_name="Consolas", size_pt=max(size_pt - 2.0, 8.5), bold=bold)
        else:
            run = paragraph.add_run(piece)
            _style_run(run, font_name="Times New Roman", size_pt=size_pt, bold=bold)


def _split_table_row(line: str) -> list[str]:
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    cells: list[str] = []
    current: list[str] = []
    in_code = False
    for char in body:
        if char == "`":
            in_code = not in_code
            current.append(char)
        elif char == "|" and not in_code:
            cells.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    cells.append("".join(current).strip())
    return cells


def _is_table_separator(line: str) -> bool:
    stripped = line.strip()
    return bool(re.fullmatch(r"\|?[\s:|-]+\|?", stripped)) and "-" in stripped


def _set_table_black_borders(table) -> None:
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        borders.append(el)
    tblPr.append(borders)


def _add_table(document: Document, rows: list[list[str]], body_size: float) -> None:
    cols = max(len(r) for r in rows)
    table = document.add_table(rows=0, cols=cols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _set_table_black_borders(table)

    cell_size = max(body_size - 2.0, 9.0)
    available_cm = 16.0
    col_width = available_cm / cols

    for r_idx, row_data in enumerate(rows):
        row = table.add_row()
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if r_idx == 0:
            trPr.append(OxmlElement("w:tblHeader"))

        for c_idx in range(cols):
            text = row_data[c_idx] if c_idx < len(row_data) else ""
            cell = row.cells[c_idx]
            cell.width = Cm(col_width)
            cell.text = ""
            para = cell.paragraphs[0]
            para.paragraph_format.space_before = Pt(2)
            para.paragraph_format.space_after = Pt(2)
            _add_inline_runs(para, text, size_pt=cell_size, bold=(r_idx == 0))
            if r_idx == 0:
                shade = OxmlElement("w:shd")
                shade.set(qn("w:fill"), "F2F2F2")
                cell._tc.get_or_add_tcPr().append(shade)

    document.add_paragraph()


def _render_markdown(
    document: Document,
    markdown: str,
    profile: str,
    body_size: float,
    base_dir: Path | None = None,
    image_width_cm: float = 15.5,
) -> None:
    lines = markdown.splitlines()
    first_line_cm = PROFILE_DEFAULTS[profile]["first_line_cm"]
    i = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped or stripped in ("---", "***", "___"):
            i += 1
            continue

        if stripped.startswith("```"):
            i += 1
            block: list[str] = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            para = document.add_paragraph()
            para.paragraph_format.left_indent = Cm(0.4)
            para.paragraph_format.space_before = Pt(4)
            para.paragraph_format.space_after = Pt(6)
            shade = OxmlElement("w:shd")
            shade.set(qn("w:fill"), "F5F5F5")
            para._p.get_or_add_pPr().append(shade)
            run = para.add_run("\n".join(block))
            _style_run(run, font_name="Consolas", size_pt=8.5)
            continue

        image_match = IMAGE_RE.fullmatch(stripped)
        if image_match:
            caption, src = image_match.group(1), image_match.group(2)
            img_path = Path(src)
            if not img_path.is_absolute() and base_dir is not None:
                img_path = base_dir / img_path
            if img_path.exists():
                pic_para = document.add_paragraph()
                pic_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pic_para.add_run().add_picture(str(img_path), width=Cm(image_width_cm))
                if caption:
                    cap_para = document.add_paragraph()
                    cap_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    cap_run = cap_para.add_run(caption)
                    _style_run(cap_run, size_pt=max(body_size - 1.5, 9.5), italic=True)
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and _is_table_separator(lines[i + 1]):
            rows = [_split_table_row(stripped)]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(_split_table_row(lines[i]))
                i += 1
            _add_table(document, rows, body_size)
            continue

        if stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            heading_text = stripped[level:].strip()
            heading = document.add_heading("", level=min(level, 3))
            if level == 1 and profile == "academic":
                heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
            h_size = body_size + max(3 - level, 0)
            run = heading.add_run(heading_text)
            _style_run(run, size_pt=h_size, bold=True)
            i += 1
            continue

        plus_match = LEVEL2_PLUS_RE.match(line)
        if plus_match:
            content = (plus_match.group(1) or plus_match.group(2) or "").strip()
            para = document.add_paragraph()
            para.paragraph_format.left_indent = Cm(1.2)
            para.paragraph_format.space_after = Pt(3)
            prefix = para.add_run("+ ")
            _style_run(prefix, size_pt=body_size)
            _add_inline_runs(para, content, size_pt=body_size)
            i += 1
            continue

        dash_match = LEVEL1_DASH_RE.match(stripped)
        if dash_match:
            content = dash_match.group(1).strip()
            para = document.add_paragraph()
            para.paragraph_format.left_indent = Cm(0.6)
            para.paragraph_format.space_after = Pt(3)
            prefix = para.add_run("- ")
            _style_run(prefix, size_pt=body_size)
            _add_inline_runs(para, content, size_pt=body_size)
            i += 1
            continue

        num_match = NUMBERED_RE.match(stripped)
        if num_match:
            para = document.add_paragraph()
            para.paragraph_format.left_indent = Cm(0.6)
            para.paragraph_format.space_after = Pt(3)
            prefix = para.add_run(f"{num_match.group(1)}. ")
            _style_run(prefix, size_pt=body_size)
            _add_inline_runs(para, num_match.group(2).strip(), size_pt=body_size)
            i += 1
            continue

        para = document.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if first_line_cm > 0:
            para.paragraph_format.first_line_indent = Cm(first_line_cm)
        _add_inline_runs(para, stripped, size_pt=body_size)
        i += 1


def save_docx_with_fallback(document: Document, output_path: Path) -> Path:
    """Save DOCX, falling back to *_v2.docx, *_v3.docx if target is locked."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    candidate = output_path
    counter = 2
    while True:
        try:
            document.save(str(candidate))
            return candidate
        except PermissionError:
            candidate = output_path.with_name(f"{output_path.stem}_v{counter}{output_path.suffix}")
            counter += 1


def export_docx_to_pdf(docx_path: Path, pdf_path: Path | None = None) -> Path:
    """Export DOCX to PDF via Microsoft Word COM on Windows with locked-file fallback."""
    target = pdf_path if pdf_path is not None else docx_path.with_suffix(".pdf")
    try:
        import win32com.client  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError(
            "Không tìm thấy pywin32 (win32com.client) để xuất PDF qua Microsoft Word."
        ) from exc

    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    doc = None
    try:
        doc = word.Documents.Open(str(docx_path.resolve()), ReadOnly=True)
        candidate = target.resolve()
        counter = 2
        while True:
            try:
                doc.ExportAsFixedFormat(str(candidate), 17)  # 17 = wdExportFormatPDF
                return candidate
            except Exception:
                if counter > 10:
                    raise
                candidate = target.with_name(f"{target.stem}_v{counter}{target.suffix}").resolve()
                counter += 1
    finally:
        if doc is not None:
            doc.Close(False)
        word.Quit()


def convert_markdown_to_docx(
    markdown_texts: Sequence[str],
    output_path: Path,
    profile: str = "academic",
    template_path: Path | None = None,
    footer_text: str | None = None,
    font_size: float | None = None,
    base_dir: Path | None = None,
    image_width_cm: float = 15.5,
) -> Path:
    """Build a formatted .docx document from one or more Markdown strings."""
    if profile not in PROFILE_DEFAULTS:
        raise ValueError(f"Unsupported profile '{profile}'. Choose from {list(PROFILE_DEFAULTS)}.")

    document = Document(str(template_path)) if template_path else Document()
    body_size = _setup_document(document, profile=profile, font_size=font_size)

    if footer_text:
        _add_footer(document, footer_text)

    for idx, text in enumerate(markdown_texts):
        if idx > 0:
            document.add_page_break()
        _render_markdown(
            document,
            text,
            profile=profile,
            body_size=body_size,
            base_dir=base_dir,
            image_width_cm=image_width_cm,
        )

    return save_docx_with_fallback(document, output_path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Chuyển đổi báo cáo Markdown sang file Word (.docx) chuẩn Zero-AI & Times New Roman."
    )
    parser.add_argument("--input", "-i", nargs="+", required=True, type=Path, help="Các file .md đầu vào.")
    parser.add_argument("--output", "-o", required=True, type=Path, help="Đường dẫn file .docx đầu ra.")
    parser.add_argument(
        "--profile",
        choices=("academic", "lab", "qa"),
        default="academic",
        help="Hồ sơ định dạng báo cáo (mặc định: academic).",
    )
    parser.add_argument("--template", type=Path, default=None, help="File .docx mẫu tùy chọn.")
    parser.add_argument("--footer", default=None, help="Nội dung chân trang tùy chọn.")
    parser.add_argument("--font-size", type=float, default=None, help="Cỡ chữ thân bài (pt).")
    parser.add_argument(
        "--image-width",
        type=float,
        default=15.5,
        help="Độ rộng ảnh nhúng tính bằng cm (mặc định: 15.5 cm).",
    )
    parser.add_argument(
        "--pdf",
        action="store_true",
        help="Xuất thêm file PDF bằng Microsoft Word COM (chỉ Windows có Word).",
    )
    args = parser.parse_args(argv)

    missing = [p for p in args.input if not p.exists()]
    if missing:
        for p in missing:
            print(f"ERROR: Không tìm thấy file đầu vào: {p}", file=sys.stderr)
        return 2

    if args.template is not None and not args.template.exists():
        print(f"ERROR: Không tìm thấy file template: {args.template}", file=sys.stderr)
        return 2

    texts = [p.read_text(encoding="utf-8") for p in args.input]
    saved_docx = convert_markdown_to_docx(
        markdown_texts=texts,
        output_path=args.output,
        profile=args.profile,
        template_path=args.template,
        footer_text=args.footer,
        font_size=args.font_size,
        base_dir=args.input[0].parent,
        image_width_cm=args.image_width,
    )
    print(f"OK: Đã xuất báo cáo tại {saved_docx}")
    if args.pdf:
        saved_pdf = export_docx_to_pdf(saved_docx)
        print(f"OK: Đã xuất PDF tại {saved_pdf}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
