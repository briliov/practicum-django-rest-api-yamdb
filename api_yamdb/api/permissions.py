"""
Permission classes for the API views, defining access control based on user
roles and object ownership.
"""

from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """Access is granted only to admin users."""
    def has_permission(self, request, view):
        """Check if the user is an admin."""
        return request.user.is_authenticated and (
            request.user.is_admin or request.user.is_superuser
        )


class IsModeratorOrAuthor(permissions.BasePermission):
    """Access is granted to moderators and object authors."""
    def has_object_permission(self, request, view, obj):
        """Check permissions for the object."""
        return (
            request.method in permissions.SAFE_METHODS
            or request.user.is_moderator
            or request.user.is_admin
            or obj.author == request.user
        )


class IsAdminOrReadOnly(permissions.BasePermission):
    """Access is granted for reading only to admin users."""
    def has_permission(self, request, view):
        """Check permissions for the request."""
        return (
            request.method in permissions.SAFE_METHODS
            or (request.user.is_authenticated
                and request.user.is_admin)
        )


class IsAuthorOrModeratorOrAdmin(permissions.BasePermission):
    """Permission: author, moderator or admin can edit/delete."""
    def has_permission(self, request, view):
        return (
            request.method in permissions.SAFE_METHODS
            or request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return (obj.author == request.user
                or request.user.is_moderator
                or request.user.is_admin)
