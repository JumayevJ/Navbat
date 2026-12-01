from django.db import transaction
from django.utils import timezone

from .models import Activity, Queue, Ticket

Status = Ticket.Status
ACTIVE = [Status.WAITING, Status.CALLED, Status.SKIPPED]


class QueueConflict(Exception):
    pass


@transaction.atomic
def join(queue_id, visitor):
    queue = Queue.objects.get(pk=queue_id, service__organization__active=True)
    existing = queue.tickets.filter(visitor=visitor, status__in=ACTIVE).first()
    if existing:
        return existing
    if queue.paused:
        raise QueueConflict("paused")
    queue.last_number += 1
    queue.save(update_fields=["last_number"])
    return queue.tickets.create(visitor=visitor, number=queue.last_number)


@transaction.atomic
def cancel(ticket_id, visitor):
    return Ticket.objects.filter(
        pk=ticket_id, visitor=visitor, status__in=ACTIVE,
    ).update(status=Status.CANCELLED, closed_at=timezone.now())


@transaction.atomic
def manage(queue_id, organization_id, actor, action, number):
    queue = Queue.objects.get(pk=queue_id, service__organization_id=organization_id,
                              service__organization__active=True)
    tickets = queue.tickets
    ticket = None
    now = timezone.now()

    if action in {"pause", "resume"}:
        queue.paused = action == "pause"
        queue.save(update_fields=["paused"])
    elif action in {"next", "recall"}:
        current = tickets.filter(status=Status.CALLED).first()
        if action == "next":
            if queue.paused or current:
                raise QueueConflict("Finish the current ticket and resume the queue before calling next.")
            ticket = tickets.filter(status=Status.WAITING).order_by("number").first()
        else:
            ticket = tickets.filter(number=number, status__in=[Status.CALLED, Status.SKIPPED]).first()
            if ticket and current and ticket.pk != current.pk:
                raise QueueConflict("Finish the current ticket before recalling a skipped ticket.")
        if not ticket:
            raise QueueConflict("There is no eligible ticket to call.")
        ticket.status = Status.CALLED
        ticket.first_called_at = ticket.first_called_at or now
        ticket.called_at = now
        ticket.save(update_fields=["status", "first_called_at", "called_at"])
    elif action in {"skip", "complete"}:
        ticket = tickets.filter(number=number, status=Status.CALLED).first()
        if not ticket:
            raise QueueConflict("This ticket is no longer being served.")
        ticket.status = Status.SKIPPED if action == "skip" else Status.COMPLETED
        ticket.closed_at = now if action == "complete" else None
        ticket.save(update_fields=["status", "closed_at"])
    else:
        raise QueueConflict("Unknown queue action.")

    Activity.objects.create(organization_id=organization_id, queue=queue, actor=actor,
                            action=action, ticket_number=ticket.number if ticket else None)
