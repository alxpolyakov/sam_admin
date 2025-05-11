from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.core.management.base import BaseCommand
import random
import string
from app.models import ShopPassword
from django.utils.timezone import now

User = get_user_model()
N = 6


class Command(BaseCommand):
    def handle(self, *args, **options):
        Session.objects.filter(expire_date__gt=now()).delete()
        for s in Session.objects.all():
            try:
                user = User.objects.get(id=s.get_decoded().get('_auth_user_id'), clear_sessions=True)
                user.set_unusable_password()
                s.delete()
            except User.DoesNotExist:
                continue


