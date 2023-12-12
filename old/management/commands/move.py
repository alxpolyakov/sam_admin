from django.core.management.base import BaseCommand
from ...models import KeysGroups, KeysSklad
import os
from django.conf import settings


class Command(BaseCommand):
    def handle(self, *args, **options):
        dl = os.listdir(settings.BASE_DIR)
        dl.sort()
        for _f in dl:
            if _f == 'requierements.txt':
                continue
            fn = os.path.join(settings.BASE_DIR, _f)
            if not fn.endswith('.txt'):
                continue
            print(_f)
            grp = []

            for l in open(fn, mode='r', encoding='utf-8-sig').readlines():
                if l.strip() == '':
                    continue
                if l.startswith('в группу '):
                    group_name = l.replace('в группу', '').strip()
                    dst = KeysGroups.objects.using('old').filter(name_group=group_name).first()
                    if dst is None:
                        print('No group ' + l.replace('в группу ', ''))
                        continue
                    KeysSklad.objects.filter(id__in=grp).using('old').update(group_id=dst.id)
                    grp = []
                else:
                    g = KeysSklad.objects.filter(artikul__icontains=l.strip()).using('old').first()
                    if g is None:
                        print(l, 'not found', l.strip())
                    else:
                        grp.append(g.id)






