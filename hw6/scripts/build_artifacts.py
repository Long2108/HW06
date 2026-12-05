import html
import json
import re
from collections import defaultdict
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

HW6 = Path(__file__).resolve().parents[1]
TC_DIR = HW6 / "test-cases"
REPORTS_DIR = HW6 / "reports"
PDF_DIR = HW6 / "pdf"
PDF_DIR.mkdir(parents=True, exist_ok=True)


def load_newman_tc_results():
    data = json.loads((REPORTS_DIR / "newman-report.json").read_text(encoding="utf-8"))
    tc_map = defaultdict(lambda: {"passed": 0, "failed": 0, "errors": []})
    for ex in data["run"]["executions"]:
        name = ex["item"]["name"]
        m = re.match(r"^(TC-A\d-(?:EXT-\d+|\d+))", name)
        if not m:
            continue
        tc_id = m.group(1)
        for a in ex.get("assertions", []):
            if a.get("error"):
                tc_map[tc_id]["failed"] += 1
                tc_map[tc_id]["errors"].append(a["error"].get("message", ""))
            else:
                tc_map[tc_id]["passed"] += 1
    results = {}
    for tc_id, info in tc_map.items():
        status = "FAIL" if info["failed"] > 0 else "PASS"
        detail = "; ".join(info["errors"]) if info["errors"] else f"All {info['passed']} assertion(s) passed"
        results[tc_id] = (status, detail)
    return results


def parse_md_test_cases(md_path: Path):
    lines = md_path.read_text(encoding="utf-8").splitlines()
    generated = {}
    audits = {}
    extensions = []

    section = 0
    for line in lines:
        if line.startswith("## Phần 1"):
            section = 1
        elif line.startswith("## Phần 2"):
            section = 2
        elif line.startswith("## Phần 3"):
            section = 3

        if not line.startswith("|"):
            continue
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cols or cols[0] in ("ID", "---") or set(cols[0]) == {"-"}:
            continue

        tc_id = cols[0].strip("* ")
        if section == 1 and tc_id.startswith("TC-A"):
            generated[tc_id] = {
                "id": tc_id,
                "category": cols[1],
                "endpoint": cols[2].strip("`"),
                "description": cols[3],
                "input": cols[4],
                "ai_expected": cols[5],
            }
        elif section == 2 and tc_id.startswith("TC-A"):
            audits[tc_id] = {
                "audit_label": cols[1].strip("* "),
                "audit_reason": cols[2],
                "refined_expected": cols[3],
            }
        elif section == 3 and tc_id.startswith("TC-A"):
            extensions.append({
                "id": tc_id,
                "category": cols[1],
                "endpoint": cols[2].strip("`"),
                "description": cols[3],
                "input": cols[4],
                "ai_expected": "-",
                "audit_label": "HUMAN_EXTENDED",
                "audit_reason": f"AI bỏ sót: {cols[6]}",
                "refined_expected": cols[5],
            })

    rows = []
    for tc_id, item in generated.items():
        aud = audits.get(tc_id, {"audit_label": "VALID", "audit_reason": "", "refined_expected": "Giữ nguyên"})
        rows.append({**item, **aud})
    rows.extend(extensions)
    return rows


def style_header_row(ws, row_idx, max_col):
    fill = PatternFill("solid", fgColor="174A7E")
    font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    for col in range(1, max_col + 1):
        cell = ws.cell(row=row_idx, column=col)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def auto_fit_columns(ws, widths):
    for idx, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w


