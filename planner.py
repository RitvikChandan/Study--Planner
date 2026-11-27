"""
planner.py  --  The computational core: priority scoring, schedule
generation and overload (conflict) detection (Member 3)

PRIORITY SCORE (0 - ~15, higher = study this first)
    score = (0.5 * urgency + 0.3 * difficulty_points + 0.2 * workload) * type_weight

    urgency           : 2 - 10, depends on days left until the deadline
    difficulty_points : difficulty (1-5) x 2  ->  2 - 10
    workload          : remaining hours, capped at 10
    type_weight       : exam 1.5, project 1.3, assignment 1.2, revision 1.0
"""

from datetime import timedelta

TYPE_WEIGHT = {"exam": 1.5, "project": 1.3, "assignment": 1.2, "revision": 1.0}
SESSION_MAX = 2.0     # longest single study block (hours) before moving on


def remaining_hours(task):
    """Hours still needed for a task (never negative)."""
    return max(task["est_hours"] - task["hours_done"], 0.0)


def days_left(task, today):
    """Days until the deadline (0 = due today, negative = overdue)."""
    return (task["deadline"] - today).days


def urgency(days):
    """Convert days left into an urgency value from 2 to 10."""
    if days <= 0:
        return 10
    if days == 1:
        return 9
    if days <= 3:
        return 8
    if days <= 7:
        return 6
    if days <= 14:
        return 4
    return 2


def priority_score(task, today):
    """Compute the priority score of one task as of the given date."""
    u = urgency(days_left(task, today))
    d = task["difficulty"] * 2
    w = min(remaining_hours(task), 10)
    weight = TYPE_WEIGHT.get(task["type"], 1.0)
    return round((0.5 * u + 0.3 * d + 0.2 * w) * weight, 2)


def priority_label(score):
    """Turn a numeric score into HIGH / MEDIUM / LOW."""
    if score >= 8:
        return "HIGH"
    if score >= 5:
        return "MEDIUM"
    return "LOW"


def rank_tasks(tasks, today):
    """Return [(score, task), ...] for pending tasks, highest score first."""
    ranked = [(priority_score(t, today), t) for t in tasks if t["status"] == "pending"]
    ranked.sort(key=lambda pair: (-pair[0], pair[1]["deadline"]))
    return ranked


def print_ranking(tasks, today):
    """Show pending tasks ordered by priority."""
    ranked = rank_tasks(tasks, today)
    if not ranked:
        print("  No pending tasks to rank.")
        return
    print(f"{'Rank':<5}{'Score':<7}{'Level':<8}{'ID':<4}{'Subject':<12}{'Title':<20}"
          f"{'Days left':<10}{'Hrs left':<8}")
    print("-" * 74)
    for rank, (score, t) in enumerate(ranked, start=1):
        dl = days_left(t, today)
        dl_text = "OVERDUE" if dl < 0 else str(dl)
        print(f"{rank:<5}{score:<7}{priority_label(score):<8}{t['id']:<4}{t['subject'][:11]:<12}"
              f"{t['title'][:19]:<20}{dl_text:<10}{remaining_hours(t):<8g}")


def detect_conflicts(tasks, today, daily_hours):
    """
    Find deadlines that cannot be met with the given daily study hours.

    For every deadline date we add up the remaining hours of ALL pending tasks
    due on or before that date and compare it with the hours available from
    today up to that date. If the work is more than the capacity, report it.
    """
    warnings = []
    pending = [t for t in tasks if t["status"] == "pending" and remaining_hours(t) > 0]

    for t in pending:
        if days_left(t, today) < 0:
            warnings.append(f"OVERDUE: '{t['title']}' ({t['subject']}) was due "
                            f"{t['deadline']} and still needs {remaining_hours(t):g}h.")

    deadlines = []                       # each upcoming deadline date, once
    for t in pending:
        if t["deadline"] >= today and t["deadline"] not in deadlines:
            deadlines.append(t["deadline"])
    deadlines.sort()

    for d in deadlines:
        work = 0.0
        for t in pending:
            if t["deadline"] <= d:
                work += remaining_hours(t)
        capacity = daily_hours * ((d - today).days + 1)
        if work > capacity:
            warnings.append(f"OVERLOAD by {d}: {work:g}h of work but only {capacity:g}h "
                            f"available at {daily_hours:g}h/day (short by {work - capacity:g}h).")
    return warnings


def generate_schedule(tasks, today, daily_hours, num_days=7):
    """
    Build a day-by-day study plan (greedy algorithm).

    For each day:  sort tasks by that day's priority score, then give each
    task a study block of at most SESSION_MAX hours until the day is full.
    Returns (plan, leftover):  plan = {date: [(task, hours), ...]},
    leftover = {task_id: hours that did not fit in the plan window}.
    """
    pending = [t for t in tasks if t["status"] == "pending" and remaining_hours(t) > 0]
    left = {}
    by_id = {}
    for t in pending:
        left[t["id"]] = remaining_hours(t)
        by_id[t["id"]] = t
    plan = {}

    for offset in range(num_days):
        day = today + timedelta(days=offset)
        free = daily_hours
        blocks = {}                      # task id -> hours given today

        # tasks that can still be worked on today (overdue tasks stay eligible)
        candidates = [t for t in pending
                      if left[t["id"]] > 0 and (t["deadline"] >= day or t["deadline"] < today)]
        candidates.sort(key=lambda t: -priority_score(t, day))

        progress = True
        while free > 0 and progress:
            progress = False
            for t in candidates:
                if free <= 0:
                    break
                chunk = min(SESSION_MAX, left[t["id"]], free)
                if chunk > 0:
                    blocks[t["id"]] = round(blocks.get(t["id"], 0) + chunk, 2)
                    left[t["id"]] = round(left[t["id"]] - chunk, 2)
                    free = round(free - chunk, 2)
                    progress = True

        plan[day] = [(by_id[i], h) for i, h in blocks.items()]

    leftover = {}
    for i, h in left.items():
        if h > 0:
            leftover[i] = h
    return plan, leftover


def print_schedule(plan, leftover, tasks):
    """Print the study plan day by day."""
    planned_anything = False
    for blocks in plan.values():
        if len(blocks) > 0:
            planned_anything = True
    if not planned_anything:
        print("  Nothing to schedule - no pending work.")
        return
    for day, blocks in plan.items():
        total = 0
        for _, h in blocks:
            total += h
        print(f"\n{day.strftime('%a %d %b %Y')}   ({total:g}h planned)")
        if not blocks:
            print("   - free day")
        for t, h in blocks:
            print(f"   - {h:g}h  {t['subject']}: {t['title']}  (due {t['deadline']})")
    if leftover:
        print("\nStill unscheduled after this plan window:")
        for tid, h in leftover.items():
            for t in tasks:
                if t["id"] == tid:
                    print(f"   - {t['title']}: {h:g}h")
