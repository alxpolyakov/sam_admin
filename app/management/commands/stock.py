from django.core.management.base import BaseCommand
from ...models import Product, Shop
from django.db import connections


class Command(BaseCommand):
    def handle(self, *args, **options):
        mysql_conn = connections['old']
        cur = mysql_conn.cursor()
        cur.execute('SELECT * FROM `companies`')
        pg_cursor = connections['default'].cursor()

        cur.execute('SELECT ID, ID_SHOP, KOL FROM `keys_in_shops`')
        values = []
        n = 0
        product_ids = list(Product.objects.values_list('id', flat=True))
        shop_ids = list(Shop.objects.values_list('id', flat=True))

        for x in cur.fetchall():
            if x[0] not in product_ids:
                continue
            if x[1] not in shop_ids:
                continue
            values += [
                x[0],  # product_id
                x[1],  # shop_id,
                x[2],  # in_stock
            ]
            n += 1
        fmt = ', '.join(['(%s, %s, %s)'] * n)
        sql = 'INSERT INTO app_shopstock (product_id, shop_id, in_stock) VALUES {} ' \
              ' ON CONFLICT DO NOTHING'
        sql = sql.format(fmt)
        if n > 0:
            pg_cursor.execute(sql, values)
        pg_cursor.close()
        print('stock ready')
