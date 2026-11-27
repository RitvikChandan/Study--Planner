# Smart Study Planner with Task Prioritizer

Course: Computational Thinking and Programming (2026CSAE100)

## Run
    python main.py          # the program (Python 3.8+; matplotlib is optional, for the chart)
    python tests.py         # 19 automated tests (PASS / FAIL for each)

Run both commands from inside the project folder, because the data files are read from the current folder.

## Files
| File | Purpose |
|---|---|
| main.py | Menu and integration of all modules |
| tasks.py | Add / view / edit / delete tasks, log study hours |
| planner.py | Priority score, study-plan generator, overload detection |
| reports.py | Subject summary, advice, report.txt, charts |
| storage.py | Reading and writing CSV / TXT files |
| validators.py | Input checking helpers |
| tests.py | Automated tests for planner, reports and storage |
| tasks.csv, study_log.csv, settings.txt | Sample data (delete the task lines below the header to start fresh) |

## Priority score
score = (0.5 x urgency + 0.3 x difficulty x 2 + 0.2 x min(hours left, 10)) x type weight
Type weights: exam 1.5, project 1.3, assignment 1.2, revision 1.0. HIGH >= 8, MEDIUM >= 5, else LOW.

## Syllabus mapping
| Course topic | Where it is used |
|---|---|
| Variables, data types, input() / print(), type conversion (CO1) | validators.py, tasks.py |
| Operators, conditionals, nested conditions (CO2) | planner.py (urgency, labels, scoring) |
| Loops, break / continue, nested loops (CO2) | main.py menu loop, planner.py schedule generator |
| Lists, tuples, dictionaries, sets, list comprehension (CO2) | tasks as dictionaries, ranking as (score, task) tuples, summaries |
| Strings and string methods (CO2) | validators.py, validators.py, report formatting |
| Functions, arguments, scope, lambda (CO3) | every module; lambda used as sort key |
| Modules and libraries: datetime, csv, matplotlib (CO3, permitted by the project instructions) | deadlines and dates; CSV storage; progress chart |
| File handling and exception handling (CO3) | storage.py (read / write / append, FileNotFoundError, ValueError) |


Collabraters-  
ritvik chandan - s26cseu0133
mayank yadav - s26cseu0147
praneel singh - s26cseu0149
devik garg - s26cseu0134
abhijeet saxena - s26cseu0148
