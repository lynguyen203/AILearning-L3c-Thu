#!/usr/bin/env python3
"""JSON -> Word kế hoạch tuần. Mặc định: bản nháp. --chinh-thuc: chỉ học viên đã duyệt."""
import argparse, json, sys
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY = RGBColor(0x1F, 0x3A, 0x5F)
W = 17.4
CAN = ["ma","ten","gv","nhac_cu","trinh_do","lich","thoi_luong","tien_do","do_kho","ly_do",
       "muc_tieu","buoi","bai_tap","checklist","de_hon","kho_hon"]

def kiem_tra(d):
    loi = []
    for h in d["hoc_vien"]:
        t = h.get("ma", "?")
        loi += [f"{t}: thiếu '{k}'" for k in CAN if not h.get(k)]
        for b in h.get("buoi", []):
            s = sum(p for p, _ in b["hoat_dong"])
            if s != h.get("thoi_luong"):
                loi.append(f"{t} {b['ngay']}: tổng {s} phút, cần {h.get('thoi_luong')}")
        if h.get("do_kho") not in ("Giảm", "Giữ", "Tăng"):
            loi.append(f"{t}: do_kho không hợp lệ")
        tt = h.get("trang_thai", "Nháp")
        if tt not in ("Nháp", "Cần sửa", "Duyệt"):
            loi.append(f"{t}: trang_thai không hợp lệ")
        if tt == "Duyệt" and not (h.get("nguoi_duyet") and h.get("ngay_duyet")):
            loi.append(f"{t}: Duyệt nhưng thiếu nguoi_duyet/ngay_duyet")
    return loi

def shade(c, color):
    e = OxmlElement("w:shd")
    for k, v in (("val", "clear"), ("color", "auto"), ("fill", color)): e.set(qn("w:" + k), v)
    c._tc.get_or_add_tcPr().append(e)

def bang(doc, head, rows, widths):
    t = doc.add_table(rows=1, cols=len(head)); t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    for c, w in zip(t.columns, widths): c.width = Cm(w)
    def fill(row, vals, hd=False):
        e = OxmlElement("w:cantSplit"); row._tr.get_or_add_trPr().append(e)
        for c, v, w in zip(row.cells, vals, widths):
            c.width = Cm(w); p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(v)); r.font.size = Pt(10); r.bold = hd
            if hd: shade(c, "DCE6F1")
    fill(t.rows[0], head, True)
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for r in rows: fill(t.add_row(), r)
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = Pt(6)

def ds(doc, items):
    for i in items:
        doc.add_paragraph(i, style="List Bullet").paragraph_format.space_after = Pt(1)

def kv(doc, k, v):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(3)
    p.add_run(k + ": ").bold = True; p.add_run(v)

