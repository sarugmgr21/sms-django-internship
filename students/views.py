from django.forms import modelform_factory
from django.shortcuts import get_object_or_404, redirect, render
from .models import Student

# Create your views here.
def student_list(request):
    students = Student.objects.all()
    return render(request, "students/student_list.html", {"students": students})


def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    return render(request, "students/student_detail.html", {"student": student})


def student_create(request):
    StudentForm = modelform_factory(Student, fields="__all__")
    form = StudentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("students:list")
    return render(request, "students/student_form.html", {"form": form})


def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    StudentForm = modelform_factory(Student, fields="__all__")
    form = StudentForm(request.POST or None, instance=student)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("students:list")
    return render(request, "students/student_form.html", {"form": form})
