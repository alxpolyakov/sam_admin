from django.core.management.base import BaseCommand
from django.db import connections
from ...models import User, Shop


class Command(BaseCommand):
    def handle(self, *args, **options):
        mysql_conn = connections['old']
        cur = mysql_conn.cursor()
        cur.execute('SELECT * FROM sheet_masters')
        pg_cursor = connections['default'].cursor()
        n = 0
        values = []
        sid = list(Shop.objects.values_list('id', flat=True))
        uid = list(User.objects.values_list('id', flat=True))
        for x in cur.fetchall():
            if x[0] not in uid:
                continue
            if x[1] not in sid:
                continue
            values += x
            n += 1
        sql = 'INSERT INTO app_shopuserassign (user_id, shop_id, date) VALUES {} ON CONFLICT DO NOTHING'
        fmt = ', '.join(['(%s, %s, %s)'] * n)
        sql = sql.format(fmt)
        pg_cursor.execute(sql, values)



