"""
Unit tests for the Notes Application.

Test coverage:
  - User registration
  - User login / logout
  - Dashboard access control (unauthenticated redirect)
  - Note creation
  - Note editing
  - Note deletion
  - Note ownership (users cannot access other users' notes)
  - Search functionality
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User

from .models import Note


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def create_user(username="testuser", password="TestPass123!"):
    return User.objects.create_user(username=username, password=password)


def create_note(user, title="Test Note", content="Some content here."):
    return Note.objects.create(user=user, title=title, content=content)


# ------------------------------------------------------------------
# Authentication tests
# ------------------------------------------------------------------

class RegistrationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = reverse("register")

    def test_register_page_loads(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Create Account")

    def test_register_creates_user_and_redirects(self):
        response = self.client.post(self.url, {
            "username": "newuser",
            "email": "newuser@example.com",
            "password1": "StrongPass99!",
            "password2": "StrongPass99!",
        })
        self.assertRedirects(response, reverse("dashboard"))
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_register_with_mismatched_passwords_fails(self):
        response = self.client.post(self.url, {
            "username": "newuser",
            "email": "newuser@example.com",
            "password1": "StrongPass99!",
            "password2": "WrongPass99!",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="newuser").exists())

    def test_duplicate_username_fails(self):
        create_user("dupuser")
        response = self.client.post(self.url, {
            "username": "dupuser",
            "email": "other@example.com",
            "password1": "StrongPass99!",
            "password2": "StrongPass99!",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.filter(username="dupuser").count(), 1)


class LoginTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = create_user()
        self.url = reverse("login")

    def test_login_page_loads(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_valid_login_redirects_to_dashboard(self):
        response = self.client.post(self.url, {
            "username": "testuser",
            "password": "TestPass123!",
        })
        self.assertRedirects(response, reverse("dashboard"))

    def test_invalid_password_stays_on_login(self):
        response = self.client.post(self.url, {
            "username": "testuser",
            "password": "WrongPassword!",
        })
        self.assertEqual(response.status_code, 200)

    def test_logout(self):
        self.client.login(username="testuser", password="TestPass123!")
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("login"))


# ------------------------------------------------------------------
# Dashboard / access control tests
# ------------------------------------------------------------------

class DashboardAccessTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = create_user()
        self.url = reverse("dashboard")

    def test_unauthenticated_redirects_to_login(self):
        response = self.client.get(self.url)
        self.assertRedirects(response, f"{reverse('login')}?next={self.url}")

    def test_authenticated_user_can_access_dashboard(self):
        self.client.login(username="testuser", password="TestPass123!")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Dashboard")


# ------------------------------------------------------------------
# Note CRUD tests
# ------------------------------------------------------------------

class NoteCreationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = create_user()
        self.client.login(username="testuser", password="TestPass123!")
        self.url = reverse("note_create")

    def test_create_note_form_loads(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Create New Note")

    def test_create_note_saves_to_db(self):
        response = self.client.post(self.url, {
            "title": "My First Note",
            "content": "Hello, NoteKeeper!",
        })
        self.assertRedirects(response, reverse("dashboard"))
        self.assertTrue(Note.objects.filter(title="My First Note", user=self.user).exists())

    def test_create_note_missing_title_fails(self):
        response = self.client.post(self.url, {
            "title": "",
            "content": "No title provided.",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Note.objects.filter(content="No title provided.").exists())

    def test_note_belongs_to_logged_in_user(self):
        self.client.post(self.url, {
            "title": "Owned Note",
            "content": "Owner check.",
        })
        note = Note.objects.get(title="Owned Note")
        self.assertEqual(note.user, self.user)


class NoteEditTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = create_user()
        self.client.login(username="testuser", password="TestPass123!")
        self.note = create_note(self.user)
        self.url = reverse("note_edit", args=[self.note.pk])

    def test_edit_form_loads_with_existing_data(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.note.title)

    def test_edit_note_updates_title_and_content(self):
        response = self.client.post(self.url, {
            "title": "Updated Title",
            "content": "Updated content.",
        })
        self.assertRedirects(response, reverse("dashboard"))
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, "Updated Title")
        self.assertEqual(self.note.content, "Updated content.")

    def test_other_user_cannot_edit_note(self):
        other_user = create_user("otheruser", "OtherPass99!")
        self.client.logout()
        self.client.login(username="otheruser", password="OtherPass99!")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)


class NoteDeletionTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = create_user()
        self.client.login(username="testuser", password="TestPass123!")
        self.note = create_note(self.user)
        self.url = reverse("note_delete", args=[self.note.pk])

    def test_delete_confirmation_page_loads(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Confirm Deletion")

    def test_delete_note_removes_from_db(self):
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse("dashboard"))
        self.assertFalse(Note.objects.filter(pk=self.note.pk).exists())

    def test_other_user_cannot_delete_note(self):
        other_user = create_user("deluser", "DelPass99!")
        self.client.logout()
        self.client.login(username="deluser", password="DelPass99!")
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Note.objects.filter(pk=self.note.pk).exists())


# ------------------------------------------------------------------
# Search tests
# ------------------------------------------------------------------

class NoteSearchTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = create_user()
        self.client.login(username="testuser", password="TestPass123!")
        create_note(self.user, title="Python Tips", content="Use list comprehensions.")
        create_note(self.user, title="Django Guide", content="ORM is powerful.")
        create_note(self.user, title="Linux Commands", content="Use grep for searching.")

    def test_search_returns_matching_notes(self):
        response = self.client.get(reverse("dashboard"), {"q": "Django"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Django Guide")
        self.assertNotContains(response, "Python Tips")

    def test_search_returns_all_notes_when_empty(self):
        response = self.client.get(reverse("dashboard"), {"q": ""})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python Tips")
        self.assertContains(response, "Django Guide")
        self.assertContains(response, "Linux Commands")

    def test_search_no_results(self):
        response = self.client.get(reverse("dashboard"), {"q": "Kubernetes"})
        self.assertNotContains(response, "Python Tips")


# ------------------------------------------------------------------
# Note model tests
# ------------------------------------------------------------------

class NoteModelTests(TestCase):
    def setUp(self):
        self.user = create_user()

    def test_note_str_representation(self):
        note = create_note(self.user, title="My Note")
        self.assertIn("My Note", str(note))
        self.assertIn("testuser", str(note))

    def test_notes_ordered_by_updated_at_desc(self):
        note1 = create_note(self.user, title="First")
        note2 = create_note(self.user, title="Second")
        notes = Note.objects.filter(user=self.user)
        # Second was created last, so it should appear first
        self.assertEqual(notes[0].title, "Second")

    def test_note_timestamps_set_automatically(self):
        note = create_note(self.user)
        self.assertIsNotNone(note.created_at)
        self.assertIsNotNone(note.updated_at)
