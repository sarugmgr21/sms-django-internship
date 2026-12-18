from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import StudentForm, StudentSearchForm
from .models import Student

ITEMS_PER_PAGE = 10
SORT_OPTIONS = {
    "name": "full_name",
    "-name": "-full_name",
    "newest": "-id",
    "oldest": "id",
    "roll": "roll_number",
    "-roll": "-roll_number",
}


def student_list(request):
    form = (
        StudentSearchForm(initial={"sort": "name"})
        if not request.GET
        else StudentSearchForm(request.GET)
    )
    students = Student.objects.select_related("department")
    sort = "name"

    if request.GET and form.is_valid():
        data = form.cleaned_data
        q = data.get("q")
        department = data.get("department")
        status = data.get("status")
        selected_sort = data.get("sort") or "name"
        if selected_sort in SORT_OPTIONS:
            sort = selected_sort

        if q:
            students = students.filter(
                Q(full_name__icontains=q)
                | Q(email__icontains=q)
                | Q(roll_number__icontains=q)
            )
        if department:
            students = students.filter(department=department)
        if status == "active":
            students = students.filter(is_active=True)
        elif status == "inactive":
            students = students.filter(is_active=False)

    students = students.order_by(SORT_OPTIONS[sort], "id")

    paginator = Paginator(students, ITEMS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get("page"))
    page_range = list(
        paginator.get_elided_page_range(page_obj.number, on_each_side=2, on_ends=1)
    )

    params = request.GET.copy()
    params.pop("page", None)
    querystring = params.urlencode()

    filter_params = request.GET.copy()
    filter_params.pop("page", None)
    filter_params.pop("sort", None)
    filter_qs = filter_params.urlencode()

    context = {
        "students": page_obj,
        "page_obj": page_obj,
        "page_range": page_range,
        "total_students": paginator.count,
        "form": form,
        "sort": sort,
        "querystring": f"{querystring}&" if querystring else "",
        "filter_querystring": f"{filter_qs}&" if filter_qs else "",
    }
    return render(request, "students/student_list.html", context)


def student_detail(request, pk):
    student = get_object_or_404(Student.objects.select_related("department"), pk=pk)
    enrollments = student.enrollments.select_related("course")
    context = {
        "student": student,
        "enrollments": enrollments,
    }
    return render(request, "students/student_detail.html", context)


def student_create(request):
    if request.method == "POST":
        form = StudentForm(request.POST, request.FILES)  # request.FILES for the image
        if form.is_valid():
            student = form.save()
            messages.success(request, f"Student {student.full_name} was added.")
            return redirect("students:list")
    else:
        form = StudentForm()
    return render(
        request, "students/student_form.html", {"form": form, "title": "Add Student"}
    )


def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        form = StudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            student = form.save()
            messages.success(request, f"Student {student.full_name} was updated.")
            return redirect("students:detail", pk=student.pk)
    else:
        form = StudentForm(instance=student)  # pre-filled with current values
    context = {"form": form, "student": student, "title": "Edit Student"}
    return render(request, "students/student_form.html", context)


def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        name = student.full_name
        student.delete()
        messages.success(request, f"Student {name} was deleted.")
        return redirect("students:list")
    context = {
        "student": student,
        "enrollment_count": student.enrollments.count(),
    }
    return render(request, "students/student_confirm_delete.html", context)
