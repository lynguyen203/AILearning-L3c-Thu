# BA Requirement Agent – vòng lặp làm rõ yêu cầu

Agent nhận yêu cầu (ví dụ: "Tôi muốn bổ sung chức năng thanh toán online"), tự đánh giá còn thiếu gì theo checklist 8 mục, đặt tối đa 3 câu hỏi mỗi vòng, nhận câu trả lời rồi phân tích tiếp. Dừng khi đủ thông tin để viết User Story + Acceptance Criteria, hoặc khi đạt giới hạn 5 vòng phân tích.

## Các file

| File | Nội dung |
|---|---|
| `flowise_ba_requirement_agentflow.json` | Workflow Flowise AgentFlow V2 (Start, Agent, LLM, Condition, Custom Function, Human Input, Loop) |
| `agent_loop.py` | Code vòng lặp chạy độc lập, cùng logic với workflow. Backend: `mock`, `anthropic`, `ollama` |
| `logs/run_success.log` | Lần hoàn thành: đủ thông tin sau 4 lần phân tích (3 vòng hỏi-đáp) |
| `logs/run_max_rounds.log` | Lần dừng do đạt giới hạn: lần phân tích thứ 5 vẫn thiếu 5/8 mục |

## Luồng

```
Start → Agent "Phân tích yêu cầu" → LLM "Đánh giá độ đủ" (status, missing, questions)
      → Condition "Đủ thông tin?"
          TRUE  → LLM "Tạo User Story và AC"                      (kết thúc COMPLETED)
          ELSE  → Custom Function "Đếm vòng" (round + 1)
                → Condition "Đạt giới hạn vòng?" (round >= 5)
                    TRUE → LLM "Bản nháp khi dừng"                (kết thúc MAX_ROUNDS)
                    ELSE → Human Input "Hỏi khách hàng"
                             proceed → Loop "Quay lại phân tích" (về Agent)
                             reject  → LLM "Bản nháp khi dừng"    (kết thúc USER_STOPPED)
```

Bộ đếm `round` nằm trong Flow State. Node Loop vẫn đặt `Max Loop Count = 5` làm chốt chặn thứ hai. Theo mã nguồn Flowise, Loop chỉ quay lại khi `loopCount < maxLoopCount`, nên giá trị 5 cho tối đa 4 lần quay lại. Vì bộ đếm dừng ở lần phân tích thứ 5 (mới quay lại 4 lần), chốt chặn này bình thường không bị chạm.

## Dùng trên Flowise

1. Agentflows → Add New → menu ⋮ → Load Agentflow → chọn file JSON.
2. Ở 5 node có model (Phân tích yêu cầu, Đánh giá độ đủ, Tạo User Story và AC, Bản nháp khi dừng, Hỏi khách hàng), chọn lại **Chat Ollama** và kiểm tra Base URL, Model Name. Mặc định trong file: `http://localhost:11434`, `llama3.1`. Có thể đổi sang model khác (ví dụ ChatAnthropic).
3. Chat thử: `Tôi muốn bổ sung chức năng thanh toán online`. Khi node Hỏi khách hàng hiện ra, nhập câu trả lời vào ô phản hồi rồi chọn Proceed.

## Chạy code độc lập

```bash
python agent_loop.py --backend mock --scenario success    --log logs/run_success.log
python agent_loop.py --backend mock --scenario max_rounds --log logs/run_max_rounds.log
python agent_loop.py --backend ollama --interactive        # cần Ollama đang chạy
ANTHROPIC_API_KEY=... python agent_loop.py --backend anthropic --interactive   # pip install anthropic
```

Mã thoát: `0` = COMPLETED, `2` = dừng do giới hạn hoặc người dùng dừng.

## Lưu ý

- Hai file log được tạo bằng backend `mock`: LLM mô phỏng theo luật (nhận diện mục checklist bằng từ khóa) và câu trả lời của khách hàng do kịch bản viết sẵn. Log chứng minh logic vòng lặp và điều kiện dừng, không chứng minh chất lượng của một mô hình thật.
- File JSON được dựng từ các node mẫu chính thức của Flowise và đã kiểm tra cấu trúc (id, cạnh, handle, Loop). Chưa import và chạy thử trên một server Flowise thật. Cần kiểm tra lần đầu: hiển thị câu hỏi ở node Hỏi khách hàng, và node Đạt giới hạn vòng? đọc đúng giá trị `round`.
- Quy tắc của agent: chỉ dùng thông tin khách hàng đã nêu, giữ nguyên số liệu, lợi ích không nêu thì ghi "Chưa nêu trong tài liệu", mục chưa có câu trả lời nằm ở phần "Thông tin còn thiếu / Câu hỏi mở".
