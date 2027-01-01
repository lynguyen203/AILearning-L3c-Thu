# Kế hoạch và trạng thái thực hiện

- Trạng thái chung: **in_progress** | Tiến độ: **3/9** nhiệm vụ hoàn thành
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
| [~] | T4 | Phân tích mục 3: Tính phí bảo hiểm theo level và độ tuổi, có xử lý các t… | T1 | Đang làm | 1 |  |
| [ ] | T5 | Phân tích mục 4: Xuất 3 báo cáo: báo cáo tăng giảm gửi công ty bảo hiểm,… | T1 | Chưa làm | 0 |  |
| [ ] | T6 | Phân tích mục 5: Đối chiếu báo cáo hệ thống xuất ra với báo cáo mẫu của … | T1 | Chưa làm | 0 |  |
| [ ] | T7 | Viết User Story cho từng mục | T2, T3, T4, T5, T6 | Chưa làm | 0 |  |
| [ ] | T8 | Viết Acceptance Criteria | T7 | Chưa làm | 0 |  |
| [ ] | T9 | Rà soát độ phủ và liệt kê điểm chưa rõ | T7, T8 | Chưa làm | 0 |  |

## Đã hoàn thành

- T1 – Xác định phạm vi và các mục yêu cầu
- T2 – Phân tích mục 1: Lấy dữ liệu nhân viên từ hệ thống HRM, gồm nhân viên mớ…
- T3 – Phân tích mục 2: Quy đổi bậc nhân viên sang level từ 1 đến 7, level 1 đế…

## Còn thiếu

- T4 – Phân tích mục 3: Tính phí bảo hiểm theo level và độ tuổi, có xử lý các t… (Đang làm)
- T5 – Phân tích mục 4: Xuất 3 báo cáo: báo cáo tăng giảm gửi công ty bảo hiểm,… (Chưa làm)
- T6 – Phân tích mục 5: Đối chiếu báo cáo hệ thống xuất ra với báo cáo mẫu của … (Chưa làm)
- T7 – Viết User Story cho từng mục (Chưa làm)
- T8 – Viết Acceptance Criteria (Chưa làm)
- T9 – Rà soát độ phủ và liệt kê điểm chưa rõ (Chưa làm)

## Lịch sử sự kiện (10 gần nhất)

- 2027-01-01T18:54:34+07:00 | plan_created | 9 nhiệm vụ
- 2027-01-01T18:54:34+07:00 | task_started | T1 | attempt=1
- 2027-01-01T18:54:34+07:00 | task_done | T1
- 2027-01-01T18:54:34+07:00 | task_started | T2 | attempt=1
- 2027-01-01T18:54:34+07:00 | task_done | T2
- 2027-01-01T18:54:34+07:00 | task_started | T3 | attempt=1
- 2027-01-01T18:54:34+07:00 | task_done | T3
- 2027-01-01T18:54:34+07:00 | task_started | T4 | attempt=1
