from datetime import date, timedelta
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse

from departments.models import Department
from .models import Student


class FormsAndViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.dept = Department.objects.create(
            name="Computer Science", code="CS", description="Computing"
        )
        self.student = Student.objects.create(
            full_name="Aarav Sharma",
            email="aarav@example.com",
            roll_number="CS01",
            department=self.dept,
            date_of_birth=date(2002, 5, 10),
            phone="9800000000",
            is_active=True,
        )

    def test_department_custom_form_cases(self):
        url = reverse("departments:create")

        # 1. Empty name
        res_empty = self.client.post(
            url, {"name": "   ", "code": "ENG", "description": ""}
        )
        self.assertEqual(res_empty.status_code, 200)
        self.assertIn("Name is required.", res_empty.content.decode())

        # 2. Duplicate code with different case
        res_dup = self.client.post(
            url, {"name": "Civil", "code": "cs", "description": ""}
        )
        self.assertEqual(res_dup.status_code, 200)
        self.assertIn("already exists", res_dup.content.decode())

        # 3. Valid input -> redirect
        res_ok = self.client.post(
            url, {"name": "Electrical", "code": "EE", "description": "Circuits"}
        )
        self.assertRedirects(res_ok, reverse("departments:list"))
        self.assertTrue(Department.objects.filter(code="EE").exists())

    def test_student_form_cases(self):
        url = reverse("students:create")

        # 1. Empty form
        res_empty = self.client.post(url, {})
        self.assertEqual(res_empty.status_code, 200)
        self.assertContains(res_empty, "This field is required.")

        # 2. Duplicate email
        res_dup_email = self.client.post(
            url,
            {
                "full_name": "Sita Thapa",
                "email": "AARAV@example.com",
                "roll_number": "CS02",
                "department": self.dept.pk,
                "date_of_birth": "2002-01-01",
                "phone": "9811111111",
                "is_active": "on",
            },
        )
        self.assertEqual(res_dup_email.status_code, 200)
        self.assertContains(res_dup_email, "already exists")

        # 3. Future date of birth
        future_dob = (date.today() + timedelta(days=1)).isoformat()
        res_future = self.client.post(
            url,
            {
                "full_name": "Sita Thapa",
                "email": "sita@example.com",
                "roll_number": "CS02",
                "department": self.dept.pk,
                "date_of_birth": future_dob,
                "phone": "9811111111",
                "is_active": "on",
            },
        )
        self.assertEqual(res_future.status_code, 200)
        self.assertContains(res_future, "Date of birth must be in the past.")

        # 4. Phone with letters
        res_phone = self.client.post(
            url,
            {
                "full_name": "Sita Thapa",
                "email": "sita@example.com",
                "roll_number": "CS02",
                "department": self.dept.pk,
                "date_of_birth": "2002-01-01",
                "phone": "98abc123",
                "is_active": "on",
            },
        )
        self.assertEqual(res_phone.status_code, 200)
        self.assertContains(res_phone, "Use digits only, with an optional leading +.")

        # 5. Valid form with an image
        tiny_gif = (
            b"GIF89a\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff\x00\x00\x00!"
            b"\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
        )
        image = SimpleUploadedFile("avatar.gif", tiny_gif, content_type="image/gif")
        res_valid = self.client.post(
            url,
            {
                "full_name": "Sita Thapa",
                "email": "sita@example.com",
                "roll_number": "CS02",
                "department": self.dept.pk,
                "date_of_birth": "2002-01-01",
                "phone": "+9779811111111",
                "profile_image": image,
                "is_active": "on",
            },
        )
        self.assertRedirects(res_valid, reverse("students:list"))
        created = Student.objects.get(email="sita@example.com")
        self.assertTrue(bool(created.profile_image))
