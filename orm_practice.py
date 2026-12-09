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
        return f"No Student found with roll number '{roll_number}'."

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

### Advanced Beginner Queries

def a1():
    """A1 - Using Q objects: students who are inactive or belong to department MATH."""
    #OUTPUT: <QuerySet [<Student: Ananya Gurung (CS-2026-004)>, <Student: Kriti Tamang (BBA-2026-003)>, <Student: Saurav Lama (EE-2026-003)>, <Student: Bibek Neupane (MATH-2026-001)>, 
    #        <Student: Asmita Pandey (MATH-2026-002)>, <Student: Sandesh Ghimire (MATH-2026-003)>, <Student: Nischal Magar (MATH-2026-004)>, <Student: Samiksha Oli (MATH-2026-005)>]>
    return Student.objects.filter(Q(is_active=False) | Q(department__code="MATH")).distinct()

def a2():
    """A2 - Using Q with ~ (NOT): active students whose name starts with A and who are not in CS."""
    #Output : <QuerySet [<Student: Asmita Pandey (MATH-2026-002)>]>
    return Student.objects.filter(Q(is_active=True) & Q(full_name__istartswith="A") & ~Q(department__code="CS")).distinct()

def a3():
    
    """A3 - Using F(): add 1 credit hour to every CS course in a single UPDATE query. Print the number of rows updated, then revert the change."""
    #OUTPUT: Updated CS courses: 3
    #        3

    cs_courses = Course.objects.filter(department__code="CS")
    updated_count = cs_courses.update(credit_hours=F("credit_hours") + 1)
    print(f"Updated CS courses: {updated_count}")

    #Revert change
    cs_courses.update(credit_hours=F("credit_hours") - 1)
    return updated_count

def a4():
    """A4 - Using F() in annotate(): annotate each course with credits_doubled and order by it descending."""
    return Course.objects.annotate(credits_doubled=F("credit_hours")*2).order_by("-credits_doubled","code")

def a5():
    """A5 - Using aggregate(): return count, average, minimum and maximum of credit_hours over all courses."""
    #Output: {'count': 8, 'average': 3.625, 'minimum': 2, 'maximum': 5}
    return Course.objects.aggregate(
        count = Count("credit_hours"),
        average = Avg("credit_hours"),
        minimum = Min("credit_hours"),
        maximum = Max("credit_hours"),
    )  

def a6():
    """A6 - Find courses that have more than 3 enrollments."""
    # Output: <QuerySet [<Course: BBA101 - Principle of Management>, <Course: CS101 - Introduction to Programming>, <Course: MATH102 - Linear Algebra>, <Course: EE101 - Circuit Analysis>]>
    return (
        Course.objects.annotate(enrollment_count=Count("enrollments"))
        .filter(enrollment_count__gt=3)
        .order_by("-enrollment_count", "code")
    )

def a7():
    """A7 - Find the top 3 courses by number of enrollments."""
    #Output: <QuerySet [<Course: BBA101 - Principle of Management>, <Course: CS101 - Introduction to Programming>, <Course: MATH102 - Linear Algebra>]>
    return Course.objects.annotate(enrollment_count=Count("enrollments")).order_by("-enrollment_count","code")[:3]

def a8():
    """A8 - Using select_related(): list every student's name with the department name. Prove with count_queries that only 1 query runs."""
    with CaptureQueriesContext(connection) as ctx:
        qs = Student.objects.select_related("department").order_by("full_name")
        rows = [(s.full_name, s.department.name) for s in qs]
    query_count = len(ctx.captured_queries)
    print(f"A8 query count: {query_count}")
    assert query_count == 1, f"Expected 1 query, got {query_count}"
    return rows

def a9():
    """A9 - Using prefetch_related(): for every student, print the titles of enrolled courses with at most 3 queries. Prove it."""
    with CaptureQueriesContext(connection) as ctx:
        qs = Student.objects.prefetch_related("enrollments__course").order_by(
            "full_name"
        )
        result = []
        for student in qs:
            titles = [e.course.title for e in student.enrollments.all()]
            result.append((student.full_name, titles))
            print(f"{student.full_name}: {titles}")
    query_count = len(ctx.captured_queries)
    print(f"A9 query count: {query_count}")
    assert query_count <= 3, f"Expected <= 3 queries, got {query_count}"
    return result

def a10():
    """A10 - Reverse ForeignKey queries: from one Department get its students and courses; from one Course get its enrollments; from one Student get its enrollments."""
    dept = Department.objects.first()
    course = Course.objects.first()
    student = Student.objects.first()

    return {
        "dept_students": dept.students.all() if dept else Student.objects.none(),
        "dept_courses": dept.courses.all() if dept else Course.objects.none(),
        "course_enrollments": (
            course.enrollments.all() if course else Enrollment.objects.none()
        ),
        "student_enrollments": (
            student.enrollments.all() if student else Enrollment.objects.none()
        ),
    }

def a11():
    """A11 - Find students with 2 or more enrollments that are not dropped (hint: Count(..., filter=Q(...)))."""
    return(
        Student.objects.annotate(
            active_learning_count=Count(
                "enrollments", filter=~Q(enrollments__status=Enrollment.Status.DROPPED)
            )
        )
        .filter(active_learning_count__gte=2)
        .distinct()
    )

def a12():
    """A12 - Using values() and annotate(Avg(...)): average course credit hours per department."""
    #Output: <QuerySet [{'department__name': 'Business Administration', 'avg_credit_hours': 3.0}, {'department__name': 'Computer Science', 'avg_credit_hours': 4.666666666666667},
    #        {'department__name': 'Electrical Engineering', 'avg_credit_hours': 3.0}, {'department__name': 'Mathematics', 'avg_credit_hours': 3.0}]>
    return Course.objects.values("department__name").annotate(
        avg_credit_hours=Avg("credit_hours")
    )
