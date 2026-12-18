from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import StudentForm, StudentSearchForm
from .models import Student


def student_list(request):
    form = StudentSearchForm(request.GET or None)  # GET form: no CSRF token needed
    students = Student.objects.select_related("department")

    if form.is_valid():
        q = form.cleaned_data.get("q")
        department = form.cleaned_data.get("department")
        status = form.cleaned_data.get("status")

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

    students = students.order_by("full_name")
    context = {
        "students": students,
        "total_students": students.count(),
        "form": form,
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
