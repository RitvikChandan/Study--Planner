"""
tasks.py  --  Managing study tasks: add, view, edit, delete, log hours (Member 2)
"""

from validators import get_text, get_int, get_float, get_date, get_choice
from storage import save_tasks, next_id, append_log

TASK_TYPES = ["exam", "project", "assignment", "revision"]


def create_task(tasks, subject, title, task_type, deadline, difficulty, est_hours):
    """Build a new task dictionary (no input/output here, so it is easy to test)."""
    return {
        "id": next_id(tasks),
        "subject": subject,
        "title": title,
        "type": task_type,
        "deadline": deadline,
        "difficulty": difficulty,
        "est_hours": est_hours,
        "hours_done": 0.0,
        "status": "pending",
    }


def find_task(tasks, task_id):
    """Return the task with the given id, or None if it does not exist."""
    for t in tasks:
        if t["id"] == task_id:
            return t
    return None


def add_task(tasks, today):
    """Ask the user for task details, add the task and save the file."""
    print("\n--- Add a new task ---")
    subject = get_text("Subject (e.g. Maths): ")
    title = get_text("Task title (e.g. Unit 3 test): ")
    task_type = get_choice("Type (exam / project / assignment / revision): ", TASK_TYPES)
    deadline = get_date("Deadline (YYYY-MM-DD): ", min_date=today)
    difficulty = get_int("Difficulty (1 = easy ... 5 = very hard): ", 1, 5)
    est_hours = get_float("Estimated total study hours needed: ", 0.5, 200)
    task = create_task(tasks, subject, title, task_type, deadline, difficulty, est_hours)
    tasks.append(task)
    save_tasks(tasks)
    print(f"  Task #{task['id']} added.")


def print_tasks(tasks, show_done=True):
    """Print tasks as a neat table."""
    rows = [t for t in tasks if show_done or t["status"] == "pending"]
    if not rows:
        print("  (no tasks to show)")
        return
    print(f"{'ID':<4}{'Subject':<12}{'Title':<20}{'Type':<11}{'Deadline':<12}"
          f"{'Diff':<5}{'Done/Est':<10}{'Status':<8}")
    print("-" * 82)
    for t in sorted(rows, key=lambda x: x["deadline"]):
        progress = f"{t['hours_done']:g}/{t['est_hours']:g}h"
        print(f"{t['id']:<4}{t['subject'][:11]:<12}{t['title'][:19]:<20}{t['type']:<11}"
              f"{t['deadline'].isoformat():<12}{t['difficulty']:<5}{progress:<10}{t['status']:<8}")


def log_study(tasks, today):
    """Record study hours done today for a task. Auto-completes the task if finished."""
    print("\n--- Log study hours ---")
    pending = [t for t in tasks if t["status"] == "pending"]
    if not pending:
        print("  No pending tasks.")
        return
    print_tasks(pending)
    task = find_task(pending, get_int("Task ID: ", 1, 100000))
    if task is None:
        print("  ! No pending task with that ID.")
        return
    hours = get_float("Hours studied today (0.25 - 12): ", 0.25, 12)
    task["hours_done"] = round(task["hours_done"] + hours, 2)
    append_log(today, task["id"], task["subject"], hours)
    if task["hours_done"] >= task["est_hours"]:
        task["status"] = "done"
        print("  Estimated hours reached - task marked as DONE.")
    save_tasks(tasks)
    print(f"  Logged {hours:g}h for '{task['title']}'.")


def mark_done(tasks):
    """Mark a task as completed manually."""
    task = find_task(tasks, get_int("Task ID to mark as done: ", 1, 100000))
    if task is None:
        print("  ! No task with that ID.")
        return
    task["status"] = "done"
    save_tasks(tasks)
    print("  Task marked as done.")


def edit_task(tasks, today):
    """Change the deadline, difficulty or estimated hours of a task."""
    task = find_task(tasks, get_int("Task ID to edit: ", 1, 100000))
    if task is None:
        print("  ! No task with that ID.")
        return
    field = get_choice("What to change? (deadline / difficulty / hours): ",
                       ["deadline", "difficulty", "hours"])
    if field == "deadline":
        task["deadline"] = get_date("New deadline (YYYY-MM-DD): ", min_date=today)
    elif field == "difficulty":
        task["difficulty"] = get_int("New difficulty (1-5): ", 1, 5)
    else:
        task["est_hours"] = get_float("New estimated hours: ", 0.5, 200)
    save_tasks(tasks)
    print("  Task updated.")


def delete_task(tasks):
    """Delete a task after confirmation."""
    task = find_task(tasks, get_int("Task ID to delete: ", 1, 100000))
    if task is None:
        print("  ! No task with that ID.")
        return
    if get_choice(f"Delete '{task['title']}'? (yes / no): ", ["yes", "no"]) == "yes":
        tasks.remove(task)
        save_tasks(tasks)
        print("  Task deleted.")
    else:
        print("  Cancelled.")
