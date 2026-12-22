"""Maintain the 140 acceptance checks; verification always requires human-supplied evidence."""
import argparse
import re
from datetime import datetime, timezone
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--set", action="append", default=[])
parser.add_argument("--task", required=True)
parser.add_argument("--next", required=True)
parser.add_argument("--evidence", required=True)
parser.add_argument("--last-completed")
parser.add_argument("--results")
parser.add_argument("--module")
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
path = root / "docs/TODO.fa.md"
text = path.read_text(encoding="utf-8")
marker = "## سابقه پیش از چک‌لیست جاری"
current, history = text.split(marker, 1)
if len(re.findall(r"^- \[[ x]\] \*\*\d+\.\d+\*\*", current, re.M)) != 140:
    raise SystemExit("Expected exactly 140 tracked acceptance checks")
states = {"verified": ("x", "✅"), "existing": ("x", "🟢"), "implemented": (" ", "🟡"),
          "progress": (" ", "🔵"), "not_started": (" ", "⬜"), "failed": (" ", "🔴"), "blocked": (" ", "⛔")}
for change in args.set:
    key, state = change.split("=", 1)
    checked, icon = states[state]
    pattern = rf"^- \[[ x]\] \*\*{re.escape(key)}\*\* \S+ "
    current, count = re.subn(pattern, f"- [{checked}] **{key}** {icon} ", current, count=1, flags=re.M)
    if count != 1:
        raise SystemExit("Unknown requirement: " + key)
verified = len(re.findall(r"^- \[x\]", current, re.M))
percent = f"{verified/140*100:.2f}"
current = re.sub(r"- \*\*پیشرفت تأییدشده:.*", f"- **پیشرفت تأییدشده: {percent}٪ ({verified} از ۱۴۰)**", current)
current = re.sub(r"- کل بندها:.*", f"- کل بندها: ۱۴۰؛ تأییدشده: {verified}؛ باقی‌مانده: {140-verified}.", current)
current = re.sub(r"- کار دقیق جاری:.*", "- کار دقیق جاری: " + args.task, current)
current = re.sub(r"- کار بعدی:.*", "- کار بعدی: " + args.next, current)
if args.module:
    current = re.sub(r"- ماژول جاری:.*", "- ماژول جاری: " + args.module, current)
if args.last_completed:
    current = re.sub(r"- آخرین کار تمام‌شده:.*", "- آخرین کار تمام‌شده: " + args.last_completed, current)
if args.results:
    current = re.sub(r"- آخرین نتایج واقعی:.*", "- آخرین نتایج واقعی: " + args.results, current)
for number in range(1, 21):
    count = len(re.findall(rf"^- \[x\] \*\*{number}\.\d+\*\*", current, re.M))
    current = re.sub(rf"(## {number}\. .*?) — [^\n]+", rf"\g<1> — {count/7*100:.2f}٪ ({count}/۷)", current)
stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
current = re.sub(r"به‌روزرسانی: [^؛]+؛", f"به‌روزرسانی: {stamp[:10]}؛", current, count=1)
entry = f"\n\nبه‌روزرسانی {stamp}: {args.evidence}\n"
path.write_text(current + entry + "\n" + marker + history, encoding="utf-8")
with (root / "docs/HANDOFF.md").open("a", encoding="utf-8") as handoff:
    handoff.write(f"\n\n## Milestone {stamp}\n\nVerified: {verified}/140 ({percent}%).\nEvidence: {args.evidence}\nCurrent: {args.task}\nNext: {args.next}\n")
print(f"Verified {verified}/140 ({percent}%)")
