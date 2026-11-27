from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from jobs import views


urlpatterns = [

    # Admin
    path("admin/", admin.site.urls),

    # Home
    path("", views.home, name="home"),

    # Authentication
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Dashboards
    path("dashboard/", views.dashboard, name="dashboard"),
    path("seeker-dashboard/", views.seeker_dashboard, name="seeker_dashboard"),
    path("employer-dashboard/", views.employer_dashboard, name="employer_dashboard"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),

    # Jobs and Internships
    path("jobs/", views.job_list, name="job_list"),
    path("internships/", views.internship_list, name="internship_list"),

    # Job Management
    path("post-job/", views.post_job, name="post_job"),
    path("employer-jobs/", views.employer_jobs, name="employer_jobs"),
    path("edit-job/<int:job_id>/", views.edit_job, name="edit_job"),
    path("delete-job/<int:job_id>/", views.delete_job, name="delete_job"),

    # Applications
    path("apply/<int:job_id>/", views.apply_job, name="apply_job"),
    path(
        "employer-applications/<int:job_id>/",
        views.employer_applications,
        name="employer_applications"
    ),
    path("my-applications/", views.my_applications, name="my_applications"),

    # Saved Jobs
    path("save-job/<int:job_id>/", views.save_job, name="save_job"),
    path("saved-jobs/", views.saved_jobs, name="saved_jobs"),
    path(
        "remove-saved-job/<int:job_id>/",
        views.remove_saved_job,
        name="remove_saved_job"
    ),

    # Profile
    path("profile/", views.profile, name="profile"),

]


# Media Files
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )