from django.contrib import admin
from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("notifications-worker.js", views.notifications_worker),
    path("register/", views.register, name="register"),
    path("login/", views.sign_in, name="login"),
    path("logout/", LogoutView.as_view(next_page="home"), name="logout"),
    path("info/<str:page>/", views.info, name="info"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/new/", views.edit_queue, name="new_queue"),
    path("dashboard/analytics/", views.analytics, name="analytics"),
    path("dashboard/<uuid:queue_id>/", views.desk, name="manage"),
    path("dashboard/<uuid:queue_id>/edit/", views.edit_queue, name="edit_queue"),
    path("dashboard/<uuid:queue_id>/live/", views.desk_live, name="desk_live"),
    path("dashboard/<uuid:queue_id>/action/", views.queue_action, name="queue_action"),
    path("dashboard/<uuid:queue_id>/qr/", views.qr_page, name="qr"),
    path("dashboard/<uuid:queue_id>/qr.png", views.qr_png, name="qr_png"),
    path("q/<uuid:queue_id>/", views.public_queue, name="join"),
    path("display/<uuid:queue_id>/", views.display, name="display"),
    path("ticket/<uuid:ticket_id>/", views.ticket_page, name="ticket"),
    path("ticket/<uuid:ticket_id>/cancel/", views.cancel_ticket, name="cancel_ticket"),
    path("api/queues/<uuid:queue_id>/", views.queue_api, name="queue_api"),
    path("api/tickets/<uuid:ticket_id>/", views.ticket_api, name="ticket_api"),
    path("platform/", admin.site.urls),
]
