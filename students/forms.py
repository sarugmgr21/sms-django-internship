from datetime import date

from django import forms

from departments.models import Department

from .models import Student


class StudentSearchForm(forms.Form):
    STATUS_CHOICES = [
        ("", "All statuses"),
        ("active", "Active"),
        ("inactive", "Inactive"),
    ]
    SORT_CHOICES = [
        ("", "Default order"),
        ("name", "Name (A-Z)"),
        ("-name", "Name (Z-A)"),
        ("roll", "Roll number (asc)"),
        ("-roll", "Roll number (desc)"),
        ("newest", "Newest first"),
        ("oldest", "Oldest first"),
    ]

    q = forms.CharField(
        required=False,
        max_length=100,
        label="Search",
        widget=forms.TextInput(attrs={"placeholder": "Name, email or roll number"}),
    )
    department = forms.ModelChoiceField(
        queryset=Department.objects.order_by("name"),
        required=False,
        empty_label="All departments",
        widget=forms.Select(),
    )
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        widget=forms.Select(),
    )
    sort = forms.ChoiceField(
        choices=SORT_CHOICES,
        required=False,
        widget=forms.Select(),
    )

    def clean_q(self):
        return (self.cleaned_data.get("q") or "").strip()


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            "full_name",
            "email",
            "roll_number",
            "department",
            "date_of_birth",
            "phone",
            "profile_image",
            "is_active",
        ]
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "Full name"}),
            "email": forms.EmailInput(attrs={"placeholder": "name@example.com"}),
            "roll_number": forms.TextInput(),
            "department": forms.Select(),
            "date_of_birth": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "phone": forms.TextInput(attrs={"placeholder": "Digits only"}),
            "profile_image": forms.FileInput(attrs={"accept": "image/*"}),
            "is_active": forms.CheckboxInput(),
        }
        labels = {
            "full_name": "Full name",
            "date_of_birth": "Date of birth",
            "profile_image": "Profile image",
            "is_active": "Active student",
        }

    def clean_full_name(self):
        return (self.cleaned_data.get("full_name") or "").strip()

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip().lower()
        if not email:
            return email
        qs = Student.objects.filter(email__iexact=email)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("A student with this email already exists.")
        return email

    def clean_roll_number(self):
        roll = (self.cleaned_data.get("roll_number") or "").strip()
        if not roll:
            return roll
        qs = Student.objects.filter(roll_number__iexact=roll)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError(
                "A student with this roll number already exists."
            )
        return roll

    def clean_date_of_birth(self):
        dob = self.cleaned_data.get("date_of_birth")
        if dob and dob >= date.today():
            raise forms.ValidationError("Date of birth must be in the past.")
        return dob

    def clean_phone(self):
        phone = (self.cleaned_data.get("phone") or "").strip()
        if phone and not phone.lstrip("+").isdigit():
            raise forms.ValidationError("Use digits only, with an optional leading +.")
        return phone
