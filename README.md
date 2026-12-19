# Student Management System

A Django web application for managing academic departments, students, courses, and enrollments with full CRUD workflows, search/filter/sort, pagination, profile image uploads, and a customized Jazzmin admin interface. Built on relational integrity constraints—`PROTECT` department guards and unique `(student, course)` enrollments—it pairs CBVs and FBVs with WhiteNoise static file delivery.

## Features

- **CRUD Workflows:** Full create, read, update, and delete flows for departments, students, courses, and enrollments, including `PROTECT` guards on department deletion and duplicate `(student, course)` validation.

- **Search, Filter & Sort:** Query-driven filtering (search text, department, status) and whitelisted sorting across student and course listings.

- **Pagination:** Page navigation with elided page ranges and query-string preservation (`ListView` `paginate_by` on students; `Paginator.get_page()` on courses and enrollments).

- **Dashboard:** Summary stat cards, recent student registrations, recent enrollments, and responsive sidebar/top navigation.

- **Jazzmin Admin:** Customized Django Admin branding, navigation, list displays, and search/filter tooling.

- **Profile Image Uploads:** Multipart `ModelForm` uploads (`request.FILES`) with `Pillow` validation and storage under `media/students/`.

## Tech Stack

- **Language:** Python `3.13.14` (3.10+ supported)
- **Web Framework:** Django `5.2.19` LTS (`Django>=5.2,<5.3`) — MVT architecture, ORM, forms, CBVs/FBVs
- **Admin Interface:** `django-jazzmin` `3.0.5` — customized admin theme and navigation
- **Image Processing:** `Pillow` `13.0.0` — student profile image validation and storage
- **Static Files:** `whitenoise` `6.12.0` — compressed, manifest-hashed static serving (`CompressedManifestStaticFilesStorage`)
- **Frontend Styling:** Tailwind CSS (CDN in dev) & HTML templates
- **Database:** SQLite3 (default local dev) with JSON fixtures (`fixtures/sample_data.json`)
- **Version Control:** Git & GitHub

## Setup Instructions

### Prerequisites

- **Python 3.13** (3.10 or newer supported; 3.13.14 verified in local `venv`)
- **Git** installed and configured

### Local Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/sarugmgr21/sms-django-internship
   cd sms_project
   ```

2. **Create and activate a virtual environment**

    - **Windows (PowerShell)**
      ```powershell
      py -m venv venv
      venv\Scripts\Activate.ps1
      ```

   - **Linux / macOS**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

   > If PowerShell blocks script execution, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that window and run `venv\Scripts\Activate.ps1` again.

3. **Install dependencies**
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   
   Copy the template file to create your local `.env` (which is gitignored; never commit real secrets):

   - **Windows (PowerShell)**
     ```powershell
     Copy-Item .env.example .env
     ```
   - **Linux / macOS**
     ```bash
     cp .env.example .env
     ```
     
   > Update the values in `.env` as needed (for example, `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS`; generate a fresh secret key before any non-local deployment).

5. **Apply database migrations**
   ```powershell
   python manage.py migrate
   ```

6. **Create a superuser**
   ```powershell
   python manage.py createsuperuser
   ```

7. **Optional: Load sample fixture data**
   ```powershell
   python manage.py loaddata fixtures/sample_data.json
   ```

8. **Start the development server**
   ```powershell
   python manage.py runserver
   ```

   Open `http://127.0.0.1:8000/` to verify the Django setup welcome page, then visit `http://127.0.0.1:8000/admin/` to log into the Jazzmin-style admin panel.

   ![Django welcome page](docs/screenshots/django-welcome.png)

## Project Structure

- `manage.py` -> Command-line helper script used to run the development server, apply database migrations, and create apps.

- `config/__init__.py` -> Package marker for `config`.

- `config/settings.py` -> Central settings file for installed apps, database connections, templates, static files, and security keys.

- `config/urls.py` -> Main URL (Uniform Resource Locator) router mapping web paths to apps or views.

- `config/wsgi.py` -> Entry point used by traditional WSGI web servers.

- `config/asgi.py` -> Entry point used by asynchronous ASGI web servers (such as WebSockets or async features).

- `departments/` -> App defining academic departments and department-level relationships.

- `students/` -> App defining student records, status flags, and profile image uploads.

- `courses/` -> App defining courses and student-to-course enrollments.

- `fixtures/sample_data.json` -> Exported JSON fixture containing sample department, student, course, and enrollment records.

- `docs/TESTING.md` -> Verification notes and command outputs.

- `docs/screenshots/` -> Screenshots of Django Admin workflows, page views, responsive layouts, and constraint checks.


