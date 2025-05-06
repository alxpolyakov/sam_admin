from rest_framework import permissions


class IsAdminGroup(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.groups.filter(name='Администраторы').exists()


class IsMasterGroup(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.groups.filter(name='Мастера').exists()


class IsFinancialGroup(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.groups.filter(name='Бухгалтера').exists()


class IsSuAdminGroup(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.groups.filter(name='Суперадминистраторы').exists()
