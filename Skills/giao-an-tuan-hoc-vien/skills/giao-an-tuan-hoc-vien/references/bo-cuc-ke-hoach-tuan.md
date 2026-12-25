# Bố cục kế hoạch giảng dạy tuần

Đọc khi soạn hoặc sửa kế hoạch tuần (bước 4-6 của SKILL.md). Bố cục này là quy ước của skill và do `scripts/tao_ke_hoach.py` dựng sẵn; không cần tự định dạng Word.

## Thứ tự trình bày
| Vị trí | Nội dung | Trường JSON | Bản nháp | Bản chính thức |
|---|---|---|---|---|
| Đầu trang | Trạng thái, tuần | `tuan` | có | có |
| Trang 1 | Ghi chú cách đọc | `ghi_chu` | có | không |
| Trang 1 | Bảng tổng hợp học viên | tự sinh | có | có, thêm người duyệt và ngày duyệt |
| Trang 1 | Điểm cần xác nhận chung, file đã đọc | `can_xac_nhan`, `nguon` | có | không |
| Mỗi học viên | A. Dữ liệu tuần trước | `tien_do` | có | có |
| Mỗi học viên | B. Kế hoạch tuần | `do_kho`, `ly_do`, `muc_tieu`, `buoi`, `bai_tap`, `de_hon`, `kho_hon` | có, ghi "(đề xuất)" | có |
| Mỗi học viên | C. Checklist đánh giá kỹ năng | `checklist` | có | có |
| Mỗi học viên | D. Giáo viên phê duyệt | `can_xac_nhan` của học viên | có | thay bằng dòng "Phê duyệt" |

## Độ dài và cách viết
- Mỗi học viên gói trong 1 trang A4. Nếu tràn: rút gọn câu hoạt động trước, không bỏ mục, không giảm cỡ chữ.
- Mỗi hoạt động 1 dòng: `<phần của buổi>: <việc học viên làm>`. Mỗi buổi 4-6 dòng.
- Mục tiêu bắt đầu bằng động từ quan sát được: chơi, giữ, ghép, đọc, đếm. Tránh "hiểu", "nắm được", "làm quen" đứng một mình.
- Tiêu chí checklist phải trả lời được Đạt/Chưa đạt khi nghe một lần chơi, và cùng phạm vi với mục tiêu (mục tiêu nửa đoạn thì tiêu chí không đòi cả đoạn).
- Giữ nguyên tên bài, mã và nhận xét trong file. Không dịch, không viết lại phần A.

## Đối chiếu trước khi đưa giáo viên
- [ ] Mỗi mục tiêu có hoạt động tương ứng và dòng checklist tương ứng.
- [ ] Mỗi "Nội dung cần cải thiện" có trong hoạt động và checklist.
- [ ] Bài tập ở nhà chỉ gồm nội dung đã làm trên lớp trong tuần.
- [ ] Ngày nghỉ lễ đã trừ; bài tập trong kỳ nghỉ ghi riêng.
- [ ] Đã xem bản PDF/ảnh: không tràn trang, không vỡ bảng.
