"""
URL patterns for the Notes application.

Pattern          Name              View
/                login (redirect)  –
/register/       register          register_view
/login/          login             login_view
/logout/         logout            logout_view
/dashboard/      dashboard         dashboard
/notes/create/   note_create       note_create
/notes/<pk>/     note_detail       note_detail
/notes/<pk>/edit/  note_edit       note_edit
/notes/<pk>/delete/ note_delete    note_delete
"""

from django.urls import path
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    # Redirect root to dashboard (login_required will redirect to login if needed)
    path("", RedirectView.as_view(pattern_name="dashboard", permanent=False)),

    # Auth
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Dashboard / list
    path("dashboard/", views.dashboard, name="dashboard"),

    # Note CRUD
    path("notes/create/", views.note_create, name="note_create"),
    path("notes/<int:pk>/", views.note_detail, name="note_detail"),
    path("notes/<int:pk>/edit/", views.note_edit, name="note_edit"),
    path("notes/<int:pk>/delete/", views.note_delete, name="note_delete"),
]
