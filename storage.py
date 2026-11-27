"""
storage.py  --  Reading and writing CSV / TXT files (Member 1)

tasks.csv     : all study tasks
study_log.csv : one row for every study session that was logged
settings.txt  : saved daily study hours
"""

import csv
from datetime import datetime

TASK_FILE = "tasks.csv"
LOG_FILE = "study_log.csv"
SETTINGS_FILE = "settings.txt"

TASK_FIELDS = ["id", "subject", "title", "type", "deadline",
               "difficulty", "est_hours", "hours_done", "status"]
LOG_FIELDS = ["date", "task_id", "subject", "hours"]
DEFAULT_DAILY_HOURS = 4.0


def make_file_if_missing(filename, fields):
    """Create a CSV file with only a header row if it does not exist yet."""
    try:
        with open(filename, "r") as f:
            f.read()
    except FileNotFoundError:
        with open(filename, "w", newline="") as f:
            csv.writer(f).writerow(fields)


def ensure_files():
    """Make sure both data files exist."""
    make_file_if_missing(TASK_FILE, TASK_FIELDS)
    make_file_if_missing(LOG_FILE, LOG_FIELDS)


def load_tasks():
    """Return a list of task dictionaries. Corrupted rows are skipped."""
    ensure_files()
    tasks = []
    with open(TASK_FILE, newline="") as f:
        for row in csv.DictReader(f):
            try:
                task = {
                    "id": int(row["id"]),
                    "subject": row["subject"],
                    "title": row["title"],
                    "type": row["type"],
                    "deadline": datetime.strptime(row["deadline"], "%Y-%m-%d").date(),
                    "difficulty": int(row["difficulty"]),
                    "est_hours": float(row["est_hours"]),
                    "hours_done": float(row["hours_done"]),
                    "status": row["status"],
                }
            except (ValueError, KeyError, TypeError):
                print("  ! Skipping a corrupted row in tasks.csv:", row)
                continue
            tasks.append(task)
    return tasks


def save_tasks(tasks):
    """Write the full task list back to tasks.csv."""
    with open(TASK_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=TASK_FIELDS)
        writer.writeheader()
        for t in tasks:
            row = dict(t)
            row["deadline"] = t["deadline"].isoformat()
            writer.writerow(row)


def next_id(tasks):
    """Return the next free task id."""
    biggest = 0
    for t in tasks:
        if t["id"] > biggest:
            biggest = t["id"]
    return biggest + 1


def append_log(date, task_id, subject, hours):
    """Add one study session to study_log.csv."""
    ensure_files()
    with open(LOG_FILE, "a", newline="") as f:
        csv.writer(f).writerow([date.isoformat(), task_id, subject, hours])


def load_log():
    """Return the study log as a list of (date, task_id, subject, hours)."""
    ensure_files()
    log = []
    with open(LOG_FILE, newline="") as f:
        for row in csv.DictReader(f):
            try:
                log.append((datetime.strptime(row["date"], "%Y-%m-%d").date(),
                            int(row["task_id"]), row["subject"], float(row["hours"])))
            except (ValueError, KeyError, TypeError):
                continue
    return log


def load_daily_hours():
    """Read saved daily study hours from settings.txt (or use the default)."""
    try:
        with open(SETTINGS_FILE, "r") as f:
            value = float(f.read().strip())
        if 0.5 <= value <= 16:
            return value
    except (FileNotFoundError, ValueError):
        pass
    return DEFAULT_DAILY_HOURS


def save_daily_hours(hours):
    """Save daily study hours to settings.txt."""
    with open(SETTINGS_FILE, "w") as f:
        f.write(str(hours))
