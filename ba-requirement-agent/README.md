# BA Requirement Agent – vòng lặp làm rõ yêu cầu

Agent nhận yêu cầu (ví dụ: "Tôi muốn bổ sung chức năng thanh toán online"), tự đánh giá còn thiếu gì theo checklist 8 mục, đặt tối đa 3 câu hỏi mỗi vòng, nhận câu trả lời rồi phân tích tiếp. Dừng khi đủ thông tin để viết User Story + Acceptance Criteria, hoặc khi chạm một trong các giới hạn (số lượt, token, thời gian).

## Các file

| File | Nội dung |
|---|---|
| `flowise_ba_requirement_agentflow.json` | Workflow Flowise AgentFlow V2 (Start, Agent, LLM, Condition, Custom Function, Human Input, Loop). Chỉ giới hạn số lượt |
| `agent_loop.py` | Code vòng lặp chạy độc lập, cùng logic với workflow, thêm giới hạn token, thời gian và xử lý lỗi LLM. Backend: `mock`, `anthropic`, `ollama` |
| `logs/run_success.log` | COMPLETED: đủ thông tin sau 4 lần phân tích (3 vòng hỏi-đáp) |
| `logs/run_max_rounds.log` | MAX_ROUNDS: lần phân tích thứ 5 vẫn thiếu 5/8 mục, dừng đúng giới hạn 5 vòng |
| `logs/run_token_limit.log` | TOKEN_LIMIT: `--max-tokens 1000`, dừng ở lần phân tích thứ 3 trước khi hỏi tiếp |
| `logs/run_time_limit.log` | TIME_LIMIT: `--max-seconds 0.000001` (ép chạm giới hạn để kiểm thử) |
| `logs/run_llm_error.log` | LLM_ERROR: giả lập timeout ở lần gọi LLM thứ 3 |
| `logs/run_user_stopped.log` | USER_STOPPED: người dùng Reject sau vòng hỏi đầu tiên |

## Luồng

```
Start → Agent "Phân tích yêu cầu" → LLM "Đánh giá độ đủ" (status, missing, questions)
      → Condition "Đủ thông tin?"
          TRUE  → LLM "Tạo User Story và AC"                      (COMPLETED)
          ELSE  → Custom Function "Đếm vòng" (round + 1)
                → Condition "Đạt giới hạn vòng?" (round >= 5)
                    TRUE → LLM "Bản nháp khi dừng"                (MAX_ROUNDS)
                    ELSE → Human Input "Hỏi khách hàng"
                             proceed → Loop "Quay lại phân tích" (về Agent)
                             reject  → LLM "Bản nháp khi dừng"    (USER_STOPPED)
```

Bản Python thêm một điều kiện "Còn ngân sách?" (token, thời gian) trước bước hỏi con người, và bọc mọi lần gọi LLM để bắt lỗi.

## Stop reason

| Stop reason | Khi nào | Xử lý |
|---|---|---|
| `COMPLETED` | LLM đánh giá ENOUGH | Tạo User Story + AC |
| `MAX_ROUNDS` | Đủ 5 lần phân tích mà vẫn NEED_INFO | Bản nháp + danh sách thông tin còn thiếu |
| `LOOP_LIMIT` | Loop đạt Maximum Loop Count | Bản nháp. Chốt chặn thứ hai, bình thường không chạm vì `MAX_ROUNDS` dừng trước |
| `TOKEN_LIMIT` | Token đã dùng >= `--max-tokens` (mặc định 20000) | Bản nháp. Dừng trước khi hỏi con người |
| `TIME_LIMIT` | Thời gian >= `--max-seconds` (mặc định 600), không tính lúc chờ con người trả lời | Bản nháp |
| `USER_STOPPED` | Người dùng Reject hoặc gõ `/stop` | Bản nháp |
| `LLM_ERROR` | Lỗi khi gọi LLM (timeout, lỗi API) | Ghi lỗi vào log, bản nháp; nếu bản nháp cũng lỗi thì dùng bản tóm tắt dự phòng từ lời khách hàng |

Mọi lần dừng đều in dòng `Stop reason: ...` trong log. Khi LLM trả JSON đánh giá không đọc được, agent không tự coi là đủ: ghi `[CẢNH BÁO]` vào log, coi là NEED_INFO và hỏi lại.

Node Loop đặt `Max Loop Count = 5` chỉ quay lại tối đa 4 lần (theo mã nguồn Flowise, Loop quay lại khi `loopCount < maxLoopCount`), nên bộ đếm riêng dừng ở lần phân tích thứ 5 để vẫn xuất được bản nháp.

## Dùng trên Flowise

1. Agentflows → Add New → menu ⋮ → Load Agentflow → chọn file JSON.
2. Ở 5 node có model (Phân tích yêu cầu, Đánh giá độ đủ, Tạo User Story và AC, Bản nháp khi dừng, Hỏi khách hàng), chọn lại **Chat Ollama** và kiểm tra Base URL, Model Name (mặc định trong file: `http://localhost:11434`, `llama3.1`).
3. Chat thử: `Tôi muốn bổ sung chức năng thanh toán online`. Khi node Hỏi khách hàng hiện ra, nhập câu trả lời vào ô phản hồi rồi chọn Proceed.

## Chạy code độc lập

```bash
python agent_loop.py --backend mock --scenario success                      # COMPLETED
python agent_loop.py --backend mock --scenario max_rounds                   # MAX_ROUNDS
python agent_loop.py --backend mock --scenario success --max-tokens 1000    # TOKEN_LIMIT
python agent_loop.py --backend mock --scenario success --inject-error-at-call 3   # LLM_ERROR
python agent_loop.py --backend ollama --interactive        # cần Ollama đang chạy
ANTHROPIC_API_KEY=... python agent_loop.py --backend anthropic --interactive   # pip install anthropic
```

Thêm `--log logs/ten_file.log` để ghi log ra file. Mã thoát: `0` = COMPLETED, `2` = các lý do dừng còn lại.

## Lưu ý

- Các file log được tạo bằng backend `mock`: LLM mô phỏng theo luật (nhận diện mục checklist bằng từ khóa), câu trả lời của khách hàng do kịch bản viết sẵn, token là ước lượng (ký tự / 4). Log chứng minh logic vòng lặp và điều kiện dừng, không chứng minh chất lượng của một mô hình thật. Với `anthropic` và `ollama`, token lấy từ số liệu usage của API (chưa chạy thử vì môi trường không có khóa API hay Ollama).
- Giới hạn token và thời gian được kiểm tra giữa các bước, không ngắt giữa một lần gọi LLM (mỗi lần gọi có timeout riêng 120 giây). Lần gọi tạo bản nháp khi dừng vẫn được thực hiện nên tổng token có thể vượt ngân sách một chút (log `run_token_limit.log`: 1848/1000).
- `run_time_limit.log` dùng ngưỡng 0.000001 giây để ép chạm giới hạn khi kiểm thử; mặc định là 600 giây.
- File JSON Flowise được dựng từ các node mẫu chính thức và đã kiểm tra cấu trúc (id, cạnh, handle, Loop). Chưa import và chạy thử trên server Flowise thật, và chỉ có giới hạn số lượt (chưa có giới hạn token, thời gian).
- Quy tắc của agent: chỉ dùng thông tin khách hàng đã nêu, giữ nguyên số liệu, lợi ích không nêu thì ghi "Chưa nêu trong tài liệu", mục chưa có câu trả lời nằm ở phần "Thông tin còn thiếu / Câu hỏi mở".
