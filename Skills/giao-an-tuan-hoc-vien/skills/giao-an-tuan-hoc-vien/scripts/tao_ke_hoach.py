#!/usr/bin/env python3
"""JSON -> Word BẢN NHÁP kế hoạch tuần (3 phần + ô phê duyệt). Bản chính thức: xuat_chinh_thuc.py."""
import argparse, json, sys
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from bai_hoc import danh_sach, quyet_dinh

CAN = ["muc_tieu", "buoi", "bai_tap", "checklist"]

def shade(c):
    e = OxmlElement("w:shd")
    for k, v in (("val", "clear"), ("color", "auto"), ("fill", "DCE6F1")): e.set(qn("w:" + k), v)
    c._tc.get_or_add_tcPr().append(e)

def bang(doc, head, rows, widths):
    t = doc.add_table(rows=1, cols=len(head)); t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    for g, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths): g.set(qn("w:w"), str(int(w * 567)))
    for i, row in enumerate([head] + rows):
        r = t.rows[0] if i == 0 else t.add_row()
        r._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for c, v, w in zip(r.cells, row, widths):
            c.width = Cm(w); p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            x = p.add_run(str(v)); x.font.size = Pt(10); x.bold = i == 0
            if i == 0: shade(c)
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(2); p.paragraph_format.line_spacing = Pt(6)

def ds_dong(doc, items):
    for i in items: doc.add_paragraph(i, style="List Bullet").paragraph_format.space_after = Pt(1)

def kv(doc, k, v):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(3)
    p.add_run(k + ": ").bold = True; p.add_run(str(v))

def main():
    a = argparse.ArgumentParser(); a.add_argument("json"); a.add_argument("--out", required=True); a = a.parse_args()
    d = json.load(open(a.json, encoding="utf-8"))
    ds, trung = danh_sach(d["nguon_bai"])
    soan, chua, loi = [], [], []
    for h in d["hoc_vien"]:
        if h.get("trang_thai_hv", "Đang học") != "Đang học": continue
        loai, bai, so_tuan, ly_do = quyet_dinh(h, ds, d.get("anh_xa", {}))
        if not loai: chua.append([h["ma"], h["ten"], ly_do]); continue
        h.update(loai=loai, bai=bai, so_tuan=so_tuan, ly_do=ly_do)
        loi += [f"{h['ma']}: thiếu '{k}'" for k in CAN if not h.get(k)]
        co = {b.get("tuan", 1) for b in h.get("buoi", [])}
        if co != set(range(1, so_tuan + 1)): loi.append(f"{h['ma']}: cần buổi cho đúng {so_tuan} tuần, đang có tuần {sorted(co)}")
        for b in h.get("buoi", []):
            s = sum(p for p, _ in b["hoat_dong"])
            if s != h.get("thoi_luong"): loi.append(f"{h['ma']} {b['ngay']}: tổng {s} phút, cần {h.get('thoi_luong')}")
        soan.append(h)
    if loi: sys.exit("LỖI DỮ LIỆU:\n" + "\n".join(loi))

    nhan = "BẢN NHÁP - CHỜ GIÁO VIÊN PHÊ DUYỆT"
    doc = Document(); s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(1.8)
    for n, z in (("Normal", 11), ("Title", 20), ("Heading 1", 15), ("Heading 2", 12)):
        st = doc.styles[n]; st.font.name = "Arial"; st.font.size = Pt(z)
        rf = st.element.get_or_add_rPr().get_or_add_rFonts()
        for k in list(rf.attrib):
            if "Theme" in k: del rf.attrib[k]
        for k in ("ascii", "hAnsi", "eastAsia", "cs"): rf.set(qn("w:" + k), "Arial")
        if n != "Normal": st.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    s.header.paragraphs[0].add_run(f"{nhan}  |  Tuần {d['tuan']}").font.size = Pt(9)

    doc.add_paragraph("Kế hoạch bài giảng tuần theo học viên", style="Title")
    kv(doc, "Tuần", d["tuan"])
    doc.add_heading("Tổng hợp", 2)
    if soan:
        bang(doc, ["Mã HV", "Họ tên", "GV", "Bài học tuần tới", "Số tuần"],
             [[h["ma"], h["ten"], h["gv"], h["bai"], h["so_tuan"]] for h in soan], [1.8, 3, 1.8, 9.2, 1.6])
    cuoi = []   # phần chỉ có trong bản nháp
    if chua: cuoi.append("chua")
    ghi = list(d.get("can_xac_nhan", [])) + ([f"Tên tài liệu trùng trong nguồn, tính là 1 bài: {'; '.join(trung)}"] if trung else [])
    if chua or ghi or d.get("nguon"):
        doc.add_heading("Ghi chú bản nháp", 2)
        if chua:
            doc.add_paragraph("Chưa soạn được:")
            bang(doc, ["Mã HV", "Họ tên", "Lý do"], chua, [1.8, 3, 12.6])
        ds_dong(doc, ghi); ds_dong(doc, d.get("nguon", []))

    for h in soan:
        x = doc.add_heading(f"{h['ma']} - {h['ten']}", 1); x.paragraph_format.page_break_before = True
        doc.add_paragraph(f"Piano  |  {h.get('trinh_do','')}  |  {h['gv']}  |  {h.get('lich','')}  |  {h['thoi_luong']} phút/buổi")
        doc.add_heading("1. Tiến độ gần nhất", 2)
        t = h["tien_do"]
        bang(doc, ["Ngày", "Mã HV", "Bài đã học", "% hoàn thành", "Nội dung đã hoàn thành tốt", "Nội dung cần cải thiện"],
             [[t.get("ngay", ""), h["ma"], t.get("bai", ""), t.get("pct", ""), t.get("tot", ""), t.get("cai_thien", "")]],
             [2.3, 1.6, 4.4, 2, 3.6, 3.5])
        doc.add_heading("2. Kế hoạch tuần tiếp theo", 2)
        kv(doc, "Bài học", h["bai"]); kv(doc, "Quy tắc áp dụng", h["ly_do"])
        kv(doc, "Mục tiêu", ""); ds_dong(doc, h["muc_tieu"])
        for b in h["buoi"]:
            nhan_tuan = f"Tuần {b.get('tuan', 1)}/{h['so_tuan']} - " if h["so_tuan"] > 1 else ""
            bang(doc, ["Phút", nhan_tuan + b["ngay"]], b["hoat_dong"], [1.5, 15.9])
        kv(doc, "Bài tập ở nhà", ""); ds_dong(doc, h["bai_tap"])
        if h.get("de_hon"): kv(doc, "Nếu quá khó", h["de_hon"])
        if h.get("kho_hon"): kv(doc, "Nếu quá dễ", h["kho_hon"])
        doc.add_heading("3. Checklist đánh giá (đề xuất)", 2)
        bang(doc, ["Kỹ năng", "Tiêu chí đạt", "Đạt", "Chưa đạt"], [[k, v, "☐", "☐"] for k, v in h["checklist"]], [4, 10, 1.4, 2])
        doc.add_heading("Giáo viên phê duyệt", 2)
        if h.get("can_xac_nhan"): ds_dong(doc, ["Cần xác nhận: " + c for c in h["can_xac_nhan"]])
        bang(doc, ["Quyết định", "Nội dung cần sửa", "Người duyệt"], [["☐ Duyệt   ☐ Cần sửa", "", ""]], [5, 8.4, 4])
    doc.save(a.out)
    print(f"Đã tạo {a.out}: {len(soan)} học viên, chưa soạn được {len(chua)}")
    for c in chua: print(" -", c[0], c[2])

if __name__ == "__main__": main()
