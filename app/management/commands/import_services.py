from django.core.management.base import BaseCommand
from django.db import connections
from ...models import User, Firm, Position, City, Shop, KeyType, Product
from django.db.models import Max


class Command(BaseCommand):
    def handle(self, *args, **options):
        mysql_conn = connections['old']
        cur = mysql_conn.cursor()
        cur.execute('SELECT * FROM `beznal_companies`')
        values = []
        n = 0
        for r in cur.fetchall():
            values += [
                r[0],  # id
                r[1],  # code_1c
                r[2],  # name
                r[3],  # unp
                r[4],  # address_legal
                r[5],  # address_postal
                r[6],  # phone
                r[7]   # email
            ]
            n += 1
        # app_orgclient

        pg_cursor = connections['default'].cursor()
        sql = 'INSERT INTO app_orgclient (id, code_1c, name, unp, address_legal, address_postal, phone, email) ' \
              'VALUES {} ON CONFLICT DO NOTHING'
        fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s, %s)'] * n)
        sql = sql.format(fmt)
        pg_cursor.execute(sql, values)
        print('clients')
        uids = list(User.objects.values_list('id', flat=True))
        cur.execute(
            'SELECT DISTINCT ID_MASTER, ID_SHOP FROM `sheet_masters` '
            'WHERE ID_SHOP !=0 AND ID_MASTER in %s', (uids,)
        )

        values = []
        n = 0
        for x in cur.fetchall():
            r = list(x)
            if r[1] == 2222:
                r[1] = -2
            if r[1] == 1111:
                r[1] = -1
            values += r
            n += 1
        sql = 'INSERT INTO app_user_shops (user_id, shop_id) VALUES {} ON CONFLICT DO NOTHING '
        fmt = ', '.join(['(%s, %s)'] * n)
        sql = sql.format(fmt)
        pg_cursor.execute(sql, values)
        cur.close()
        pg_cursor.close()







