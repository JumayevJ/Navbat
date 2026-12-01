from django.contrib import admin

from .models import Activity, Employee, Organization, Queue, Ticket


class PlatformAdminSite(admin.AdminSite):
    site_header = "NAVBAT platform administration"
    index_title = "Platform operations"
    index_template = "navbat/platform.html"

    def index(self, request, extra_context=None):
        data = dict(extra_context or {})
        if request.user.is_superuser:
            data["overview"] = {
                "Active organizations": Organization.objects.filter(active=True).count(),
                "Queues at active organizations": Queue.objects.filter(service__organization__active=True).count(),
                "Waiting visitors": Ticket.objects.filter(
                    queue__service__organization__active=True, status=Ticket.Status.WAITING,
                ).count(),
                "Completed tickets": Ticket.objects.filter(status=Ticket.Status.COMPLETED).count(),
            }
        return super().index(request, extra_context=data)



@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ["name", "active", "created_at"]
    list_filter = ["active"]
    search_fields = ["name"]
    actions = ["activate", "deactivate"]

    @admin.action(description="Activate selected organizations")
    def activate(self, request, queryset):
        self.set_activity(request, queryset, True)

    @admin.action(description="Deactivate selected organizations")
    def deactivate(self, request, queryset):
        self.set_activity(request, queryset, False)

    def set_activity(self, request, queryset, active):
        from django.db import transaction
        with transaction.atomic():
            for organization in queryset.exclude(active=active):
                organization.active = active
                organization.save(update_fields=["active"])
                Activity.objects.create(organization=organization, actor=request.user,
                                        action="activate_org" if active else "deactivate_org")

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if change and "active" in form.changed_data:
            Activity.objects.create(organization=obj, actor=request.user,
                                    action="activate_org" if obj.active else "deactivate_org")


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ["user", "organization", "owner"]
    search_fields = ["user__username", "organization__name"]


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ["created_at", "organization", "queue", "action", "ticket_number", "actor"]
    list_filter = ["action", "organization"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
