"""
tests.py  --  Automated tests for the Smart Study Planner.

Run with:   python tests.py

Each test is a small function that uses assert. The runner at the bottom
calls every test, catches AssertionError (exception handling) and prints
PASS or FAIL.  The tests cover planner.py, reports.py and storage.py.
"""

import os
from datetime import date

import planner
import reports
import storage

TODAY = date(2026, 10, 6)


def make_task(tid, subject, deadline, difficulty=3, est=4.0, done=0.0,
              ttype="assignment", status="pending"):
    return {"id": tid, "subject": subject, "title": f"Task {tid}", "type": ttype,
            "deadline": deadline, "difficulty": difficulty, "est_hours": est,
            "hours_done": done, "status": status}


def total_hours(blocks):
    total = 0
    for _, h in blocks:
        total += h
    return total


# ---------------------------------------------------------- planner.py
def test_urgency_boundaries():
    assert planner.urgency(-3) == 10          # overdue
    assert planner.urgency(0) == 10           # due today
    assert planner.urgency(1) == 9
    assert planner.urgency(3) == 8
    assert planner.urgency(7) == 6
    assert planner.urgency(14) == 4
    assert planner.urgency(15) == 2


def test_priority_score_value():
    # exam, 6 days left (urgency 6), difficulty 5 -> 10, remaining 6h
    t = make_task(1, "Maths", date(2026, 10, 12), difficulty=5, est=10, done=4, ttype="exam")
    assert planner.priority_score(t, TODAY) == 10.8


def test_exam_ranks_above_assignment_when_otherwise_equal():
    a = make_task(1, "A", date(2026, 10, 10), ttype="exam")
    b = make_task(2, "B", date(2026, 10, 10), ttype="assignment")
    assert planner.priority_score(a, TODAY) > planner.priority_score(b, TODAY)


def test_ranking_ignores_done_tasks():
    tasks = [make_task(1, "A", date(2026, 10, 7), status="done"),
             make_task(2, "B", date(2026, 10, 20))]
    ranked = planner.rank_tasks(tasks, TODAY)
    assert len(ranked) == 1
    assert ranked[0][1]["id"] == 2


def test_labels():
    assert planner.priority_label(8) == "HIGH"
    assert planner.priority_label(5) == "MEDIUM"
    assert planner.priority_label(4.99) == "LOW"


def test_overload_detected():
    tasks = [make_task(1, "A", date(2026, 10, 7), est=6.0)]   # 2 days x 2h = 4h
    assert len(planner.detect_conflicts(tasks, TODAY, 2.0)) == 1


def test_no_overload_when_exactly_enough():
    tasks = [make_task(1, "A", date(2026, 10, 7), est=4.0)]   # 4h needed, 4h capacity
    assert planner.detect_conflicts(tasks, TODAY, 2.0) == []


def test_overdue_warning():
    tasks = [make_task(1, "A", date(2026, 10, 1), est=4.0)]
    warnings = planner.detect_conflicts(tasks, TODAY, 4.0)
    assert "OVERDUE" in warnings[0]


def test_schedule_respects_daily_hours_and_deadlines():
    tasks = [make_task(1, "A", date(2026, 10, 9), est=6.0),
             make_task(2, "B", date(2026, 10, 20), est=10.0, ttype="exam")]
    plan, _ = planner.generate_schedule(tasks, TODAY, 3.0, 10)
    for day, blocks in plan.items():
        assert total_hours(blocks) <= 3.0 + 1e-9
        for t, _h in blocks:
            assert t["deadline"] >= day       # never scheduled after its deadline


def test_schedule_empty_when_no_tasks():
    plan, leftover = planner.generate_schedule([], TODAY, 4.0, 3)
    assert len(plan) == 3
    for blocks in plan.values():
        assert blocks == []
    assert leftover == {}


def test_schedule_total_hours_match_work():
    tasks = [make_task(1, "A", date(2026, 10, 12), est=5.0, done=1.0)]   # 4h left
    plan, leftover = planner.generate_schedule(tasks, TODAY, 4.0, 7)
    scheduled = 0
    for blocks in plan.values():
        scheduled += total_hours(blocks)
    assert scheduled == 4.0
    assert leftover == {}