def build_excel(newman_results):
    wb = openpyxl.Workbook()
    ws_sum = wb.active
    ws_sum.title = "Summary"

    ws_sum.append(["HW06 API Testing — Tổng hợp Kết quả (Sinh viên: Vũ Hoàng Long - 23120058)"])
    ws_sum["A1"].font = Font(name="Calibri", size=14, bold=True, color="174A7E")
    ws_sum.append([])

    headers = [
        "API / Tính năng", "Pool", "Endpoints", "AI Sinh", "VALID", "INCOMPLETE", "INVALID",
        "Loại bỏ", "Sinh viên Mở rộng", "Tổng Thực thi", "Passed", "Failed", "Số Bugs Tìm Thấy"
    ]
    ws_sum.append(headers)
    style_header_row(ws_sum, 3, len(headers))

    api_specs = [
        ("API1_FR04_Profile", "API 1 — FR-04: Hồ sơ cá nhân", "Pool A", "GET/PUT /api/users/me", TC_DIR / "api1-fr04-profile.md", 5),
        ("API2_FR11_Orders", "API 2 — FR-11: Lịch sử đơn hàng", "Pool B", "GET /api/orders/my-orders, GET /api/orders/:id", TC_DIR / "api2-fr11-orders.md", 3),
        ("API3_FR16_Import", "API 3 — FR-16: Import sản phẩm", "Pool C", "POST /api/admin/import-products", TC_DIR / "api3-fr16-import-products.md", 4),
    ]

    totals = [0] * 10
    status_fills = {
        "PASS": PatternFill("solid", fgColor="D9F2E6"),
        "FAIL": PatternFill("solid", fgColor="FADBD8"),
        "DROPPED": PatternFill("solid", fgColor="EAEDED"),
    }

    for sheet_name, title, pool, endpoints, md_path, bug_count in api_specs:
        rows = parse_md_test_cases(md_path)
        ws = wb.create_sheet(sheet_name)
        tc_headers = [
            "TC ID", "Nhóm", "Endpoint", "Mô tả kịch bản", "Đầu vào / Header",
            "Kỳ vọng AI", "Nhãn Audit", "Lý do Audit / AI bỏ sót", "Hiệu chỉnh / Kỳ vọng cuối",
            "Kết quả Newman", "Chi tiết Newman"
        ]
        ws.append(tc_headers)
        style_header_row(ws, 1, len(tc_headers))

        ai_cnt = valid_cnt = inc_cnt = inv_cnt = drop_cnt = ext_cnt = exec_cnt = pass_cnt = fail_cnt = 0
        for r in rows:
            lbl = r["audit_label"]
            if lbl == "HUMAN_EXTENDED":
                ext_cnt += 1
            else:
                ai_cnt += 1
                if lbl == "VALID":
                    valid_cnt += 1
                elif lbl == "INCOMPLETE":
                    inc_cnt += 1
                elif lbl == "INVALID":
                    inv_cnt += 1

            if r["id"] in newman_results:
                res_status, res_detail = newman_results[r["id"]]
                exec_cnt += 1
                if res_status == "PASS":
                    pass_cnt += 1
                else:
                    fail_cnt += 1
            else:
                res_status = "DROPPED"
                res_detail = "Đã loại bỏ sau Human Audit (sai đặc tả)"
                drop_cnt += 1

            ws.append([
                r["id"], r["category"], r["endpoint"], r["description"], r["input"],
                r["ai_expected"], lbl, r["audit_reason"], r["refined_expected"],
                res_status, res_detail
            ])
            cur_row = ws.max_row
            for c in range(1, len(tc_headers) + 1):
                ws.cell(row=cur_row, column=c).alignment = Alignment(vertical="top", wrap_text=True)
            st_cell = ws.cell(row=cur_row, column=10)
            st_cell.fill = status_fills[res_status]
            st_cell.font = Font(bold=True)
            st_cell.alignment = Alignment(horizontal="center", vertical="top")

        auto_fit_columns(ws, [14, 16, 26, 36, 36, 28, 16, 36, 34, 14, 40])
        ws.freeze_panes = "A2"

        ws_sum.append([title, pool, endpoints, ai_cnt, valid_cnt, inc_cnt, inv_cnt, drop_cnt, ext_cnt, exec_cnt, pass_cnt, fail_cnt, bug_count])
        vals = [ai_cnt, valid_cnt, inc_cnt, inv_cnt, drop_cnt, ext_cnt, exec_cnt, pass_cnt, fail_cnt, bug_count]
        totals = [a + b for a, b in zip(totals, vals)]

    ws_sum.append(["TỔNG CỘNG (Main Suite)", "3 Pools", "FR-04, FR-11, FR-16", *totals])
    total_row = ws_sum.max_row
    for c in range(1, len(headers) + 1):
        ws_sum.cell(row=total_row, column=c).font = Font(bold=True)
        ws_sum.cell(row=total_row, column=c).fill = PatternFill("solid", fgColor="EBF5FB")

    ws_sum.append([])
    ws_sum.append(["Data-Driven CSV (import-products-cases.csv)", "Pool C", "POST /api/admin/import-products", "-", "-", "-", "-", "-", "-", 6, 2, 4, "Bắt BUG-11"])
    auto_fit_columns(ws_sum, [32, 10, 34, 10, 10, 12, 10, 10, 16, 14, 10, 10, 16])

    # Bugs sheet
    ws_bugs = wb.create_sheet("Bugs_Found")
    bug_headers = ["Bug ID", "API / FR", "Mức độ", "Mô tả lỗi", "Test Case phát hiện", "Vị trí backend/server.js"]
    ws_bugs.append(bug_headers)
    style_header_row(ws_bugs, 1, len(bug_headers))
    bugs_data = [
        ("BUG-01", "API 1 (FR-04)", "Critical", "Leo thang đặc quyền SEC-06: PUT /api/users/me cho phép cập nhật role=admin/superadmin", "TC-A1-30, TC-A1-31, TC-A1-EXT-01", "server.js:119-127"),
        ("BUG-02", "API 1 (FR-04)", "High", "Lộ password plaintext và OTP reset_token qua GET /api/users/me (SEC-01/SEC-07)", "TC-A1-01, TC-A1-32, TC-A1-36, TC-A1-EXT-03", "server.js:113"),
        ("BUG-03", "API 1 (FR-04)", "Medium", "Thiếu kiểm tra định dạng SĐT (^0\\d{9,10}$) ở PUT /api/users/me", "TC-A1-05..10, TC-A1-18", "server.js:118-135"),
        ("BUG-04", "API 1 (FR-04)", "Medium", "Chấp nhận name rỗng/khoảng trắng và ghi đè NULL khi partial PUT", "TC-A1-11, TC-A1-12, TC-A1-20b, TC-A1-39, TC-A1-EXT-04", "server.js:121-122"),
        ("BUG-05", "API 1 (FR-04)", "Medium", "Crash 500 TypeError khi thiếu body/Content-Type; user đã xóa vẫn nhận 200 rỗng", "TC-A1-EXT-02, TC-A1-EXT-06", "server.js:113,119"),
        ("BUG-06", "API 2 (FR-11)", "Critical", "GET /api/orders/:id thiếu middleware authenticateToken (SEC-02)", "TC-A2-24, TC-A2-26, TC-A2-38, TC-A2-EXT-01", "server.js:344"),
        ("BUG-07", "API 2 (FR-11)", "Critical", "Lỗ hổng IDOR: GET /api/orders/:id không kiểm tra order.user_id === req.user.id", "TC-A2-27, TC-A2-EXT-02, TC-A2-EXT-03", "server.js:345"),
        ("BUG-08", "API 2 (FR-11)", "Low", "ID không hợp lệ (-1, abc, 1.5, !@#) trả 404 thay vì 400; user bị xóa vẫn nhận 200", "TC-A2-06,08,09,12, TC-A2-EXT-06", "server.js:311,344"),
        ("BUG-09", "API 3 (FR-16)", "Critical", "Thiếu kiểm tra role === 'admin' (SEC-03/FR-12) trên /api/admin/import-products", "TC-A3-27, TC-A3-31", "server.js:199"),
        ("BUG-10", "API 3 (FR-16)", "High", "Không rollback all-or-nothing: dòng hợp lệ trước vẫn bị lưu vào SQLite khi dòng sau lỗi", "TC-A3-20,21,40, TC-A3-EXT-01,06", "server.js:209-240"),
        ("BUG-11", "API 3 (FR-16)", "High", "Thiếu validate price > 0, name <= 255, category_id tồn tại, boolean price, falsy 0||1", "TC-A3-03,10,12..18,37, TC-A3-EXT-03,05", "server.js:214-223"),
        ("BUG-12", "API 3 (FR-16)", "Medium", "Crash 500 với [null], multipart/form-data, empty body; trả HTTP 200 khi inserted=0", "TC-A3-04,35, TC-A3-EXT-02", "server.js:200,214,235"),
    ]
    for b in bugs_data:
        ws_bugs.append(list(b))
        for c in range(1, len(bug_headers) + 1):
            ws_bugs.cell(row=ws_bugs.max_row, column=c).alignment = Alignment(vertical="top", wrap_text=True)
    auto_fit_columns(ws_bugs, [10, 16, 12, 52, 34, 22])

    out_xlsx = TC_DIR / "23120058_HW06_TestCases.xlsx"
    wb.save(out_xlsx)
    print(f"Saved Excel workbook: {out_xlsx}")


