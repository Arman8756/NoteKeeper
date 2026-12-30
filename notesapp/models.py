"""
Data model for the Notes application.

Each Note belongs to exactly one User (via ForeignKey).
Django's ORM enforces that a user can only query their own notes
when the views filter by request.user.
"""

from django.db import models
from django.contrib.auth.models import User


class Note(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="notes",
    )
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]  # newest first

    def __str__(self):
        return f"{self.title} ({self.user.username})"
