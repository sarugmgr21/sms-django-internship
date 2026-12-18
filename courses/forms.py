from django import forms
from django.core.exceptions import ValidationError

from departments.models import Department
from students.models import Student
from django.db import models
from django.db.models import Q

from .models import Course, Enrollment

INPUT_CLASS = (
    "w-full rounded-lg border border-slate-300 px-3 py-2 text-sm "
    "focus:border-indigo-500 focus:outline-none"
)


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["title", "code", "department", "credit_hours", "description"]
        widgets = {
            "title": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "code": forms.TextInput(attrs={"class": INPUT_CLASS}),
            "department": forms.Select(attrs={"class": INPUT_CLASS}),
            "credit_hours": forms.NumberInput(
                attrs={"class": INPUT_CLASS, "min": 1, "max": 6}
            ),
            "description": forms.Textarea(attrs={"class": INPUT_CLASS, "rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["department"].queryset = Department.objects.order_by("name")

    def clean_code(self):
        code = (self.cleaned_data.get("code") or "").strip().upper()
        if not code:
            raise ValidationError("Course code is required.")

        qs = Course.objects.filter(code__iexact=code)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError("A course with this code already exists.")
        return code

    def clean_credit_hours(self):
        credits = self.cleaned_data.get("credit_hours")
        if credits is None or not (1 <= credits <= 6):
            raise ValidationError("Credit hours must be between 1 and 6.")
        return credits


class EnrollmentForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ["student", "course", "status"]
        widgets = {
            "student": forms.Select(attrs={"class": INPUT_CLASS}),
            "course": forms.Select(attrs={"class": INPUT_CLASS}),
            "status": forms.Select(attrs={"class": INPUT_CLASS}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        active_students = Student.objects.filter(is_active=True).order_by("full_name")
        # Keep the current student selectable when editing an existing enrollment,
        # even if they later became inactive.
        if self.instance.pk and self.instance.student_id:
            active_students = (
                Student.objects.filter(
                    models.Q(is_active=True) | models.Q(pk=self.instance.student_id)
                )
                .distinct()
                .order_by("full_name")
            )
        self.fields["student"].queryset = active_students
        self.fields["course"].queryset = Course.objects.select_related(
            "department"
        ).order_by("code")

    def clean(self):
        cleaned_data = super().clean()
        student = cleaned_data.get("student")
        course = cleaned_data.get("course")

        if student and course:
            qs = Enrollment.objects.filter(student=student, course=course)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise ValidationError(
                    "This student is already enrolled in this course."
                )

        return cleaned_data
