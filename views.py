import csv
import hashlib
import io
import ipaddress
import json
import uuid
from datetime import timedelta
from functools import wraps

import qrcode
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db import transaction
from django.db.models import Avg, DurationField, ExpressionWrapper, F
from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .forms import QueueForm, RegistrationForm
from .locale import context as locale
from .models import Activity, Employee, Organization, Queue, RateBucket, Service, Ticket
from .queue_ops import ACTIVE, QueueConflict, Status, cancel, join, manage


def visitor_id(request):
    return request.session.get("visitor")


def client_address(request):
    source = request.META.get("REMOTE_ADDR", "")
    if settings.TRUST_PROXY:
        address = request.META.get("HTTP_X_REAL_IP", "")
        try:
            return str(ipaddress.ip_address(address))
        except ValueError:
            pass
    return source


def limited(action, allowance, minutes):
    def decorate(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if request.method == "POST":
                now = timezone.now()
                client = client_address(request)
                scopes = [(client, allowance)]
                if action == "login":
                    username = request.POST.get("username", "")[:150].casefold()
                    scopes = [(client, 35), (f"{client}|{username}", allowance)]
                with transaction.atomic():
                    for scope, limit in scopes:
                        key = salted_hmac("navbat.rates", f"{action}:{scope}", algorithm="sha256").hexdigest()
                        bucket, _ = RateBucket.objects.get_or_create(
                            key=key, defaults={"expires_at": now + timedelta(minutes=minutes)},
                        )
                        if bucket.expires_at <= now:
                            bucket.count = 0
                            bucket.expires_at = now + timedelta(minutes=minutes)
                        if bucket.count >= limit:
                            response = HttpResponse("Too many attempts. Please wait and try again.", status=429)
                            response["Retry-After"] = max(1, int((bucket.expires_at - now).total_seconds()))
                            return response
                        bucket.count += 1
                        bucket.save(update_fields=["count", "expires_at"])
            return view(request, *args, **kwargs)
        return wrapper
    return decorate


@require_GET
def notifications_worker(request):
    worker = settings.BASE_DIR / "navbat" / "static" / "navbat" / "notifications-worker.js"
    return FileResponse(worker.open("rb"), content_type="text/javascript")


@require_GET
def home(request):
    return render(request, "navbat/home.html")


@require_GET
def info(request, page):
    if page not in {"pricing", "about", "contact", "privacy"}:
        raise Http404
    return render(request, "navbat/info.html", {"page": page, "contact": settings.CONTACT_EMAIL})


@never_cache
@require_http_methods(["GET", "POST"])
@limited("register", 8, 15)
def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        with transaction.atomic():
            user = form.save()
            organization = Organization.objects.create(name=form.cleaned_data["organization"])
            Employee.objects.create(user=user, organization=organization, owner=True)
        login(request, user)
        return redirect("dashboard")
    return render(request, "navbat/auth.html", {"form": form, "registering": True})


@never_cache
@require_http_methods(["GET", "POST"])
@limited("login", 8, 10)
def sign_in(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = AuthenticationForm(request, data=request.POST if request.method == "POST" else None)
    if form.is_valid():
        login(request, form.get_user())
        if request.user.is_superuser and not Employee.objects.filter(user=request.user).exists():
            return redirect("admin:index")
        return redirect("dashboard")
    return render(request, "navbat/auth.html", {"form": form})


def organization_user(view):
    @login_required
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        request.employee = get_object_or_404(
            Employee.objects.select_related("organization"), user=request.user, organization__active=True,
        )
        return view(request, *args, **kwargs)
    return wrapper


def queue_for(public_id, organization=None):
    queues = Queue.objects.select_related("service__organization").filter(service__organization__active=True)
    if organization is not None:
        queues = queues.filter(service__organization_id=organization)
    return get_object_or_404(queues, public_id=public_id)


def guest_ticket(request, ticket_id):
    visitor = visitor_id(request)
    if not visitor:
        raise Http404
    return get_object_or_404(Ticket.objects.select_related("queue__service__organization"),
                             public_id=ticket_id, visitor=visitor, queue__service__organization__active=True)


def localized_render(request, template, data, status=200):
    response = render(request, template, data, status=status)
    if "lang" in request.GET:
        response.set_cookie("navbat_lang", locale(request)["lang"], max_age=31536000,
                            samesite="Lax", secure=settings.SESSION_COOKIE_SECURE)
    return response


def localized_redirect(request, route, **kwargs):
    return redirect(f"{reverse(route, kwargs=kwargs)}?lang={locale(request)['lang']}")


def queue_stats(queue):
    counts = queue.tickets.filter(status__in=[Status.WAITING, Status.CALLED]).order_by("number")
    active = list(counts.values_list("number", "status"))
    waiting = [number for number, status in active if status == Status.WAITING]
    serving = next((number for number, status in active if status == Status.CALLED), None)
    return {"waiting": waiting, "serving": serving, "paused": queue.paused}


@never_cache
@require_http_methods(["GET", "POST"])
@limited("join", 35, 5)
def public_queue(request, queue_id):
    queue = queue_for(queue_id)
    visitor = visitor_id(request)
    if request.method == "POST":
        if not visitor:
            return localized_render(request, "navbat/join.html", {"queue": queue, "cookies": True}, 400)
        try:
            ticket = join(queue.pk, visitor)
        except QueueConflict:
            queue.refresh_from_db()
            return localized_render(request, "navbat/join.html", {"queue": queue}, 409)
        except Queue.DoesNotExist as exc:
            raise Http404 from exc
        return localized_redirect(request, "ticket", ticket_id=ticket.public_id)

    if not visitor:
        request.session["visitor"] = str(uuid.uuid4())
    else:
        ticket = queue.tickets.filter(visitor=visitor, status__in=ACTIVE).first()
        if ticket:
            return localized_redirect(request, "ticket", ticket_id=ticket.public_id)
    return localized_render(request, "navbat/join.html", {"queue": queue, **queue_stats(queue)})


def ticket_state(ticket):
    queue = ticket.queue
    ahead = None
    if ticket.status == Status.WAITING:
        ahead = queue.tickets.filter(status=Status.WAITING, number__lt=ticket.number).count()
        ahead += queue.tickets.filter(status=Status.CALLED).count()
    return {
        "number": ticket.number, "status": ticket.status, "ahead": ahead,
        "eta": ahead * queue.minutes if ahead is not None else None,
        "position": ahead + 1 if ahead is not None else None,
        "paused": queue.paused,
        "called_at": ticket.called_at.isoformat() if ticket.called_at else None,
    }


@never_cache
@require_GET
def ticket_page(request, ticket_id):
    ticket = guest_ticket(request, ticket_id)
    return localized_render(request, "navbat/ticket.html", {"queue": ticket.queue, "state": ticket_state(ticket),
                                                           "ticket_id": ticket.public_id})


@never_cache
@require_POST
def cancel_ticket(request, ticket_id):
    ticket = guest_ticket(request, ticket_id)
    cancel(ticket.pk, visitor_id(request))
    return localized_redirect(request, "ticket", ticket_id=ticket.public_id)


@never_cache
@require_GET
def ticket_api(request, ticket_id):
    # A single read transaction gives the ticket and its position the same snapshot.
    with transaction.atomic():
        return JsonResponse(ticket_state(guest_ticket(request, ticket_id)))


@never_cache
@require_GET
def queue_api(request, queue_id):
    stats = queue_stats(queue_for(queue_id))
    return JsonResponse({"waiting": len(stats["waiting"]), "serving": stats["serving"], "paused": stats["paused"]})


@never_cache
@require_GET
def display(request, queue_id):
    queue = queue_for(queue_id)
    stats = queue_stats(queue)
    return localized_render(request, "navbat/display.html", {"queue": queue, "count": len(stats["waiting"]), **stats})


def public_url(request, route, queue):
    path = reverse(route, kwargs={"queue_id": queue.public_id})
    return settings.PUBLIC_ORIGIN + path if settings.PUBLIC_ORIGIN else request.build_absolute_uri(path)


def staff_queue(request, queue_id):
    return queue_for(queue_id, request.employee.organization_id)


@never_cache
@organization_user
@require_GET
def dashboard(request):
    organization = request.employee.organization
    queues = Queue.objects.filter(service__organization=organization).select_related("service").order_by("name", "id")
    return render(request, "navbat/dashboard.html", {"organization": organization, "queues": queues})


@never_cache
@organization_user
@require_http_methods(["GET", "POST"])
def edit_queue(request, queue_id=None):
    queue = staff_queue(request, queue_id) if queue_id else None
    form = QueueForm(request.POST if request.method == "POST" else None, instance=queue)
    if form.is_valid():
        with transaction.atomic():
            service, _ = Service.objects.get_or_create(
                organization=request.employee.organization, name=form.cleaned_data["category"],
            )
            updated = form.save(commit=False)
            if queue:
                Queue.objects.filter(pk=queue.pk).update(name=updated.name, details=updated.details,
                                                        minutes=updated.minutes, service=service)
            else:
                updated.service = service
                updated.save()
            Activity.objects.create(organization=request.employee.organization, queue=updated, actor=request.user,
                                    action="edit_queue" if queue else "create_queue")
        return redirect("manage", queue_id=updated.public_id)
    return render(request, "navbat/edit.html", {"form": form, "queue": queue})


def desk_context(queue):
    active = list(queue.tickets.filter(status__in=ACTIVE).order_by("number"))
    current = next((ticket for ticket in active if ticket.status == Status.CALLED), None)
    waiting = [ticket for ticket in active if ticket.status == Status.WAITING]
    skipped = [ticket for ticket in active if ticket.status == Status.SKIPPED]
    signature = [queue.paused, [(ticket.number, ticket.status, str(ticket.called_at)) for ticket in active]]
    version = hashlib.sha256(json.dumps(signature).encode()).hexdigest()[:20]
    return {"queue": queue, "current": current, "waiting": waiting, "skipped": skipped, "version": version}


@never_cache
@organization_user
@require_GET
def desk(request, queue_id):
    queue = staff_queue(request, queue_id)
    return render(request, "navbat/desk.html", desk_context(queue))


@never_cache
@organization_user
@require_GET
def desk_live(request, queue_id):
    return render(request, "navbat/desk_live.html", desk_context(staff_queue(request, queue_id)))


@never_cache
@organization_user
@require_POST
def queue_action(request, queue_id):
    queue = staff_queue(request, queue_id)
    raw_number = request.POST.get("number", "")
    number = int(raw_number) if raw_number.isascii() and raw_number.isdigit() and len(raw_number) <= 10 else None
    try:
        manage(queue.pk, request.employee.organization_id, request.user, request.POST.get("action", ""), number)
    except QueueConflict as exc:
        messages.error(request, str(exc))
    except Queue.DoesNotExist as exc:
        raise Http404 from exc
    return redirect("manage", queue_id=queue_id)


@never_cache
@organization_user
@require_GET
def qr_page(request, queue_id):
    queue = staff_queue(request, queue_id)
    return render(request, "navbat/qr.html", {
        "queue": queue, "join_url": public_url(request, "join", queue), "display_url": public_url(request, "display", queue),
    })


@never_cache
@organization_user
@require_GET
def qr_png(request, queue_id):
    queue = staff_queue(request, queue_id)
    buffer = io.BytesIO()
    qrcode.make(public_url(request, "join", queue)).save(buffer, format="PNG")
    response = HttpResponse(buffer.getvalue(), content_type="image/png")
    if "download" in request.GET:
        response["Content-Disposition"] = 'attachment; filename="navbat-queue.png"'
    return response


@never_cache
@organization_user
@require_GET
def analytics(request):
    organization = request.employee.organization
    periods = []
    now = timezone.localtime()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    completed = Ticket.objects.filter(queue__service__organization=organization, status=Status.COMPLETED)
    waiting = ExpressionWrapper(F("first_called_at") - F("joined_at"), output_field=DurationField())
    service = ExpressionWrapper(F("closed_at") - F("called_at"), output_field=DurationField())
    for label, start in [
        ("Today", today), ("This week", today - timedelta(days=today.weekday())), ("This month", today.replace(day=1)),
    ]:
        queryset = completed.filter(closed_at__gte=start)
        metrics = queryset.aggregate(wait=Avg(waiting), service=Avg(service))
        periods.append({"label": label, "count": queryset.count(), **{
            name: round(value.total_seconds() / 60, 1) if value is not None else None
            for name, value in metrics.items()
        }})
    if request.GET.get("format") == "csv":
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="navbat-analytics.csv"'
        writer = csv.writer(response)
        writer.writerow(["Period", "Completed tickets", "Average wait (min)", "Average service (min)"])
        writer.writerows(
            (period["label"], period["count"], period["wait"], period["service"])
            for period in periods
        )
        return response
    return render(request, "navbat/analytics.html", {"periods": periods})
