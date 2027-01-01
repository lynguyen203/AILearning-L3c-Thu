# Kế hoạch và trạng thái thực hiện

- Trạng thái chung: **completed** | Tiến độ: **9/9** nhiệm vụ hoàn thành
- Tạo lúc: 2027-01-01T18:54:34+07:00 | Cập nhật lúc: 2027-01-01T18:54:34+07:00 | Backend: mock
- Mã yêu cầu (sha256, rút gọn): `04d6a3c79a31`

## Yêu cầu gốc

> Xây dựng hệ thống báo cáo bảo hiểm sức khỏe cho nhân viên, gồm các yêu cầu sau: (1) Lấy dữ liệu nhân viên từ hệ thống HRM, gồm nhân viên mới, thôi việc, thuyên chuyển và nghỉ không lương trong kỳ; (2) Quy đổi bậc nhân viên sang level từ 1 đến 7, level 1 đến 4 gửi công ty bảo hiểm A, level 5 đến 6 gửi công ty bảo hiểm B; (3) Tính phí bảo hiểm theo level và độ tuổi, có xử lý các trường hợp ngoại lệ do HR xác nhận; (4) Xuất 3 báo cáo: báo cáo tăng giảm gửi công ty bảo hiểm, báo cáo phân bổ chi phí theo vùng miền, báo cáo quyết toán cuối năm; (5) Đối chiếu báo cáo hệ thống xuất ra với báo cáo mẫu của khách hàng và xử lý nhanh các chênh lệch.

## Danh sách nhiệm vụ

| | ID | Nhiệm vụ | Phụ thuộc | Trạng thái | Số lần chạy | Kết quả (rút gọn) |
|---|---|---|---|---|---|---|
| [x] | T1 | Xác định phạm vi và các mục yêu cầu | - | Hoàn thành | 1 | Yêu cầu gốc gồm 5 mục: (1) Lấy dữ liệu nhân viên từ hệ thống HRM, g… / (2) Quy đổi bậc nhâ… |
| [x] | T2 | Phân tích mục 1: Lấy dữ liệu nhân viên từ hệ thống HRM, gồm nhân viên mớ… | T1 | Hoàn thành | 1 | Mục 1: «Lấy dữ liệu nhân viên từ hệ thống HRM, gồm nhân viên mới, thôi việc, thuyên chuyển… |
| [x] | T3 | Phân tích mục 2: Quy đổi bậc nhân viên sang level từ 1 đến 7, level 1 đế… | T1 | Hoàn thành | 1 | Mục 2: «Quy đổi bậc nhân viên sang level từ 1 đến 7, level 1 đến 4 gửi công ty bảo hiểm A,… |
| [x] | T4 | Phân tích mục 3: Tính phí bảo hiểm theo level và độ tuổi, có xử lý các t… | T1 | Hoàn thành | 2 | Mục 3: «Tính phí bảo hiểm theo level và độ tuổi, có xử lý các trường hợp ngoại lệ do HR xá… |
| [x] | T5 | Phân tích mục 4: Xuất 3 báo cáo: báo cáo tăng giảm gửi công ty bảo hiểm,… | T1 | Hoàn thành | 1 | Mục 4: «Xuất 3 báo cáo: báo cáo tăng giảm gửi công ty bảo hiểm, báo cáo phân bổ chi phí th… |
| [x] | T6 | Phân tích mục 5: Đối chiếu báo cáo hệ thống xuất ra với báo cáo mẫu của … | T1 | Hoàn thành | 1 | Mục 5: «Đối chiếu báo cáo hệ thống xuất ra với báo cáo mẫu của khách hàng và xử lý nhanh c… |
| [x] | T7 | Viết User Story cho từng mục | T2, T3, T4, T5, T6 | Hoàn thành | 1 | US-01: Lấy dữ liệu nhân viên từ hệ thống HRM, gồm nhân viên mới, thôi việc, thuyên chuyển … |
| [x] | T8 | Viết Acceptance Criteria | T7 | Hoàn thành | 1 | AC-01: hệ thống đáp ứng đúng nội dung «Lấy dữ liệu nhân viên từ hệ thống HRM, gồm nhân viê… |
| [x] | T9 | Rà soát độ phủ và liệt kê điểm chưa rõ | T7, T8 | Hoàn thành | 1 | Độ phủ: 5/5 mục có User Story. Từ ngữ mơ hồ cần hỏi lại khách hàng: «nhanh» |

## Đã hoàn thành

- T1 – Xác định phạm vi và các mục yêu cầu
- T2 – Phân tích mục 1: Lấy dữ liệu nhân viên từ hệ thống HRM, gồm nhân viên mớ…
- T3 – Phân tích mục 2: Quy đổi bậc nhân viên sang level từ 1 đến 7, level 1 đế…
- T4 – Phân tích mục 3: Tính phí bảo hiểm theo level và độ tuổi, có xử lý các t…
- T5 – Phân tích mục 4: Xuất 3 báo cáo: báo cáo tăng giảm gửi công ty bảo hiểm,…
- T6 – Phân tích mục 5: Đối chiếu báo cáo hệ thống xuất ra với báo cáo mẫu của …
- T7 – Viết User Story cho từng mục
- T8 – Viết Acceptance Criteria
- T9 – Rà soát độ phủ và liệt kê điểm chưa rõ

## Còn thiếu

- (không còn)

## Lịch sử sự kiện (10 gần nhất)

- 2027-01-01T18:54:34+07:00 | task_done | T5
- 2027-01-01T18:54:34+07:00 | task_started | T6 | attempt=1
- 2027-01-01T18:54:34+07:00 | task_done | T6
- 2027-01-01T18:54:34+07:00 | task_started | T7 | attempt=1
- 2027-01-01T18:54:34+07:00 | task_done | T7
- 2027-01-01T18:54:34+07:00 | task_started | T8 | attempt=1
- 2027-01-01T18:54:34+07:00 | task_done | T8
- 2027-01-01T18:54:34+07:00 | task_started | T9 | attempt=1
- 2027-01-01T18:54:34+07:00 | task_done | T9
- 2027-01-01T18:54:34+07:00 | run_finished | completed