## Model Overview

- **`Department` (`departments`):** Stores academic department details and acts as a parent entity referenced with `on_delete=models.PROTECT` so departments with      linked records cannot be deleted directly.

- **`Student` (`students`):** Stores student information linked to a `Department`, along with enrollment/active status and profile media.

- **`Course` (`courses`):** Stores course details associated with a `Department` and credit hours.

- **`Enrollment` (`courses`):** Connects a `Student` and a `Course` with enrollment metadata and enforces uniqueness on `(student, course)` to prevent duplicate enrollments.

## Data Model

| Model | App | Key Fields & Relations | Constraints / Notes |
|---|---|---|---|
| `Department` | `departments` | `name`, metadata | Referenced by `Student` (`PROTECT`) and `Course` (`CASCADE`) |
| `Student` | `students` | `department` (`FK` -> `Department`, `PROTECT`), `roll_number`, `email`, `profile_image` | Blocks deleting a department that still has students; media under `media/students/` |
| `Course` | `courses` | `department` (`FK` -> `Department`, `CASCADE`), credits/metadata | Cascades if its department is deleted |
| `Enrollment` | `courses` | `student` (`FK` -> `Student`, `CASCADE`), `course` (`FK` -> `Course`, `CASCADE`) | `UniqueConstraint` on `(student, course)` prevents duplicate enrollments |

```mermaid
erDiagram
    DEPARTMENT ||--o{ STUDENT : "PROTECT"
    DEPARTMENT ||--o{ COURSE : "CASCADE"
    STUDENT ||--o{ ENROLLMENT : "CASCADE"
    COURSE ||--o{ ENROLLMENT : "CASCADE"
```

## Customized Admin Screenshots

- **Jazzmin Login Page:** Customized Django Admin login screen themed with Jazzmin.

![Django Jazzmin login page](docs/screenshots/login.png)

- **Jazzmin Admin Dashboard:** Customized navigation, site title, and app organization.

![Django Jazzmin admin dashboard](docs/screenshots/dashboard.png)

- **Departments Management:** List display, search, and department records.

![Department list in Django Admin](docs/screenshots/departments.png)

- **Students Management:** List display, filters, search, and profile image handling.

![Students list in Django Admin](docs/screenshots/students.png)

- **Courses Management:** Course listings grouped by department and credit hours.

![Courses list in Django Admin](docs/screenshots/courses.png)

- **Enrollments Management:** Student-course join records with status tracking.

![Enrollments list in Django Admin](docs/screenshots/enrollments.png)


## Data Integrity and Constraint Verification

* **Duplicate Enrollment Prevention:** Attempting to save an enrollment with an existing `(student,course)` pair in Django Admin is blocked with the validation message: *"This student is already enrolled in this course."*

![Duplicate enrollment error in Django Admin](docs/screenshots/duplicate-enrollment.png)


* **Department Deletion Protection(`PROTECT`):** Attempting to delete a department that has assigned students is refused by Django Admin, which displays the protected `Student` records preventing deletion(`on_delete = models.PROTECT`)

![Protected department deletion error in Django Admin](docs/screenshots/protected-department-delete.png)


---
---

## Responsive Layout Testing

Tested layout responsiveness across mobile, tablet, and desktop viewports using browser DevTools Device Toolbar.

### 375px - Mobile View

Verified that the page renders without horizontal overflow, the mobile sidebar toggles cleanly, and the table scrolls horizontally (`overflow-x-auto`) to reveal all columns.

| Initial View | Table Scrolled Horizontally |
|---|---|
| ![375px Initial View](docs/screenshots/layout-375px-front.png) | ![375px Table Scrolled Horizontally](docs/screenshots/layout-375px-scrolled.png) |

---

### 768px - Tablet View 

Verified tablet spacing, navigation layout, and horizontal table scrolling across columns.

| Initial View | Table Scrolled Horizontally |
|---|---|
| ![768px Initial View](docs/screenshots/layout-768px-front.png) | ![768px Table Scrolled Horizontally](docs/screenshots/layout-768px-scrolled.png) |

---

### 1280px - Desktop View

Verified the full desktop layout with expanded navigation and all table columns visible without scrolling.

![1280px Desktop View](docs/screenshots/layout-1280px.png)

---

### WhiteNoise Verification (`DEBUG = False`)

```powershell
python manage.py shell
>>> from django.templatetags.static import static 
>>> static("css/custom.css")
>>> exit()
```

```text
'/static/css/custom.77873b8f93f5.css'
```

#### 1. Static File Served (`200 OK`)

```powershell
curl.exe -I http://127.0.0.1:8000/static/admin/css/base.css
```

