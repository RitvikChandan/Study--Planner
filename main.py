"""
main.py  --  Smart Study Planner with Task Prioritizer

Menu-driven program that joins all modules together.
Run with:   python main.py
"""

from datetime import date

import storage
import tasks as tk
import planner
import reports
from validators import get_float, get_int

MENU = """
========== SMART STUDY PLANNER ==========
 1. Add a task
 2. View all tasks
 3. Priority ranking (what to study first)
 4. Log study hours
 5. Mark a task as done
 6. Edit a task
 7. Delete a task
 8. Generate study plan
 9. Check deadline overload warnings
10. Progress report and chart
11. Set daily study hours
 0. Exit
=========================================="""


def main():
    today = date.today()
    task_list = storage.load_tasks()
    daily_hours = storage.load_daily_hours()
    print(f"Today is {today.strftime('%A, %d %B %Y')}.  Daily study hours: {daily_hours:g}")

    while True:
        print(MENU)
        try:
            choice = get_int("Choose an option: ", 0, 11)
        except EOFError:
            break

        try:
            if choice == 0:
                print("Goodbye - keep studying!")
                break
            elif choice == 1:
                tk.add_task(task_list, today)
            elif choice == 2:
                tk.print_tasks(task_list)
            elif choice == 3:
                planner.print_ranking(task_list, today)
            elif choice == 4:
                tk.log_study(task_list, today)
            elif choice == 5:
                tk.mark_done(task_list)
            elif choice == 6:
                tk.edit_task(task_list, today)
            elif choice == 7:
                tk.delete_task(task_list)
            elif choice == 8:
                days = get_int("Plan for how many days (1-14): ", 1, 14)
                plan, leftover = planner.generate_schedule(task_list, today, daily_hours, days)
                planner.print_schedule(plan, leftover, task_list)
            elif choice == 9:
                warnings = planner.detect_conflicts(task_list, today, daily_hours)
                if warnings:
                    for w in warnings:
                        print("  !", w)
                else:
                    print("  No problems found - all deadlines look achievable.")
            elif choice == 10:
                log = storage.load_log()
                text = reports.build_report(task_list, log, today, daily_hours)
                print(text)
                reports.save_report(text)
                print("\n  Report saved to report.txt")
                if reports.save_chart(task_list):
                    print("  Chart saved to progress_chart.png")
            elif choice == 11:
                daily_hours = get_float("Hours you can study per day (0.5 - 16): ", 0.5, 16)
                storage.save_daily_hours(daily_hours)
                print("  Saved.")
        except EOFError:
            break


main()
