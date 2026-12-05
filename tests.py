import csv
from datetime import timedelta
from io import BytesIO
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from .models import Employee, Organization, Queue, Service, Ticket

PASSWORD = "a-strong-test-password-75"


class QueueFlowTests(TestCase):
    def setUp(self):
        self.staff = Client()
        response = self.staff.post(reverse("register"), {
            "organization": "Campus Centre", "username": "campus", "password1": PASSWORD, "password2": PASSWORD,
        })
        self.assertRedirects(response, reverse("dashboard"))
        response = self.staff.post(reverse("new_queue"), {
            "name": "Student desk", "category": "Student services", "details": "Go to desk 2.", "minutes": 4,
        })
        self.queue = Queue.objects.get(name="Student desk")
        self.desk_url = reverse("manage", args=[self.queue.public_id])
        self.assertRedirects(response, self.desk_url)
        self.join_url = reverse("join", args=[self.queue.public_id])
        self.queue_api = reverse("queue_api", args=[self.queue.public_id])

    def guest(self, language="en"):
        client = Client()
        self.assertEqual(client.get(self.join_url + "?lang=" + language).status_code, 200)
        response = client.post(self.join_url)
        self.assertEqual(response.status_code, 302)
        return client, response.url

    def action(self, action, number=None):
        data = {"action": action}
        if number is not None:
            data["number"] = number
        return self.staff.post(reverse("queue_action", args=[self.queue.public_id]), data)

    def state(self, client, url):
        ticket_id = url.split("/")[2]
        return client.get(reverse("ticket_api", args=[ticket_id])).json()

    def test_two_visitors_and_public_display_follow_the_same_queue(self):
        one, url_one = self.guest()
        two, url_two = self.guest("uz")
        self.assertContains(two.get(url_two), "Chiptangiz")
        self.assertEqual(self.state(one, url_one)["position"], 1)
        self.assertEqual(self.state(two, url_two)["ahead"], 1)
        self.assertEqual(self.state(two, url_two)["eta"], 4)
        self.assertEqual(two.get(url_one).status_code, 404)
        self.assertEqual(one.get(self.queue_api).json(), {"waiting": 2, "serving": None, "paused": False})
        self.assertRedirects(self.action("next"), self.desk_url)
        self.assertEqual(self.state(one, url_one)["status"], "called")
        self.assertEqual(one.get(self.queue_api).json()["serving"], 1)
        self.assertEqual(self.state(two, url_two)["ahead"], 1)
        self.action("next", 2)
        self.assertContains(self.staff.get(self.desk_url), "Finish the current ticket")
        self.action("skip", 1)
        self.assertEqual(self.state(one, url_one)["status"], "skipped")
        self.action("recall", 1)
        self.assertEqual(self.state(one, url_one)["status"], "called")
        self.action("complete", 1)
        self.assertEqual(self.state(one, url_one)["status"], "completed")
        self.assertEqual(self.state(two, url_two)["ahead"], 0)
        self.action("next")
        self.assertEqual(self.state(two, url_two)["status"], "called")
        self.assertContains(self.staff.get(reverse("analytics")), "Completed tickets")
        self.assertContains(two.get(reverse("display", args=[self.queue.public_id])), "#002")

    def test_duplicate_join_pause_cancel_and_resume(self):
        client, url = self.guest()
        self.assertEqual(client.post(self.join_url).url, url)
        self.assertEqual(self.queue.tickets.count(), 1)
        self.action("pause")
        other = Client()
        other.get(self.join_url)
        self.assertEqual(other.post(self.join_url).status_code, 409)
        ticket_id = url.split("/")[2]
        target = reverse("cancel_ticket", args=[ticket_id])
        self.assertEqual(other.post(target).status_code, 404)
        self.assertEqual(client.post(target).status_code, 302)
        self.assertEqual(self.state(client, url)["status"], "cancelled")
        self.action("resume")
        second = client.post(self.join_url)
        self.assertEqual(self.state(client, second.url)["number"], 2)

    def test_staff_auth_scope_and_deactivation(self):
        user = get_user_model().objects.get(username="campus")
        intruder = get_user_model().objects.create_user(username="another", password=PASSWORD)
        Employee.objects.create(user=intruder, organization=Organization.objects.create(name="Other Centre"))
        client = Client()
        self.assertEqual(client.get(self.desk_url).status_code, 302)
        self.assertEqual(client.post(reverse("login"), {"username": "another", "password": PASSWORD}).status_code, 302)
        for route in ["manage", "edit_queue", "desk_live", "qr", "qr_png"]:
            self.assertEqual(client.get(reverse(route, args=[self.queue.public_id])).status_code, 404)
        self.assertEqual(client.post(reverse("queue_action", args=[self.queue.public_id]), {"action": "pause"}).status_code, 404)
        self.assertNotContains(client.get(reverse("dashboard")), "Student desk")
        self.assertFalse(user.check_password("wrong"))
        self.assertTrue(user.check_password(PASSWORD))
        self.assertNotEqual(user.password, PASSWORD)
        Organization.objects.filter(name="Campus Centre").update(active=False)
        self.assertEqual(self.staff.get(self.desk_url).status_code, 404)
        self.assertEqual(client.get(self.join_url).status_code, 404)
        self.assertEqual(client.get(self.queue_api).status_code, 404)

    @override_settings(PUBLIC_ORIGIN="https://navbat.example")
    def test_qr_creation_csrf_and_identity(self):
        qr = reverse("qr_png", args=[self.queue.public_id])
        self.assertContains(self.staff.get(reverse("qr", args=[self.queue.public_id])), "https://navbat.example" + self.join_url)
        response = self.staff.get(qr + "?download")
        self.assertEqual(response["Content-Type"], "image/png")
        self.assertIn("attachment", response["Content-Disposition"])
        image = Image.open(BytesIO(response.content))
        self.assertEqual(image.width, image.height)
        image.verify()
        guest = Client(enforce_csrf_checks=True)
        guest.get(self.join_url)
        self.assertEqual(guest.post(self.join_url).status_code, 403)
        self.assertEqual(guest.post(self.join_url, {"csrfmiddlewaretoken": guest.cookies["csrftoken"].value}).status_code, 302)
        self.assertEqual(Client().post(self.join_url).status_code, 400)
        self.assertEqual(Ticket.objects.count(), 1)
        self.assertEqual(self.staff.get(reverse("logout")).status_code, 405)

    def test_login_rate_limit(self):
        client = Client()
        for _ in range(8):
            self.assertEqual(client.post(reverse("login"), {"username": "campus", "password": "wrong"}).status_code, 200)
        self.assertEqual(client.post(reverse("login"), {"username": "campus", "password": PASSWORD}).status_code, 429)

    def test_edit_preserves_counter_and_service_relations(self):
        self.guest()
        self.assertEqual(self.staff.post(reverse("edit_queue", args=[self.queue.public_id]), {
            "name": "Advising", "category": "Advising services", "minutes": 8,
        }).status_code, 302)
        self.queue.refresh_from_db()
        self.assertEqual(self.queue.name, "Advising")
        self.assertEqual(self.queue.last_number, 1)
        self.assertEqual(Service.objects.get(name="Advising services").pk, self.queue.service_id)
        visitor, url = self.guest()
        self.assertEqual(self.state(visitor, url)["number"], 2)
        self.assertEqual(self.state(visitor, url)["eta"], 8)


    def test_analytics_csv_exports_only_the_staff_organizations_totals(self):
        now = timezone.now()
        service = Service.objects.create(
            organization=Organization.objects.create(name="Other Centre"), name="Admissions"
        )
        other_queue = Queue.objects.create(service=service, name="Admissions desk")
        for queue in (self.queue, other_queue):
            ticket = Ticket.objects.create(
                queue=queue,
                visitor=uuid4(),
                number=1,
                status=Ticket.Status.COMPLETED,
                first_called_at=now - timedelta(minutes=4),
                called_at=now - timedelta(minutes=4),
                closed_at=now,
            )
            Ticket.objects.filter(pk=ticket.pk).update(joined_at=now - timedelta(minutes=10))

        url = reverse("analytics")
        self.assertContains(self.staff.get(url), "Download CSV")
        self.assertEqual(Client().get(f"{url}?format=csv").status_code, 302)
        response = self.staff.get(url, {"format": "csv"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/csv; charset=utf-8")
        self.assertEqual(response["Content-Disposition"], 'attachment; filename="navbat-analytics.csv"')
        rows = list(csv.reader(response.content.decode("utf-8").splitlines()))
        self.assertEqual(rows, [
            ["Period", "Completed tickets", "Average wait (min)", "Average service (min)"],
            ["Today", "1", "6.0", "4.0"],
            ["This week", "1", "6.0", "4.0"],
            ["This month", "1", "6.0", "4.0"],
        ])

    def test_platform_operations_are_staff_only(self):
        url = reverse("admin:index")
        self.assertEqual(self.staff.get(url).status_code, 302)
        admin = Client()
        account = get_user_model().objects.create_superuser(username="platform-admin", password=PASSWORD)
        admin.force_login(account)
        self.assertContains(admin.get(url), "Platform overview")
        self.assertContains(admin.get(url), "Active organizations")