```text
HTTP/1.1 200 OK
Date: Tue, 08 Dec 2026 12:14:47 GMT
Server: WSGIServer/0.2 CPython/3.13.14
Content-Type: text/css; charset="utf-8"
Cache-Control: max-age=60, public
Access-Control-Allow-Origin: *
Vary: Accept-Encoding
Last-Modified: Tue, 08 Dec 2026 12:06:54 GMT
ETag: "6b17a202-5668"
Content-Length: 4950
Content-Encoding: gzip
X-Content-Type-Options: nosniff
Referrer-Policy: same-origin
Cross-Origin-Opener-Policy: same-origin
```

#### 2. Gzip Compression Enabled (`Content-Encoding: gzip`)

```powershell
curl.exe -I -H "Accept-Encoding: gzip" http://127.0.0.1:8000/static/admin/css/base.css
```

```text 
HTTP/1.1 200 OK
Date: Tue, 08 Dec 2026 12:14:47 GMT
Server: WSGIServer/0.2 CPython/3.13.14
Content-Type: text/css; charset="utf-8"
Cache-Control: max-age=60, public
Access-Control-Allow-Origin: *
Vary: Accept-Encoding
Last-Modified: Tue, 08 Dec 2026 12:06:54 GMT
ETag: "6b17a202-5668"
Content-Length: 4950
Content-Encoding: gzip
X-Content-Type-Options: nosniff
Referrer-Policy: same-origin
Cross-Origin-Opener-Policy: same-origin
```

#### 3. Media Blocked When `DEBUG = False` (`404 Not Found`)

```powershell
curl.exe -I http://127.0.0.1:8000/media/students/download_2.jpg
```

```text
HTTP/1.1 404 Not Found
Date: Tue, 08 Dec 2026 12:14:55 GMT
Server: WSGIServer/0.2 CPython/3.13.14
Content-Type: text/html; charset=utf-8
X-Frame-Options: DENY
Content-Length: 179
X-Content-Type-Options: nosniff
Referrer-Policy: same-origin
Cross-Origin-Opener-Policy: same-origin
```
> **Note:** `DEBUG` was temporarily set to `False` (with `ALLOWED_HOSTS = ["127.0.0.1","localhost"]`) for these WhiteNoise checks and restored to `True` afterward.

### `/admin/` Behaviour & How to Run It

- **Why `/admin/` returned a `500` error with `DEBUG = False`:**

`STORAGES["staticfiles"]["BACKEND"]` is set to `whitenoise.storage.CompressedManifestStaticFilesStorage`, which requires every `{% static ... %}` tag to resolve to a file in `staticfiles.json`. A `django-jazzmin` template passes `'vendor/bootswatch'` (a directory path rather than a file), triggering `ValueError: Missing staticfiles manifest entry for 'vendor/bootswatch'`.

- **Running `/admin/` in normal development (`DEBUG = True`):**

Set `DEBUG = True` in `config/settings.py` and run `python manage.py runserver`.

- **Running `/admin/` with `DEBUG = False` when needed:**

Temporarily switch `STORAGES["staticfiles"]["BACKEND"]` to `"whitenoise.storage.CompressedStaticFilesStorage"`, run `python manage.py collectstatic --noinput`, and restart `python manage.py runserver`. Switch back to `"whitenoise.storage.CompressedManifestStaticFilesStorage"` and re-run `python manage.py collectstatic --noinput` afterwards to keep manifest storage active.

---

### Static Files vs Media Files

* **Static Files** (`STATIC_URL`,`STATICFILES_DIRS`, `STATIC_ROOT`) are project/app assets (CSS, Javascript, images) collected into `STATIC_ROOT` via `collectstatic` and served by Whitenoise wiith compression and content-hashed filenames (`whitenoise.storage.CompressedManifestStaticFilesStorage`)
* **Media Files** (`MEDIA_URL`, `MEDIA_ROOT`) are runtime user uploads (such as student profile images under `media/students/`). In local development they are served via `static()` when `DEBUG = True`; WhiteNoise is not used for media files and doesnot serve them when `DEBUG=False`.

---

### Page & Form Screenshots 

#### Student List (`/students/`)

- Displays total matching student card, search/department/status filters, responsive student table with profile image or initials fallback, and empty-state handling.

![Student List](docs/screenshots/week2_student_list.png)

---

#### Student Detail (`/students/<pk>`)

- Displays student profile photo or initials fallback, personal information, department details, and enrolled courses using numeric primary keys (`pk`).

![Student Detail](docs/screenshots/week2_student_detail.png)

---

#### Department List (`/departments/`)