def main():
    a = argparse.ArgumentParser(); a.add_argument("json"); a.add_argument("--out", required=True)
    a.add_argument("--chinh-thuc", action="store_true"); a = a.parse_args()
    d = json.load(open(a.json, encoding="utf-8"))
    loi = kiem_tra(d)
    if loi: sys.exit("LỖI DỮ LIỆU:\n" + "\n".join(loi))
    hv = d["hoc_vien"]
    if a.chinh_thuc:
        bo = [h["ma"] for h in hv if h.get("trang_thai") != "Duyệt"]
        hv = [h for h in hv if h.get("trang_thai") == "Duyệt"]
        if bo: print("CHƯA DUYỆT, không đưa vào bản chính thức:", ", ".join(bo))
        if not hv: sys.exit("DỪNG: chưa có học viên nào được duyệt.")
    nhan = "BẢN CHÍNH THỨC" if a.chinh_thuc else "BẢN NHÁP - CHỜ GIÁO VIÊN PHÊ DUYỆT"

    doc = Document(); s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(1.8); s.top_margin = s.bottom_margin = Cm(1.8)
    for n, z in (("Normal", 11), ("Title", 20), ("Heading 1", 15), ("Heading 2", 12)):
        st = doc.styles[n]; st.font.name = "Arial"; st.font.size = Pt(z)
        rf = st.element.get_or_add_rPr().get_or_add_rFonts()
        for k in list(rf.attrib):
            if "Theme" in k: del rf.attrib[k]
        for k in ("ascii", "hAnsi", "eastAsia", "cs"): rf.set(qn("w:" + k), "Arial")
        if n != "Normal": st.font.color.rgb = NAVY
    doc.styles["Heading 1"].paragraph_format.space_before = Pt(0)
    doc.styles["Heading 2"].paragraph_format.space_before = Pt(8)
    doc.styles["Heading 2"].paragraph_format.space_after = Pt(3)
    s.header.paragraphs[0].add_run(f"{nhan}  |  Tuần {d['tuan']}").font.size = Pt(9)

    doc.add_paragraph("Kế hoạch bài giảng tuần theo học viên", style="Title")
    kv(doc, "Tuần", d["tuan"]); kv(doc, "Trạng thái", nhan)
    if not a.chinh_thuc: ds(doc, d.get("ghi_chu", []))
    doc.add_heading("Tổng hợp", 2)
    if a.chinh_thuc:
        bang(doc, ["Mã HV","Họ tên","GV","Trình độ","Số buổi","Người duyệt","Ngày duyệt"],
             [[h["ma"],h["ten"],h["gv"],h["trinh_do"],len(h["buoi"]),h["nguoi_duyet"],h["ngay_duyet"]] for h in hv],
             [2,3.6,2,2.4,2,2.6,2.8])
    else:
        bang(doc, ["Mã HV","Họ tên","GV","Trình độ","Bài gần nhất","%","Độ khó","Buổi","GV duyệt"],
             [[h["ma"],h["ten"],h["gv"],h["trinh_do"],h["tien_do"][-1][1],h["tien_do"][-1][2],h["do_kho"],
               len(h["buoi"]),"☐" if h.get("trang_thai","Nháp")!="Duyệt" else "☑"] for h in hv],
             [1.7,2.6,1.6,1.9,4.2,1.1,1.5,1.2,1.6])
        if d.get("can_xac_nhan"):
            doc.add_heading("Điểm cần xác nhận / Dữ liệu thiếu (chung)", 2); ds(doc, d["can_xac_nhan"])
        if d.get("nguon"):
            doc.add_heading("File đã đọc", 2); ds(doc, d["nguon"])

    for h in hv:
        x = doc.add_heading(f"{h['ma']} - {h['ten']}", 1); x.paragraph_format.page_break_before = True
        p = doc.add_paragraph(f"{h['nhac_cu']}  |  {h['trinh_do']}  |  {h['gv']}  |  {h['lich']}  |  {h['thoi_luong']} phút/buổi")
        p.paragraph_format.space_after = Pt(2)
        doc.add_heading("A. Dữ liệu tuần trước", 2)
        bang(doc, ["Ngày","Bài đã học","% hoàn thành","Đã hoàn thành tốt","Cần cải thiện"], h["tien_do"], [2.2,4.4,2.2,4.3,4.3])
        doc.add_heading("B. Kế hoạch tuần" + ("" if a.chinh_thuc else " (đề xuất)"), 2)
        kv(doc, "Độ khó", f"{h['do_kho']}. {h['ly_do']}")
        kv(doc, "Mục tiêu", ""); ds(doc, h["muc_tieu"])
        for b in h["buoi"]:
            bang(doc, ["Phút", b["ngay"]], b["hoat_dong"], [1.5, W - 1.5])
        kv(doc, "Bài tập ở nhà", ""); ds(doc, h["bai_tap"])
        kv(doc, "Nếu quá khó", h["de_hon"]); kv(doc, "Nếu quá dễ", h["kho_hon"])
        doc.add_heading("C. Checklist đánh giá kỹ năng", 2)
        bang(doc, ["Kỹ năng","Tiêu chí đạt","Đạt","Chưa đạt"], [[k,t,"☐","☐"] for k,t in h["checklist"]], [4,10,1.4,2])
        if a.chinh_thuc:
            kv(doc, "Phê duyệt", f"{h['nguoi_duyet']}, {h['ngay_duyet']}")
        else:
            doc.add_heading("D. Giáo viên phê duyệt", 2)
            if h.get("can_xac_nhan"): ds(doc, ["Cần xác nhận: " + c for c in h["can_xac_nhan"]])
            bang(doc, ["Quyết định","Nội dung cần sửa","Người duyệt / Ngày"], [["☐ Duyệt   ☐ Cần sửa","",""]], [5,7.4,5])
    doc.save(a.out); print(f"Đã tạo {a.out}: {len(hv)} học viên, {nhan}")

if __name__ == "__main__": main()
