from rest_framework import permissions

from .models import User


class IsAdminUser(permissions.BasePermission):
    """
    Permission check for Bank Admin users
    """

    message = "Only Bank Admin can perform this action."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == User.UserRole.BANK_ADMIN
        )


class IsCustomer(permissions.BasePermission):
    """
    Permission check for Customer users
    """

    message = "Only Customers can perform this action."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == User.UserRole.CUSTOMER
        )


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Permission check for object owner or admin
    """

    message = "You must be the owner or admin to perform this action."

    def has_object_permission(self, request, view, obj):
        if request.user.role == User.UserRole.BANK_ADMIN:
            return True

        if hasattr(obj, "owner"):
            return obj.owner == request.user

        if isinstance(obj, User):
            return obj == request.user

        return False

