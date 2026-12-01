import secrets

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.urls import reverse

from navbat.models import Employee, Organization, Queue, Service


class Command(BaseCommand):
    help = "Create the Ideathon organization and two sample queues without inserting visitor tickets."

    @transaction.atomic
    def handle(self, *args, **options):
        username = "navbat-demo"
        user_model = get_user_model()
        user = user_model.objects.filter(username=username).first()
        if user:
            member = Employee.objects.filter(user=user, owner=True, organization__name="Campus Service Centre").first()
            if not member:
                raise CommandError("The demo username is already assigned. Use a fresh demo database.")
            organization = member.organization
        else:
            password = secrets.token_urlsafe(18)
            user = user_model.objects.create_user(username=username, password=password)
            organization = Organization.objects.create(name="Campus Service Centre")
            Employee.objects.create(user=user, organization=organization, owner=True)
            self.stdout.write(f"Demo username: {username}\nDemo password: {password}")

        service, _ = Service.objects.get_or_create(organization=organization, name="Student Services")
        for name, details, minutes in [
            ("Student Help Desk", "When called, go to the Student Services desk by the entrance.", 4),
            ("Document Collection", "Bring your student ID and go to the collection counter when called.", 3),
        ]:
            queue = service.queues.filter(name=name).order_by("pk").first()
            if not queue:
                queue = service.queues.create(name=name, details=details, minutes=minutes)
            self.stdout.write(f"{queue.name}: {reverse('manage', args=[queue.public_id])}")
