from django.db import models
from django.contrib.auth.models import User


class Job(models.Model):

    TYPE_CHOICES = [
        ("job", "Job"),
        ("internship", "Internship"),
    ]

    WORK_MODE_CHOICES = [
        ("onsite", "On-site"),
        ("remote", "Remote"),
        ("hybrid", "Hybrid"),
    ]

    employer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="posted_jobs"
    )

    title = models.CharField(max_length=200)
    company = models.CharField(max_length=200)
    location = models.CharField(max_length=200)

    job_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default="job"
    )

    salary = models.CharField(max_length=100, blank=True)
    stipend = models.CharField(max_length=100, blank=True)
    duration = models.CharField(max_length=100, blank=True)

    work_mode = models.CharField(
        max_length=20,
        choices=WORK_MODE_CHOICES,
        default="onsite"
    )

    description = models.TextField()
    requirements = models.TextField(blank=True)
    posted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.get_job_type_display()}"


class JobApplication(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("shortlisted", "Shortlisted"),
        ("rejected", "Rejected"),
        ("accepted", "Accepted"),
    ]

    applicant = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="job_applications"
    )

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name="applications",
        null=True,
        blank=True
    )

    job_title = models.CharField(max_length=200)
    company = models.CharField(max_length=200)

    resume = models.FileField(
        upload_to="resumes/",
        blank=True,
        null=True
    )

    cover_letter = models.TextField(blank=True)

    work_experience = models.TextField(blank=True)
    is_switching_job = models.BooleanField(default=False)
    switch_reason = models.TextField(blank=True)
    previous_company = models.CharField(max_length=200, blank=True)

    college_name = models.CharField(max_length=200, blank=True)
    university_affiliated = models.CharField(max_length=200, blank=True)
    registration_number = models.CharField(max_length=100, blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.applicant.username} - {self.job_title}"


class SavedJob(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="saved_jobs"
    )

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name="saved_by"
    )

    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "job"],
                name="unique_saved_job_per_user"
            )
        ]

    def __str__(self):
        return f"{self.user.username} saved {self.job.title}"