# -------------------------
# PDF RENDERER (ReportLab + Arial UTF-8)
# -------------------------
pdfmetrics.registerFont(TTFont("Arial", r"C:\Windows\Fonts\arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", r"C:\Windows\Fonts\arialbd.ttf"))

STYLES = getSampleStyleSheet()
STYLES.add(ParagraphStyle(name="BodyVI", parent=STYLES["BodyText"], fontName="Arial", fontSize=9.2, leading=13, spaceAfter=4, wordWrap="CJK"))
STYLES.add(ParagraphStyle(name="H1VI", parent=STYLES["Heading1"], fontName="Arial-Bold", fontSize=15, leading=19, spaceBefore=8, spaceAfter=6, textColor=colors.HexColor("#174A7E")))
STYLES.add(ParagraphStyle(name="H2VI", parent=STYLES["Heading2"], fontName="Arial-Bold", fontSize=12, leading=15, spaceBefore=7, spaceAfter=4, textColor=colors.HexColor("#226699")))
STYLES.add(ParagraphStyle(name="H3VI", parent=STYLES["Heading3"], fontName="Arial-Bold", fontSize=10.5, leading=13.5, spaceBefore=5, spaceAfter=3))
STYLES.add(ParagraphStyle(name="QuoteVI", parent=STYLES["BodyText"], fontName="Arial", fontSize=8.8, leading=12, leftIndent=8, textColor=colors.HexColor("#444444"), spaceAfter=4))
STYLES.add(ParagraphStyle(name="CodeVI", parent=STYLES["Code"], fontName="Arial", fontSize=7.8, leading=10, backColor=colors.HexColor("#F1F3F5"), borderPadding=4))
STYLES.add(ParagraphStyle(name="CellVI", parent=STYLES["BodyText"], fontName="Arial", fontSize=7.8, leading=10, wordWrap="CJK"))


