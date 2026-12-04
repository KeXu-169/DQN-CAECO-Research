# -*- coding: utf-8 -*-
"""Tao file 'NOI_DUNG_CAN_DAN_Manuscript.docx' - tai lieu THAM KHAO de nguoi dung
tu copy/paste tung phan vao file goc 9024cdfb-Manuscript-v2.docx.
Dung lai dung noi dung (da sua) tu manuscript/build.py bang cach exec phan
sinh noi dung cua no voi cac ham h1/h2/h3/para/fig_img/table_ duoc redirect
sang 1 document moi, co chen them dong huong dan truoc moi heading."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

FIG = "../analysis_code/figures"
SVG2 = "../figures_architecture"
KLTN = "../figures_architecture"  # not referenced elsewhere in build.py; kept as a harmless fallback
OUT = "/mnt/user-data/outputs/NOI_DUNG_CAN_DAN_Manuscript_tu_3.2.docx"

g = Document()
GREY = RGBColor(0x80, 0x00, 0x00)

def note(text):
    p = g.add_paragraph()
    r = p.add_run("→ " + text)
    r.italic = True
    r.font.color.rgb = GREY
    r.font.size = Pt(10)
    return p

def h1(text):
    g.add_page_break()
    note(f'Tạo Heading 1 trong file gốc với đúng tiêu đề "{text}" (nếu mục này đã có sẵn trong file gốc thì bỏ qua, chỉ cần các Heading 2/3 bên dưới).')
    p = g.add_paragraph(); p.style = g.styles["Heading 1"]; p.add_run(text)
    return p

def h2(text):
    note(f'Tạo Heading 2 với đúng tiêu đề "{text}" trong file gốc, rồi dán toàn bộ nội dung bên dưới (đến mục kế tiếp) vào đó.')
    p = g.add_paragraph(); p.style = g.styles["Heading 2"]; p.add_run(text)
    return p

def h3(text):
    note(f'Tạo Heading 3 với đúng tiêu đề "{text}".')
    p = g.add_paragraph(); p.style = g.styles["Heading 3"]; p.add_run(text)
    return p

def para(text):
    p = g.add_paragraph(text)
    return p

def fig_img(path, caption, width_cm=15.5):
    note("Chèn hình dưới đây (Insert > Pictures), đặt ngay sau đoạn văn ở trên, rồi Insert Caption với đúng chữ in nghiêng bên dưới hình.")
    p = g.add_paragraph(); run = p.add_run(); run.add_picture(path, width=Cm(width_cm))
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c = g.add_paragraph(caption); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.runs[0].italic = True
    return c

def _set_table_borders(t):
    tbl = t._tbl
    tblPr = tbl.tblPr
    borders = tblPr.find(qn("w:tblBorders"))
    if borders is None:
        borders = tblPr.makeelement(qn("w:tblBorders"), {})
        tblPr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = borders.makeelement(qn(f"w:{edge}"), {
            qn("w:val"): "single", qn("w:sz"): "4", qn("w:space"): "0", qn("w:color"): "999999"})
        borders.append(el)

def table_(caption, header, rows, widths=None):
    note("Chèn bảng dưới đây (Insert > Table), đặt caption đúng chữ in nghiêng ở trên bảng.")
    cap = g.add_paragraph(caption); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER; cap.runs[0].italic = True
    t = g.add_table(rows=1, cols=len(header))
    try: t.style = "Table Grid"
    except KeyError: t.style = "Normal Table"
    _set_table_borders(t)
    for i, htext in enumerate(header):
        c = t.rows[0].cells[i]; c.text = htext
        c.paragraphs[0].runs[0].bold = True
    for r in rows:
        cells = t.add_row().cells
        for i, v in enumerate(r):
            cells[i].text = str(v)
    for row in t.rows:
        for j, c in enumerate(row.cells):
            if widths: c.width = Cm(widths[j])
            for pp in c.paragraphs:
                pp.paragraph_format.space_after = Pt(2)
                for rr in pp.runs: rr.font.size = Pt(10.5)
    g.add_paragraph()
    return t

# ---- trang bia ----
tt = g.add_paragraph(); tt.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = tt.add_run("TÀI LIỆU THAM KHẢO — NỘI DUNG CẦN DÁN VÀO Manuscript-v2.docx")
r.bold = True; r.font.size = Pt(16)
sub = g.add_paragraph(); sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sr = sub.add_run("Đây KHÔNG phải bản nộp. Đây là nội dung tham khảo (đã kiểm chứng số liệu) để bạn tự đọc, hiểu, "
                 "rồi tự tay gõ/copy vào đúng mục trong file gốc của thầy (9024cdfb-Manuscript-v2.docx). "
                 "Mỗi khối nội dung có dòng chỉ dẫn màu đỏ phía trên nói rõ dán vào đâu. Bắt đầu từ Mục 3.2 "
                 "(Mục 3.1 đã xử lý riêng bằng ảnh infographic mới).")
sr.italic = True
warn = g.add_paragraph()
wr = warn.add_run("CHƯA SỬA trong bản này (xem chi tiết trong tài liệu \"doi-chieu-khung-thay-vs-ban-soan\" "
                   "trong project): (1) Figure 3 và Figure 4 vẫn đang gộp làm một, thầy yêu cầu tách riêng; "
                   "(2) tên nhóm thực nghiệm vẫn là A1-A6/B1-B6 (nội bộ), chưa đổi sang đúng A1-A4/B của thầy; "
                   "(3) số thứ tự bảng (Table) chưa khớp đúng Table 2-10 thầy đã đặt. Nếu muốn sửa 3 chỗ này "
                   "trước khi copy, báo lại trước khi bạn bắt đầu dán, để khỏi phải làm lại.")
wr.italic = True; wr.bold = True; wr.font.color.rgb = GREY
g.add_page_break()

print("scaffold ready (content-pack mode)")

_src = open("build.py").read().split('print("scaffold ready, cut at:", cut_from.text)', 1)[1]
_src = _src.split('# ---- append reference used in Section 4.6', 1)[0]
_src = _src.split('h2("3.2. Agricultural Risk-State Estimation at the Edge")', 1)[1]
_src = 'h2("3.2. Agricultural Risk-State Estimation at the Edge")' + _src
note('Mục 3.1 (kiến trúc 3 lớp) đã xử lý riêng — dùng ảnh infographic mới gửi kèm văn bản mô tả 3 lớp đã thống nhất, không lặp lại ở đây. Bắt đầu từ 3.2:')
exec(compile(_src, "build.py", "exec"))

note('Thêm vào CUỐI danh sách tài liệu tham khảo hiện có (sau mục [10]), đánh số [11]:')
g.add_paragraph("11. Agarwal, R., Schwarzer, M., Castro, P. S., Courville, A. C., & Bellemare, M. (2021). "
                 "Deep Reinforcement Learning at the Edge of the Statistical Precipice. Advances in Neural "
                 "Information Processing Systems, 34, 29304–29320.")

g.save(OUT)
print("saved", OUT)
