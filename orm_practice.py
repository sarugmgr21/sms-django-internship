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

### Basic queries (B1 - B8)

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
    #Output:['Samiksha Oli', 'Nischal Magar', 'Sandesh Ghimire', 'Asmita Pandey', 'Bibek Neupane']
    return list(Student.objects.order_by("-joined_at").values_list("full_name",flat=True)[:5])

### Intermediate queries (I1 - I8)

def i1():
    """I1 - Count the students in each department."""
    #Output: <QuerySet [('Business Administration', 5), ('Computer Science', 5), ('Electrical Engineering', 5), ('Mathematics', 5)]>
    return (Department.objects.annotate(student_count=Count("students")).order_by("name").values_list("name","student_count"))

def i2():
    """I2 - Retrieve all courses belonging to the CS department."""
    #Output: <QuerySet [<Course: CS101 - Introduction to Programming>, <Course: CS201 - Data Structures and Algorithms>, <Course: CS305 - Database Systems>]>
    return Course.objects.filter(department__code="CS").order_by("code")

def i3(course_code="EE204"):
    """I3 - Find all students enrolled in one specific course (choose a course code)."""
    #Output: <QuerySet [<Student: Dipesh Basnet (EE-2026-001)>, <Student: Saurav Lama (EE-2026-003)>]>
    return Student.objects.filter(enrollments__course__code=course_code).distinct()

def i4():
    """I4 - Count the enrollments of every course."""
    #Output:<QuerySet [('BBA101', 'Principle of Management', 5), ('BBA202', 'Financial Accounting', 2), ('CS101', 'Introduction to Programming', 5),
    # ('CS201', 'Data Structures and Algorithms', 2), ('CS305', 'Database Systems', 0), ('EE101', 'Circuit Analysis', 4), ('EE204', 'Signals and Systems', 2), ('MATH102', 'Linear Algebra', 5)]>
    return(
        Course.objects.annotate(enrollment_count=Count("enrollments")).order_by("code").values_list("code","title","enrollment_count")
    )

def i5():
    """I5 - Retrieve students who have no enrollments."""
    #Output: <QuerySet ['Bikash Adhikari', 'Suman Rai', 'Rashmi Khadka', 'Bibek Neupane']>
    return Student.objects.filter(enrollments__isnull=True).values_list("full_name",flat=True)

def i6():
    """I6 - Find students who have at least one completed enrollment, without duplicates."""
    return Student.objects.filter(enrollments__status=Enrollment.Status.COMPLETED).distinct()

def i7():
    """I7 - Retrieve departments that have no courses."""
    #Output: <QuerySet []> -> because every department in my database currently has at least one course 
    #        (courses__isnull=True only matches departments with zero related Course rows).
    return Department.objects.filter(courses__isnull=True)

def i8():
    """I8 - Calculate the total credit hours offered by each department."""
    #Output:<QuerySet [('Business Administration', 6), ('Computer Science', 11), ('Electrical Engineering', 6), ('Mathematics', 3)]>
    return (
        Department.objects.annotate(total_credits=Sum("courses__credit_hours"))
        .order_by("name").values_list("name","total_credits")
    )