def fmt_inline(text: str) -> str:
    t = html.escape(text.strip())
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*(.+?)\*", r"<i>\1</i>", t)
    t = re.sub(r"`(.+?)`", r'<font name="Arial">\1</font>', t)
    t = re.sub(r"\[(.+?)\]\((.+?)\)", r"\1", t)
    return t


def flush_table(story, tbl_lines):
    if len(tbl_lines) < 2:
        return
    rows = []
    for i, ln in enumerate(tbl_lines):
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if i == 1 and all(set(c.replace(":", "").replace("-", "")) == set() for c in cells):
            continue
        style = STYLES["CellVI"]
        row_p = [Paragraph(f"<b>{fmt_inline(c)}</b>" if len(rows) == 0 else fmt_inline(c), style) for c in cells]
        rows.append(row_p)
    if not rows:
        return
    ncols = max(len(r) for r in rows)
    for r in rows:
        while len(r) < ncols:
            r.append(Paragraph("", STYLES["CellVI"]))
    usable_w = 180 * mm
    col_w = [usable_w / ncols] * ncols
    t = Table(rows, colWidths=col_w, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#174A7E")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(Spacer(1, 5))


def render_markdown_to_pdf(md_files, pdf_path: Path):
    story = []
    for idx, md_file in enumerate(md_files):
        if idx > 0:
            story.append(Spacer(1, 10))
        lines = md_file.read_text(encoding="utf-8").splitlines()
        in_code = False
        code_buf = []
        tbl_buf = []
        for ln in lines:
            if ln.strip().startswith("```"):
                if tbl_buf:
                    flush_table(story, tbl_buf)
                    tbl_buf = []
                if in_code:
                    story.append(Preformatted("\n".join(code_buf), STYLES["CodeVI"]))
                    story.append(Spacer(1, 4))
                    code_buf = []
                    in_code = False
                else:
                    in_code = True
                continue
            if in_code:
                code_buf.append(ln)
                continue
            if ln.strip().startswith("|") and "|" in ln.strip()[1:]:
                tbl_buf.append(ln)
                continue
            elif tbl_buf:
                flush_table(story, tbl_buf)
                tbl_buf = []

            s = ln.strip()
            if not s or s == "---":
                story.append(Spacer(1, 3))
            elif s.startswith("# "):
                story.append(Paragraph(fmt_inline(s[2:]), STYLES["H1VI"]))
            elif s.startswith("## "):
                story.append(Paragraph(fmt_inline(s[3:]), STYLES["H2VI"]))
            elif s.startswith("### "):
                story.append(Paragraph(fmt_inline(s[4:]), STYLES["H3VI"]))
            elif s.startswith("> "):
                story.append(Paragraph(fmt_inline(s[2:]), STYLES["QuoteVI"]))
            elif s.startswith("!["):
                m_img = re.match(r"^!\[(.*?)\]\((.+?)\)$", s)
                if m_img:
                    img_path = (md_file.parent / m_img.group(2)).resolve()
                    if img_path.exists():
                        story.append(Image(str(img_path), width=170 * mm, height=105 * mm, kind="proportional"))
                        story.append(Spacer(1, 4))
                else:
                    story.append(Paragraph(fmt_inline(s), STYLES["BodyVI"]))
            elif s.startswith("- ") or s.startswith("* "):
                story.append(Paragraph("• " + fmt_inline(s[2:]), STYLES["BodyVI"]))
            else:
                story.append(Paragraph(fmt_inline(s), STYLES["BodyVI"]))
        if tbl_buf:
            flush_table(story, tbl_buf)

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=15 * mm,
        rightMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
    )
    doc.build(story)
    print(f"Saved PDF: {pdf_path}")


def main():
    newman_results = load_newman_tc_results()
    build_excel(newman_results)
    render_markdown_to_pdf(
        [REPORTS_DIR / "HW06-REPORT.md", REPORTS_DIR / "BUG-REPORT.md", REPORTS_DIR / "CICD-REPORT.md"],
        PDF_DIR / "23120058_HW06_Main_Report.pdf",
    )
    render_markdown_to_pdf([REPORTS_DIR / "AI-AUDIT-REPORT.md"], PDF_DIR / "23120058_HW06_AI_Audit_Report.pdf")
    render_markdown_to_pdf([REPORTS_DIR / "AI-CRITIQUE.md"], PDF_DIR / "23120058_HW06_AI_Critique.pdf")


if __name__ == "__main__":
    main()
