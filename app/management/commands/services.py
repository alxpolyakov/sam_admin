from django.core.management.base import BaseCommand
from ...models import KeyType
from django.db import connections


class Command(BaseCommand):
    def handle(self, *args, **options):
        mysql_conn = connections['old']
        cur = mysql_conn.cursor()
        st = KeyType.objects.update_or_create(name='Услуги',
                                              defaults={'is_active': True, 'percent': 50}
                                              )[0]
        services_id = st.id
        cur.execute('SELECT * FROM `companies`')
        pg_cursor = connections['default'].cursor()
        cur.execute('SELECT * FROM uslugi')
        values = []
        n = 0

        for x in cur.fetchall():
            r = [
                services_id,  # group_id
                x[0],  # service_id
                x[1],  # sku
                x[2],  # price2
                x[3],  # price2_d
                x[4],  # price2_d2
                True,  # is_active
                x[6],  # worker_percent
                'S',
                False  # stock_only
            ]
            values += r
            n += 1
        sql = 'INSERT INTO app_product (group_id, service_id, sku, price2, price2_d, ' \
              'price2_d2, is_active, worker_percent, "type", stock_only) ' \
              'VALUES {} ON CONFLICT DO NOTHING'
        fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)'] * n)
        sql = sql.format(fmt)
        pg_cursor.execute(sql, values)
        print('Services ready')

