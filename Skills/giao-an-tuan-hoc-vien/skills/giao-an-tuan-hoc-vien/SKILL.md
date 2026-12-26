---
name: "giao-an-tuan-hoc-vien"
description: "Soạn kế hoạch bài giảng tuần theo từng học viên lớp Piano từ file tiến độ và thư mục học liệu trên Drive: BẢN NHÁP Word 3 phần, giáo viên sửa và phê duyệt, rồi xuất PDF chính thức và ghi dòng mới cho 05_TienDo. Dùng khi người dùng nói: soạn giáo án, kế hoạch bài giảng, bài học tuần tới, bài tập cho HV_xx, checklist đánh giá, hoặc báo duyệt/sửa một kế hoạch tuần đã soạn."
---

# Kế hoạch bài giảng tuần theo học viên

## Nguồn (chỉ đọc hai nơi này)
| Nguồn | Nội dung |
|---|---|
| Thư mục Drive "Piano class" | File quản lý (QuanLy_LopPiano_CotNhom.xlsx nếu mới hơn QuanLy_LopPiano.xlsx) và NghiLe_LopPiano |
| Thư mục học liệu https://drive.google.com/drive/folders/1as_twSRMqXvbO4eSZ0zO0Z0APeNU6XcZ | Tên tài liệu là tên bài học |

Mỗi lần đọc, liệt kê tên file, thư mục, ngày sửa, liên kết. Đọc lại cả hai nguồn mỗi tuần (lấy hết các trang kết quả).

## Quy tắc chọn bài (theo dòng mới nhất của học viên trong 05_TienDo)
| % hoàn thành | Kế hoạch |
|---|---|
| >= 80 | Học viên tự ôn luyện bài đó; lên lớp học bài tiếp theo trong học liệu |
| > 50 và < 80 | Tuần tiếp theo hoàn thiện nốt phần còn lại của bài đó |
| < 50 | Tiếp tục bài đó trong 2 tuần tiếp theo (soạn đủ buổi cho cả 2 tuần) |
| = 50 | Quy tắc không nêu: hỏi giáo viên, không tự chọn |

- Thứ tự bài: tên tài liệu A-Z theo bảng chữ cái tiếng Việt (bỏ đuôi file). Tên trùng tính là 1 bài và phải báo.
- Tên bài trong 05_TienDo không có trong học liệu: không đoán. Hỏi giáo viên bài tương ứng, ghi vào `anh_xa`; nếu giáo viên chọn bắt đầu từ bài số 1 thì đặt `"bat_dau": true` cho học viên đó.
- Dòng mới nhất chưa có %: nhắc giáo viên cập nhật, chưa soạn cho học viên đó.
- Không có dữ liệu tiến độ: ghi "chưa có dữ liệu".

## Quy tắc chung
- Chỉ học viên Trạng thái "Đang học"; không soạn cho học viên đã nghỉ học.
- Không sửa, xóa file có sẵn. Kết quả là file mới. Không gửi cho học viên/phụ huynh.
- Phần 1 chép nguyên văn. Phần 2 và 3 là đề xuất; mục tiêu ghi để giáo viên duyệt.
- Không hỏi dồn trước khi làm: soạn phần đủ dữ liệu, gom điểm thiếu vào ghi chú bản nháp.

## Các bước soạn bản nháp
1. Tuần cần soạn: Thứ 2 đến Thứ 7. Buổi lấy từ 04_ThoiKhoaBieu, áp đổi lịch trong 06_DangKyNghi, bỏ ngày trong NghiLe_LopPiano.
2. Liệt kê thư mục học liệu, ghi `nguon_bai` và `hoc_vien` (kèm `tien_do`) vào JSON.
3. Chạy `python3 scripts/bai_hoc.py du_lieu.json` để lấy bài và số tuần. Không tự tính tay.
4. ĐỌC nội dung tài liệu của từng bài được chọn, rồi soạn mục tiêu, hoạt động (tổng đúng bằng Thời lượng), bài tập, checklist bám theo tài liệu đó. Không đọc được thì báo, không soạn theo tên bài.
5. `python3 scripts/tao_ke_hoach.py du_lieu.json --out KeHoachTuan_<Thứ 2>_BanNhap.docx`, xem lại bản PDF thử, đưa file Word cho giáo viên.

## Phê duyệt và bản chính thức
1. Giáo viên sửa trực tiếp file Word và gửi lại. Duyệt bằng cách đổi ô thành "☒ Duyệt" trong file, hoặc nói rõ mã học viên được duyệt. "Ổn đấy" cho một học viên không phải duyệt cả lớp.
2. Khi giáo viên xác nhận, chạy ngay trên FILE GIÁO VIÊN GỬI LẠI (không dựng lại từ JSON):
   `python3 scripts/xuat_chinh_thuc.py <file.docx> --nguon du_lieu.json --thu-muc ra [--duyet HV_01,..] --nguoi-duyet <Mã GV> [--ngay YYYY-MM-DD] [--xlsx <file quản lý>]`
3. Script xuất PDF chính thức và tạo dòng cho 05_TienDo: Ngày = ngày duyệt, Mã HV, Bài đã học = tên tài liệu; % và hai cột nội dung để trống.
4. Ghi vào 05_TienDo: có file xlsx trên máy thì dùng `--xlsx` (ra bản sao đã thêm dòng). Không có thì giao file CSV để giáo viên dán. Chỉ nói "đã ghi lên Drive" khi thật sự đã ghi; công cụ Drive không sửa được ô trong file có sẵn thì nói rõ.
5. Tuần sau: giáo viên điền %, nội dung vào 05_TienDo rồi yêu cầu soạn lại.

## Mẫu JSON
```json
{"tuan":"28/12/2026 - 02/01/2027","nguon":["tên | thư mục | ngày sửa | link"],"can_xac_nhan":[],
 "nguon_bai":[{"title":"Viết tên quãng.pdf"}],"anh_xa":{"<tên trong 05_TienDo>":"<tên tài liệu>"},
 "hoc_vien":[{"ma":"HV_01","ten":"","gv":"GV_01","trinh_do":"","lich":"","thoi_luong":90,"trang_thai_hv":"Đang học",
  "tien_do":{"ngay":"","bai":"","pct":62,"tot":"","cai_thien":""},"chon_50":null,
  "muc_tieu":[""],"buoi":[{"tuan":1,"ngay":"Thứ 2, 28/12","hoat_dong":[[90,"..."]]}],
  "bai_tap":[""],"checklist":[["Kỹ năng","Tiêu chí đạt"]],"de_hon":"","kho_hon":"","can_xac_nhan":[]}]}
```

## References
| File | Đọc khi |
|---|---|
| `references/bo-cuc-ke-hoach-tuan.md` | Soạn hoặc sửa kế hoạch tuần |
| `references/bo-cuc-giao-an-buoi.md` | Giáo viên cần giáo án chi tiết một buổi |
