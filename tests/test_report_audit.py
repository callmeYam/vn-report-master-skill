"""Tests for scripts/report_audit.py."""

import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.report_audit import audit_docx, audit_markdown_file, audit_text


def _codes(issues):
    return {issue.code for issue in issues}


def test_clean_text_passes_with_zero_issues():
    clean = (
        "# BÁO CÁO KỸ THUẬT\n\n"
        "Hệ thống ngăn chặn xâm nhập (IPS) xử lý gói tin tại tầng mạng với độ trễ 0,4 ms.\n"
        "Ở lần đo thứ hai, IPS chặn 99,2% lưu lượng tấn công trong bài thử nghiệm.\n\n"
        "- Tầng thu thập: đọc gói tin qua NFQUEUE;\n"
        "- Tầng hiển thị: cập nhật biểu đồ theo chu kỳ 2 giây.\n"
    )
    assert audit_text(clean) == []


def test_detects_em_dash_and_en_dash():
    text = "Hệ thống mới — phiên bản 2.0 – chạy ổn định."
    codes = _codes(audit_text(text))
    assert "DASH_LONG" in codes


def test_detects_forbidden_bullets():
    text = "• Mục thứ nhất\n* Mục thứ hai\n- Mục hợp lệ\n"
    issues = audit_text(text)
    bullet_issues = [i for i in issues if i.code == "FORBIDDEN_BULLET"]
    assert len(bullet_issues) == 2


def test_detects_trong_boi_canh_opening():
    text = "Trong bối cảnh công nghệ phát triển nhanh, hệ thống cần được nâng cấp."
    assert "FORBIDDEN_OPENING" in _codes(audit_text(text))

    text2 = "Trong thời đại số hóa, bảo mật là ưu tiên."
    assert "FORBIDDEN_OPENING" in _codes(audit_text(text2))


def test_detects_banned_ai_phrases_and_connectors():
    samples = [
        "Chúng ta cần đi sâu vào phân tích kiến trúc.",
        "Giải pháp dệt nên tấm thảm công nghệ mới.",
        "Đây là minh chứng sống cho nỗ lực kỹ thuật.",
        "Cơ sở dữ liệu đóng vai trò như là trái tim hệ thống.",
        "Dự án đã hoàn thành trọn vẹn 100% mục tiêu.",
        "Giải pháp không chỉ nhanh mà còn tiết kiệm.",
        "Ngoài ra, hệ thống hỗ trợ xuất báo cáo.",
        "Hơn nữa, độ trễ giảm đáng kể.",
        "Đáng chú ý, máy chủ chạy liên tục 30 ngày.",
        "Tóm lại, hệ thống đáp ứng yêu cầu.",
    ]
    for sample in samples:
        codes = _codes(audit_text(sample))
        assert codes & {"BANNED_PHRASE", "STARTER_CONNECTOR", "NEGATIVE_PARALLELISM"}, (
            f"Expected violation for: {sample}"
        )


def test_detects_parentheses_abuse():
    # Repeated acronym in parentheses
    repeated = (
        "Trí tuệ nhân tạo (AI) hỗ trợ phân loại gói tin. "
        "Sau đó, mô hình (AI) đạt độ chính xác 96%."
    )
    assert "PAREN_REPEATED_ACRONYM" in _codes(audit_text(repeated))

    # Example or explanation markers inside parentheses
    examples = "Các giao thức bảo mật (ví dụ: TLS 1.3, IPSec) đã được kích hoạt."
    assert "PAREN_ABUSE" in _codes(audit_text(examples))


def test_ignores_code_blocks_in_markdown():
    md = (
        "# BÁO CÁO LAB\n\n"
        "Đoạn văn sạch không lỗi.\n\n"
        "```bash\n"
        "* Đây là comment trong code block — không tính lỗi\n"
        "```\n"
    )
    assert audit_text(md) == []


def test_audit_docx_detects_font_color_and_table_xml_issues(tmp_path: Path):
    doc_path = tmp_path / "bad.docx"
    doc = Document()
    p = doc.add_paragraph()
    r = p.add_run("Trong bối cảnh số hóa — báo cáo thử.")
    r.font.name = "Calibri"
    r.font.size = Pt(12)
    r.font.color.rgb = RGBColor(0x11, 0x22, 0x33)

    table = doc.add_table(rows=2, cols=2)
    table.rows[0].cells[0].text = "Cột 1"
    table.rows[0].cells[1].text = "Cột 2"
    table.rows[1].cells[0].text = "Giá trị 1"
    table.rows[1].cells[1].text = "Giá trị 2"
    doc.save(str(doc_path))

    codes = _codes(audit_docx(doc_path))
    assert "DOCX_FONT" in codes
    assert "DOCX_COLOR" in codes
    assert "DOCX_TABLE_HEADER" in codes
    assert "DOCX_TABLE_CANTSPLIT" in codes
    assert "DASH_LONG" in codes
    assert "FORBIDDEN_OPENING" in codes


