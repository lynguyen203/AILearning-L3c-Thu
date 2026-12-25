---
name: "giao-an-tuan-hoc-vien"
description: "Soạn kế hoạch bài giảng tuần theo từng học viên nhạc cụ (nội dung, mục tiêu, bài tập, checklist kỹ năng, điều chỉnh độ khó) dạng BẢN NHÁP để giáo viên phê duyệt, rồi mới xuất bản chính thức. Dùng khi người dùng nói: soạn giáo án, kế hoạch bài giảng, bài học tuần tới, bài tập cho HV_xx, checklist đánh giá kỹ năng, hoặc báo duyệt/sửa một kế hoạch tuần đã soạn."
---

# Kế hoạch bài giảng tuần theo học viên

## Đầu vào
| Thông tin | Giáo viên nhập | Nếu không nhập, lấy từ Drive "Piano class" |
|---|---|---|
| Nhạc cụ | có | Piano (theo tên lớp) |
| Trình độ | có | 02_HocVien, cột Trình độ |
| Bài học tuần trước | có | 05_TienDo, cột Bài đã học |
| Kết quả luyện tập | có | 05_TienDo: % hoàn thành, Nội dung đã hoàn thành tốt, Nội dung cần cải thiện |
| Mục tiêu tuần tiếp theo | có | Không có trong file: đề xuất và ghi "GV cần xác nhận" |

Thông tin giáo viên nhập được ưu tiên hơn file. Nếu hai nguồn khác nhau, nêu khác biệt trong `can_xac_nhan`.
Không hỏi dồn trước khi làm: soạn phần đủ dữ liệu, gom điểm thiếu vào mục cần xác nhận.

## Quy tắc
- Chỉ đọc trong thư mục Drive "Piano class" (QuanLy_LopPiano_CotNhom.xlsx nếu mới hơn QuanLy_LopPiano.xlsx, và NghiLe_LopPiano). Mỗi lần đọc, liệt kê tên file, thư mục, ngày sửa, liên kết.
- Không sửa/xóa file hiện có. Kết quả luôn là file mới.
- Chỉ học viên Trạng thái "Đang học".
- Tách rõ phần A (dữ liệu, chép nguyên văn) và phần B (đề xuất của Claude). Không trình bày đề xuất như dữ liệu.
- Học viên không có dữ liệu tiến độ: ghi "chưa có dữ liệu", không soạn nội dung chi tiết, đưa vào danh sách cần giáo viên bổ sung.
- Không gửi cho học viên/phụ huynh. Không tự chuyển bản nháp thành chính thức.

## References
Đọc file tương ứng trước khi trình bày; không cần đọc hết.
| File | Đọc khi |
|---|---|
| `references/bo-cuc-ke-hoach-tuan.md` | Soạn hoặc sửa kế hoạch tuần (bước 4-6) |
| `references/bo-cuc-giao-an-buoi.md` | Giáo viên cần giáo án chi tiết một buổi, hoặc trình bày theo Công văn 5512 |
| `references/nguon-va-cap-nhat.md` | Thêm mẫu/hướng dẫn mới, hoặc cần dẫn nguồn, hoặc các mẫu khác nhau |

## Các bước
1. Xác định tuần cần soạn (Thứ 2 đến Thứ 7) và học viên. Tính các buổi từ 04_ThoiKhoaBieu, bỏ ngày trong NghiLe_LopPiano.
2. Không thực hiện giáo án cho học sinh có trạng thái đã nghỉ học. 
3. Lấy tiến độ của tuần gần nhất CÓ dữ liệu. Nếu đó không phải tuần liền trước, nói rõ.
4. Chọn mức độ khó (bảng dưới).
5. Soạn cho từng học viên: 2-3 mục tiêu quan sát được; nội dung từng buổi có số phút, tổng đúng bằng Thời lượng; bài tập ở nhà; checklist; phương án dễ hơn/khó hơn. Mọi "Nội dung cần cải thiện" trong tuần phải xuất hiện ở ít nhất một hoạt động và một dòng checklist.
6. Ghi JSON (mẫu bên dưới), chạy `python3 scripts/tao_ke_hoach.py du_lieu.json --out <file>.docx`. Script báo lỗi nếu sai tổng số phút hoặc thiếu mục.
7. Chuyển PDF/ảnh để xem lại, rồi đưa bản nháp cho giáo viên kèm danh sách điểm cần xác nhận.

## Mức độ khó 
Dựa trên % hoàn thành của buổi gần nhất:
| % | Mức | Cách điều chỉnh |
|---|---|---|
| < 60 | Giảm | Chia đoạn ngắn, tách tay, chậm, chưa sang nội dung mới |
| 60-84 | Giữ | Hoàn thiện bài hiện tại, tập trung nội dung cần cải thiện |
| >= 85 | Tăng | Hoàn thiện nhanh rồi mở nội dung mới do giáo viên chọn |
Nếu % và nhận xét mâu thuẫn (ví dụ 100% nhưng còn mục cần cải thiện), vẫn xử lý mục đó và nêu để giáo viên xác nhận.

## Phê duyệt và xuất bản chính thức
1. Mỗi học viên có `trang_thai`: "Nháp", "Cần sửa" hoặc "Duyệt". Mặc định "Nháp".
2. Chỉ đổi sang "Duyệt" khi giáo viên nói rõ học viên nào được duyệt; ghi `nguoi_duyet` (Mã GV) và `ngay_duyet`. "Ổn đấy" cho một học viên không phải duyệt cả lớp.
3. Giáo viên yêu cầu sửa: sửa JSON, đặt lại "Nháp", tạo lại bản nháp, chỉ tóm tắt phần thay đổi.
4. Khi được yêu cầu xuất chính thức: chạy thêm `--chinh-thuc`. Script chỉ xuất học viên đã duyệt và liệt kê học viên bị bỏ lại; báo danh sách này cho giáo viên.
5. Tên file: `KeHoachTuan_<YYYY-MM-DD thứ 2>_BanNhap.docx` / `..._ChinhThuc.docx`. Lưu lên Drive "Piano class" chỉ khi được đồng ý.

## Mẫu JSON
```json
{"tuan":"28/12/2026 - 02/01/2027","ghi_chu":["..."],"nguon":["tên file | thư mục | ngày sửa | link"],"can_xac_nhan":["..."],
 "hoc_vien":[{"ma":"HV_01","ten":"","gv":"GV_01","nhac_cu":"Piano","trinh_do":"Basic","lich":"Nhóm 1, 19h","thoi_luong":90,
  "tien_do":[["Ngày","Bài đã học",40,"hoàn thành tốt","cần cải thiện"]],
  "do_kho":"Giữ","ly_do":"","muc_tieu":[""],
  "buoi":[{"ngay":"Thứ 2, 28/12","hoat_dong":[[10,"Khởi động: ..."]]}],
  "bai_tap":[""],"checklist":[["Kỹ năng","Tiêu chí đạt"]],"de_hon":"","kho_hon":"","can_xac_nhan":[""],
  "trang_thai":"Nháp","nguoi_duyet":"","ngay_duyet":""}]}
```
