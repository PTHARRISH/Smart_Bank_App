from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Account, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):

    list_display = [
        "username",
        "email",
        "first_name",
        "last_name",
        "role",
        "mobile_number",
        "kyc_verified",
        "is_verified",
        "is_active",
        "date_joined",
    ]
    list_filter = ["role", "kyc_verified", "is_verified", "is_active", "date_joined"]
    search_fields = ["username", "email", "first_name", "last_name", "mobile_number"]
    ordering = ["-date_joined"]

    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "Additional Info",
            {
                "fields": (
                    "role",
                    "mobile_number",
                    "date_of_birth",
                    "address",
                )
            },
        ),
        (
            "KYC Information",
            {
                "fields": (
                    "kyc_document_type",
                    "kyc_document_number",
                    "kyc_document_file",
                    "kyc_verified",
                    "kyc_verified_at",
                    "kyc_verified_by",
                )
            },
        ),
        (
            "Verification",
            {"fields": ("is_verified",)},
        ),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (
            "Additional Info",
            {
                "fields": (
                    "email",
                    "first_name",
                    "last_name",
                    "role",
                    "mobile_number",
                )
            },
        ),
    )


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = [
        "account_number",
        "account_type",
        "owner",
        "balance",
        "status",
        "approved_by",
        "created_at",
    ]
    list_filter = ["account_type", "status", "created_at"]
    search_fields = ["account_number", "owner__username", "owner__email"]
    ordering = ["-created_at"]
    readonly_fields = ["account_number", "created_at", "updated_at", "created_by", "updated_by"]

    fieldsets = (
        (
            "Account Details",
            {
                "fields": (
                    "account_number",
                    "account_type",
                    "owner",
                )
            },
        ),
        (
            "Financial Details",
            {"fields": ("balance", "initial_deposit")},
        ),
        (
            "Status & Approval",
            {
                "fields": (
                    "status",
                    "approved_by",
                    "approved_at",
                    "rejection_reason",
                )
            },
        ),
        (
            "FD Details (if applicable)",
            {
                "fields": (
                    "fd_tenure_months",
                    "fd_interest_rate",
                    "fd_maturity_date",
                ),
                "classes": ("collapse",),
            },
        ),
        (
            "Audit Fields",
            {
                "fields": (
                    "created_at",
                    "created_by",
                    "updated_at",
                    "updated_by",
                ),
                "classes": ("collapse",),
            },
        ),
    )

    def save_model(self, request, obj, form, change):
        if not change: 
            obj.created_by = request.user
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)
