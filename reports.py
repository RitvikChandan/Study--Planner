"""
reports.py  --  Analysis, summaries and visualisation (Member 4)

Contains: subject-wise summary, weakest-subject detection, rule-based advice,
a text report saved to report.txt, a text bar chart and an optional
Matplotlib chart saved as progress_chart.png.
"""

from datetime import timedelta
from planner import rank_tasks, days_left, remaining_hours, detect_conflicts, priority_label

REPORT_FILE = "report.txt"
CHART_FILE = "progress_chart.png"


def subject_summary(tasks):
    """Return {subject: {tasks, done, est, hours_done, pct}} using a dictionary."""
    summary = {}
    for t in tasks:
        s = summary.setdefault(t["subject"], {"tasks": 0, "done": 0, "est": 0.0, "hours_done": 0.0})
        s["tasks"] += 1
        s["est"] += t["est_hours"]
        s["hours_done"] += min(t["hours_done"], t["est_hours"])
        if t["status"] == "done":
            s["done"] += 1
    for s in summary.values():
        s["pct"] = round(100 * s["hours_done"] / s["est"], 1) if s["est"] > 0 else 0.0
    return summary


def weakest_subject(summary):
    """Subject with the lowest completion percentage (None if no data)."""
    if not summary:
        return None
    return min(summary, key=lambda name: summary[name]["pct"])


def hours_per_day(log, today, num_days=7):
    """Return [(date, hours)] for the last num_days days (oldest first)."""
    totals = {}
    for date, _tid, _subj, hours in log:
        totals[date] = totals.get(date, 0) + hours
    days = [today - timedelta(days=i) for i in range(num_days - 1, -1, -1)]
    return [(d, totals.get(d, 0)) for d in days]


def advice(tasks, today, daily_hours):
    """Simple rule-based suggestions."""
    tips = []
    ranked = rank_tasks(tasks, today)
    if ranked:
        score, top = ranked[0]
        tips.append(f"Start with '{top['title']}' ({top['subject']}) - priority score {score}.")
    for score, t in ranked:
        if days_left(t, today) <= 2 and t["hours_done"] == 0:
            tips.append(f"'{t['title']}' is due very soon and you have not started it.")
    weak = weakest_subject(subject_summary(tasks))
    if weak:
        tips.append(f"{weak} has the lowest completion - give it extra time this week.")
    if detect_conflicts(tasks, today, daily_hours):
        tips.append("Your workload is too high for your daily hours - increase hours or move deadlines.")
    return tips


def build_report(tasks, log, today, daily_hours):
    """Create the full text report as one string."""
    lines = []
    lines.append("=" * 60)
    lines.append(f"STUDY PLANNER REPORT   -   {today.strftime('%d %b %Y')}")
    lines.append("=" * 60)

    total = len(tasks)
    done = 0
    overdue = 0
    for t in tasks:
        if t["status"] == "done":
            done += 1
        elif days_left(t, today) < 0:
            overdue += 1
    lines.append(f"Total tasks: {total}   Completed: {done}   Pending: {total - done}   Overdue: {overdue}")

    lines.append("\nSUBJECT-WISE PROGRESS")
    summary = subject_summary(tasks)
    if not summary:
        lines.append("  (no data)")
    for name, s in sorted(summary.items()):
        lines.append(f"  {name:<14} tasks {s['done']}/{s['tasks']}   hours {s['hours_done']:g}/{s['est']:g}   {s['pct']}%")
    weak = weakest_subject(summary)
    if weak:
        lines.append(f"  -> Weakest subject: {weak}")

    lines.append("\nTOP PRIORITY TASKS")
    for score, t in rank_tasks(tasks, today)[:3]:
        lines.append(f"  [{priority_label(score)}] {score}  {t['subject']}: {t['title']} (due {t['deadline']})")

    lines.append("\nLAST 7 DAYS - HOURS STUDIED")
    for d, h in hours_per_day(log, today):
        lines.append(f"  {d.strftime('%a %d %b')}  {'#' * int(round(h * 2))} {h:g}h")

    lines.append("\nWARNINGS")
    warnings = detect_conflicts(tasks, today, daily_hours)
    lines.extend(["  - " + w for w in warnings] if warnings else ["  None - workload looks manageable."])

    lines.append("\nADVICE")
    tips = advice(tasks, today, daily_hours)
    lines.extend(["  - " + tip for tip in tips] if tips else ["  Add some tasks to get advice."])
    return "\n".join(lines)


def save_report(text):
    """Write the report string to report.txt."""
    with open(REPORT_FILE, "w") as f:
        f.write(text + "\n")


def save_chart(tasks):
    """Save a bar chart (hours done vs estimated, per subject). Needs matplotlib."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  matplotlib is not installed - skipping the chart (run: pip install matplotlib).")
        return False
    summary = subject_summary(tasks)
    if not summary:
        print("  No data for a chart yet.")
        return False
    names = sorted(summary)
    est = [summary[n]["est"] for n in names]
    done = [summary[n]["hours_done"] for n in names]
    x = range(len(names))
    plt.figure(figsize=(7, 4))
    plt.bar([i - 0.2 for i in x], est, width=0.4, label="Estimated hours")
    plt.bar([i + 0.2 for i in x], done, width=0.4, label="Hours studied")
    plt.xticks(list(x), names)
    plt.ylabel("Hours")
    plt.title("Study progress by subject")
    plt.legend()
    plt.tight_layout()
    plt.savefig(CHART_FILE, dpi=120)
    plt.close()
    return True
