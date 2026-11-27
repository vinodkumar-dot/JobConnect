from django.contrib import admin
from django.urls import path
from jobs import views

urlpatterns = [

    # HOME PAGE
    path("", views.home, name="home"),

    # USER AUTHENTICATION
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # DASHBOARDS
    path("dashboard/", views.dashboard, name="dashboard"),

    path(
        "seeker-dashboard/",
        views.seeker_dashboard,
        name="seeker_dashboard",
    ),

    path(
        "employer-dashboard/",
        views.employer_dashboard,
        name="employer_dashboard",
    ),

    path(
        "admin-dashboard/",
        views.admin_dashboard,
        name="admin_dashboard",
    ),

    # JOB LISTINGS
    path("jobs/", views.job_list, name="job_list"),

    path(
        "internships/",
        views.internship_list,
        name="internship_list",
    ),

    # JOB POSTING
    path("post-job/", views.post_job, name="post_job"),

    path(
        "employer-jobs/",
        views.employer_jobs,
        name="employer_jobs",
    ),

    path(
        "edit-job/<int:job_id>/",
        views.edit_job,
        name="edit_job",
    ),

    path(
        "delete-job/<int:job_id>/",
        views.delete_job,
        name="delete_job",
    ),

    # JOB APPLICATIONS
    path(
        "apply/<int:job_id>/",
        views.apply_job,
        name="apply_job",
    ),

    path(
        "my-applications/",
        views.my_applications,
        name="my_applications",
    ),

    path(
        "employer-applications/<int:job_id>/",
        views.employer_applications,
        name="employer_applications",
    ),

    # SAVED JOBS
    path(
        "save-job/<int:job_id>/",
        views.save_job,
        name="save_job",
    ),

    path(
        "saved-jobs/",
        views.saved_jobs,
        name="saved_jobs",
    ),

    path(
        "remove-saved-job/<int:job_id>/",
        views.remove_saved_job,
        name="remove_saved_job",
    ),

    # USER PROFILE
    path("profile/", views.profile, name="profile"),

    # DJANGO ADMIN
    path("admin/", admin.site.urls),

]