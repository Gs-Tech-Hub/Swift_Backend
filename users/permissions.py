from rest_framework.permissions import IsAdminUser, IsAuthenticated
from django.template.context_processors import request
from rest_framework import permissions

class IsAdminOrDisputeManager(permissions.BasePermission):
    """ Custom permission to allow only ADMIN OR DISPUTE MANAGER ROLES"""
    def has_permission(self, request, view):
        return(
            request.user.is_authenticated and request.user.role in ["ADMIN", "DISPUTE_MANAGER"]
        )