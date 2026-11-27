from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User, Group
from django.db.models import Q, Count
from django.views.decorators.http import require_POST

from .models import Job, JobApplication, SavedJob


def home(request):
    if not request.user.is_authenticated:
        return redirect("register")

    jobs = Job.objects.filter(
        job_type="job"
    ).order_by("-posted_at")[:6]

    internships = Job.objects.filter(
        job_type="internship"
    ).order_by("-posted_at")[:4]

    return render(request, "jobs/home.html", {
        "jobs": jobs,
        "internships": internships,
    })


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        role = request.POST.get("role", "seeker")

        if role not in ["seeker", "employer"]:
            messages.error(request, "Please select a valid account type.")
            return render(request, "jobs/register.html", {"form": form})

        if form.is_valid():
            user = form.save()

            group_name = "Employer" if role == "employer" else "Job Seeker"
            group, created = Group.objects.get_or_create(name=group_name)

            user.groups.clear()
            user.groups.add(group)

            login(request, user)

            messages.success(request, "Registration successful! Welcome to JobConnect.")
            return redirect("dashboard")

        messages.error(request, "Please correct the errors below.")
    else:
        form = UserCreationForm()

    return render(request, "jobs/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            messages.success(request, "Login successful! Welcome to JobConnect.")
            return redirect("dashboard")

        messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, "jobs/login.html", {"form": form})


@login_required(login_url="login")
def logout_view(request):
    logout(request)
    messages.success(request, "You have logged out successfully.")
    return redirect("login")


@login_required(login_url="login")
def dashboard(request):
    if request.user.is_superuser or request.user.is_staff:
        return redirect("admin_dashboard")

    if request.user.groups.filter(name="Employer").exists():
        return redirect("employer_dashboard")

    if request.user.groups.filter(name="Job Seeker").exists():
        return redirect("seeker_dashboard")

    if Job.objects.filter(employer=request.user).exists():
        group, created = Group.objects.get_or_create(name="Employer")
        request.user.groups.add(group)
        return redirect("employer_dashboard")

    return redirect("seeker_dashboard")


@login_required(login_url="login")
def seeker_dashboard(request):
    applications = JobApplication.objects.filter(applicant=request.user)

    context = {
        "total_jobs": Job.objects.count(),
        "my_applications": applications.count(),
        "pending_applications": applications.filter(status="pending").count(),
        "shortlisted_applications": applications.filter(status="shortlisted").count(),
        "accepted_applications": applications.filter(status="accepted").count(),
        "rejected_applications": applications.filter(status="rejected").count(),
        "recent_applications": applications.order_by("-applied_at")[:5],

        "application_chart": {
            "pending": applications.filter(status="pending").count(),
            "shortlisted": applications.filter(status="shortlisted").count(),
            "accepted": applications.filter(status="accepted").count(),
            "rejected": applications.filter(status="rejected").count(),
        },
    }

    return render(request, "jobs/seeker_dashboard.html", context)


def job_list(request):
    search_query = request.GET.get("q", "").strip()
    location_query = request.GET.get("location", "").strip()
    work_mode = request.GET.get("work_mode", "").strip()
    salary_range = request.GET.get("salary", "").strip()
    company_query = request.GET.get("company", "").strip()

    jobs = Job.objects.filter(job_type="job")

    if search_query:
        jobs = jobs.filter(
            Q(title__icontains=search_query)
            | Q(company__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(requirements__icontains=search_query)
        )

    if company_query:
        jobs = jobs.filter(company__icontains=company_query)

    if location_query:
        jobs = jobs.filter(location__icontains=location_query)

    if work_mode in ["onsite", "remote", "hybrid"]:
        jobs = jobs.filter(work_mode=work_mode)

    if salary_range:
        if salary_range == "below_10000":
            jobs = jobs.filter(salary__iregex=r"^([₹]?\s*)?([0-9]{1,4})(\s|$)")
        elif salary_range == "10000_25000":
            jobs = jobs.filter(salary__iregex=r"^([₹]?\s*)?(1[0-9]{4}|2[0-4][0-9]{3}|25000)")
        elif salary_range == "25000_50000":
            jobs = jobs.filter(salary__iregex=r"^([₹]?\s*)?(2[5-9][0-9]{3}|[3-4][0-9]{4}|50000)")
        elif salary_range == "above_50000":
            jobs = jobs.filter(salary__iregex=r"^([₹]?\s*)?([5-9][0-9]{4}|[1-9][0-9]{5,})")

    jobs = jobs.order_by("-posted_at")

    context = {
        "jobs": jobs,
        "search_query": search_query,
        "location_query": location_query,
        "work_mode": work_mode,
        "salary_range": salary_range,
        "company_query": company_query,
        "total_results": jobs.count(),
    }

    return render(request, "jobs/jobs.html", context)


@login_required(login_url="login")
def apply_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)

    if request.method == "POST":
        resume = request.FILES.get("resume")
        cover_letter = request.POST.get("cover_letter", "").strip()

        if not resume:
            messages.error(request, "Please upload your resume.")
            return render(request, "jobs/apply_job.html", {"job": job})

        already_applied = JobApplication.objects.filter(
            applicant=request.user,
            job=job
        ).exists()

        if already_applied:
            messages.warning(request, "You have already applied for this opportunity.")
            return redirect("my_applications")

        JobApplication.objects.create(
            applicant=request.user,
            job=job,
            job_title=job.title,
            company=job.company,
            resume=resume,
            cover_letter=cover_letter,
        )

        messages.success(request, "Your application was submitted successfully!")
        return redirect("my_applications")

    return render(request, "jobs/apply_job.html", {"job": job})


