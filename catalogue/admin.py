from django.contrib import admin

from .models import Approval, Work


class ApprovalInline(admin.StackedInline):
    model = Approval
    extra = 0


@admin.register(Work)
class WorkAdmin(admin.ModelAdmin):
    list_display = (
        "name", "date", "status", "owner", "duration", "is_approved",
    )
    list_filter = ("status", "date", "approval__approved")
    search_fields = ("name", "approval__comment", "owner__username")
    ordering = ("-date", "pk")
    list_select_related = ("approval", "owner")
    inlines = [ApprovalInline]

    @admin.display(boolean=True, description="Согласовано")
    def is_approved(self, obj):
        return getattr(getattr(obj, "approval", None), "approved", False)


@admin.register(Approval)
class ApprovalAdmin(admin.ModelAdmin):
    list_display = ("work", "approved", "comment")
    list_filter = ("approved",)
    list_select_related = ("work",)
    search_fields = ("work__name", "comment")
    ordering = ("-work__date", "pk")
