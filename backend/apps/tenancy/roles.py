from django.db import models


class Role(models.TextChoices):
    """Tenant-scoped roles. The platform operator is not a tenant role (it is is_staff)."""

    STUDENT = "student", "Student"
    FACULTY_VERIFIER = "faculty_verifier", "Faculty / verifier"
    TPO = "tpo", "Training & Placement Officer"
    RECRUITER = "recruiter", "Recruiter"
    INSTITUTION_ADMIN = "institution_admin", "Institution administrator"
