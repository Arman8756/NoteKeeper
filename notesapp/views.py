"""
Views for the Notes application.

All note-related views require the user to be logged in
(@login_required). Notes are always filtered by request.user so
users can never access another person's notes.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db.models import Q

from .models import Note
from .forms import NoteForm, RegisterForm


# ------------------------------------------------------------------
# Authentication
# ------------------------------------------------------------------

def register_view(request):
    """Create a new user account and log them in immediately."""
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Your account was created.")
            return redirect("dashboard")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = RegisterForm()

    return render(request, "notesapp/register.html", {"form": form})


def login_view(request):
    """Authenticate an existing user."""
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect(request.GET.get("next", "dashboard"))
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    # Add Bootstrap classes to the built-in AuthenticationForm fields
    for field in form.fields.values():
        field.widget.attrs.setdefault("class", "form-control")

    return render(request, "notesapp/login.html", {"form": form})


def logout_view(request):
    """Log the current user out (POST only for CSRF safety)."""
    if request.method == "POST":
        logout(request)
        messages.info(request, "You have been logged out.")
    return redirect("login")


# ------------------------------------------------------------------
# Dashboard / Note list
# ------------------------------------------------------------------

@login_required
def dashboard(request):
    """
    Main dashboard: list the current user's notes.
    Supports optional ?q= search query filtering by title.
    """
    query = request.GET.get("q", "").strip()
    notes = Note.objects.filter(user=request.user)

    if query:
        notes = notes.filter(Q(title__icontains=query) | Q(content__icontains=query))

    context = {
        "notes": notes,
        "query": query,
        "total_notes": Note.objects.filter(user=request.user).count(),
    }
    return render(request, "notesapp/dashboard.html", context)


# ------------------------------------------------------------------
# CRUD operations
# ------------------------------------------------------------------

@login_required
def note_create(request):
    """Create a new note owned by the current user."""
    if request.method == "POST":
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.user = request.user
            note.save()
            messages.success(request, "Note created successfully!")
            return redirect("dashboard")
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = NoteForm()

    return render(request, "notesapp/note_form.html", {"form": form, "action": "Create"})


@login_required
def note_edit(request, pk):
    """Edit an existing note. Users can only edit their own notes."""
    note = get_object_or_404(Note, pk=pk, user=request.user)

    if request.method == "POST":
        form = NoteForm(request.POST, instance=note)
        if form.is_valid():
            form.save()
            messages.success(request, "Note updated successfully!")
            return redirect("dashboard")
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = NoteForm(instance=note)

    return render(request, "notesapp/note_form.html", {"form": form, "action": "Edit", "note": note})


@login_required
def note_delete(request, pk):
    """Delete a note after confirming via POST. GET shows a confirmation page."""
    note = get_object_or_404(Note, pk=pk, user=request.user)

    if request.method == "POST":
        note.delete()
        messages.success(request, "Note deleted.")
        return redirect("dashboard")

    return render(request, "notesapp/note_confirm_delete.html", {"note": note})


@login_required
def note_detail(request, pk):
    """View the full content of a single note."""
    note = get_object_or_404(Note, pk=pk, user=request.user)
    return render(request, "notesapp/note_detail.html", {"note": note})
