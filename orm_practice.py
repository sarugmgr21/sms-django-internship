"""ORM practice for Week 2
Run one function at a time:
    python manage.py shell -c "from orm_practice import *; print(b1())"
"""
from datetime import date

from django.db import connection
from django.db.models import Avg, Count, F, Max, Min, Q, Sum
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from courses.models import Course, Enrollment
from departments.models import Department
from students.models import Student

### BAsic queries (B1 - B8)

def b1():
    """B1 - Retrieve all students """
    return Student.objects.all()

def b2():
    """B2 - Retrieve only active students"""
    return Student.objects.filter(is_active=True)

def b3():
    """B3 - Retrieve all students in the department whose code is CS (filter through the relationship). """
    return Student.objects.filter(department__code="CS")

def b4():
    """B4 -  Return all students ordered alphabetically by full name; break ties with roll number."""
    return Student.objects.order_by("full_name", "roll_number")

def b5():
    """B5 - Retrieve students who joined after 1 January of the current year."""
    start_of_year = date(timezone.now().year, 1, 1)
    return Student.objects.filter(joined_at__date__gt=start_of_year)

def b6(roll_number="CS-2026-001"):
    """B6 - Fetch one student by roll number using get(). Handle DoesNotExist safely."""
    #Output: Aarav Sharma (CS-2026-001)
    try:
        return Student.objects.get(roll_number = roll_number)
    except Student.DoesNotExist:
        return f"No Student foind with roll number '{roll_number}'."

def b7(term="an"):
    """B7 - Find students whose full name contains an (case-insensitive)."""
    #Output: <QuerySet [<Student: Rohan Thapa (CS-2026-003)>, <Student: Ananya Gurung (CS-2026-004)>, <Student: Sneha Maharjan (BBA-2026-001)>, 
    #        <Student: Kriti Tamang (BBA-2026-003)>, <Student: Suman Rai (BBA-2026-004)>, <Student: Manisha Joshi (EE-2026-002)>, 
    #        <Student: Bibek Neupane (MATH-2026-001)>, <Student: Asmita Pandey (MATH-2026-002)>, <Student: Sandesh Ghimire (MATH-2026-003)>]>
    return Student.objects.filter(full_name__icontains=term)

def b8():
    """B8 - Retrieve the 5 most recently joined students."""
    #Output: [<Student: Samiksha Oli (MATH-2026-005)>, <Student: Nischal Magar (MATH-2026-004)>, <Student: Sandesh Ghimire (MATH-2026-003)>, 
    #        <Student: Asmita Pandey (MATH-2026-002)>, <Student: Bibek Neupane (MATH-2026-001)>]
    return list(Student.objects.order_by("-joined_at")[:5])
