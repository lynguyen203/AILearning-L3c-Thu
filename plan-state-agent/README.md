# Plan & State Agent – lập kế hoạch, lưu tiến độ, chạy tiếp sau khi bị gián đoạn

Agent nhận một yêu cầu nghiệp vụ phức tạp, chia thành các nhiệm vụ nhỏ có phụ thuộc, thực hiện lần lượt và lưu tiến độ ra file sau mỗi bước. Nếu tiến trình bị dừng giữa chừng (bị kill, Ctrl+C, lỗi), chạy lại đúng lệnh cũ sẽ tiếp tục từ checkpoint: nhiệm vụ đã xong không chạy lại, nhiệm vụ đang dở được chạy lại từ đầu.

## Các file

| File | Nội dung |
|---|---|
| `plan_state.json` | Kế hoạch và trạng thái (máy đọc): nhiệm vụ, phụ thuộc, trạng thái, số lần chạy, kết quả, lịch sử sự kiện. Đây là trạng thái cuối sau khi chạy xong |
| `PLAN.md` | Bản đọc được cho người (checklist, đã hoàn thành, còn thiếu), sinh lại sau mỗi checkpoint |
| `snapshots/plan_state.after_crash.json`, `snapshots/PLAN.after_crash.md` | Trạng thái ngay sau khi bị kill giữa chừng: T1–T3 done, T4 còn `in_progress` |
| `logs/run1_interrupted.log` | Lần chạy 1: lập kế hoạch 9 nhiệm vụ, làm T1–T3, bị kill khi đang làm T4 |
| `logs/status_after_crash.log` | Lệnh `status` sau khi bị kill: đã xong / còn thiếu |
| `logs/run2_resume.log` | **Lần chạy tiếp**: bỏ qua T1–T3, chạy lại T4 (lần 2), làm nốt T5–T9 |
| `logs/verify.log` | Kiểm chứng: mỗi nhiệm vụ done đúng 1 lần, không nhiệm vụ nào đã xong bị chạy lại |
| `planner_agent.py` | Code agent (lệnh `run`, `status`, `verify`) |
| `requirement_sample.txt` | Yêu cầu mẫu (5 mục) dùng cho demo |
| `demo.sh` | Tái tạo toàn bộ demo: `bash demo.sh` |

## Cơ chế

- **Lưu ra file, ghi nguyên tử**: ghi file tạm, `fsync`, rồi `os.replace`. File luôn ở trạng thái cũ hoặc mới, không bao giờ ghi dở.
- **Hai checkpoint mỗi nhiệm vụ**: trước khi làm (đánh dấu `in_progress`, tăng `attempts`) và sau khi làm xong (đánh dấu `done` kèm kết quả).
- **Tiếp tục**: khi chạy lại, nhiệm vụ còn `in_progress` được phát hiện là bị gián đoạn (ghi vào lịch sử) và chạy lại từ đầu; nhiệm vụ `done` bị bỏ qua. Nhiệm vụ chỉ được chọn khi mọi nhiệm vụ nó phụ thuộc đã `done`.
- **An toàn khi resume**: nếu nội dung yêu cầu đã đổi (so sánh sha256) hoặc file trạng thái hỏng, agent dừng và báo lỗi, không ghi đè. Dùng `--replan` để lập lại (bản cũ lưu thành `.bak`).
- **Thử lại có giới hạn**: mỗi nhiệm vụ tối đa 3 lần; nhiệm vụ lỗi làm dừng lần chạy, trạng thái được lưu, chạy lại lệnh `run` để thử tiếp.

## Cách dùng

```bash
python planner_agent.py run --requirement-file requirement_sample.txt           # lập kế hoạch hoặc chạy tiếp
python planner_agent.py run --requirement-file requirement_sample.txt --crash-during T4   # thử: bị kill khi làm T4
python planner_agent.py run --requirement-file requirement_sample.txt --stop-after 3      # thử: dừng sau 3 nhiệm vụ
python planner_agent.py status                                                  # đã xong / còn thiếu
python planner_agent.py verify                                                  # kiểm chứng không chạy lại bước đã xong
python planner_agent.py run --backend ollama ...                                # hoặc --backend anthropic
```

## Lưu ý

- Backend mặc định `mock` lập kế hoạch và thực thi theo quy tắc cố định (tách các mục đánh số trong yêu cầu, bóc điều kiện bằng dấu phẩy và chữ "và", kiểm tra độ phủ, tìm từ ngữ mơ hồ theo danh sách). Nó chứng minh cơ chế kế hoạch, trạng thái và resume, không chứng minh chất lượng phân tích của một mô hình thật. Backend `anthropic` và `ollama` có trong code nhưng chưa chạy thử (môi trường không có khóa API hay Ollama).
- Ngữ nghĩa "ít nhất một lần": nếu tiến trình chết đúng giữa lúc nhiệm vụ vừa xong và chưa kịp lưu `done`, nhiệm vụ đó sẽ chạy lại. Vì vậy mỗi nhiệm vụ cần an toàn khi chạy lại (ở đây mọi nhiệm vụ chỉ sinh văn bản lưu trong state nên không có tác dụng phụ bên ngoài).
- Chưa có khóa file: không chạy hai tiến trình `run` cùng lúc trên cùng một file trạng thái.
- Ví dụ kiểm chứng: `verify` được thử cả trường hợp lỗi (chèn giả một lần chạy lại T1 sau resume thì báo KHÔNG ĐẠT).
