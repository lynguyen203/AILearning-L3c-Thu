#!/usr/bin/env bash
# Demo: chạy -> bị kill giữa chừng -> xem trạng thái -> chạy tiếp từ checkpoint -> kiểm chứng.
# Ghi ra: plan_state.json, PLAN.md (kết quả cuối), snapshots/ (trạng thái ngay sau khi bị kill), logs/
set -u
cd "$(dirname "$0")"
rm -rf plan_state.json plan_state.json.bak PLAN.md snapshots logs
mkdir -p snapshots logs

echo "##### LẦN 1: chạy, bị kill khi đang làm T4 #####"
python3 planner_agent.py run --requirement-file requirement_sample.txt --crash-during T4 \
  --log logs/run1_interrupted.log
echo "(mã thoát lần 1 = $?  -> 137 nghĩa là tiến trình bị kill)"

# Lưu lại trạng thái ngay sau khi bị kill để làm bằng chứng (T4 còn in_progress)
cp plan_state.json snapshots/plan_state.after_crash.json
cp PLAN.md snapshots/PLAN.after_crash.md

echo; echo "##### Trạng thái sau khi bị kill #####"
python3 planner_agent.py status --log logs/status_after_crash.log

echo; echo "##### LẦN 2: chạy lại đúng lệnh cũ (không cờ gián đoạn) -> tiếp tục từ checkpoint #####"
python3 planner_agent.py run --requirement-file requirement_sample.txt --log logs/run2_resume.log
echo "(mã thoát lần 2 = $?)"

echo; echo "##### Kiểm chứng không chạy lại nhiệm vụ đã xong #####"
python3 planner_agent.py verify --log logs/verify.log
