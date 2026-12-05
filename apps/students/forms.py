from django import forms

from apps.familylink.models import GuardianRelationship

from .models import Application, Student

DATE = forms.DateInput(attrs={"type": "date"})


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["first_name", "middle_name", "last_name", "gender", "date_of_birth", "current_class",
                  "admission_date", "address", "state_of_origin", "previous_school"]
        widgets = {"date_of_birth": DATE, "admission_date": DATE}
        help_texts = {"current_class": "e.g. JSS 1A. Becomes a proper class link when Academics is built."}


class RegisterStudentForm(StudentForm):
    admission_number = forms.CharField(required=False, max_length=40,
                                       help_text="Leave blank to generate the next number automatically.")
    # Optional first guardian. If a guardian with this phone or email already exists
    # in the school, that record is reused and the child joins their family.
    guardian_name = forms.CharField(required=False, max_length=150, label="Parent/guardian name")
    guardian_relationship = forms.ChoiceField(choices=GuardianRelationship.RELATIONSHIP_CHOICES, initial="mother",
                                              label="Relationship to student", required=False)
    guardian_phone = forms.CharField(required=False, max_length=30, label="Parent/guardian phone")
    guardian_email = forms.EmailField(required=False, label="Parent/guardian email")

    class Meta(StudentForm.Meta):
        fields = ["admission_number"] + StudentForm.Meta.fields

    def clean(self):
        d = super().clean()
        if d.get("guardian_name") and not (d.get("guardian_phone") or d.get("guardian_email")):
            self.add_error("guardian_phone", "Give a phone number or email so the school can reach this guardian.")
        if (d.get("guardian_phone") or d.get("guardian_email")) and not d.get("guardian_name"):
            self.add_error("guardian_name", "Enter the guardian's name.")
        return d


class StatusForm(forms.Form):
    status = forms.ChoiceField(choices=Student.STATUS_CHOICES)


class ApplicationForm(forms.ModelForm):
    guardian_relationship = forms.ChoiceField(choices=GuardianRelationship.RELATIONSHIP_CHOICES, initial="mother")

    class Meta:
        model = Application
        fields = ["first_name", "middle_name", "last_name", "gender", "date_of_birth", "class_applied_for",
                  "previous_school", "guardian_name", "guardian_relationship", "guardian_phone", "guardian_email",
                  "notes"]
        widgets = {"date_of_birth": DATE, "notes": forms.Textarea(attrs={"rows": 3})}


class AcceptForm(forms.Form):
    admission_number = forms.CharField(required=False, max_length=40,
                                       help_text="Leave blank to generate the next number automatically.")


class RejectForm(forms.Form):
    note = forms.CharField(max_length=255, label="Reason (internal)")


class PortalInviteForm(forms.Form):
    email = forms.EmailField()