- Responsive grid showing departments with annotated student and course counts.

![Department List](docs/screenshots/week2_department_list.png)

---

#### Course List (`/courses/`)

- Lists courses with department details and annotated enrollment counts.

![Course List](docs/screenshots/week2_course_list.png)

---

#### Department Create (`/departments/create/`)

- Custom HTML form for creating a department with required-field checks, case insensitive duplicate prevention (`__iexact`), preservation of prior values/errors on invalid `POST`, and redirect to `departments:list` on valid submission.

| Clean Create Form | Validation Error State |
|---|---|
| ![Department Create](docs/screenshots/week2_department_create.png) | ![Department Form Validation](docs/screenshots/week2_department_form_validation.png) |

---

#### Student Create and Edit (`/students/create/` and `/students/<pk>/edit`)

- `ModelForm` views for creating and updating students with `multipart/form-data` uploads (`request.FILES`) for `profile_image`.
- Validates required fields and unique `email`/`roll_number`, renders field errors via `includes/form_field.html`, normalizes `email` lowercase, rejects non-past dates of birth and non-digit phones (allowing leading `+`), and saves valid image uploads to `media/students/`.


| Create Form | Edit Form |
|---|---|
| ![Student Create](docs/screenshots/week2_student_create.png) | ![Student Edit](docs/screenshots/week2_student_edit.png) |

**Validation Error State**

![Student Form Validation](docs/screenshots/week2_student_form_validation.png)

---
---

## Feature Verification & UI Walkthrough

### Dashboard Overview

- Summary stat cards, recent student registrations, recent enrollments, and responsive sidebar/navbar navigation.

![Dashboard Overview](docs/screenshots/week3-dashboard.png)

  ### 1. Desktop View - `1280px`

  - Summary stat cards, recent student registrations, recent enrollments, and full sidebar navigation at desktop width (1280 x 645).

  ![Dashboard Desktop](docs/screenshots/week3-dashboard-desktop.png)

  ### 2. Mobile View - `375px`

  - Side-by-side view of the responsive mobile layout showing the initial screen (collapsed navigation bar and stacked summary cards) and the scrolled view (recent registrations and enrollments) at `375px` width (375 x 645).

  | Initial View | Scrolled View |
  | --- | --- |
  | ![Dashboard Mobile Top](docs/screenshots/week3-dashboard-mobile-top.png) | ![Dashboard Mobile Bottom](docs/screenshots/week3-dashboard-mobile-bottom.png) |

  ### 3. Tablet View - `768px`

  - Responsive tablet layout showing the adapted navigation bar, multi-column summary stat cards, and recent registration and enrollment tables at `768px` width.

  ![Dashboard Tablet](docs/screenshots/week3-dashboard-tablet.png)

---

### Search, Filter & Sort (`/students/`)

- Combined GET search, department and active-status filters, and whitelisted sort controls.

![Search, Filter & Sort](docs/screenshots/week3-search-filter.png)

---

### Pagination Controls (`?page=2`)

- Elided page links, Previous/Next buttons, result counts, and query-string filter preservation.

![Pagination Controls](docs/screenshots/week3-pagination.png)

---

### Invalid Page `404` Behavior

- Strict `ListView` pagination response when requesting an out-of-range or non-numeric `?page=` value (`Page is not “last”, nor can it be converted to an int.`).

![Invalid Page 404 Behavior](docs/screenshots/week3-pagination-404.png)

---

### Delete Confirmation Prompt

- Two-step POST-only deletion screen with relationship/cascade warnings before removing a record.

![Delete Confirmation](docs/screenshots/week3-delete-confirm.png)

---

### Department Delete Protection (`PROTECT`)

- Side-by-side view showing the confirmation prompt for a department with assigned students and the error message confirming deletion is blocked to preserve relational integrity.

| Department Delete Confirmation (With Assigned Students) | Department Delete Blocked (`PROTECT`) |
| --- | --- |
| ![Department Delete Confirmation](docs/screenshots/week3-dept-delete-confirm.png) | ![Department Delete Blocked](docs/screenshots/week3-dept-delete-protect.png) |

---

### Enrollment Workflow (`/courses/enrollments/` & `/courses/enrollments/create/`)

- Side-by-side view showing a successful student enrollment with confirmation feedback and duplicate-enrollment validation blocking a repeated `(student, course)` pair.

| Enrollment Success (`/courses/enrollments/`) | Duplicate Enrollment Blocked (`/courses/enrollments/create/`) |
| --- | --- |
| ![Enrollment Success](docs/screenshots/week3-enrollment-success.png) | ![Duplicate Enrollment Blocked](docs/screenshots/week3-enrollment-duplicate.png) |

