# Changelog - giao-an-tuan-hoc-vien

Quy ước version: MAJOR.MINOR.PATCH. Mỗi lần sửa skill: tăng "version" trong .claude-plugin/plugin.json và thêm một mục ở đầu file này.

## [1.0.1] - 2026-12-26
### Thêm
- `bat_dau`: học viên có tên bài cũ không thuộc học liệu được bắt đầu từ bài số 1 khi giáo viên chọn.

## [1.0.0] - 2026-12-26
### Đổi (không tương thích bản 0.x)
- Tên bài học lấy từ tên tài liệu trong thư mục học liệu Drive, thay cho tên giả lập; thứ tự A-Z tiếng Việt.
- Quy tắc chọn bài: >= 80% học bài tiếp theo và tự ôn; >50% và <80% hoàn thiện trong tuần; <50% học tiếp 2 tuần. Thay bảng Giảm/Giữ/Tăng.
- Kế hoạch 3 phần: tiến độ gần nhất, kế hoạch tuần tiếp theo, checklist đánh giá.
- Cấu trúc JSON mới.
- Bản chính thức là PDF, tạo từ file Word giáo viên đã sửa và duyệt.
### Thêm
- scripts/bai_hoc.py, scripts/xuat_chinh_thuc.py.
- Sau khi duyệt: tạo dòng mới cho 05_TienDo (CSV; hoặc bản sao xlsx nếu có file).
### Sửa
- Bỏ tham chiếu tới file không tồn tại references/nguon-va-cap-nhat.md.
### Vấn đề đã biết
- Đúng 50% chưa có quy tắc: skill hỏi giáo viên.
- Tên bài cũ trong 05_TienDo cần giáo viên chỉ định bài tương ứng.
- Không ghi trực tiếp được vào 05_TienDo trên Drive.

## [0.2.1] - 2026-12-26
### Thêm
- File CHANGELOG.md.

Không đổi nội dung SKILL.md, references, scripts so với bản 0.2.0 có dòng "Không thực hiện giáo án cho học sinh có trạng thái đã nghỉ học."

### Vấn đề đã biết
- SKILL.md nhắc tới `references/nguon-va-cap-nhat.md` nhưng gói không có file này.

## [0.2.0] - không rõ ngày
- Không có ghi chép thay đổi cho bản này và các bản trước.
- Có hai bản sao cùng mang số 0.2.0: một bản có, một bản không có dòng "Lưu ý: Không thực hiện giáo án cho học sinh có trạng thái đã nghỉ học." trong SKILL.md. Bản 0.2.1 dựa trên bản CÓ dòng này.
