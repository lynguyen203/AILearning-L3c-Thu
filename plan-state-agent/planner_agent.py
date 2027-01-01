#!/usr/bin/env python3
"""
Agent lập kế hoạch phân tích một yêu cầu nghiệp vụ phức tạp, chia thành nhiệm vụ nhỏ,
quản lý trạng thái và chạy tiếp được sau khi bị gián đoạn mà không làm lại bước đã xong.

Kế hoạch và tiến độ được lưu ra 2 file (ghi nguyên tử: ghi file tạm -> fsync -> os.replace):
  plan_state.json   trạng thái máy đọc được (nhiệm vụ, phụ thuộc, trạng thái, kết quả, lịch sử sự kiện)
  PLAN.md           bản đọc được cho người (checklist, còn thiếu gì), được sinh lại sau MỖI checkpoint

Checkpoint:
  - TRƯỚC khi làm một nhiệm vụ: đánh dấu in_progress, tăng attempts, lưu file
  - SAU khi làm xong: đánh dấu done kèm kết quả, lưu file
Nếu tiến trình chết giữa chừng, nhiệm vụ còn in_progress sẽ được phát hiện ở lần chạy sau
(đánh dấu interrupted) và chạy lại; nhiệm vụ đã done không bao giờ chạy lại.

Lệnh:
  python planner_agent.py run    --requirement-file requirement_sample.txt --state plan_state.json
  python planner_agent.py status --state plan_state.json
  python planner_agent.py verify --state plan_state.json

Tùy chọn kiểm thử gián đoạn (chỉ cho lệnh run):
  --crash-during T4   tiến trình tự kết thúc đột ngột (os._exit 137) khi đang làm T4, lần chạy đầu
  --stop-after N      dừng có chủ đích sau khi hoàn thành N nhiệm vụ trong lần chạy này
Ctrl+C cũng được xử lý: trạng thái đã lưu, chạy lại lệnh `run` là tiếp tục.

Backend: mock (mặc định, quy tắc cố định, không gọi mạng), anthropic, ollama.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import time
from datetime import datetime, timezone

MAX_ATTEMPTS = 3
STATE_VERSION = 1
ICON = {"done": "[x]", "in_progress": "[~]", "interrupted": "[~]", "pending": "[ ]", "failed": "[!]"}
LABEL = {"done": "Hoàn thành", "in_progress": "Đang làm", "interrupted": "Bị gián đoạn, chờ chạy lại",
         "pending": "Chưa làm", "failed": "Lỗi"}


def now():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


# ---------------------------------------------------------------------------
# Lưu / đọc trạng thái (nguyên tử)
# ---------------------------------------------------------------------------
def atomic_write(path, text):
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp_", suffix=".part")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)   # thay thế nguyên tử: file luôn ở trạng thái cũ hoặc mới, không bao giờ nửa vời
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def md_path(state_path):
    return os.path.join(os.path.dirname(os.path.abspath(state_path)), "PLAN.md")


def save(state, path, event=None, task=None, detail=None):
    state["updated_at"] = now()
    if event:
        state["history"].append({"ts": now(), "event": event, "task": task, "detail": detail})
    atomic_write(path, json.dumps(state, ensure_ascii=False, indent=2) + "\n")
    atomic_write(md_path(path), render_md(state))


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def counts(state):
    c = {}
    for t in state["tasks"]:
        c[t["status"]] = c.get(t["status"], 0) + 1
    return c


def render_md(state):
    tasks = state["tasks"]
    done = [t for t in tasks if t["status"] == "done"]
    rest = [t for t in tasks if t["status"] != "done"]
    L = ["# Kế hoạch và trạng thái thực hiện", "",
         f"- Trạng thái chung: **{state['status']}** | Tiến độ: **{len(done)}/{len(tasks)}** nhiệm vụ hoàn thành",
         f"- Tạo lúc: {state['created_at']} | Cập nhật lúc: {state['updated_at']} | Backend: {state['backend']}",
         f"- Mã yêu cầu (sha256, rút gọn): `{state['requirement_sha256'][:12]}`", "",
         "## Yêu cầu gốc", "", "> " + state["requirement"].strip().replace("\n", "\n> "), "",
         "## Danh sách nhiệm vụ", "",
         "| | ID | Nhiệm vụ | Phụ thuộc | Trạng thái | Số lần chạy | Kết quả (rút gọn) |",
         "|---|---|---|---|---|---|---|"]
    for t in tasks:
        res = (t.get("result") or t.get("error") or "").replace("\n", " ").replace("|", "/")
        L.append(f"| {ICON[t['status']]} | {t['id']} | {t['title']} | {', '.join(t['depends_on']) or '-'} | "
                 f"{LABEL[t['status']]} | {t['attempts']} | {res[:90]}{'…' if len(res) > 90 else ''} |")
    L += ["", "## Đã hoàn thành", ""] + ([f"- {t['id']} – {t['title']}" for t in done] or ["- (chưa có)"])
    L += ["", "## Còn thiếu", ""] + ([f"- {t['id']} – {t['title']} ({LABEL[t['status']]})" for t in rest] or ["- (không còn)"])
    L += ["", "## Lịch sử sự kiện (10 gần nhất)", ""]
    for h in state["history"][-10:]:
        L.append(f"- {h['ts']} | {h['event']}" + (f" | {h['task']}" if h.get("task") else "") +
                 (f" | {h['detail']}" if h.get("detail") else ""))
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------------
# Kiểm tra kế hoạch
# ---------------------------------------------------------------------------
def validate_plan(tasks):
    ids = [t["id"] for t in tasks]
    if len(set(ids)) != len(ids):
        raise ValueError("ID nhiệm vụ bị trùng")
    for t in tasks:
        for d in t["depends_on"]:
            if d not in ids:
                raise ValueError(f"{t['id']} phụ thuộc vào {d} không tồn tại")
    done, left = set(), list(tasks)
    while left:   # sắp xếp topo để phát hiện vòng phụ thuộc
        ready = [t for t in left if all(d in done for d in t["depends_on"])]
        if not ready:
            raise ValueError("Kế hoạch có vòng phụ thuộc")
        for t in ready:
            done.add(t["id"])
            left.remove(t)


def next_runnable(state):
    done = {t["id"] for t in state["tasks"] if t["status"] == "done"}
    for t in state["tasks"]:
        if t["status"] in ("pending", "interrupted", "failed") and t["attempts"] < MAX_ATTEMPTS \
                and all(d in done for d in t["depends_on"]):
            return t
    return None


# ---------------------------------------------------------------------------
# Backend
# ---------------------------------------------------------------------------
AMBIGUOUS = ["nhanh", "phù hợp", "tối ưu", "thân thiện", "v.v", "vân vân", "linh hoạt", "hợp lý"]


def split_clauses(requirement):
    """Tách các mục đánh số (1) (2) ... trong yêu cầu; không có thì tách theo câu."""
    parts = re.findall(r"\((\d+)\)\s*(.+?)(?=\s*\(\d+\)|\Z)", requirement.strip(), re.S)
    if parts:
        return [re.sub(r"\s+", " ", t).strip().rstrip(";.") for _, t in parts]
    return [s.strip() for s in re.split(r"(?<=[.;])\s+", requirement.strip()) if s.strip()]


class MockBackend:
    """Lập kế hoạch và thực thi theo quy tắc cố định (không gọi mạng). Chỉ dùng thông tin trong yêu cầu."""
    name = "mock"

    def plan(self, requirement):
        clauses = split_clauses(requirement)
        tasks = [{"id": "T1", "title": "Xác định phạm vi và các mục yêu cầu", "kind": "scope", "depends_on": [],
                  "description": "Liệt kê các mục trong yêu cầu gốc, giữ nguyên thuật ngữ khách hàng"}]
        analysis_ids = []
        for i, c in enumerate(clauses, 1):
            tid = f"T{len(tasks) + 1}"
            analysis_ids.append(tid)
            tasks.append({"id": tid, "title": f"Phân tích mục {i}: {c[:55]}{'…' if len(c) > 55 else ''}",
                          "kind": "analyse", "clause": i, "depends_on": ["T1"],
                          "description": f"Bóc điều kiện, đầu vào/đầu ra của mục ({i}) trong yêu cầu"})
        tid_us = f"T{len(tasks) + 1}"
        tasks.append({"id": tid_us, "title": "Viết User Story cho từng mục", "kind": "stories",
                      "depends_on": analysis_ids, "description": "Mỗi mục yêu cầu ít nhất một User Story"})
        tid_ac = f"T{len(tasks) + 1}"
        tasks.append({"id": tid_ac, "title": "Viết Acceptance Criteria", "kind": "ac", "depends_on": [tid_us],
                      "description": "Acceptance Criteria bám đúng nội dung yêu cầu"})
        tasks.append({"id": f"T{len(tasks) + 1}", "title": "Rà soát độ phủ và liệt kê điểm chưa rõ", "kind": "review",
                      "depends_on": [tid_us, tid_ac], "description": "Mục nào chưa có story, từ ngữ nào mơ hồ"})
        return tasks

    def execute(self, task, state):
        res = {t["id"]: t.get("result") or "" for t in state["tasks"]}
        clauses = split_clauses(state["requirement"])
        k = task["kind"]
        if k == "scope":
            return f"Yêu cầu gốc gồm {len(clauses)} mục: " + " | ".join(f"({i}) {c[:40]}…" for i, c in enumerate(clauses, 1))
        if k == "analyse":
            c = clauses[task["clause"] - 1]
            conds = [p.strip() for p in re.split(r",\s*|\s+và\s+", c) if p.strip()]
            return f"Mục {task['clause']}: «{c}». Điều kiện nêu trong yêu cầu ({len(conds)}): " + "; ".join(conds)
        if k == "stories":
            return " || ".join(f"US-{i:02d}: {c}" for i, c in enumerate(clauses, 1))
        if k == "ac":
            stories = [s for s in res[task["depends_on"][0]].split(" || ")]
            return " || ".join(f"AC-{i:02d}: hệ thống đáp ứng đúng nội dung «{s.split(': ', 1)[1]}»"
                               for i, s in enumerate(stories, 1))
        if k == "review":
            us = res[task["depends_on"][0]]
            covered = sum(1 for c in clauses if c in us)
            amb = sorted({w for w in AMBIGUOUS if w in state["requirement"].lower()})
            return (f"Độ phủ: {covered}/{len(clauses)} mục có User Story. "
                    + ("Từ ngữ mơ hồ cần hỏi lại khách hàng: " + ", ".join(f"«{w}»" for w in amb) if amb
                       else "Không phát hiện từ ngữ mơ hồ theo danh sách kiểm tra."))
        raise ValueError(f"kind không hỗ trợ: {k}")


class LLMBackend:
    """Backend LLM thật (chưa kiểm thử trong môi trường này)."""

    def complete(self, system, user, as_json=False):
        raise NotImplementedError

    def plan(self, requirement):
        system = ("Bạn là Business Analyst. Chia yêu cầu nghiệp vụ thành các nhiệm vụ phân tích nhỏ, có thứ tự và phụ thuộc. "
                  "Chỉ dùng thông tin trong yêu cầu, không thêm yêu cầu mới. Trả lời bằng tiếng Việt.")
        user = (f"Yêu cầu:\n{requirement}\n\nChỉ trả về JSON: "
                '{"tasks":[{"id":"T1","title":"...","description":"...","depends_on":[]}]}. '
                "Id dạng T1, T2...; 5 đến 12 nhiệm vụ; nhiệm vụ cuối là rà soát độ phủ và điểm chưa rõ.")
        m = re.search(r"\{.*\}", self.complete(system, user, as_json=True), re.S)
        tasks = json.loads(m.group(0))["tasks"]
        return [{"id": t["id"], "title": t["title"], "kind": "llm", "depends_on": list(t.get("depends_on", [])),
                 "description": t.get("description", "")} for t in tasks]

    def execute(self, task, state):
        ctx = "\n".join(f"[{t['id']}] {t['title']}: {t['result']}" for t in state["tasks"]
                        if t["status"] == "done" and t["id"] in task["depends_on"])
        system = ("Bạn là Business Analyst. Thực hiện đúng một nhiệm vụ. Chỉ dùng thông tin trong yêu cầu và kết quả "
                  "các bước trước; không bịa. Điều chưa rõ ghi là 'Chưa rõ'. Trả lời bằng tiếng Việt, ngắn gọn.")
        user = (f"Yêu cầu gốc:\n{state['requirement']}\n\nKết quả các bước trước:\n{ctx or '(không có)'}\n\n"
                f"Nhiệm vụ {task['id']}: {task['title']}\n{task['description']}")
        return self.complete(system, user).strip()


class AnthropicBackend(LLMBackend):
    name = "anthropic"

    def __init__(self):
        import anthropic
        self.client = anthropic.Anthropic()
        self.model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-5")

    def complete(self, system, user, as_json=False):
        r = self.client.messages.create(model=self.model, max_tokens=2000, system=system, timeout=120,
                                        messages=[{"role": "user", "content": user}])
        return "".join(b.text for b in r.content if getattr(b, "type", "") == "text")


class OllamaBackend(LLMBackend):
    name = "ollama"

    def __init__(self):
        self.host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
        self.model = os.environ.get("OLLAMA_MODEL", "llama3.1")

    def complete(self, system, user, as_json=False):
        import urllib.request
        body = {"model": self.model, "stream": False, "options": {"temperature": 0.2},
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        if as_json:
            body["format"] = "json"
        req = urllib.request.Request(self.host + "/api/chat", json.dumps(body).encode("utf-8"),
                                     {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=int(os.environ.get("OLLAMA_TIMEOUT", "120"))) as resp:
            return json.loads(resp.read().decode("utf-8"))["message"]["content"]


# ---------------------------------------------------------------------------
# Log
# ---------------------------------------------------------------------------
class Logger:
    def __init__(self, path=None):
        self.f = None
        if path:
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
            self.f = open(path, "w", encoding="utf-8")

    def __call__(self, text=""):
        print(text, flush=True)
        if self.f:
            self.f.write(text + "\n")
            self.f.flush()
            os.fsync(self.f.fileno())   # log phải còn nguyên kể cả khi tiến trình bị kill ngay sau đó


def summary_line(state):
    done = [t["id"] for t in state["tasks"] if t["status"] == "done"]
    rest = [t["id"] for t in state["tasks"] if t["status"] != "done"]
    return f"Đã hoàn thành ({len(done)}): {', '.join(done) or '-'} | Còn thiếu ({len(rest)}): {', '.join(rest) or '-'}"


# ---------------------------------------------------------------------------
# Lệnh run: lập kế hoạch (nếu chưa có) hoặc chạy tiếp từ checkpoint
# ---------------------------------------------------------------------------
def cmd_run(a, log):
    requirement = open(a.requirement_file, encoding="utf-8").read().strip()
    backend = {"mock": MockBackend, "anthropic": AnthropicBackend, "ollama": OllamaBackend}[a.backend]()
    resumed = False

    if os.path.exists(a.state) and not a.replan:
        try:
            state = load(a.state)
        except (json.JSONDecodeError, OSError) as e:
            log(f"[LỖI] File trạng thái hỏng hoặc không đọc được: {e}. Không tự ghi đè; kiểm tra file hoặc dùng --replan.")
            return 4
        if state.get("requirement_sha256") != sha(requirement):
            log("[LỖI] Yêu cầu đã thay đổi so với lúc lập kế hoạch. Không chạy tiếp để tránh lẫn kết quả cũ. "
                "Dùng --replan để lập lại (bản cũ được lưu thành .bak).")
            return 4
        resumed = True
        log(f"[Resume] Tìm thấy trạng thái đã lưu: {a.state} (cập nhật lần cuối {state['updated_at']})")
        log(f"[Resume] {summary_line(state)}")
        for t in state["tasks"]:
            if t["status"] == "in_progress":   # tiến trình trước chết khi đang làm nhiệm vụ này
                t["status"] = "interrupted"
                log(f"[Resume] {t['id']} đang dở khi bị dừng (in_progress, lần chạy {t['attempts']}) -> chạy lại từ đầu")
                state["history"].append({"ts": now(), "event": "task_interrupted_detected", "task": t["id"],
                                         "detail": f"attempts={t['attempts']}"})
        save(state, a.state, "resumed", detail=summary_line(state))
    else:
        if os.path.exists(a.state) and a.replan:
            os.replace(a.state, a.state + ".bak")
            log(f"[Replan] Đã lưu trạng thái cũ thành {a.state}.bak")
        log("[Plan] Chưa có trạng thái -> lập kế hoạch mới")
        tasks = backend.plan(requirement)
        validate_plan(tasks)
        for t in tasks:
            t.update(status="pending", attempts=0, started_at=None, finished_at=None, result=None, error=None)
        state = {"version": STATE_VERSION, "status": "in_progress", "backend": backend.name,
                 "requirement": requirement, "requirement_sha256": sha(requirement),
                 "created_at": now(), "updated_at": now(), "tasks": tasks, "history": []}
        save(state, a.state, "plan_created", detail=f"{len(tasks)} nhiệm vụ")
        log(f"[Plan] Đã chia thành {len(tasks)} nhiệm vụ, lưu vào {a.state} và {os.path.relpath(md_path(a.state))}:")
        for t in tasks:
            log(f"    {t['id']}  {t['title']}  (phụ thuộc: {', '.join(t['depends_on']) or '-'})")

    executed = 0
    skipped = [t["id"] for t in state["tasks"] if t["status"] == "done"]
    if resumed and skipped:
        log(f"[Resume] BỎ QUA các nhiệm vụ đã xong (không chạy lại): {', '.join(skipped)}")

    try:
        while True:
            t = next_runnable(state)
            if t is None:
                break
            t["status"], t["started_at"] = "in_progress", now()
            t["attempts"] += 1
            save(state, a.state, "task_started", t["id"], f"attempt={t['attempts']}")   # checkpoint TRƯỚC khi làm
            log(f"[Run] {t['id']} bắt đầu (lần {t['attempts']}): {t['title']}")

            if a.crash_during == t["id"] and t["attempts"] == 1:
                log(f"[CRASH] Giả lập tiến trình bị kill khi đang làm {t['id']} (os._exit 137). "
                    f"Trạng thái {t['id']} trong file đang là in_progress.")
                os._exit(137)

            try:
                result = backend.execute(t, state)
            except Exception as e:
                t["status"], t["error"], t["finished_at"] = "failed", f"{type(e).__name__}: {e}", now()
                save(state, a.state, "task_failed", t["id"], t["error"])
                log(f"[LỖI] {t['id']} thất bại: {t['error']} (lần {t['attempts']}/{MAX_ATTEMPTS}); trạng thái đã lưu, "
                    f"chạy lại lệnh run để thử lại")
                return 2
            t["status"], t["result"], t["error"], t["finished_at"] = "done", result, None, now()
            save(state, a.state, "task_done", t["id"])                                   # checkpoint SAU khi làm xong
            executed += 1
            log(f"[Done] {t['id']} hoàn thành -> đã lưu checkpoint")

            if a.stop_after and executed >= a.stop_after and next_runnable(state):
                log(f"[Stop] Dừng có chủ đích sau {executed} nhiệm vụ. {summary_line(state)}")
                return 3
    except KeyboardInterrupt:
        log("[Interrupted] Nhận Ctrl+C. Trạng thái đã lưu; chạy lại lệnh run để tiếp tục.")
        return 130

    blocked = [t["id"] for t in state["tasks"] if t["status"] != "done"]
    state["status"] = "completed" if not blocked else "blocked"
    save(state, a.state, "run_finished", detail=state["status"])
    log(f"[Kết thúc] Trạng thái: {state['status']} | lần chạy này đã thực hiện {executed} nhiệm vụ | {summary_line(state)}")
    if blocked:
        log(f"[Kết thúc] Nhiệm vụ không thể hoàn thành (đã thử tối đa {MAX_ATTEMPTS} lần hoặc bị chặn): {', '.join(blocked)}")
        return 2
    return 0


def cmd_status(a, log):
    if not os.path.exists(a.state):
        log(f"Chưa có file trạng thái: {a.state}")
        return 1
    s = load(a.state)
    log(f"Trạng thái chung: {s['status']} | cập nhật lần cuối: {s['updated_at']}")
    log(summary_line(s))
    for t in s["tasks"]:
        log(f"  {ICON[t['status']]} {t['id']}  {LABEL[t['status']]:<28} lần chạy={t['attempts']}  {t['title']}")
    return 0


def cmd_verify(a, log):
    """Kiểm chứng: không nhiệm vụ nào đã done mà bị chạy lại sau lần resume, và số lần start khớp attempts."""
    s = load(a.state)
    ok = True
    hist = s["history"]
    starts, dones = {}, {}
    for h in hist:
        if h["event"] == "task_started":
            starts[h["task"]] = starts.get(h["task"], 0) + 1
        if h["event"] == "task_done":
            dones[h["task"]] = dones.get(h["task"], 0) + 1
    for t in s["tasks"]:
        i = t["id"]
        cond = t["status"] == "done" and dones.get(i) == 1 and starts.get(i) == t["attempts"]
        log(f"  {i}: status={t['status']} | số lần start={starts.get(i, 0)} | số lần done={dones.get(i, 0)} | attempts={t['attempts']} -> {'OK' if cond else 'LỖI'}")
        ok &= cond
    # không có task_started của nhiệm vụ đã done (trước lần resume) xuất hiện sau sự kiện resumed
    done_so_far, done_at_resume = set(), set()
    for h in hist:
        if h["event"] == "task_done":
            done_so_far.add(h["task"])
        elif h["event"] == "resumed":
            done_at_resume = set(done_so_far)   # những nhiệm vụ đã xong tại thời điểm resume
        elif h["event"] == "task_started" and h["task"] in done_at_resume:
            log(f"  LỖI: {h['task']} đã xong trước lần resume nhưng bị chạy lại")
            ok = False
    resumes = sum(1 for h in hist if h["event"] == "resumed")
    log(f"Số lần resume: {resumes} | Kết quả kiểm chứng: {'ĐẠT – không nhiệm vụ nào đã xong bị chạy lại' if ok else 'KHÔNG ĐẠT'}")
    return 0 if ok else 1


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("run", "status", "verify"):
        sp = sub.add_parser(name)
        sp.add_argument("--state", default="plan_state.json")
        sp.add_argument("--log")
        if name == "run":
            sp.add_argument("--requirement-file", default="requirement_sample.txt")
            sp.add_argument("--backend", choices=["mock", "anthropic", "ollama"], default="mock")
            sp.add_argument("--crash-during", help="ID nhiệm vụ: giả lập bị kill khi đang làm nhiệm vụ này (lần chạy đầu)")
            sp.add_argument("--stop-after", type=int, help="dừng có chủ đích sau N nhiệm vụ hoàn thành")
            sp.add_argument("--replan", action="store_true", help="lập lại kế hoạch (lưu bản cũ thành .bak)")
    a = p.parse_args()
    log = Logger(a.log)
    return {"run": cmd_run, "status": cmd_status, "verify": cmd_verify}[a.cmd](a, log)


if __name__ == "__main__":
    sys.exit(main())