def test_audit_docx_passes_compliant_document(tmp_path: Path):
    doc_path = tmp_path / "good.docx"
    doc = Document()
    p = doc.add_paragraph()
    r = p.add_run("Hệ thống ghi nhận độ trễ trung bình 12 ms.")
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    r.font.color.rgb = RGBColor(0x00, 0x00, 0x00)

    table = doc.add_table(rows=2, cols=2)
    for row_idx, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if row_idx == 0:
            trPr.append(OxmlElement("w:tblHeader"))
        for cell in row.cells:
            cp = cell.paragraphs[0]
            cr = cp.add_run("Dữ liệu")
            cr.font.name = "Times New Roman"
            cr.font.size = Pt(11)
            cr.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    doc.save(str(doc_path))

    assert audit_docx(doc_path) == []


def test_cli_exit_codes(tmp_path: Path):
    clean_md = tmp_path / "clean.md"
    clean_md.write_text("# BÁO CÁO\n\nKết quả đo đạt 98%.\n", encoding="utf-8")
    res_ok = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "report_audit.py"), str(clean_md)],
        capture_output=True,
        text=True,
    )
    assert res_ok.returncode == 0

    bad_md = tmp_path / "bad.md"
    bad_md.write_text("• Dòng lỗi — có em dash.\n", encoding="utf-8")
    res_bad = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "report_audit.py"), str(bad_md)],
        capture_output=True,
        text=True,
    )
    assert res_bad.returncode == 1
    assert audit_markdown_file(clean_md) == []


def test_detects_unfilled_placeholders():
    samples = [
        "Chúng em xin cảm ơn thầy/cô (Điền tên Giảng viên hướng dẫn) đã hỗ trợ.",
        "Mã số sinh viên: [Điền MSSV].",
        "Phần thực nghiệm sẽ bổ sung TODO sau.",
        "Thông số cấu hình hiện đang là TBD.",
    ]
    for sample in samples:
        assert "UNFILLED_PLACEHOLDER" in _codes(audit_text(sample)), (
            f"Expected UNFILLED_PLACEHOLDER for: {sample}"
        )


def test_detects_stray_punctuation_lines():
    bad = "# CHƯƠNG 3\n\nNội dung chính.\n.\n[\n"
    issues = [i for i in audit_text(bad) if i.code == "STRAY_LINE"]
    assert len(issues) == 2

    # Horizontal rules in Markdown must NOT be flagged as stray lines
    hr = "# CHƯƠNG 1\n\n---\n\nNội dung sạch.\n"
    assert "STRAY_LINE" not in _codes(audit_text(hr))


def test_detects_inconsistent_heading_numbering():
    mixed = (
        "## 1.1 Khái niệm\n\n"
        "Nội dung thứ nhất.\n\n"
        "## 2.1. Các khái niệm nền tảng\n\n"
        "Nội dung thứ hai.\n"
    )
    assert "HEADING_NUMBERING_INCONSISTENT" in _codes(audit_text(mixed))

    consistent = (
        "## 1.1. Khái niệm\n\n"
        "Nội dung thứ nhất.\n\n"
        "## 2.1. Các khái niệm nền tảng\n\n"
        "Nội dung thứ hai.\n"
    )
    assert "HEADING_NUMBERING_INCONSISTENT" not in _codes(audit_text(consistent))


def test_detects_english_translation_gloss_in_parentheses():
    bad = (
        "Hệ thống kết hợp kỹ thuật máy tính (Technical Skills) "
        "và giai đoạn tạo mồi nhử (Payload Creation) với tâm lý khẩn cấp (Urgency)."
    )
    gloss_issues = [i for i in audit_text(bad) if i.code == "PAREN_ENGLISH_GLOSS"]
    assert len(gloss_issues) >= 1

    # Single-use uppercase acronyms and pure numeric/math expressions remain valid
    ok = (
        "Hệ thống phát hiện xâm nhập (IPS) dùng thuật toán độ phức tạp O(N+M) "
        "và xác thực đa yếu tố (2FA) ở bước (1)."
    )
    assert "PAREN_ENGLISH_GLOSS" not in _codes(audit_text(ok))

