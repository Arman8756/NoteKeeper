"""
Root URL configuration.
All application URLs are delegated to notesapp.urls.
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("notesapp.urls")),
]
