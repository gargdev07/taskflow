from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Task


@override_settings(SECURE_SSL_REDIRECT=False)
class TaskFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="dev", password="test-password-123")
        self.other = User.objects.create_user(username="other", password="test-password-123")

    def test_task_list_requires_login(self):
        response = self.client.get(reverse("task_list"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('task_list')}")

    def test_user_sees_only_own_tasks(self):
        Task.objects.create(owner=self.user, title="Mine")
        Task.objects.create(owner=self.other, title="Theirs")
        self.client.force_login(self.user)
        response = self.client.get(reverse("task_list"))
        self.assertContains(response, "Mine")
        self.assertNotContains(response, "Theirs")

    def test_valid_task_is_created_for_authenticated_user(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("task_list"), {
            "title": "Ship a fix", "priority": "high", "due_date": "2026-12-20",
        })
        task = Task.objects.get()
        self.assertRedirects(response, reverse("task_list"))
        self.assertEqual(task.owner, self.user)
        self.assertEqual(task.due_date, date(2026, 12, 20))

    def test_invalid_title_priority_and_date_are_rejected(self):
        self.client.force_login(self.user)
        for payload in (
            {"title": "", "priority": "medium", "due_date": ""},
            {"title": "Bad priority", "priority": "urgent", "due_date": ""},
            {"title": "Bad date", "priority": "low", "due_date": "not-a-date"},
        ):
            response = self.client.post(reverse("task_list"), payload)
            self.assertEqual(response.status_code, 200)
        self.assertEqual(Task.objects.count(), 0)

    def test_mutations_are_post_only(self):
        task = Task.objects.create(owner=self.user, title="Mine")
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("toggle_task", args=[task.id])).status_code, 405)
        self.assertEqual(self.client.get(reverse("delete_task", args=[task.id])).status_code, 405)

    def test_user_cannot_mutate_another_users_task(self):
        task = Task.objects.create(owner=self.other, title="Private")
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(reverse("toggle_task", args=[task.id])).status_code, 404)
        self.assertEqual(self.client.post(reverse("delete_task", args=[task.id])).status_code, 404)
        task.refresh_from_db()
        self.assertFalse(task.done)

    def test_csrf_is_enabled_for_real_clients(self):
        task = Task.objects.create(owner=self.user, title="Mine")
        client = self.client_class(enforce_csrf_checks=True)
        client.force_login(self.user)
        response = client.post(reverse("delete_task", args=[task.id]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Task.objects.filter(pk=task.pk).exists())
