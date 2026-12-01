import uuid

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q


class Organization(models.Model):
    name = models.CharField(max_length=100)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Employee(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="employees")
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    owner = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user} · {self.organization}"


class Service(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    name = models.CharField(max_length=80)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["organization", "name"], name="unique_service")]

    def __str__(self):
        return self.name


class Queue(models.Model):
    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name="queues")
    name = models.CharField(max_length=80)
    details = models.CharField(max_length=240, blank=True)
    minutes = models.PositiveSmallIntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(120)])
    paused = models.BooleanField(default=False)
    last_number = models.PositiveIntegerField(default=0, editable=False)

    def __str__(self):
        return self.name


class Ticket(models.Model):
    class Status(models.TextChoices):
        WAITING = "waiting", "Waiting"
        CALLED = "called", "Called"
        SKIPPED = "skipped", "Skipped"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    queue = models.ForeignKey(Queue, on_delete=models.CASCADE, related_name="tickets")
    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    visitor = models.UUIDField(editable=False)
    number = models.PositiveIntegerField()
    status = models.CharField(max_length=10, choices=Status, default=Status.WAITING)
    joined_at = models.DateTimeField(auto_now_add=True)
    first_called_at = models.DateTimeField(null=True)
    called_at = models.DateTimeField(null=True)
    closed_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["queue", "number"], name="unique_queue_number"),
            models.UniqueConstraint(
                fields=["queue", "visitor"], condition=Q(status__in=["waiting", "called", "skipped"]),
                name="one_live_ticket_per_browser",
            ),
            models.UniqueConstraint(fields=["queue"], condition=Q(status="called"), name="one_called_per_queue"),
        ]
        indexes = [models.Index(fields=["queue", "status", "number"])]


class Activity(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    queue = models.ForeignKey(Queue, on_delete=models.SET_NULL, null=True, blank=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=32)
    ticket_number = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class RateBucket(models.Model):
    key = models.CharField(max_length=64, primary_key=True)
    expires_at = models.DateTimeField(db_index=True)
    count = models.PositiveIntegerField(default=0)