def test_leftover_reported_when_plan_window_too_short():
    tasks = [make_task(1, "A", date(2026, 10, 30), est=20.0)]
    _, leftover = planner.generate_schedule(tasks, TODAY, 2.0, 3)   # only 6h fit
    assert leftover == {1: 14.0}


# ---------------------------------------------------------- reports.py
def test_weakest_subject():
    tasks = [make_task(1, "Maths", date(2026, 10, 9), est=4, done=4, status="done"),
             make_task(2, "Physics", date(2026, 10, 9), est=4, done=1)]
    assert reports.weakest_subject(reports.subject_summary(tasks)) == "Physics"


def test_weakest_subject_empty():
    assert reports.weakest_subject({}) is None


def test_hours_per_day_covers_seven_days():
    log = [(date(2026, 10, 5), 1, "Maths", 2.0), (date(2026, 10, 5), 2, "Physics", 1.5)]
    result = reports.hours_per_day(log, TODAY)
    assert len(result) == 7
    assert result[-2] == (date(2026, 10, 5), 3.5)     # 5 Oct is the second-last day
    assert result[-1] == (TODAY, 0)


def test_report_text_contains_sections():
    tasks = [make_task(1, "Maths", date(2026, 10, 12), difficulty=5, est=10, done=4, ttype="exam")]
    text = reports.build_report(tasks, [], TODAY, 4.0)
    assert "STUDY PLANNER REPORT" in text
    assert "SUBJECT-WISE PROGRESS" in text
    assert "Weakest subject: Maths" in text


# ---------------------------------------------------------- storage.py
def test_save_and_load_round_trip():
    storage.TASK_FILE = "_test_tasks.csv"          # use a throw-away file
    tasks = [make_task(7, "Maths", date(2026, 10, 12), difficulty=4, est=6.5, done=1.5, ttype="exam")]
    storage.save_tasks(tasks)
    loaded = storage.load_tasks()
    os.remove(storage.TASK_FILE)
    assert loaded == tasks


def test_corrupted_rows_are_skipped():
    storage.TASK_FILE = "_test_tasks.csv"
    with open(storage.TASK_FILE, "w") as f:
        f.write("id,subject,title,type,deadline,difficulty,est_hours,hours_done,status\n")
        f.write("1,Maths,Exam,exam,2026-10-12,5,10.0,4.0,pending\n")
        f.write("x,y\n")
        f.write("2,Bad,Row,exam,notadate,3,2,0,pending\n")
    loaded = storage.load_tasks()
    os.remove(storage.TASK_FILE)
    assert len(loaded) == 1
    assert loaded[0]["id"] == 1


def test_next_id():
    assert storage.next_id([]) == 1
    assert storage.next_id([make_task(1, "A", TODAY), make_task(5, "B", TODAY)]) == 6


# ---------------------------------------------------------- runner
ALL_TESTS = [
    test_urgency_boundaries, test_priority_score_value,
    test_exam_ranks_above_assignment_when_otherwise_equal,
    test_ranking_ignores_done_tasks, test_labels, test_overload_detected,
    test_no_overload_when_exactly_enough, test_overdue_warning,
    test_schedule_respects_daily_hours_and_deadlines, test_schedule_empty_when_no_tasks,
    test_schedule_total_hours_match_work, test_leftover_reported_when_plan_window_too_short,
    test_weakest_subject, test_weakest_subject_empty, test_hours_per_day_covers_seven_days,
    test_report_text_contains_sections, test_save_and_load_round_trip,
    test_corrupted_rows_are_skipped, test_next_id,
]

passed = 0
for test in ALL_TESTS:
    try:
        test()
        print("PASS ", test.__name__)
        passed += 1
    except AssertionError as error:
        print("FAIL ", test.__name__, error)

print(f"\n{passed} of {len(ALL_TESTS)} tests passed.")
