from django.core.management.base import BaseCommand
from django.db import connections
from ...models import User, Firm, Position, City, Shop, KeyType, Product
from django.db.models import Max


class Command(BaseCommand):
    def handle(self, *args, **options):
        mysql_conn = connections['old']
        cur = mysql_conn.cursor()
        cur.execute('SELECT * FROM `companies`')
        for r in cur.fetchall():
            Firm.objects.update_or_create(id=r[0], defaults={'name': r[1]})

        cur.execute('SHOW COLUMNS FROM shops')
        shop_cols = []
        for r in cur.fetchall():
            shop_cols.append(r[0])
        print(shop_cols)
        cur.execute('SELECT * FROM `shops` ORDER BY `shops`.`ID` ASC')
        minsk = City.objects.get_or_create(id=1, defaults=dict(name='Минск', is_capital=True))[0]
        for r in cur.fetchall():
            r = dict(zip(shop_cols, r))
            if r['MINSK_OR_REGION'] == 1:
                city = minsk
            else:
                city = None
            Shop.objects.update_or_create(
                id=r['ID'],
                defaults={'city': city, 'name': r['NAME_SHOP'],
                          'phone': r['PHONE'], 'sort': r['SORT'],
                          'sort_orders': r['SORT_ZAYAVKI'],
                          'time_on': r['TIME_ON'], 'time_off': r['TIME_OFF']
                          }
                                          )
        cur.execute('SELECT * FROM `users` ORDER BY `users`.`ID` ASC')
        for r in cur.fetchall():
            pos_name = r[9]
            if pos_name:
                pos = Position.objects.get_or_create(name=pos_name)[0]
            else:
                pos = None

            User.objects.update_or_create(
                id=r[0],
                defaults={'firm_id': r[3], 'username': r[1],
                          'is_staff': r[5], 'edit_keys': r[6],
                          'sort': r[7], 'sort_sheet': r[8],
                          'can_work_minsk': bool(r[10]),
                          'can_work_region': bool(r[11]),
                          'phone': r[12], 'position': pos}
                                          )
        cur.execute('SELECT * FROM `keys_groups` order by id')
        for r in cur.fetchall():
            KeyType.objects.update_or_create(
                id=r[0], defaults={'name': r[1], 'is_active': bool(r[2]),
                                   'percent': r[3]})
        max_id = KeyType.objects.aggregate(mid=Max('id'))['mid'] + 1
        st = KeyType.objects.update_or_create(name='Услуги', id=max_id,
                                              defaults={'is_active': True, 'percent': 50}
                                         )[0]
        services_id = st.id

        cur.execute('SELECT * FROM `keys_sklad` ORDER BY `keys_sklad`.`ID` ASC')
        price_data = []
        product_data = []
        for r in cur.fetchall():
            product_data.append([
                r[0],  # id
                r[1],  # group_id,
                r[2],  # sku
                r[6],  # stock_qty
                r[7],  # stock_reserve
                bool(r[8]),  # is_active
                bool(r[9]),  # stock_only

            ])
            price_data.append([
                r[0],  # product_id,
                r[5],  # price,
                'S'    # стандарт
            ])
            price_data.append([
                r[0],  # product_id,
                r[4],  # price,
                'D2'    # скидка2
            ])
            price_data.append([
                r[0],  # product_id,
                r[3],  # price,
                'D'    # скидка
            ])
        pg_cursor = connections['default'].cursor()
        if len(product_data) > 0:
            sql = 'INSERT INTO app_product (id, group_id, sku, stock_qty, ' \
                  'stock_reserve, is_active, stock_only) VALUES {} ON CONFLICT DO NOTHING'
            fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s)'] * len(product_data))
            sql = sql.format(fmt)
            values = []
            for x in product_data:
                values += x
            pg_cursor.execute(sql, values)
        if len(price_data) > 0:
            sql = 'INSERT INTO app_productprice (product_id, price, type) VALUES ' \
                  '{}  ON CONFLICT DO NOTHING'
            fmt = ', '.join(['(%s, %s, %s)'] * len(price_data))
            sql = sql.format(fmt)
            values = []
            for x in price_data:
                values += x
            pg_cursor.execute(sql, values)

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







