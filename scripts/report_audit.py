"""Automated Zero-AI style and DOCX formatting auditor for Vietnamese reports.

Usage:
    python scripts/report_audit.py <report.md|report.docx> [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping

from docx import Document

ALLOWED_FONTS = {"Times New Roman", "Consolas", "Courier New"}
CODE_FONTS = {"Consolas", "Courier New"}

FORBIDDEN_BULLET_RE = re.compile(r"^\s*(?:•|\*\s|◦|▪|▫|➢|➤|➔)")
LONG_DASH_RE = re.compile(r"[—–]")
FORBIDDEN_OPENING_RE = re.compile(
    r"^(?:trong bối cảnh|trong kỷ nguyên|trong thời đại|trong những năm gần đây|trong xu thế)\b",
    re.IGNORECASE,
)
STARTER_CONNECTOR_RE = re.compile(
    r"(?:^|[.!?]\s+)(?:ngoài ra,|bên cạnh đó,|hơn nữa,|đáng chú ý,|đáng chú ý là\b|quan trọng là\b|tóm lại,|nhìn chung,|kết luận lại,|kết quả là,)",
    re.IGNORECASE,
)
NEGATIVE_PARALLELISM_RE = re.compile(
    r"\b(?:không chỉ\s+.+?\s+mà còn|không đơn thuần\s+.+?\s+mà là|không phải\s+.+?\s+mà là)\b",
    re.IGNORECASE,
)
AI_DISCLOSURE_RE = re.compile(
    r"(?:khai báo công cụ trí tuệ nhân tạo|sự hỗ trợ của\s+ai\b|được viết bởi\s+ai\b|"
    r"sử dụng chatgpt\b|sử dụng trí tuệ nhân tạo để viết)",
    re.IGNORECASE,
)
BANNED_PHRASE_PATTERNS = [
    re.compile(r"\bđi sâu vào\b", re.IGNORECASE),
    re.compile(r"\btấm thảm\b", re.IGNORECASE),
    re.compile(r"\bbức tranh đa sắc\b", re.IGNORECASE),
    re.compile(r"\bbức tranh công nghệ\b", re.IGNORECASE),
    re.compile(r"\bminh chứng sống\b", re.IGNORECASE),
    re.compile(r"\bminh chứng rõ nét\b", re.IGNORECASE),
    re.compile(r"\bcó thể thấy rằng\b", re.IGNORECASE),
    re.compile(r"\bmột cách toàn diện\b", re.IGNORECASE),
    re.compile(r"\bvai trò quan trọng\b", re.IGNORECASE),
    re.compile(r"\bqua đó cho thấy\b", re.IGNORECASE),
    re.compile(r"\bnhằm mục đích\b", re.IGNORECASE),
    re.compile(r"\bđóng vai trò như(?:\s+là)?\b", re.IGNORECASE),
    re.compile(r"\btự hào sở hữu\b", re.IGNORECASE),
    re.compile(r"\btiêu chuẩn vàng\b", re.IGNORECASE),
    re.compile(r"\bhoàn thành trọn vẹn 100%", re.IGNORECASE),
    re.compile(r"\bqua đó góp phần\b", re.IGNORECASE),
    re.compile(r"\btạo tiền đề cho\b", re.IGNORECASE),
    re.compile(r"\btọa lạc tại trái tim\b", re.IGNORECASE),
    re.compile(r"\b(?:delve|tapestry|pivotal|crucial|testament|underscore|vibrant)\b", re.IGNORECASE),
]
CAPTION_SPACING_RE = re.compile(r"\b(?:Hình|Bảng)\s+\d+\.\s+\d+\b")
DOUBLE_PERIOD_RE = re.compile(r"(?<![./\\])\.\.(?![./\\])")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
ANNOTATION_BULLET_RE = re.compile(r"^-\s*\((\d+)\)")
PAREN_ABUSE_RE = re.compile(
    r"\(\s*(?:ví dụ\s*:|chẳng hạn\b|e\.g\.|i\.e\.)",
    re.IGNORECASE,
)
ACRONYM_IN_PAREN_RE = re.compile(r"\(([A-Z][A-Z0-9-]{1,15})\)")
PAREN_ENGLISH_GLOSS_RE = re.compile(r"\(([A-Za-z][A-Za-z0-9\s/&'-]{2,})\)")
UNFILLED_PLACEHOLDER_RE = re.compile(
    r"\(\s*điền\b[^)]*\)|\[\s*điền\b[^\]]*\]|\b(?:TODO|TBD|FIXME)\b",
    re.IGNORECASE,
)
STRAY_PUNCTUATION_CHARS = {".", ",", ";", ":", "[", "]", "(", ")"}
NUMBERED_HEADING_RE = re.compile(r"^\s*(?:#{1,4}\s+)?(\d+(?:\.\d+)+)(\.?)\s+\S")


@dataclass(frozen=True)
class AuditIssue:
    """Single audit violation found in a Markdown or DOCX report."""

    code: str
    message: str
    location: str
    excerpt: str = ""


def _strip_fenced_code_blocks(lines: list[str]) -> list[tuple[int, str]]:
    """Return (1-based line number, text) pairs outside fenced ``` code blocks."""
    result: list[tuple[int, str]] = []
    in_code = False
    for idx, line in enumerate(lines, start=1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if not in_code:
            result.append((idx, line))
    return result


def _audit_line(
    line: str,
    location: str,
    seen_acronyms: dict[str, str],
    heading_styles: list[tuple[bool, str, str]] | None = None,
) -> list[AuditIssue]:
    issues: list[AuditIssue] = []
    stripped = line.strip()
    if not stripped:
        return issues

    excerpt = stripped[:120]

    if stripped in STRAY_PUNCTUATION_CHARS:
        issues.append(
            AuditIssue(
                code="STRAY_LINE",
                message=f"Phát hiện ký tự lẻ '{stripped}' đứng riêng một dòng (lỗi copy-paste).",
                location=location,
                excerpt=excerpt,
            )
        )
        return issues

    if UNFILLED_PLACEHOLDER_RE.search(stripped):
        issues.append(
            AuditIssue(
                code="UNFILLED_PLACEHOLDER",
                message="Phát hiện placeholder mẫu chưa điền (Điền tên..., TODO, TBD, FIXME).",
                location=location,
                excerpt=excerpt,
            )
        )

    if heading_styles is not None:
        h_match = NUMBERED_HEADING_RE.match(stripped)
        if h_match:
            has_dot = h_match.group(2) == "."
            heading_styles.append((has_dot, location, excerpt))

    if LONG_DASH_RE.search(line):
        issues.append(
            AuditIssue(
                code="DASH_LONG",
                message="Phát hiện gạch ngang dài em dash (—) hoặc en dash (–).",
                location=location,
                excerpt=excerpt,
            )
        )

    if FORBIDDEN_BULLET_RE.match(line):
        issues.append(
            AuditIssue(
                code="FORBIDDEN_BULLET",
                message="Phát hiện đầu dòng cấm (•, *, ký tự đặc biệt); phải dùng '- ' hoặc '  + '.",
                location=location,
                excerpt=excerpt,
            )
        )

    if FORBIDDEN_OPENING_RE.match(stripped):
        issues.append(
            AuditIssue(
                code="FORBIDDEN_OPENING",
                message="Cấm mở đầu đoạn bằng 'Trong bối cảnh / thời đại / kỷ nguyên...'.",
                location=location,
                excerpt=excerpt,
            )
        )

    if AI_DISCLOSURE_RE.search(stripped):
        issues.append(
            AuditIssue(
                code="AI_DISCLOSURE",
                message="Cấm chèn mục khai báo AI hoặc nhắc đến AI hỗ trợ trong báo cáo nộp.",
                location=location,
                excerpt=excerpt,
            )
        )

    if CAPTION_SPACING_RE.search(stripped):
        issues.append(
            AuditIssue(
                code="CAPTION_SPACING",
                message="Dư khoảng trắng trong nhãn hình/bảng (ví dụ dùng 'Hình 2.1.' thay vì 'Hình 2. 1.').",
                location=location,
                excerpt=excerpt,
            )
        )

    cleaned_for_dots = INLINE_CODE_RE.sub("", stripped)
    if DOUBLE_PERIOD_RE.search(cleaned_for_dots):
        issues.append(
            AuditIssue(
                code="DOUBLE_PERIOD",
                message="Phát hiện dấu chấm đôi '..' (dư dấu chấm cuối câu hoặc lỗi gõ).",
                location=location,
                excerpt=excerpt,
            )
        )

    if STARTER_CONNECTOR_RE.search(stripped):
        issues.append(
            AuditIssue(
                code="STARTER_CONNECTOR",
                message="Phát hiện từ nối công thức đầu câu kiểu AI (Ngoài ra, Hơn nữa, Tóm lại...).",
                location=location,
                excerpt=excerpt,
            )
        )

    if NEGATIVE_PARALLELISM_RE.search(stripped):
        issues.append(
            AuditIssue(
                code="NEGATIVE_PARALLELISM",
                message="Phát hiện cấu trúc phủ định song hành kiểu AI ('Không chỉ... mà còn...').",
                location=location,
                excerpt=excerpt,
            )
        )

    for pattern in BANNED_PHRASE_PATTERNS:
        match = pattern.search(stripped)
        if match:
            issues.append(
                AuditIssue(
                    code="BANNED_PHRASE",
                    message=f"Phát hiện cụm từ AI bị cấm: '{match.group(0)}'.",
                    location=location,
                    excerpt=excerpt,
                )
            )
            break

    if PAREN_ABUSE_RE.search(stripped):
        issues.append(
            AuditIssue(
                code="PAREN_ABUSE",
                message="Cấm chêm ví dụ hoặc giải thích lặt vặt trong dấu ngoặc đơn ().",
                location=location,
                excerpt=excerpt,
            )
        )
    else:
        for match in PAREN_ENGLISH_GLOSS_RE.finditer(stripped):
            inner = match.group(1).strip()
            if any(ch.islower() for ch in inner) and (inner[0].isupper() or " " in inner):
                issues.append(
                    AuditIssue(
                        code="PAREN_ENGLISH_GLOSS",
                        message=f"Cấm dịch chú thích tiếng Anh trong ngoặc đơn: '({inner})'.",
                        location=location,
                        excerpt=excerpt,
                    )
                )
                break

    for match in ACRONYM_IN_PAREN_RE.finditer(stripped):
        acronym = match.group(1)
        if acronym in seen_acronyms:
            issues.append(
                AuditIssue(
                    code="PAREN_REPEATED_ACRONYM",
                    message=(
                        f"Từ viết tắt ({acronym}) lặp lại trong ngoặc đơn; "
                        f"đã khai báo lần đầu tại {seen_acronyms[acronym]}."
                    ),
                    location=location,
                    excerpt=excerpt,
                )
            )
        else:
            seen_acronyms[acronym] = location

    return issues


def _check_heading_consistency(
    heading_styles: list[tuple[bool, str, str]],
) -> list[AuditIssue]:
    dotted = [item for item in heading_styles if item[0]]
    plain = [item for item in heading_styles if not item[0]]
    if dotted and plain:
        return [
            AuditIssue(
                code="HEADING_NUMBERING_INCONSISTENT",
                message=(
                    f"Đánh số tiêu đề mục không đồng nhất: có mục có dấu chấm ({dotted[0][1]}) "
                    f"lẫn mục không dấu chấm ({plain[0][1]})."
                ),
                location=plain[0][1],
                excerpt=f"{plain[0][2]} <> {dotted[0][2]}",
            )
        ]
    return []


def audit_text(text: str, source_name: str = "<text>") -> list[AuditIssue]:
    """Audit raw text or Markdown content against Zero-AI and bullet rules."""
    issues: list[AuditIssue] = []
    seen_acronyms: dict[str, str] = {}
    heading_styles: list[tuple[bool, str, str]] = []
    for line_no, line in _strip_fenced_code_blocks(text.splitlines()):
        issues.extend(
            _audit_line(
                line,
                f"{source_name}:{line_no}",
                seen_acronyms,
                heading_styles=heading_styles,
            )
        )
    issues.extend(_check_heading_consistency(heading_styles))
    return issues


def audit_markdown_file(path: Path) -> list[AuditIssue]:
    """Audit a Markdown file on disk."""
    content = path.read_text(encoding="utf-8")
    return audit_text(content, source_name=path.name)


def _effective_run_font(run, paragraph, document: Document) -> str | None:
    if run.font.name:
        return run.font.name
    if paragraph.style and paragraph.style.font and paragraph.style.font.name:
        return paragraph.style.font.name
    if "Normal" in document.styles and document.styles["Normal"].font.name:
        return document.styles["Normal"].font.name
    return None


def _is_code_paragraph(paragraph, document: Document) -> bool:
    for run in paragraph.runs:
        if run.text and _effective_run_font(run, paragraph, document) in CODE_FONTS:
            return True
    return False


def _audit_paragraph_style(
    paragraph,
    document: Document,
    location: str,
    issues: list[AuditIssue],
    seen_acronyms: dict[str, str],
    heading_styles: list[tuple[bool, str, str]] | None = None,
) -> None:
    text = paragraph.text
    if text.strip() and not _is_code_paragraph(paragraph, document):
        issues.extend(
            _audit_line(
                text,
                location,
                seen_acronyms,
                heading_styles=heading_styles,
            )
        )

    for run in paragraph.runs:
        if not run.text or not run.text.strip():
            continue
        font_name = _effective_run_font(run, paragraph, document)
        if font_name not in ALLOWED_FONTS:
            issues.append(
                AuditIssue(
                    code="DOCX_FONT",
                    message=f"Font '{font_name or 'default'}' không phải Times New Roman.",
                    location=location,
                    excerpt=run.text.strip()[:80],
                )
            )
            break

    for run in paragraph.runs:
        if not run.text or not run.text.strip():
            continue
        color_rgb = run.font.color.rgb if run.font.color else None
        if color_rgb is not None and str(color_rgb).upper() != "000000":
            issues.append(
                AuditIssue(
                    code="DOCX_COLOR",
                    message=f"Màu chữ #{str(color_rgb).upper()} không phải đen tuyệt đối #000000.",
                    location=location,
                    excerpt=run.text.strip()[:80],
                )
            )
            break


def _has_tr_pr_tag(row, tag_suffix: str) -> bool:
    trPr = row._tr.trPr
    if trPr is None:
        return False
    return any(child.tag.endswith(tag_suffix) for child in trPr)


def _png_dimensions_from_bytes(data: bytes) -> tuple[int, int] | None:
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def _check_embedded_png_dimensions(docx_path: Path, expected_images_dir: Path) -> list[AuditIssue]:
    expected_dims: dict[str, tuple[int, int]] = {}
    for img_file in sorted(expected_images_dir.glob("*.png")):
        dims = _png_dimensions_from_bytes(img_file.read_bytes()[:24])
        if dims is not None:
            expected_dims[img_file.name] = dims

    if not expected_dims:
        return []

    embedded_dims: set[tuple[int, int]] = set()
    with zipfile.ZipFile(docx_path, "r") as zf:
        for member in zf.namelist():
            if member.startswith("word/media/") and member.lower().endswith(".png"):
                dims = _png_dimensions_from_bytes(zf.read(member)[:24])
                if dims is not None:
                    embedded_dims.add(dims)

    issues: list[AuditIssue] = []
    for name, dims in expected_dims.items():
        if dims not in embedded_dims:
            issues.append(
                AuditIssue(
                    code="DOCX_IMAGE_RES_MISMATCH",
                    message=(
                        f"Không tìm thấy ảnh PNG đúng độ phân giải gốc {dims[0]}x{dims[1]} "
                        f"cho '{name}' trong word/media/."
                    ),
                    location=f"{docx_path.name}:media:{name}",
                )
            )
    return issues


def _extract_expected_box_nums(box_list: Iterable[Any]) -> list[int]:
    nums: list[int] = []
    for box in box_list:
        if isinstance(box, Mapping):
            nums.append(int(box["num"]))
        elif len(box) >= 5:
            nums.append(int(box[4]))
    return sorted(nums)


def _check_annotation_box_matches(
    document: Document,
    docx_name: str,
    annotations_config: Mapping[str, Iterable[Any]],
) -> list[AuditIssue]:
    fig_bullets: list[list[int]] = []
    for paragraph in document.paragraphs:
        has_pic = bool(
            paragraph._p.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/main}blip")
        )
        if has_pic:
            fig_bullets.append([])
        elif fig_bullets:
            match = ANNOTATION_BULLET_RE.match(paragraph.text.strip())
            if match:
                fig_bullets[-1].append(int(match.group(1)))

    issues: list[AuditIssue] = []
    entries = list(annotations_config.items())
    if len(fig_bullets) != len(entries):
        issues.append(
            AuditIssue(
                code="DOCX_ANNOTATION_MISMATCH",
                message=(
                    f"Số lượng hình ảnh trong Word ({len(fig_bullets)}) không khớp "
                    f"số mục trong annotations config ({len(entries)})."
                ),
                location=f"{docx_name}:annotations",
            )
        )

    for idx, (img_name, raw_boxes) in enumerate(entries):
        if idx >= len(fig_bullets):
            break
        expected = _extract_expected_box_nums(raw_boxes)
        actual = sorted(fig_bullets[idx])
        if expected != actual:
            issues.append(
                AuditIssue(
                    code="DOCX_ANNOTATION_MISMATCH",
                    message=(
                        f"Lệch chú thích số tại hình #{idx + 1} ({img_name}): "
                        f"khung={expected}, bullet={actual}."
                    ),
                    location=f"{docx_name}:figure{idx + 1}",
                )
            )
    return issues


def audit_docx(
    path: Path,
    expected_images_dir: Path | None = None,
    annotations_config: Mapping[str, Iterable[Any]] | None = None,
) -> list[AuditIssue]:
    """Audit a .docx file for Zero-AI text rules, fonts, colors, tables, and optional image QA."""
    document = Document(str(path))
    issues: list[AuditIssue] = []
    seen_acronyms: dict[str, str] = {}
    heading_styles: list[tuple[bool, str, str]] = []

    for idx, paragraph in enumerate(document.paragraphs, start=1):
        _audit_paragraph_style(
            paragraph,
            document,
            f"{path.name}:p{idx}",
            issues,
            seen_acronyms,
            heading_styles=heading_styles,
        )

    issues.extend(_check_heading_consistency(heading_styles))

    for t_idx, table in enumerate(document.tables, start=1):
        if table.rows and not _has_tr_pr_tag(table.rows[0], "tblHeader"):
            issues.append(
                AuditIssue(
                    code="DOCX_TABLE_HEADER",
                    message="Hàng tiêu đề bảng thiếu thuộc tính w:tblHeader.",
                    location=f"{path.name}:table{t_idx}:row1",
                )
            )
        for r_idx, row in enumerate(table.rows, start=1):
            if not _has_tr_pr_tag(row, "cantSplit"):
                issues.append(
                    AuditIssue(
                        code="DOCX_TABLE_CANTSPLIT",
                        message="Hàng trong bảng thiếu thuộc tính w:cantSplit (dễ bị tách đôi khi sang trang).",
                        location=f"{path.name}:table{t_idx}:row{r_idx}",
                    )
                )
            for c_idx, cell in enumerate(row.cells, start=1):
                for p_idx, paragraph in enumerate(cell.paragraphs, start=1):
                    _audit_paragraph_style(
                        paragraph,
                        document,
                        f"{path.name}:table{t_idx}:r{r_idx}c{c_idx}:p{p_idx}",
                        issues,
                        seen_acronyms,
                    )

    if expected_images_dir is not None:
        issues.extend(_check_embedded_png_dimensions(path, expected_images_dir))

    if annotations_config is not None:
        issues.extend(_check_annotation_box_matches(document, path.name, annotations_config))

    return issues


def audit_paths(
    paths: Iterable[Path],
    expected_images_dir: Path | None = None,
    annotations_config: Mapping[str, Iterable[Any]] | None = None,
) -> list[AuditIssue]:
    """Dispatch audit across Markdown, text, and DOCX files."""
    all_issues: list[AuditIssue] = []
    for path in paths:
        suffix = path.suffix.lower()
        if suffix == ".docx":
            all_issues.extend(
                audit_docx(
                    path,
                    expected_images_dir=expected_images_dir,
                    annotations_config=annotations_config,
                )
            )
        else:
            all_issues.extend(audit_markdown_file(path))
    return all_issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Kiểm định văn phong Zero-AI và chuẩn định dạng DOCX cho báo cáo."
    )
    parser.add_argument("files", nargs="+", type=Path, help="Đường dẫn file .md hoặc .docx cần kiểm tra.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Xuất kết quả dạng JSON.")
    parser.add_argument(
        "--check-images-dir",
        type=Path,
        default=None,
        help="Thư mục ảnh PNG gốc để kiểm tra ảnh nhúng trong .docx không bị nén mất độ phân giải.",
    )
    parser.add_argument(
        "--annotations-json",
        type=Path,
        default=None,
        help="(Tùy chọn) File JSON cấu hình khung số để đối chiếu khớp 1-1 với bullet '- (N)' trong .docx.",
    )
    args = parser.parse_args(argv)

    missing = [p for p in args.files if not p.exists()]
    if missing:
        for p in missing:
            print(f"ERROR: Không tìm thấy file: {p}", file=sys.stderr)
        return 2

    if args.check_images_dir is not None and not args.check_images_dir.exists():
        print(f"ERROR: Không tìm thấy thư mục ảnh: {args.check_images_dir}", file=sys.stderr)
        return 2

    annotations_config: Mapping[str, Iterable[Any]] | None = None
    if args.annotations_json is not None:
        if not args.annotations_json.exists():
            print(f"ERROR: Không tìm thấy file annotations JSON: {args.annotations_json}", file=sys.stderr)
            return 2
        annotations_config = json.loads(args.annotations_json.read_text(encoding="utf-8"))

    issues = audit_paths(
        args.files,
        expected_images_dir=args.check_images_dir,
        annotations_config=annotations_config,
    )

    if args.as_json:
        print(json.dumps([asdict(i) for i in issues], ensure_ascii=False, indent=2))
    else:
        if not issues:
            print("PASS: Không phát hiện lỗi văn phong AI hoặc lỗi định dạng.")
        else:
            print(f"FAIL: Phát hiện {len(issues)} lỗi:")
            for issue in issues:
                detail = f" | {issue.excerpt}" if issue.excerpt else ""
                print(f"- [{issue.code}] ({issue.location}) {issue.message}{detail}")

    return 0 if not issues else 1


if __name__ == "__main__":
    raise SystemExit(main())
