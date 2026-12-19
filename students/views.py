from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import StudentForm, StudentSearchForm
from .models import Student

SORT_OPTIONS = {
    "name": "full_name",
    "-name": "-full_name",
    "newest": "-joined_at",
    "oldest": "joined_at",
    "roll": "roll_number",
    "-roll": "-roll_number",
}


class StudentListView(ListView):
    model = Student
    template_name = "students/student_list.html"
    context_object_name = "students"
    paginate_by = 10

    def get_queryset(self):
        self.form = (
            StudentSearchForm(initial={"sort": "name"})
            if not self.request.GET
            else StudentSearchForm(self.request.GET)
        )
        queryset = Student.objects.select_related("department")
        sort = "name"

        if self.request.GET and self.form.is_valid():
            data = self.form.cleaned_data
            q = data.get("q")
            department = data.get("department")
            status = data.get("status")
            selected_sort = data.get("sort") or "name"
            if selected_sort in SORT_OPTIONS:
                sort = selected_sort

            if q:
                queryset = queryset.filter(
                    Q(full_name__icontains=q)
                    | Q(email__icontains=q)
                    | Q(roll_number__icontains=q)
                )
            if department:
                queryset = queryset.filter(department=department)
            if status == "active":
                queryset = queryset.filter(is_active=True)
            elif status == "inactive":
                queryset = queryset.filter(is_active=False)

        self.sort = sort
        return queryset.order_by(SORT_OPTIONS[self.sort], "id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        page_obj = context["page_obj"]
        paginator = context["paginator"]

        params = self.request.GET.copy()
        params.pop("page", None)
        querystring = params.urlencode()

        filter_params = self.request.GET.copy()
        filter_params.pop("page", None)
        filter_params.pop("sort", None)
        filter_qs = filter_params.urlencode()

        context.update(
            form=self.form,
            total_students=paginator.count,
            querystring=f"{querystring}&" if querystring else "",
            filter_querystring=f"{filter_qs}&" if filter_qs else "",
            page_range=list(
                paginator.get_elided_page_range(
                    page_obj.number, on_each_side=2, on_ends=1
                )
            ),
            sort=self.sort,
        )
        return context


class StudentDetailView(DetailView):
    model = Student
    template_name = "students/student_detail.html"
    context_object_name = "student"

    def get_queryset(self):
        return Student.objects.select_related("department")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["enrollments"] = self.object.enrollments.select_related("course")
        return context


class StudentCreateView(SuccessMessageMixin, CreateView):
    model = Student
    form_class = StudentForm
    template_name = "students/student_form.html"
    success_url = reverse_lazy("students:list")
    success_message = "Student %(full_name)s was added."

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Add Student"
        return context


class StudentUpdateView(SuccessMessageMixin, UpdateView):
    model = Student
    form_class = StudentForm
    template_name = "students/student_form.html"
    context_object_name = "student"
    success_message = "Student %(full_name)s was updated."

    def get_success_url(self):
        return reverse("students:detail", kwargs={"pk": self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Edit Student"
        return context


class StudentDeleteView(DeleteView):
    model = Student
    template_name = "students/student_confirm_delete.html"
    context_object_name = "student"
    success_url = reverse_lazy("students:list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["enrollment_count"] = self.object.enrollments.count()
        return context

    def form_valid(self, form):
        student_name = self.object.full_name
        response = super().form_valid(form)
        messages.success(self.request, f"Student {student_name} was deleted.")
        return response
