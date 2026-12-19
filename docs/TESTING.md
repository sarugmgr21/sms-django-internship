# Testing Log — Student Management System

Manual testing results for Task 7 checks. Update each `Pending` row as you verify it before the final `week-3` submission.

| # | Check | What I Did | Status | Notes |
|---|-------|------------|--------|-------|
| 1 | All URLs work | Click sidebar/navbar links, open each route, visit `/students/9999/`. | Pending | Confirm no 500 errors and unknown IDs return 404. |
| 2 | CRUD operations | Create, view, edit, and delete one record each for students, departments, courses, and enrollments. | Pending | Verify redirects and success messages. |
| 3 | ForeignKey relationships | Delete a department with students; delete a student with enrollments; delete a course with enrollments. | Pending | PROTECT refuses with message; CASCADE removes children. |
| 4 | Forms validate invalid input | Submit empty forms, duplicate email/roll/code, future DOB, bad phone, duplicate enrollment, inactive student enrollment. | Pending | Field-level errors shown; nothing saved. |
| 5 | Profile image uploads | Create/edit student with JPG/PNG; edit again without a new file. | Pending | Saved in `media/students/`, displayed properly, preserved on re-save. |
| 6 | Static files load correctly | Set `DEBUG=False`, run `collectstatic`, reload pages, then restore `DEBUG=True`. | Pending | Verify styles/JS served by WhiteNoise. |
| 7 | Pagination handles invalid pages | Tested `/students/?page=abc`, `/students/?page=0`, and `/students/?page=999` on CBV `StudentListView` (and compared against FBV `views_fbv.py`). | Pass | Confirmed HTTP 404 on invalid/out-of-range pages in CBV `ListView` with no 500 traceback. FBV `student_list` in `students/views_fbv.py` uses `Paginator.get_page()` for forgiving fallback (`abc` -> page 1; `0`/`999` -> last page). |
| 8 | Search and filters work together | Combine search text + department + status + sort, then move to page 2. | Pending | Verify results and preserved query parameters. |
| 9 | Delete requires confirmation | Visit delete URL via GET and confirm via POST button. | Pending | GET shows confirmation only; POST deletes. |
| 10 | No major console errors | Open DevTools (F12) and watch `runserver` output across pages. | Pending | No JS errors, tracebacks, or static/media 404s. |

## Command Checks
- `python manage.py check` — `System check identified no issues (0 silenced).`
- `python manage.py makemigrations --check --dry-run` — `No changes detected`