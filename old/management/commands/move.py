from django.core.management.base import BaseCommand
from ...models import KeysGroups, KeysSklad
import os
from django.conf import settings

class Command(BaseCommand):
    def handle(self, *args, **options):
        for _f in os.listdir(settings.BASE_DIR):
            if _f == 'requierements.txt':
                continue
            fn = os.path.join(settings.BASE_DIR, _f)
            if not fn.endswith('.txt'):
                continue
            print(fn)
            grp = []

            for l in open(fn).readlines():
                if l.lower().startswith('из группы '):
                    grp = []
                elif l.startswith('в группу '):
                    group_name = l.replace('в группу', '').strip()
                    dst = KeysGroups.objects.using('old').filter(name_group=group_name).first()
                    if dst is None:
                        raise Exception(l.replace('в группу ', ''))
                    KeysSklad.objects.filter(id__in=grp).using('old').update(group_id=dst.id)
                    grp = []
                    if dst is None:
                        raise Exception(l.replace('в группу ', ''))
                else:
                    g = KeysSklad.objects.filter(artikul__icontains=l.strip()).using('old').first()
                    if g is None:
                        print(l, 'not found', l.strip())
                        continue
                    grp.append(g.id)






