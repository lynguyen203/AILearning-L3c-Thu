#!/usr/bin/env python3
"""Thứ tự bài học (A-Z tiếng Việt) và quy tắc chọn bài theo % hoàn thành.
Dùng: python3 bai_hoc.py du_lieu.json   -> in thứ tự bài và quyết định cho từng học viên."""
import json, re, sys, unicodedata

CHU = "aăâbcdđeêfghijklmnoôơpqrstuưvwxyz"
DAU_CHU = {"\u0306", "\u0302", "\u031b"}                 # ă, â/ê/ô, ơ/ư
THANH = ["\u0300", "\u0309", "\u0303", "\u0301", "\u0323"]  # huyền hỏi ngã sắc nặng
DUOI = re.compile(r"\.(pdf|jpe?g|png|docx?|pptx?)$", re.I)

def ten_bai(title):
    """Tên bài = tên tài liệu, bỏ đuôi file và khoảng trắng thừa."""
    return " ".join(DUOI.sub("", unicodedata.normalize("NFC", title).strip()).split())

def khoa(s):
    chinh, phu = [], []
    for ch in unicodedata.normalize("NFC", s).lower():
        d = unicodedata.normalize("NFD", ch)
        goc = unicodedata.normalize("NFC", d[0] + "".join(c for c in d[1:] if c in DAU_CHU))
        phu.append(next((THANH.index(c) + 1 for c in d if c in THANH), 0))
        if goc in CHU: chinh.append((2, CHU.index(goc)))
        elif goc.isdigit(): chinh.append((1, int(goc)))
        else: chinh.append((0, ord(goc[0])))
    return chinh, phu

def danh_sach(nguon_bai):
    """Danh sách tên bài đã sắp A-Z. Trả thêm các tên bị trùng (chỉ giữ 1 lần)."""
    ten = [ten_bai(x["title"] if isinstance(x, dict) else x) for x in nguon_bai]
    trung = sorted({t for t in ten if ten.count(t) > 1}, key=khoa)
    return sorted(set(ten), key=khoa), trung

def quyet_dinh(h, ds, anh_xa):
    """Trả (loai, bai, so_tuan, ly_do). loai None = chưa soạn được."""
    td = h.get("tien_do") or {}
    if not td.get("bai"): return None, None, 0, "Chưa có dữ liệu tiến độ."
    pct = td.get("pct")
    if pct in (None, ""): return None, None, 0, "Dòng tiến độ mới nhất chưa có % hoàn thành: GV cập nhật."
    pct = float(pct)
    goc = " ".join(str(td["bai"]).split())
    bai = ten_bai(anh_xa.get(goc, goc))
    if bai not in ds and h.get("bat_dau"):
        return "moi", ds[0], 1, f"Bài '{goc}' không có trong học liệu: GV chọn bắt đầu từ bài số 1."
    if bai not in ds:
        return None, None, 0, f"Bài '{goc}' không có trong nguồn học liệu: GV chỉ định bài tương ứng (anh_xa)."
    if pct >= 80:
        i = ds.index(bai) + 1
        if i == len(ds): return None, None, 0, "Đã tới bài cuối trong nguồn học liệu."
        return "moi", ds[i], 1, f"Bài '{bai}' đạt {pct:g}% (>= 80%): học viên tự ôn, học bài tiếp theo."
    if pct > 50: return "hoan_thien", bai, 1, f"Đạt {pct:g}% (>50% và <80%): hoàn thiện nốt phần còn lại."
    if pct < 50: return "hoc_lai", bai, 2, f"Đạt {pct:g}% (<50%): tiếp tục bài này trong 2 tuần."
    chon = h.get("chon_50")
    if chon in (1, 2): return ("hoan_thien" if chon == 1 else "hoc_lai"), bai, chon, f"Đạt đúng 50%: GV chọn {chon} tuần."
    return None, None, 0, "Đạt đúng 50%: quy tắc không nêu, GV chọn 1 hay 2 tuần (chon_50)."

if __name__ == "__main__":
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    ds, trung = danh_sach(d["nguon_bai"])
    print(f"{len(ds)} bài (A-Z):"); [print(f"{i:3}. {t}") for i, t in enumerate(ds, 1)]
    if trung: print("Tên trùng:", "; ".join(trung))
    for h in d.get("hoc_vien", []):
        loai, bai, n, ly_do = quyet_dinh(h, ds, d.get("anh_xa", {}))
        print(h["ma"], "|", loai, "|", bai, "|", n, "tuần |", ly_do)