@login_required(login_url="login")
def my_applications(request):
    applications = JobApplication.objects.filter(
        applicant=request.user
    ).order_by("-applied_at")

    return render(request, "jobs/my_applications.html", {
        "applications": applications
    })


@login_required(login_url="login")
def employer_dashboard(request):
    my_jobs = Job.objects.filter(
        employer=request.user
    ).annotate(
        applications_count=Count("applications")
    ).order_by("-posted_at")

    employer_applications = JobApplication.objects.filter(
        job__employer=request.user
    )

    context = {
        "my_jobs": my_jobs,
        "total_jobs": my_jobs.count(),
        "total_applications": employer_applications.count(),

        "total_posted_jobs": my_jobs.filter(job_type="job").count(),
        "total_posted_internships": my_jobs.filter(job_type="internship").count(),

        "employer_application_chart": {
            "pending": employer_applications.filter(status="pending").count(),
            "shortlisted": employer_applications.filter(status="shortlisted").count(),
            "accepted": employer_applications.filter(status="accepted").count(),
            "rejected": employer_applications.filter(status="rejected").count(),
        },
    }

    return render(request, "jobs/employer_dashboard.html", context)


@login_required(login_url="login")
def employer_jobs(request):
    my_jobs = Job.objects.filter(
        employer=request.user
    ).annotate(
        applications_count=Count("applications")
    ).order_by("-posted_at")

    context = {
        "my_jobs": my_jobs,
        "total_jobs": my_jobs.count(),
        "total_applications": JobApplication.objects.filter(
            job__employer=request.user
        ).count(),
    }

    return render(request, "jobs/employer_dashboard.html", context)


@login_required(login_url="login")
def employer_applications(request, job_id):
    job = get_object_or_404(Job, id=job_id, employer=request.user)

    applications = JobApplication.objects.filter(
        job=job
    ).select_related("applicant").order_by("-applied_at")

    context = {
        "job": job,
        "applications": applications,
        "total_applications": applications.count(),
    }

    return render(request, "jobs/employer_applications.html", context)


@login_required(login_url="login")
def post_job(request):
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        company = request.POST.get("company", "").strip()
        location = request.POST.get("location", "").strip()
        salary = request.POST.get("salary", "").strip()
        stipend = request.POST.get("stipend", "").strip()
        duration = request.POST.get("duration", "").strip()
        description = request.POST.get("description", "").strip()
        requirements = request.POST.get("requirements", "").strip()
        job_type = request.POST.get("job_type", "job")
        work_mode = request.POST.get("work_mode", "onsite")

        if not title or not company or not location or not description:
            messages.error(request, "Please fill in all required fields.")

        elif job_type not in ["job", "internship"]:
            messages.error(request, "Invalid opportunity type.")

        elif work_mode not in ["onsite", "remote", "hybrid"]:
            messages.error(request, "Invalid work mode.")

        else:
            Job.objects.create(
                employer=request.user,
                title=title,
                company=company,
                location=location,
                salary=salary,
                stipend=stipend,
                duration=duration,
                description=description,
                requirements=requirements,
                job_type=job_type,
                work_mode=work_mode,
            )

            group, created = Group.objects.get_or_create(name="Employer")
            request.user.groups.add(group)

            messages.success(request, "Opportunity posted successfully!")
            return redirect("employer_dashboard")

    return render(request, "jobs/post_job.html")


