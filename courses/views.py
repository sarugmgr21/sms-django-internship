from django.db.models import Count
from django.shortcuts import render

from .models import Course


def course_list(request):
    courses = (
        Course.objects.select_related("department")
        .annotate(enrollment_count=Count("enrollments"))
        .order_by("title")
    )
    context = {"courses": courses}
    return render(request, "courses/course_list.html", context)
