from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from departments.models import Department

from .forms import CourseForm, EnrollmentForm
from .models import Course, Enrollment

ITEMS_PER_PAGE = 10
COURSE_SORT_OPTIONS = {
    "code": "code",
    "-code": "-code",
    "title": "title",
    "-title": "-title",
    "credits": "-credit_hours",
    "-credits": "credit_hours",
    "popular": "-enrollment_count",
    "-popular": "enrollment_count",
    "newest": "-id",
}


def course_list(request):
    q = (request.GET.get("q") or "").strip()
    department_raw = (request.GET.get("department") or "").strip()
    sort = (request.GET.get("sort") or "code").strip()
    if sort not in COURSE_SORT_OPTIONS:
        sort = "code"

    departments = Department.objects.order_by("name")
    selected_department_id = None
    if department_raw.isdigit():
        selected_department_id = int(department_raw)

    courses = Course.objects.select_related("department").annotate(
        enrollment_count=Count("enrollments", distinct=True)
    )

    if q:
        courses = courses.filter(Q(title__icontains=q) | Q(code__icontains=q))
    if selected_department_id is not None:
        courses = courses.filter(department_id=selected_department_id)

    courses = courses.order_by(COURSE_SORT_OPTIONS[sort], "id")

    paginator = Paginator(courses, ITEMS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get("page"))
    page_range = list(
        paginator.get_elided_page_range(page_obj.number, on_each_side=2, on_ends=1)
    )

    params = request.GET.copy()
    params.pop("page", None)
    querystring = params.urlencode()

    params_no_sort = params.copy()
    params_no_sort.pop("sort", None)
    querystring_no_sort = params_no_sort.urlencode()

    context = {
        "courses": page_obj,
        "page_obj": page_obj,
        "page_range": page_range,
        "total_courses": paginator.count,
        "departments": departments,
        "q": q,
        "selected_department": selected_department_id,
        "sort": sort,
        "sort_options": [
            ("code", "Code (A-Z)"),
            ("-code", "Code (Z-A)"),
            ("title", "Title (A-Z)"),
            ("-title", "Title (Z-A)"),
            ("credits", "Credits (High-Low)"),
            ("-credits", "Credits (Low-High)"),
            ("popular", "Most Popular"),
            ("-popular", "Least Popular"),
            ("newest", "Newest first"),
        ],
        "querystring": f"{querystring}&" if querystring else "",
        "querystring_no_sort": f"{querystring_no_sort}&" if querystring_no_sort else "",
    }
    return render(request, "courses/course_list.html", context)


def course_detail(request, pk):
    course = get_object_or_404(
        Course.objects.select_related("department"),
        pk=pk,
    )
    enrollments = course.enrollments.select_related("student").order_by(
        "-enrolled_at", "id"
    )
    return render(
        request,
        "courses/course_detail.html",
        {"course": course, "enrollments": enrollments},
    )


def course_create(request):
    if request.method == "POST":
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save()
            messages.success(request, f"Course {course.code} was created.")
            return redirect("courses:detail", pk=course.pk)
    else:
        form = CourseForm()
    return render(
        request,
        "courses/course_form.html",
        {"form": form, "title": "Add Course"},
    )


def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == "POST":
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            course = form.save()
            messages.success(request, f"Course {course.code} was updated.")
            return redirect("courses:detail", pk=course.pk)
    else:
        form = CourseForm(instance=course)
    return render(
        request,
        "courses/course_form.html",
        {"form": form, "course": course, "title": "Edit Course"},
    )


def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    enrollment_count = course.enrollments.count()
    if request.method == "POST":
        code = course.code
        course.delete()
        messages.success(request, f"Course {code} was deleted.")
        return redirect("courses:list")
    return render(
        request,
        "courses/course_confirm_delete.html",
        {"course": course, "enrollment_count": enrollment_count},
    )


def enrollment_list(request):
    enrollments = Enrollment.objects.select_related(
        "student", "course", "course__department"
    ).order_by("-enrolled_at", "id")

    paginator = Paginator(enrollments, ITEMS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get("page"))
    page_range = list(
        paginator.get_elided_page_range(page_obj.number, on_each_side=2, on_ends=1)
    )

    params = request.GET.copy()
    params.pop("page", None)
    querystring = params.urlencode()

    context = {
        "enrollments": page_obj,
        "page_obj": page_obj,
        "page_range": page_range,
        "total_enrollments": paginator.count,
        "querystring": f"{querystring}&" if querystring else "",
    }
    return render(
        request,
        "courses/enrollment_list.html",
        context,
    )


def enrollment_create(request):
    if request.method == "POST":
        form = EnrollmentForm(request.POST)
        if form.is_valid():
            enrollment = form.save()
            messages.success(
                request,
                f"Enrolled {enrollment.student.full_name} in {enrollment.course.code}.",
            )
            return redirect("courses:enrollment_list")
    else:
        form = EnrollmentForm()
    return render(
        request,
        "courses/enrollment_form.html",
        {"form": form, "title": "Add Enrollment"},
    )


def enrollment_update(request, pk):
    enrollment = get_object_or_404(Enrollment, pk=pk)
    if request.method == "POST":
        form = EnrollmentForm(request.POST, instance=enrollment)
        if form.is_valid():
            enrollment = form.save()
            messages.success(
                request,
                f"Updated enrollment for {enrollment.student.full_name}.",
            )
            return redirect("courses:enrollment_list")
    else:
        form = EnrollmentForm(instance=enrollment)
    return render(
        request,
        "courses/enrollment_form.html",
        {"form": form, "enrollment": enrollment, "title": "Edit Enrollment"},
    )


def enrollment_delete(request, pk):
    enrollment = get_object_or_404(
        Enrollment.objects.select_related("student", "course"),
        pk=pk,
    )
    if request.method == "POST":
        label = f"{enrollment.student.full_name} - {enrollment.course.code}"
        enrollment.delete()
        messages.success(request, f"Enrollment ({label}) was deleted.")
        return redirect("courses:enrollment_list")
    return render(
        request,
        "courses/enrollment_confirm_delete.html",
        {"enrollment": enrollment},
    )
