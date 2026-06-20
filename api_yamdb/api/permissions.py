from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """Доступ только для администраторов."""

    def has_permission(self, request, view):
        """Проверяет, что пользователь админ."""
        return request.user.is_authenticated and (
            request.user.is_admin or request.user.is_superuser
        )


class IsModeratorOrAuthor(permissions.BasePermission):
    """Доступ для модераторов и авторов объекта."""

    def has_object_permission(self, request, view, obj):
        """Проверяет права на объект."""
        return (
            request.method in permissions.SAFE_METHODS
            or request.user.is_moderator
            or request.user.is_admin
            or obj.author == request.user
        )


class IsAdminOrReadOnly(permissions.BasePermission):
    """Доступ на запись только для администраторов."""

    def has_permission(self, request, view):
        """Проверяет права на запрос."""
        return (
            request.method in permissions.SAFE_METHODS
            or (request.user.is_authenticated
                and request.user.is_admin)
        )


class IsAuthorOrModeratorOrAdmin(permissions.BasePermission):
    """
    Разрешение: автор, модератор или администратор могут редактировать/удалять.
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return (obj.author == request.user
                or request.user.is_moderator
                or request.user.is_admin)
