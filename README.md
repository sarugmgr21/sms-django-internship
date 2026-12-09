# Student Management System

A Django web application for managing academic departments, students, courses, and course enrollments, featuring a customized Django Admin interface with Jazzmin and relational integrity constraints. 

## Tech Stack

- **Language & Framework:** Python 3.10+ (3.12 recommended), Django LTS (`Django>=5.2,<5.3`) using standard MVT architecture
- **Admin Interface:** `django-jazzmin`
- **Image Processing:** `Pillow`
- **Database:** SQLite3 (default local database) with JSON fixtures
- **Version Control:** Git & Github

## Setup Instructions

### Prerequisites

- **Python 3.10 or newer** (3.12 recommended)
- **Git** installed and configured

### Local Setup (Windows PowerShell)

1. **Create the project directory and virtual environment**
   ```powershell
   mkdir folder_name; cd folder_name
   py -m venv venv
   venv\Scripts\Activate.ps1
   ```
   > If PowerShell blocks script execution, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that window and run `venv\Scripts\Activate.ps1` again.

2. **Install dependencies**
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Clone the repository (when working from GitHub)**
   ```powershell
   git clone <your-repository-url>
   cd folder_name
   ```

4. **Apply database migrations**
   ```powershell
   python manage.py migrate
   ```

5. **Create a superuser**
   ```powershell
   python manage.py createsuperuser
   ```

6. **Start the development server**
   ```powershell
   python manage.py runserver
   ```
   Open `http://127.0.0.1:8000/` to verify the Django setup welcome page, then visit `http://127.0.0.1:8000/admin/` to log into the Jazzmin-style admin panel.

   ![Django welcome page](docs/screenshots/django-welcome.png)

## Project Structure

- `manage.py` -> Command-line helper script used to run the development server, apply database migrations, and create apps.

- `config/__init__.py` -> An empty file that tells Python to treat config as an importable package.

- `config/settings.py` -> Central settings file for installed apps, database connections, templates, stsatic files and security keys.

- `config/urls.py` -> The main URL(Unform Resource Locator) router that maps web paths to specific apps or views.

- `config/wsgi.py` -> The entry point used by traditional web servers to serve the project in production.

- `config/asgi.py` -> The entry point used by asynchronous web servers(such as for WebSockets or async features).

- `departments/` -> App defining academic departments and department-level relationships.

- `students/` -> App defining student records, status flags, and profile image uploads.

- `courses/` -> App defining courses and student-to-course enrollments.

- `fixtures/sample_data.json` -> Exported JSON fixture containing sample department, student, course, and enrollment records.

- `docs/screenshots/` -> Screenshots of Django Admin workflows and constraint verification checks.


## Model Overview

- **`Department` (`departments`):** Stores academic department details and acts as a parent entity referenced with `on_delete=models.PROTECT` so departments with      linked records cannot be deleted directly.

- **`Student` (`students`):** Stores student information linked to a `Department`, along with enrollment/active status and profile media.

- **`Course` (`courses`):** Stores course details associated with a `Department` and credit hours.

- **`Enrollment` (`courses`):** Connects a `Student` and a `Course` with enrollment metadata and enforces uniqueness on `(student, course)` to prevent duplicate enrollments.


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


## Responsive Layout Testing

Tested layout responsiveness across mobile, tablet, and desktop viewports using browser DevTools Device Toolbar.

### 375px - Mobile View

Verified that the page renders without horizontal overflow, the mobile sidebar toggles cleanly, and the table scrolls horizontally (`overflow-x-auto`) to reveal all columns.

**Initial View**

![375px Initial View](docs/screenshots/layout-375px-front.png)

**Table Scrolled Horizontally**

![375px Table Scrolled Horizontally](docs/screenshots/layout-375px-scrolled.png)

---

### 768px - Tablet View 

Verified tablet spacing, navigation layout, and horizontal table scrolling across columns.

**Initial View**

![768px Initial View](docs/screenshots/layout-768px-front.png)

**Table Scrolled Horizontally**

![768px Table Scrolled Horizontally](docs/screenshots/layout-768px-scrolled.png)

---

### 1280px - Desktop View

Verified the full desktop layout with expanded navigation and all table columns visible without scrolling.

![1280px Desktop View](docs/screenshots/layout-1280px.png)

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

![Department Create](docs/screenshots/week2_department_create.png)

![Department Form Validation](docs/screenshots/week2_department_form_validation.png)

---

#### Student Create and Edit (`/students/create/` and `/students/<pk>/edit`)

- `ModelForm` views for creating and updating students with `multipart/form-data` uploads (`request.FILES`) for `profile_image`.
- Validates required fields and unique `email`/`roll_number`, renders field errors via `includes/form_field.html`, normalizes `email` lowercase, rejects non-past dates of birth and non-digit phones (allowing leading `+`), and saves valid image uploads to `media/students/`.

![Student Create](docs/screenshots/week2_student_create.png)

![Student Edit](docs/screenshots/week2_student_edit.png)

![Student Form Validation](docs/screenshots/week2_student_form_validation.png)