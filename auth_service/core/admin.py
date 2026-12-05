"""Django Admin configuration for FireWatch accounts and role history."""
from django import forms
from django.contrib import admin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm
from django.contrib.auth.admin import UserAdmin

from .models import RoleChangeLog, User


class FireWatchUserCreationForm(UserCreationForm):
    """Creation form that explicitly exposes FireWatch's custom account fields."""

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "role", "phone_number")


class FireWatchUserChangeForm(UserChangeForm):
    """Change form bound to the FireWatch custom user model."""

    class Meta(UserChangeForm.Meta):
        model = User
        fields = "__all__"


@admin.register(User)
class FireWatchUserAdmin(UserAdmin):
    form = FireWatchUserChangeForm
    add_form = FireWatchUserCreationForm

    list_display = (
        "username", "email", "role", "is_active", "is_staff", "date_joined",
    )
    list_filter = ("role", "is_active", "is_staff", "date_joined")
    search_fields = ("username", "email", "first_name", "last_name", "phone_number")
    ordering = ("-date_joined",)
    list_per_page = 30
    readonly_fields = ("last_login", "date_joined")

    fieldsets = UserAdmin.fieldsets + (
        ("FireWatch access", {"fields": ("role", "phone_number", "profile_photo_url")}),
        ("Alert preferences", {
            "fields": (
                "preferred_latitude", "preferred_longitude", "alert_radius_km",
                "alert_areas", "notify_nearby_fires", "notify_authority_updates",
                "notify_report_updates",
            ),
        }),
        ("Account moderation", {"fields": ("suspended_until", "suspension_reason")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("username", "email", "role", "phone_number", "password1", "password2"),
        }),
    )

    @admin.display(description="FireWatch role", ordering="role")
    def role_label(self, obj):
        return obj.get_role_display()

    def save_model(self, request, obj, form, change):
        old_role = None
        if change:
            old_role = User.objects.filter(pk=obj.pk).values_list("role", flat=True).first()

        # The administrator role is the only role allowed into Django Admin.
        # Keep staff access aligned when an account role is changed here.
        if obj.is_superuser:
            obj.role = "admin"
        if obj.role == "admin":
            obj.is_staff = True
            obj.is_superuser = True
        else:
            obj.is_staff = False
            obj.is_superuser = False
        super().save_model(request, obj, form, change)

        if old_role is not None and old_role != obj.role:
            RoleChangeLog.objects.create(
                target_user_id=obj.pk,
                changed_by_username=request.user.get_username(),
                old_role=old_role,
                new_role=obj.role,
                reason="Changed through Django Admin",
            )
        elif old_role is None and obj.role != "user":
            RoleChangeLog.objects.create(
                target_user_id=obj.pk,
                changed_by_username=request.user.get_username(),
                old_role="none",
                new_role=obj.role,
                reason="Account created through Django Admin",
            )


@admin.register(RoleChangeLog)
class RoleChangeLogAdmin(admin.ModelAdmin):
    list_display = ("target_user_id", "changed_by_username", "old_role", "new_role", "created_at")
    list_filter = ("old_role", "new_role", "created_at")
    search_fields = ("changed_by_username", "reason")
    ordering = ("-created_at",)
    readonly_fields = (
        "target_user_id", "changed_by_username", "old_role", "new_role", "reason", "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.site_header = "FireWatch Administration"
admin.site.site_title = "FireWatch Admin"
admin.site.index_title = "Accounts and operations"
