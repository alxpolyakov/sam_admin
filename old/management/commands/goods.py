from django.core.management.base import BaseCommand
from old.models import KeysGroups, KeysSklad


class Command(BaseCommand):
    def handle(self, *args, **options):
        grp = KeysGroups.objects.filter(name_group__startswith='х (').using('old')

        for cat in grp:
            qs = KeysSklad.objects.filter(group_id=cat.id).using('old')
            for x in qs:
                try:
                    p = KeysSklad.objects.exclude(id=x.id).using('old').get(artikul=x.artikul)
                    # print(grp)
                    p.group_id = cat.id
                    p.save(using='old')
                    x.delete()
                except KeysSklad.DoesNotExist:
                    print('%s\t%s\t%s\t%s\t%s' % (cat.id, cat.name_group, x.id, x.artikul, 'not exists',))
                except KeysSklad.MultipleObjectsReturned:
                    for p in KeysSklad.objects.exclude(id=x.id).using('old').filter(artikul=x.artikul):
                        print('%s\t%s\t%s\t%s\t%s' % (cat.id, cat.name_group, p.id, p.artikul, 'multiple'))
                        p.group_id = cat.id
                        p.save(using='old')
                        print(x.id, x.artikul)
                        if x.id is not None:
                            x.delete()


'''
SELECT m.name, COUNT(p.id) AS n, b.name AS bn 
FROM app_model AS m 
LEFT OUTER JOIN app_paint AS p ON (m.id = p.model_id) 
INNER JOIN app_brand AS b ON (m.brand_id = b.id) 
GROUP BY m.id, b.name ORDER BY n DESC
'''