@login_required(login_url="login")
def edit_job(request, job_id):
    job = get_object_or_404(Job, id=job_id, employer=request.user)

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        company = request.POST.get("company", "").strip()
        location = request.POST.get("location", "").strip()
        salary = request.POST.get("salary", "").strip()
        stipend = request.POST.get("stipend", "").strip()
        duration = request.POST.get("duration", "").strip()
        description = request.POST.get("description", "").strip()
        requirements = request.POST.get("requirements", "").strip()
        job_type = request.POST.get("job_type", "job")
        work_mode = request.POST.get("work_mode", "onsite")

        if not title or not company or not location or not description:
            messages.error(request, "Please fill in all required fields.")

        elif job_type not in ["job", "internship"]:
            messages.error(request, "Invalid opportunity type.")

        elif work_mode not in ["onsite", "remote", "hybrid"]:
            messages.error(request, "Invalid work mode.")

        else:
            job.title = title
            job.company = company
            job.location = location
            job.salary = salary
            job.stipend = stipend
            job.duration = duration
            job.description = description
            job.requirements = requirements
            job.job_type = job_type
            job.work_mode = work_mode
            job.save()

            messages.success(request, "Your published opportunity was updated successfully!")
            return redirect("employer_dashboard")

    return render(request, "jobs/edit_job.html", {"job": job})


@login_required(login_url="login")
@require_POST
def delete_job(request, job_id):
    job = get_object_or_404(Job, id=job_id, employer=request.user)
    job.delete()

    messages.success(request, "Published opportunity deleted successfully!")
    return redirect("employer_dashboard")


@login_required(login_url="login")
def admin_dashboard(request):
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, "You are not authorized to access this page.")
        return redirect("home")

    total_users = User.objects.count()
    total_jobs = Job.objects.count()
    total_applications = JobApplication.objects.count()

    total_seekers = User.objects.filter(
        groups__name="Job Seeker"
    ).distinct().count()

    total_employers = User.objects.filter(
        groups__name="Employer"
    ).distinct().count()

    total_job_posts = Job.objects.filter(job_type="job").count()
    total_internships = Job.objects.filter(job_type="internship").count()

    context = {
        "total_users": total_users,
        "total_jobs": total_jobs,
        "total_applications": total_applications,
        "total_seekers": total_seekers,
        "total_employers": total_employers,
        "total_job_posts": total_job_posts,
        "total_internships": total_internships,

        "admin_application_chart": {
            "pending": JobApplication.objects.filter(status="pending").count(),
            "shortlisted": JobApplication.objects.filter(status="shortlisted").count(),
            "accepted": JobApplication.objects.filter(status="accepted").count(),
            "rejected": JobApplication.objects.filter(status="rejected").count(),
        },

        "jobs": Job.objects.all().order_by("-posted_at")[:10],
    }

    return render(request, "jobs/admin_dashboard.html", context)


@login_required(login_url="login")
def save_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)

    saved_job, created = SavedJob.objects.get_or_create(
        user=request.user,
        job=job
    )

    if created:
        messages.success(request, "Job saved successfully!")
    else:
        messages.info(request, "You have already saved this job.")

    return redirect(request.META.get("HTTP_REFERER") or "job_list")


@login_required(login_url="login")
@require_POST
def remove_saved_job(request, job_id):
    saved_job = get_object_or_404(
        SavedJob,
        user=request.user,
        job_id=job_id
    )

    saved_job.delete()
    messages.success(request, "Saved job removed successfully!")
    return redirect("saved_jobs")


@login_required(login_url="login")
def saved_jobs(request):
    saved_jobs_list = SavedJob.objects.filter(
        user=request.user
    ).select_related("job").order_by("-id")

    return render(request, "jobs/saved_jobs.html", {
        "saved_jobs": saved_jobs_list
    })


@login_required(login_url="login")
def profile(request):
    return render(request, "jobs/profile.html")


def internship_list(request):
    internships = Job.objects.filter(
        job_type="internship"
    ).order_by("-posted_at")

    return render(request, "jobs/internships.html", {
        "internships": internships
    })