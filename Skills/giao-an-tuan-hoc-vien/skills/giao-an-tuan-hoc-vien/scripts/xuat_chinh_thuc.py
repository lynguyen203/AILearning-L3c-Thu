#!/usr/bin/env python3
"""Từ file Word GIÁO VIÊN ĐÃ SỬA: chỉ lấy học viên được duyệt -> Word + PDF chính thức, và dòng mới cho 05_TienDo.
Dùng: python3 xuat_chinh_thuc.py nhap_da_sua.docx --nguon du_lieu.json --thu-muc ra [--duyet HV_01,HV_02]
      [--nguoi-duyet GV_01] [--ngay YYYY-MM-DD] [--xlsx QuanLy.xlsx]"""
import argparse, csv, datetime, json, os, re, subprocess, sys
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.oxml.ns import qn
from bai_hoc import danh_sach, ten_bai

COT = ["Ngày", "Mã HV", "Bài đã học", "% hoàn thành", "Nội dung đã hoàn thành tốt", "Nội dung cần cải thiện"]
TICK = re.compile(r"(☒|☑|✓|✔|\[x\]|\bx)\s*Duyệt", re.I)
SUA = re.compile(r"(☒|☑|✓|✔|\[x\]|\bx)\s*Cần sửa", re.I)

def khoi(doc, el):
    return Paragraph(el, doc._body) if el.tag == qn("w:p") else Table(el, doc._body) if el.tag == qn("w:tbl") else None

def main():
    a = argparse.ArgumentParser(); a.add_argument("docx"); a.add_argument("--nguon", required=True)
    a.add_argument("--thu-muc", required=True); a.add_argument("--duyet", default=""); a.add_argument("--nguoi-duyet", default="")
    a.add_argument("--ngay", default=datetime.date.today().isoformat()); a.add_argument("--xlsx"); a = a.parse_args()
    datetime.date.fromisoformat(a.ngay)
    ds, _ = danh_sach(json.load(open(a.nguon, encoding="utf-8"))["nguon_bai"])
    chi_dinh = {x.strip() for x in a.duyet.split(",") if x.strip()}
    doc = Document(a.docx); body = doc.element.body
    phan, hien = {}, None
    for el in list(body):
        if el.tag == qn("w:sectPr"): continue
        b = khoi(doc, el)
        if isinstance(b, Paragraph) and b.style.name == "Heading 1":
            m = re.match(r"(HV_\d+)", b.text); hien = m.group(1) if m else None
            if hien: phan[hien] = []
        if hien: phan[hien].append(el)
    if chi_dinh - set(phan): sys.exit("DỪNG: không có trong file: " + ", ".join(sorted(chi_dinh - set(phan))))

    duyet, bo, loi = {}, [], []
    for ma, els in phan.items():
        bai, gv, o, i_duyet = "", a.nguoi_duyet, None, None
        for i, el in enumerate(els):
            b = khoi(doc, el)
            if isinstance(b, Paragraph):
                if b.text.startswith("Bài học:"): bai = ten_bai(b.text.split(":", 1)[1])
                if b.style.name == "Heading 2" and b.text == "Giáo viên phê duyệt": i_duyet = i
            elif b is not None and b.rows[0].cells[0].text == "Quyết định": o = b.rows[1].cells
        qd = o[0].text if o else ""
        if SUA.search(qd) or not (ma in chi_dinh or TICK.search(qd)): bo.append(ma); continue
        gv = (o[2].text.strip() if o else "") or gv
        if not gv: loi.append(f"{ma}: thiếu người duyệt (--nguoi-duyet)")
        if bai not in ds: loi.append(f"{ma}: 'Bài học: {bai}' không khớp tên tài liệu trong nguồn")
        if i_duyet is None: loi.append(f"{ma}: không tìm thấy mục phê duyệt, không sửa tiêu đề mục này")
        duyet[ma] = (bai, gv, i_duyet)
    if loi: sys.exit("LỖI:\n" + "\n".join(loi))
    if not duyet: sys.exit("DỪNG: chưa có học viên nào được duyệt.")

    for ma, els in phan.items():
        if ma in bo:
            for el in els: body.remove(el)
            continue
        bai, gv, i = duyet[ma]
        p = khoi(doc, els[i]); p.style = doc.styles["Normal"]; p.text = f"Phê duyệt: {gv}, ngày {a.ngay}"
        for el in els[i + 1:]: body.remove(el)
    # Trang đầu: bỏ ghi chú bản nháp, bỏ học viên chưa duyệt khỏi bảng tổng hợp
    xoa = False
    for el in list(body):
        b = khoi(doc, el)
        if isinstance(b, Paragraph):
            if b.style.name == "Heading 1": break
            if b.text == "Ghi chú bản nháp": xoa = True
        elif b is not None and not xoa and b.rows[0].cells[0].text == "Mã HV":
            for r in b.rows[1:]:
                if r.cells[0].text not in duyet: r._tr.getparent().remove(r._tr)
        if xoa: body.remove(el)
    for p in doc.sections[0].header.paragraphs:
        for r in p.runs: r.text = r.text.replace("BẢN NHÁP - CHỜ GIÁO VIÊN PHÊ DUYỆT", "BẢN CHÍNH THỨC")

    os.makedirs(a.thu_muc, exist_ok=True)
    goc = os.path.splitext(os.path.basename(a.docx))[0].replace("_BanNhap", "") + "_ChinhThuc"
    out = os.path.join(a.thu_muc, goc + ".docx")
    pdf = os.path.join(a.thu_muc, goc + ".pdf")
    if os.path.exists(pdf): sys.exit(f"DỪNG: đã có {pdf}; không ghi đè (tránh thêm trùng tiến độ).")
    doc.save(out)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", a.thu_muc, out], check=True, capture_output=True)
    if not os.path.exists(pdf): sys.exit("LỖI: không tạo được PDF, chưa thêm dòng tiến độ.")

    dong = [[a.ngay, ma, bai, "", "", ""] for ma, (bai, _, _) in duyet.items()]
    ra_csv = os.path.join(a.thu_muc, f"05_TienDo_them_{goc}.csv")
    with open(ra_csv, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(COT); w.writerows(dong)
    print("PDF:", pdf); print("Dòng tiến độ mới:", ra_csv)
    if a.xlsx:
        import openpyxl
        wb = openpyxl.load_workbook(a.xlsx); ws = wb["05_TienDo"]
        dau = [c.value for c in ws[1]][:6]
        if dau != COT: sys.exit(f"LỖI: cột 05_TienDo khác mẫu: {dau}")
        cuoi = max(r for r in range(1, ws.max_row + 1) if ws.cell(r, 2).value)
        for n, d in enumerate(dong, 1):
            for c, v in enumerate(d, 1):
                ws.cell(cuoi + n, c, datetime.date.fromisoformat(v) if c == 1 else (v or None))
            ws.cell(cuoi + n, 1).number_format = "yyyy-mm-dd"
        ra = os.path.join(a.thu_muc, os.path.splitext(os.path.basename(a.xlsx))[0] + f"_capnhat_{a.ngay}.xlsx")
        wb.save(ra); print("Bản sao đã thêm vào 05_TienDo:", ra)
    if bo: print("CHƯA DUYỆT, không đưa vào:", ", ".join(bo))

if __name__ == "__main__": main()