---

## Views Architecture: CBVs vs. FBVs & Pagination Behavior

This project uses a clear split by app: **Students** is implemented with Class-Based Views (CBVs), while **Departments** and **Courses/Enrollments** are implemented with Function-Based Views (FBVs).

- **Class-Based Views (CBVs) — `students/views.py`:** All five student views inherit from Django generic CBVs (`ListView`, `DetailView`, `CreateView`, `UpdateView`, `DeleteView`), with `StudentCreateView` and `StudentUpdateView` also mixing in `SuccessMessageMixin`. `StudentListView` handles `StudentSearchForm` filtering, whitelisted sorting (`SORT_OPTIONS`), `select_related("department")`, and `paginate_by = 10` with elided page ranges.

- **Function-Based Views (FBVs) — `departments/views.py` & `courses/views.py`:** Used for department, course, and enrollment CRUD plus custom query/constraint handling—such as `ProtectedError` interception in `department_delete`, annotated `Count(..., distinct=True)` queries, `COURSE_SORT_OPTIONS` sorting in `course_list`, and `EnrollmentForm` validation in `enrollment_create`.

### View Inventory

| App | Type | Views | Pagination / Key Behavior |
| --- | --- | --- | --- |
| **Students** (`students/views.py`) | CBV | `StudentListView`, `StudentDetailView`, `StudentCreateView`, `StudentUpdateView`, `StudentDeleteView` | `StudentListView` uses `paginate_by = 10` (strict `ListView` page validation); `StudentDeleteView` passes `enrollment_count` to the confirm template |
| **Departments** (`departments/views.py`) | FBV | `department_list`, `department_detail`, `department_create`, `department_update`, `department_delete` | Unpaginated; `department_delete` catches `ProtectedError` and flashes an error message before redirecting to `departments:detail` |
| **Courses** (`courses/views.py`) | FBV | `course_list`, `course_detail`, `course_create`, `course_update`, `course_delete` | `course_list` uses `Paginator(..., 10).get_page()` with `Q` search, department filter, and `COURSE_SORT_OPTIONS` |
| **Enrollments** (`courses/views.py`) | FBV | `enrollment_list`, `enrollment_create`, `enrollment_update`, `enrollment_delete` | `enrollment_list` uses `Paginator(..., 10).get_page()`; `enrollment_create`/`enrollment_update` delegate validation to `EnrollmentForm` |

### Invalid-Page Behavior (`ListView` vs. `Paginator.get_page()`)

- **Strict `404` (`StudentListView`):** Because `StudentListView` uses `paginate_by = 10` on Django's `ListView`, non-numeric (`?page=abc`) or out-of-range (`?page=999`) page values raise `Http404` (`404 Not Found`).

- **Clamped fallback (`course_list` & `enrollment_list`):** Both FBVs call `paginator.get_page(request.GET.get("page"))`, which silently clamps non-integer input to page `1` and values above `num_pages` to the last page instead of returning `404`.

- **Verification note:** Keep the `404` screenshot paired with `StudentListView` in your walkthrough, and record both the `ListView` `404` check and the `get_page()` clamping check in [docs/TESTING.md](docs/TESTING.md).

## Testing, Known Issues & Learnings

- **Test Documentation:** See [docs/TESTING.md](docs/TESTING.md) for manual test cases, automated test commands, and verification logs.

### Known Issues

- **Tailwind CDN warning:** Browser console warnings may appear in development when using the Tailwind CDN instead of a compiled local build.

- **`/favicon.ico` 404:** Requests for `/favicon.ico` can return `404` until a dedicated favicon asset or route is configured.

- **Media blocked with `DEBUG = False`:** Django's `static()` media helper is disabled when `DEBUG = False`, so `/media/...` requests return `404` unless served by a separate web server or object storage.

- **Jazzmin + `DEBUG = False` with manifest storage:** `CompressedManifestStaticFilesStorage` can raise a `500` (`ValueError` for `'vendor/bootswatch'`) on `/admin/` under `DEBUG = False`; follow the temporary `STORAGES` / `collectstatic` workaround in the WhiteNoise section above if you need to test admin with `DEBUG = False`.

### Key Learnings

- **Constraints belong in both models and docs:** Verifying `models.py` caught that `Student.department` uses `PROTECT` while `Course.department` uses `CASCADE`, keeping the schema table accurate.

- **Static vs. media boundaries:** Manifest hashing and gzip compression work cleanly through WhiteNoise for collected static assets, while user uploads require separate media handling.

- **Defensive form UX:** Preserving user input and surfacing clear validation errors prevents rework on `POST` retries.