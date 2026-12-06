from django.forms import modelform_factory
from django.shortcuts import get_object_or_404, redirect, render
from .models import Department


def department_list(request):
    departments = Department.objects.all()
    return render(request, "departments/department_list.html", {"departments": departments})


def department_create(request):
    DepartmentForm = modelform_factory(Department, fields="__all__")
    form = DepartmentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("departments:list")
    return render(request, "departments/department_form.html", {"form": form})


def department_update(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    DepartmentForm = modelform_factory(Department, fields="__all__")
    form = DepartmentForm(request.POST or None, instance=dept)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("departments:list")
    return render(request, "departments/department_form.html", {"form": form})