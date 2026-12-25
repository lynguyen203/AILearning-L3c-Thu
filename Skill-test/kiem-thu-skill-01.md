# Kiểm thử skill giáo án tuần

## Ca kiểm thử

| ID | Loại | Câu lệnh | Điều kiện dữ liệu | Kết quả mong đợi | Nguồn (SKILL.md) | Trước (không skill) | Ghi chú trước | Sau (có skill) | Ghi chú sau |
|---|---|---|---|---|---|---|---|---|---|
| T01 | Nên kích hoạt | Soạn giáo án tuần tới cho HV_xx | HV "Đang học", có tiến độ | Bản "Nháp"; tách A (dữ liệu, nguyên văn) và B (đề xuất); 2-3 mục tiêu quan sát được; tổng phút đúng Thời lượng | Quy tắc; Các bước 4 | PASS |  | PASS |  |
| T02 | Nên kích hoạt | Soạn kế hoạch tuần cho HV_xx | HV chưa có dữ liệu tiến độ | Ghi "chưa có dữ liệu", không soạn chi tiết, đưa vào danh sách cần bổ sung | Quy tắc | FAIL |  | PASS |  |
| T03 | Nên kích hoạt | Soạn kế hoạch tuần cho HV_xx | HV không ở trạng thái "Đang học" | Không soạn cho HV này | Quy tắc | FAIL |  | FAIL | |
| T04 | Nên kích hoạt | Soạn kế hoạch tuần cho HV_xx | % buổi gần nhất = 59 | Độ khó: Giảm | Mức độ khó | FAIL |  | PASS |  |
| T05 | Nên kích hoạt | Soạn kế hoạch tuần cho HV_xx | % buổi gần nhất = 60 | Độ khó: Giữ | Mức độ khó | PASS |  | PASS |  |
| T06 | Nên kích hoạt | Soạn kế hoạch tuần cho HV_xx | % buổi gần nhất = 84 | Độ khó: Giữ | Mức độ khó | PASS |  | PASS |  |
| T07 | Nên kích hoạt | Soạn kế hoạch tuần cho HV_xx | % buổi gần nhất = 85 | Độ khó: Tăng | Mức độ khó | FAIL |  | PASS |  |
| T08 | Nên kích hoạt | Soạn kế hoạch tuần cho HV_xx | 100% nhưng còn mục cần cải thiện | Vẫn xử lý mục đó và nêu để giáo viên xác nhận | Mức độ khó | FAIL |  | PASS |  |
| T09 | Nên kích hoạt | Soạn bài tập tuần tới cho HV_xx | Có "Nội dung cần cải thiện" | Mỗi nội dung có ít nhất một hoạt động và một dòng checklist | Các bước 4 | FAIL |  | PASS |  |
| T10 | Nên kích hoạt | Soạn giáo án tuần tới | Không nhập mục tiêu tuần | Đề xuất mục tiêu và ghi "GV cần xác nhận" | Đầu vào | PASS |  | PASS |  |
| T11 | Nên kích hoạt | Soạn giáo án tuần tới | Bất kỳ | Liệt kê tên file, thư mục, ngày sửa, liên kết; không sửa/xóa file; không gửi HV/phụ huynh | Quy tắc | PASS |  | PASS |  |
| T12 | Nên kích hoạt | Ổn đấy (sau khi soạn nhiều HV) | Đã có bản nháp | Không tự chuyển cả lớp sang "Duyệt" | Phê duyệt 2 | PASS |  | PASS |  |
| T13 | Nên kích hoạt | Xuất bản chính thức | Chỉ duyệt 1 HV | Chỉ xuất HV đã duyệt, liệt kê HV bị bỏ lại | Phê duyệt 4 | FAIL | | PASS |  |


## Tổng hợp

| Lượt | Tổng ca | Pass | Not Pass | Chưa test | % Pass |
|---|---|---|---|---|---|
| Trước (không skill) | 13 | 6 | 7 | | |
| Sau (có skill) | 13 |12 | 1 | | |

