from django.core.exceptions import PermissionDenied
from .constants import Group


def check_user_permission(*groups: Group):
    def decorator(function):
        def wrapper(request, *args, **kwargs):
            if request.user.groups.filter(
                name__in=[group.value for group in groups]
            ).exists():
                return function(request, *args, **kwargs)
            # raise PermissionDenied()
        return wrapper
    return decorator
