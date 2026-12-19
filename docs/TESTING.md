# Testing Log — Student Management System

End-to-end manual verification log for the Student Management System covering core CRUD features, validation, relationships, static/media handling, pagination, and browser console checks ahead of the `week-3` submission.

| # | Check | What I Did | Status | Notes |
|---|-------|------------|--------|-------|
| 1 | All URLs work | Click sidebar/navbar links, open each route, visit `/students/9999/`. | Pass | Navbar/sidebar links work, `/` dashboard renders, `/students/9999/` returns 404 with no 500 errors. |
| 2 | CRUD operations | Create, view, edit, and delete one record each for students, departments, courses, and enrollments. | Pass | Redirects, success messages, and Enrolled/Completed/Dropped badges on dashboard and enrollments list. |
| 3 | ForeignKey relationships | Delete a department with students; delete a student with enrollments; delete a course with enrollments. | Pass | `PROTECT` blocks department deletion with message; `CASCADE` removes dependent enrollments. |
| 4 | Forms validate invalid input | Submit empty forms, duplicate email/roll/code, future DOB, bad phone, duplicate enrollment, inactive student enrollment. | Pass | Validation errors shown without saving invalid records; duplicate enrollment deduplicated via `UniqueConstraint`. |
| 5 | Profile image uploads | Create/edit student with JPG/PNG; edit again without a new file. | Pass | Images save under `media/students/`, display on detail/list views, and persist on re-save. Removed 13 unreferenced 43-byte `avatar*.gif` seed placeholders. |
| 6 | Static files load correctly | Set `DEBUG=False`, run `collectstatic`, reload pages, then restore `DEBUG=True`. | Pass | WhiteNoise served CSS/JS (219 unmodified, 565 post-processed) under `DEBUG=False`; `/media/` avatars returned 404 as expected with `runserver`, and `favicon.ico` returned 404. Restored `DEBUG=True`. |
| 7 | Pagination handles invalid pages | Tested `/students/?page=abc`, `/students/?page=0`, and `/students/?page=999` on CBV `StudentListView` (and compared against FBV `views_fbv.py`). | Pass | Confirmed HTTP 404 on invalid/out-of-range pages in CBV `ListView` with no 500 traceback. FBV `student_list` in `students/views_fbv.py` uses `Paginator.get_page()` for forgiving fallback (`abc` -> page 1; `0`/`999` -> last page). |
| 8 | Search and filters work together | Combine search text + department + status + sort, then move to page 2. | Pass | Filters combine as expected and query parameters stay preserved across pagination. |
| 9 | Delete requires confirmation | Visit delete URL via GET and confirm via POST button. | Pass | GET renders confirmation screen without deleting; POST removes the record. |
| 10 | No major console errors | Open DevTools (F12) and watch `runserver` output across `/`, `/students/`, and `/courses/enrollments/`. | Pass | Checked at 375px, 768px, and 1280px: layout responsive with no JS runtime errors or tracebacks; minor Tailwind CDN warning and `favicon.ico` 404 observed. |

## Command Checks
- Date: `2026-12-19`
- `python manage.py check` — `System check identified no issues (0 silenced).`
- `python manage.py makemigrations --check --dry-run` — `No changes detected`
- `python manage.py collectstatic --noinput` — `0 static files copied, 219 unmodified, 565 post-processed.`