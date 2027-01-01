#!/usr/bin/env python3
"""
Agent hỗ trợ BA thu thập & phân tích yêu cầu khách hàng - vòng lặp làm rõ.

Luồng (giống workflow Flowise AgentFlow V2 trong flowise_ba_requirement_agentflow.json):

  Start
    -> Agent   "Phân tích yêu cầu"      (phân tích thông tin hiện có)
    -> LLM     "Đánh giá độ đủ"         (status = ENOUGH | NEED_INFO, missing, questions)
    -> Condition status == ENOUGH ?
         có   -> LLM "Tạo User Story & AC"                       => kết thúc COMPLETED
         không-> CustomFunction "Đếm vòng" (round += 1)
              -> Condition round >= MAX_ROUNDS ?
                   có   -> LLM "Bản nháp khi dừng"               => kết thúc MAX_ROUNDS
                   không-> Human Input (hiển thị câu hỏi, nhận câu trả lời)
                              proceed -> Loop quay lại "Phân tích yêu cầu"
                              reject  -> LLM "Bản nháp khi dừng" => kết thúc USER_STOPPED

Giới hạn và stop reason (luôn ghi rõ trong log, không lỗi âm thầm):
  COMPLETED     đủ thông tin, đã tạo User Story + AC
  MAX_ROUNDS    đạt số lần phân tích tối đa (mặc định 5) mà vẫn thiếu thông tin
  LOOP_LIMIT    đạt Maximum Loop Count của node Loop
  TOKEN_LIMIT   hết ngân sách token (--max-tokens)
  TIME_LIMIT    hết ngân sách thời gian (--max-seconds, không tính thời gian chờ con người)
  USER_STOPPED  người dùng Reject / gõ /stop
  LLM_ERROR     lỗi khi gọi LLM; dùng bản tóm tắt dự phòng nếu không tạo được bản nháp

Backend:
  mock       LLM mô phỏng theo luật (không gọi mạng) - dùng để kiểm thử logic vòng lặp
  anthropic  Claude qua SDK `anthropic` (cần ANTHROPIC_API_KEY, pip install anthropic)
  ollama     Ollama cục bộ (OLLAMA_HOST, OLLAMA_MODEL), không cần thư viện ngoài

Ví dụ:
  python agent_loop.py --backend mock --scenario success    --log logs/run_success.log
  python agent_loop.py --backend mock --scenario max_rounds --log logs/run_max_rounds.log
  python agent_loop.py --backend ollama --interactive
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.request

DEFAULT_REQUIREMENT = "Tôi muốn bổ sung chức năng thanh toán online"
MAX_ROUNDS_DEFAULT = 5
MAX_TOKENS_DEFAULT = 20000
MAX_SECONDS_DEFAULT = 600
QUESTIONS_PER_ROUND = 3

# ---------------------------------------------------------------------------
# Checklist đánh giá độ đủ thông tin (dùng chung cho prompt và backend mock)
# key, nhãn, câu hỏi làm rõ, từ khóa (chỉ backend mock dùng để nhận diện)
# ---------------------------------------------------------------------------
DIMENSIONS = [
    ("actor", "Đối tượng sử dụng / vai trò",
     "Ai là người thực hiện thanh toán (vai trò nào)?",
     ["khách hàng", "người dùng", "nhân viên", "thành viên", "học viên", "quản trị", "kế toán"]),
    ("objective", "Đối tượng và mục đích thanh toán",
     "Thanh toán cho cái gì (đơn hàng, hóa đơn, gói dịch vụ...) và kết quả mong muốn là gì?",
     ["đơn hàng", "hóa đơn", "gói", "học phí", "dịch vụ", "phí "]),
    ("methods", "Phương thức và đối tác thanh toán",
     "Hỗ trợ những phương thức và cổng/đối tác thanh toán nào?",
     ["thẻ", "ví ", "momo", "zalopay", "vnpay", "qr", "chuyển khoản", "stripe", "cổng", "internet banking"]),
    ("amount_rules", "Số tiền, tiền tệ, hạn mức",
     "Tiền tệ nào, có hạn mức tối thiểu/tối đa hoặc phí giao dịch không?",
     ["vnd", "usd", "hạn mức", "tối đa", "tối thiểu", "phí giao dịch"]),
    ("failure", "Ngoại lệ và xử lý lỗi",
     "Khi giao dịch thất bại, hết hạn hoặc timeout thì hệ thống xử lý thế nào?",
     ["thất bại", "lỗi", "hết hạn", "timeout", "thử lại", "hủy giao dịch"]),
    ("refund", "Hoàn tiền / hủy",
     "Có cho hoàn tiền hoặc hủy không, trong điều kiện nào?",
     ["hoàn tiền", "refund", "hủy đơn"]),
    ("notify_recon", "Thông báo và đối soát",
     "Gửi thông báo/biên lai nào cho người dùng, và đối soát với đối tác ra sao?",
     ["email", "sms", "thông báo", "biên lai", "đối soát", "báo cáo"]),
    ("security", "Bảo mật và tuân thủ",
     "Yêu cầu xác thực, bảo mật hoặc tuân thủ nào (OTP, 3D Secure, PCI...)?",
     ["pci", "otp", "3d secure", "mã hóa", "bảo mật", "xác thực"]),
]
DIM_BY_KEY = {d[0]: d for d in DIMENSIONS}

CHECKLIST_TEXT = "\n".join(f"{i}. {d[1]}" for i, d in enumerate(DIMENSIONS, 1))

# ---------------------------------------------------------------------------
# Prompt (cũng được dùng khi sinh file workflow Flowise)
# ---------------------------------------------------------------------------
SYSTEM_ANALYST = (
    "Bạn là trợ lý Business Analyst. Nhiệm vụ: phân tích yêu cầu khách hàng.\n"
    "Quy tắc bắt buộc:\n"
    "- Chỉ dùng thông tin khách hàng đã nêu trong hội thoại. Không tự thêm, không suy đoán, "
    "không bổ sung theo 'thông lệ'.\n"
    "- Giữ nguyên thuật ngữ, con số, tên riêng của khách hàng. Trả lời bằng tiếng Việt.\n"
    "Đánh giá thông tin theo checklist sau:\n" + CHECKLIST_TEXT + "\n"
    "Hãy tóm tắt: (a) điều đã rõ, (b) điều còn thiếu hoặc mâu thuẫn, theo từng mục checklist."
)

PROMPT_ASSESS = (
    "Dựa vào hội thoại và phần phân tích ở trên, đánh giá xem thông tin đã đủ để viết User Story "
    "và Acceptance Criteria hay chưa, theo checklist:\n" + CHECKLIST_TEXT + "\n"
    "Đủ (ENOUGH) chỉ khi mọi mục đã được khách hàng trả lời hoặc nói rõ là không áp dụng. "
    f"Nếu chưa đủ (NEED_INFO) thì liệt kê mục còn thiếu trong 'missing' và tối đa {QUESTIONS_PER_ROUND} "
    "câu hỏi làm rõ quan trọng nhất trong 'questions' (mỗi câu một dòng, ngắn, đánh số)."
)

SYSTEM_WRITER = (
    "Bạn là Business Analyst. Viết User Story và Acceptance Criteria bằng tiếng Việt, "
    "CHỈ từ thông tin khách hàng đã cung cấp trong hội thoại. Không bịa yêu cầu, số liệu hay điều kiện. "
    "Nếu lợi ích (benefit) không được nêu, ghi 'Chưa nêu trong tài liệu'.\n"
    "Định dạng mỗi story: Tiêu đề; Mô tả (Là <vai trò>, tôi muốn <chức năng>, để <lợi ích>); "
    "Chúng ta sẽ làm (liệt kê đầy đủ điều kiện đã nêu); Acceptance Criteria (chỉ từ thông tin đã nêu)."
)

PROMPT_DRAFT_ENOUGH = "Viết các User Story kèm Acceptance Criteria từ toàn bộ thông tin trong hội thoại."
PROMPT_DRAFT_GAPS = (
    "Quá trình làm rõ đã dừng (đạt giới hạn vòng lặp hoặc người dùng dừng) khi thông tin CHƯA đủ. "
    "Viết bản NHÁP User Story và Acceptance Criteria chỉ từ phần thông tin đã có, "
    "rồi thêm mục 'Thông tin còn thiếu / Câu hỏi mở' liệt kê các mục checklist chưa có câu trả lời."
)


# ---------------------------------------------------------------------------
# Backend
# ---------------------------------------------------------------------------
def transcript(convo):
    names = {"user": "Khách hàng", "assistant": "BA Agent"}
    return "\n".join(f"[{names[r]}] {t}" for r, t in convo)


class Backend:
    name = "base"
    tokens_used = 0   # tổng token đã dùng (backend thật lấy từ usage, mock ước lượng ký tự/4)

    def analyse(self, convo):            # -> str
        raise NotImplementedError

    def assess(self, convo, analysis):   # -> dict(status, missing[list], questions[list])
        raise NotImplementedError

    def draft(self, convo, complete):    # -> str
        raise NotImplementedError


class MockBackend(Backend):
    """LLM mô phỏng theo luật: nhận diện mục checklist đã được trả lời bằng từ khóa.
    Quyết định ENOUGH / NEED_INFO và câu hỏi tiếp theo phụ thuộc NỘI DUNG hội thoại,
    không phải kịch bản cố định."""
    name = "mock"

    def __init__(self, fail_at_call=None):
        self.calls = 0
        self.fail_at_call = fail_at_call   # giả lập lỗi LLM ở lần gọi thứ N (để kiểm thử LLM_ERROR)

    def _call(self, convo, out):
        """Đếm lần gọi, giả lập lỗi nếu được yêu cầu, và ước lượng token (ký tự / 4)."""
        self.calls += 1
        if self.fail_at_call and self.calls == self.fail_at_call:
            raise TimeoutError(f"LLM timeout (giả lập) ở lần gọi thứ {self.calls}")
        self.tokens_used += (len(transcript(convo)) + len(out)) // 4
        return out

    @staticmethod
    def _user_text(convo):
        return "\n".join(t for r, t in convo if r == "user")

    def covered(self, convo):
        low = " " + self._user_text(convo).lower() + " "
        return {k: any(kw in low for kw in kws) for k, _label, _q, kws in DIMENSIONS}

    def analyse(self, convo):
        cov = self.covered(convo)
        ok = [DIM_BY_KEY[k][1] for k in DIM_BY_KEY if cov[k]]
        miss = [DIM_BY_KEY[k][1] for k in DIM_BY_KEY if not cov[k]]
        return self._call(convo, f"Đã rõ ({len(ok)}/{len(DIMENSIONS)}): " + ("; ".join(ok) or "chưa có") +
                          f". Còn thiếu ({len(miss)}): " + ("; ".join(miss) or "không"))

    def assess(self, convo, analysis):
        cov = self.covered(convo)
        missing = [k for k in DIM_BY_KEY if not cov[k]]
        ask = missing[:QUESTIONS_PER_ROUND]
        result = ({"status": "ENOUGH", "missing": [], "questions": []} if not missing else
                  {"status": "NEED_INFO",
                   "missing": [DIM_BY_KEY[k][1] for k in missing],
                   "questions": [f"{i}. {DIM_BY_KEY[k][2]}" for i, k in enumerate(ask, 1)]})
        self._call(convo, json.dumps(result, ensure_ascii=False))
        return result

    def draft(self, convo, complete):
        text = self._user_text(convo)
        # Tách câu ở dấu chấm/chấm phẩy theo sau bởi khoảng trắng hoặc hết dòng,
        # để KHÔNG cắt số liệu như 50.000.000
        sentences = [s.strip().rstrip(".;") for s in re.split(r"(?<=[.;])\s+|\n+", text) if s.strip()]
        cov = self.covered(convo)
        lines = ["### US-01 – Thanh toán online",
                 "**Mô tả:** Là " + self._role(sentences) +
                 ", tôi muốn thực hiện thanh toán online, để Chưa nêu trong tài liệu.",
                 "", "**Chúng ta sẽ làm:**"]
        ac = []
        for k, label, _q, kws in DIMENSIONS:
            if not cov[k]:
                continue
            for s in sentences:
                if any(kw in " " + s.lower() + " " for kw in kws):
                    lines.append(f"- [{label}] {s}")
                    ac.append(f"AC-{len(ac) + 1} ({label}): hệ thống đáp ứng đúng nội dung khách hàng nêu: «{s}»")
                    break
        lines += ["", "**Acceptance Criteria:**"] + [f"- {a}" for a in ac]
        if not complete:
            lines += ["", "**Thông tin còn thiếu / Câu hỏi mở:**"]
            for k, label, q, _ in DIMENSIONS:
                if not cov[k]:
                    lines.append(f"- {label}: {q} (chưa có câu trả lời)")
        return self._call(convo, "\n".join(lines))

    @staticmethod
    def _role(sentences):
        for s in sentences:
            for kw in DIMENSIONS[0][3]:
                if kw in s.lower():
                    return kw
        return "người dùng (chưa nêu rõ vai trò)"


class LLMBackend(Backend):
    """Backend gọi LLM thật. Lớp con cài `complete(system, user, as_json)`."""

    def complete(self, system, user, as_json=False):
        raise NotImplementedError

    def analyse(self, convo):
        return self.complete(SYSTEM_ANALYST, transcript(convo))

    def assess(self, convo, analysis):
        user = (f"{transcript(convo)}\n\n[Phân tích]\n{analysis}\n\n{PROMPT_ASSESS}\n"
                'Chỉ trả về JSON: {"status":"ENOUGH|NEED_INFO","missing":["..."],"questions":["1. ..."]}')
        raw = self.complete(SYSTEM_ANALYST, user, as_json=True)
        m = re.search(r"\{.*\}", raw, re.S)
        try:
            data = json.loads(m.group(0))
        except Exception:
            # Không đọc được JSON thì KHÔNG tự coi là ENOUGH: coi như chưa đủ và hỏi lại,
            # đồng thời gắn 'warning' để vòng lặp ghi cảnh báo vào log (không lỗi âm thầm)
            return {"status": "NEED_INFO", "missing": ["(không đọc được kết quả đánh giá)"],
                    "questions": ["1. Anh/chị vui lòng mô tả thêm chi tiết yêu cầu."],
                    "warning": "Không đọc được JSON đánh giá từ LLM, coi là NEED_INFO. Đầu ra thô: " + raw[:120]}
        status = "ENOUGH" if str(data.get("status", "")).upper() == "ENOUGH" else "NEED_INFO"
        return {"status": status, "missing": list(data.get("missing", [])),
                "questions": list(data.get("questions", []))[:QUESTIONS_PER_ROUND]}

    def draft(self, convo, complete):
        prompt = PROMPT_DRAFT_ENOUGH if complete else PROMPT_DRAFT_GAPS
        return self.complete(SYSTEM_WRITER, f"{transcript(convo)}\n\n{prompt}")


class AnthropicBackend(LLMBackend):
    name = "anthropic"

    def __init__(self):
        import anthropic  # pip install anthropic
        self.client = anthropic.Anthropic()
        self.model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-5")

    def complete(self, system, user, as_json=False):
        r = self.client.messages.create(model=self.model, max_tokens=2000, system=system, timeout=120,
                                        messages=[{"role": "user", "content": user}])
        self.tokens_used += r.usage.input_tokens + r.usage.output_tokens
        return "".join(b.text for b in r.content if getattr(b, "type", "") == "text")


class OllamaBackend(LLMBackend):
    name = "ollama"

    def __init__(self):
        self.host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
        self.model = os.environ.get("OLLAMA_MODEL", "llama3.1")

    def complete(self, system, user, as_json=False):
        body = {"model": self.model, "stream": False, "options": {"temperature": 0.2},
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        if as_json:
            body["format"] = "json"
        req = urllib.request.Request(self.host + "/api/chat", json.dumps(body).encode("utf-8"),
                                     {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=int(os.environ.get("OLLAMA_TIMEOUT", "120"))) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        self.tokens_used += data.get("prompt_eval_count", 0) + data.get("eval_count", 0)
        return data["message"]["content"]


# ---------------------------------------------------------------------------
# Kịch bản trả lời cho backend mock (lời khách hàng giả lập, không phải yêu cầu thật)
# ---------------------------------------------------------------------------
SCENARIOS = {
    # Khách trả lời đủ -> hoàn thành sau 3 vòng hỏi
    "success": [
        "Người dùng cuối là khách hàng của cửa hàng, thanh toán cho đơn hàng mua trên website. "
        "Hỗ trợ thẻ ATM nội địa, ví MoMo và QR qua cổng VNPay.",
        "Chỉ dùng VND, hạn mức tối đa 50.000.000 VND mỗi giao dịch. "
        "Nếu giao dịch thất bại hoặc hết hạn sau 15 phút thì đơn chuyển sang chờ thanh toán và cho phép thử lại. "
        "Hoàn tiền toàn phần khi hủy đơn trước khi giao hàng.",
        "Gửi email biên lai cho khách và đối soát cuối ngày với báo cáo của VNPay. "
        "Xác thực OTP theo chuẩn của ngân hàng, không lưu số thẻ.",
    ],
    # Khách trả lời vòng đầu rồi chọn Reject -> USER_STOPPED
    "user_stop": [
        "Người dùng cuối là khách hàng của cửa hàng, thanh toán cho đơn hàng mua trên website. "
        "Hỗ trợ thẻ ATM nội địa, ví MoMo và QR qua cổng VNPay.",
    ],
    # Khách trả lời thiếu/mơ hồ -> không bao giờ đủ, dừng do đạt giới hạn
    "max_rounds": [
        "Người dùng là khách hàng. Các phần còn lại tôi chưa chốt, để sau.",
        "Thanh toán cho hóa đơn dịch vụ. Bên kinh doanh chưa quyết định phần còn lại.",
        "Phần này chưa có thông tin, cần hỏi lại bên kinh doanh.",
        "Tạm thời chỉ biết là dùng VND.",
        "Vẫn chưa có thêm thông tin.",
    ],
}


# ---------------------------------------------------------------------------
# Vòng lặp chính
# ---------------------------------------------------------------------------
class Logger:
    def __init__(self, path=None):
        self.f = None
        if path:
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
            self.f = open(path, "w", encoding="utf-8")

    def __call__(self, text=""):
        print(text)
        if self.f:
            self.f.write(text + "\n")
            self.f.flush()

    def close(self):
        if self.f:
            self.f.close()


STOP_REASONS = {
    "COMPLETED": "Đủ thông tin, đã tạo User Story và AC",
    "MAX_ROUNDS": "Đạt giới hạn số lần phân tích mà vẫn thiếu thông tin",
    "LOOP_LIMIT": "Đạt Maximum Loop Count của node Loop",
    "TOKEN_LIMIT": "Hết ngân sách token",
    "TIME_LIMIT": "Hết ngân sách thời gian (không tính thời gian chờ con người trả lời)",
    "USER_STOPPED": "Người dùng chọn Reject / dừng",
    "LLM_ERROR": "Lỗi khi gọi LLM (timeout, lỗi API, ...)",
}


class Budget:
    """Giới hạn token và thời gian. Thời gian chờ con người trả lời không bị tính."""

    def __init__(self, max_tokens, max_seconds):
        self.max_tokens, self.max_seconds = max_tokens, max_seconds
        self.t0 = time.monotonic()
        self.waited = 0.0

    def elapsed(self):
        return time.monotonic() - self.t0 - self.waited

    def exceeded(self, backend):
        if backend.tokens_used >= self.max_tokens:
            return "TOKEN_LIMIT"
        if self.elapsed() >= self.max_seconds:
            return "TIME_LIMIT"
        return None

    def text(self, backend):
        return f"tokens={backend.tokens_used}/{self.max_tokens} | time={self.elapsed():.1f}s/{self.max_seconds:g}s"


def fallback_draft(convo, missing):
    """Bản tóm tắt dự phòng khi không gọi được LLM để viết bản nháp."""
    lines = ["(Không tạo được bản nháp bằng LLM. Dưới đây là thông tin khách hàng đã cung cấp, giữ nguyên.)", ""]
    lines += [f"- {t}" for r, t in convo if r == "user"]
    if missing:
        lines += ["", "Thông tin còn thiếu theo lần đánh giá gần nhất:"] + [f"- {m}" for m in missing]
    return "\n".join(lines)


def run(requirement, backend, ask, max_rounds, log, budget):
    """Chạy vòng lặp. ask(questions) -> câu trả lời (str) hoặc None nếu người dùng dừng (reject).
    Mọi lần dừng đều đi qua wrap_up/finish nên luôn có stop reason rõ ràng trong log."""
    state = {"status": "", "missing": [], "questions": [], "round": 0}
    convo = [("user", requirement)]
    qa = 0                  # số vòng hỏi-đáp đã hoàn tất
    loop_count = 0          # số lần Loop đã thực thi (giống loopCounts của Flowise)
    loop_max = max_rounds   # Maximum Loop Count của node Loop

    def wrap_up(reason, passes, detail=None):
        log(f"[Stop] lý do dừng: {reason}" + (f" - {detail}" if detail else ""))
        try:
            out = backend.draft(convo, complete=False)
            log("[LLM: Bản nháp khi dừng] tạo bản nháp kèm danh sách thông tin còn thiếu")
        except Exception as e:  # không để lỗi âm thầm: ghi log và dùng bản dự phòng
            log(f"[CẢNH BÁO] Không tạo được bản nháp bằng LLM ({type(e).__name__}: {e}), dùng bản tóm tắt dự phòng")
            out = fallback_draft(convo, state["missing"])
        return finish(reason, passes, qa, out, log, budget, backend)

    log(f"[Start] Yêu cầu ban đầu: {requirement}")
    log(f"[Start] Giới hạn: MAX_ROUNDS={max_rounds} lần phân tích | Loop.maxLoopCount={loop_max} | "
        f"max_tokens={budget.max_tokens} | max_seconds={budget.max_seconds:g}")

    while True:
        n = state["round"] + 1
        reason = budget.exceeded(backend)
        if reason:   # kiểm tra trước mỗi vòng, kể cả sau khi nhận câu trả lời của con người
            return wrap_up(reason, n - 1, budget.text(backend))
        log(f"\n===== VÒNG PHÂN TÍCH {n}/{max_rounds} =====")

        try:
            analysis = backend.analyse(convo)
            log(f"[Agent: Phân tích yêu cầu] {analysis}")
            a = backend.assess(convo, analysis)
        except Exception as e:
            return wrap_up("LLM_ERROR", n - 1, f"{type(e).__name__}: {e}")
        if a.get("warning"):
            log(f"[CẢNH BÁO] {a['warning']}")
        state.update(status=a["status"], missing=a["missing"], questions=a["questions"])
        log(f"[LLM: Đánh giá độ đủ] status={a['status']} | missing={len(a['missing'])} mục")
        for m in a["missing"]:
            log(f"    - thiếu: {m}")
        log(f"[Budget] {budget.text(backend)}")

        ended = a["status"] == "ENOUGH"
        log(f"[Condition: Đủ thông tin?] status == ENOUGH -> {'TRUE' if ended else 'FALSE'}")
        if ended:
            try:
                out = backend.draft(convo, complete=True)
            except Exception as e:
                return wrap_up("LLM_ERROR", n, f"{type(e).__name__}: {e}")
            log("[LLM: Tạo User Story & AC] hoàn tất")
            return finish("COMPLETED", n, qa, out, log, budget, backend)

        state["round"] += 1
        log(f"[CustomFunction: Đếm vòng] round = {state['round']}")
        reached = state["round"] >= max_rounds
        log(f"[Condition: Đạt giới hạn?] round >= {max_rounds} -> {'TRUE' if reached else 'FALSE'}")
        if reached:
            return wrap_up("MAX_ROUNDS", n)

        reason = budget.exceeded(backend)
        log(f"[Condition: Còn ngân sách?] {budget.text(backend)} -> {'FALSE' if reason else 'TRUE'}")
        if reason:   # dừng trước khi hỏi con người, tránh hỏi một câu không còn được phân tích
            return wrap_up(reason, n, budget.text(backend))

        log("[Human Input] Câu hỏi làm rõ gửi cho khách hàng:")
        for q in a["questions"]:
            log(f"    {q}")
        t = time.monotonic()
        answer = ask(a["questions"])
        budget.waited += time.monotonic() - t
        if answer is None:
            log("[Human Input] Người dùng chọn REJECT (dừng)")
            return wrap_up("USER_STOPPED", n)
        log(f"[Human Input] Trả lời (proceed): {answer}")

        qa += 1
        convo.append(("assistant", "\n".join(a["questions"])))
        convo.append(("user", answer))

        loop_count += 1
        if loop_count >= loop_max:   # cùng điều kiện với node Loop của Flowise: chỉ quay lại khi count < max
            log(f"[Loop] đạt Maximum Loop Count ({loop_max}) -> dừng")
            return wrap_up("LOOP_LIMIT", n)
        log(f"[Loop] quay lại 'Phân tích yêu cầu' (loop {loop_count}/{loop_max})")


def finish(outcome, passes, qa_rounds, output, log, budget, backend):
    log("\n===== KẾT THÚC =====")
    log(f"Stop reason: {outcome} - {STOP_REASONS[outcome]}")
    log(f"Số lần phân tích: {passes} | số vòng hỏi-đáp đã hoàn tất: {qa_rounds} | {budget.text(backend)}")
    log("\n----- ĐẦU RA -----")
    log(output)
    return outcome, output


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--backend", choices=["mock", "anthropic", "ollama"], default="mock")
    p.add_argument("--scenario", choices=list(SCENARIOS), help="kịch bản trả lời có sẵn (chỉ với backend mock)")
    p.add_argument("--interactive", action="store_true", help="nhập câu trả lời từ bàn phím (gõ /stop để dừng)")
    p.add_argument("--requirement", default=DEFAULT_REQUIREMENT)
    p.add_argument("--max-rounds", type=int, default=MAX_ROUNDS_DEFAULT, help="số lần phân tích tối đa")
    p.add_argument("--max-tokens", type=int, default=MAX_TOKENS_DEFAULT, help="ngân sách token")
    p.add_argument("--max-seconds", type=float, default=MAX_SECONDS_DEFAULT,
                   help="ngân sách thời gian (giây), không tính thời gian chờ con người")
    p.add_argument("--inject-error-at-call", type=int,
                   help="(chỉ mock) giả lập lỗi LLM ở lần gọi thứ N để kiểm thử stop reason LLM_ERROR")
    p.add_argument("--log", help="đường dẫn file log")
    a = p.parse_args()

    if a.backend == "mock":
        backend = MockBackend(fail_at_call=a.inject_error_at_call)
    else:
        if a.inject_error_at_call:
            p.error("--inject-error-at-call chỉ dùng với backend mock")
        backend = {"anthropic": AnthropicBackend, "ollama": OllamaBackend}[a.backend]()
    log = Logger(a.log)

    if a.interactive:
        def ask(_q):
            t = input("Trả lời (/stop để dừng): ").strip()
            return None if t == "/stop" else t
    else:
        if not a.scenario:
            p.error("cần --scenario hoặc --interactive")
        answers = iter(SCENARIOS[a.scenario])

        def ask(_q):
            return next(answers, None)

    log(f"# Backend: {backend.name}" + ("  (LLM MÔ PHỎNG theo luật, KHÔNG phải mô hình thật; token = ước lượng ký tự/4)" if a.backend == "mock" else ""))
    if a.scenario:
        log(f"# Kịch bản trả lời giả lập: {a.scenario}")
    outcome, _ = run(a.requirement, backend, ask, a.max_rounds, log, Budget(a.max_tokens, a.max_seconds))
    log.close()
    return 0 if outcome == "COMPLETED" else 2


if __name__ == "__main__":
    sys.exit(main())
