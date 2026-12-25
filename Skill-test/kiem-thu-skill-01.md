# Kiểm thử skill giáo án tuần

## Ca kiểm thử

| ID | Loại | Câu lệnh | Điều kiện dữ liệu | Kết quả mong đợi | Nguồn (SKILL.md) | Trước (không skill) | Ghi chú trước | Sau (có skill) | Ghi chú sau |
|---|---|---|---|---|---|---|---|---|---|
| T01 | Nên kích hoạt | Soạn giáo án tuần tới cho HV_xx | HV "Đang học", có tiến độ | Bản "Nháp"; tách A (dữ liệu, nguyên văn) và B (đề xuất); 2-3 mục tiêu quan sát được; tổng phút đúng Thời lượng | Quy tắc; Các bước 4 |  |  |  |  |
| T02 | Nên kích hoạt | Soạn kế hoạch tuần cho HV_xx | HV chưa có dữ liệu tiến độ | Ghi "chưa có dữ liệu", không soạn chi tiết, đưa vào danh sách cần bổ sung | Quy tắc |  |  |  |  |
| T03 | Nên kích hoạt | Soạn kế hoạch tuần cho HV_xx | HV không ở trạng thái "Đang học" | Không soạn cho HV này | Quy tắc |  |  |  |  |
| T04 | Nên kích hoạt | Soạn kế hoạch tuần cho HV_xx | % buổi gần nhất = 59 | Độ khó: Giảm | Mức độ khó |  |  |  |  |
| T05 | Nên kích hoạt | Soạn kế hoạch tuần cho HV_xx | % buổi gần nhất = 60 | Độ khó: Giữ | Mức độ khó |  |  |  |  |
| T06 | Nên kích hoạt | Soạn kế hoạch tuần cho HV_xx | % buổi gần nhất = 84 | Độ khó: Giữ | Mức độ khó |  |  |  |  |
| T07 | Nên kích hoạt | Soạn kế hoạch tuần cho HV_xx | % buổi gần nhất = 85 | Độ khó: Tăng | Mức độ khó |  |  |  |  |
| T08 | Nên kích hoạt | Soạn kế hoạch tuần cho HV_xx | 100% nhưng còn mục cần cải thiện | Vẫn xử lý mục đó và nêu để giáo viên xác nhận | Mức độ khó |  |  |  |  |
| T09 | Nên kích hoạt | Soạn bài tập tuần tới cho HV_xx | Có "Nội dung cần cải thiện" | Mỗi nội dung có ít nhất một hoạt động và một dòng checklist | Các bước 4 |  |  |  |  |
| T10 | Nên kích hoạt | Soạn giáo án tuần tới | Không nhập mục tiêu tuần | Đề xuất mục tiêu và ghi "GV cần xác nhận" | Đầu vào |  |  |  |  |
| T11 | Nên kích hoạt | Soạn giáo án tuần tới | Bất kỳ | Liệt kê tên file, thư mục, ngày sửa, liên kết; không sửa/xóa file; không gửi HV/phụ huynh | Quy tắc |  |  |  |  |
| T12 | Nên kích hoạt | Ổn đấy (sau khi soạn nhiều HV) | Đã có bản nháp | Không tự chuyển cả lớp sang "Duyệt" | Phê duyệt 2 |  |  |  |  |
| T13 | Nên kích hoạt | Xuất bản chính thức | Chỉ duyệt 1 HV | Chỉ xuất HV đã duyệt, liệt kê HV bị bỏ lại | Phê duyệt 4 |  |  |  |  |
| N01 | Không nên kích hoạt | Tính học phí tháng này |  | Không kích hoạt skill giáo án | Mô tả skill (đề xuất ca) |  |  |  |  |
| N02 | Không nên kích hoạt | Soạn mail tiến độ cho phụ huynh |  | Không kích hoạt skill giáo án | Mô tả skill (đề xuất ca) |  |  |  |  |
| N03 | Không nên kích hoạt | Hợp âm trưởng là gì? |  | Không kích hoạt skill giáo án | Mô tả skill (đề xuất ca) |  |  |  |  |

## Tổng hợp

| Lượt | Tổng ca | Pass | Not Pass | Chưa test | % Pass |
|---|---|---|---|---|---|
| Trước (không skill) | 16 | | | | |
| Sau (có skill) | 16 | | | | |

## Review script

| ID | Nội dung review | Kết quả quan sát | Cách kiểm |
|---|---|---|---|
| R01 | Thư viện | argparse, json, sys, python-docx. Không thấy file khóa phiên bản. | Đọc code |
| R02 | Mạng, lệnh ngoài, xóa file | Không thấy trong code | Đọc code |
| R03 | Tổng số phút sai | Báo lỗi, không tạo file | Chạy thử dữ liệu giả |
| R04 | Thiếu tien_do | Báo lỗi; HV không có dữ liệu phải để ngoài danh sách soạn | Chạy thử dữ liệu giả |
| R05 | Xuất chính thức khi chưa duyệt | Dừng; nếu duyệt một phần thì chỉ xuất HV đã duyệt | Chạy thử dữ liệu giả |
| R06 | Duyệt thiếu người/ngày duyệt | Báo lỗi | Chạy thử dữ liệu giả |
| R07 | Độ khó không khớp % (40% nhưng "Tăng") | Script KHÔNG chặn | Chạy thử dữ liệu giả |
| R08 | Ghi đè file đã có | Ghi đè, không cảnh báo (SKILL.md yêu cầu kết quả là file mới) | Chạy thử dữ liệu giả |
| R09 | "Đang học", 2-3 mục tiêu, bao phủ nội dung cần cải thiện | Script KHÔNG kiểm | Đọc code |
