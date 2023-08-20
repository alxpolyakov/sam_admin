from django.core.management.base import BaseCommand
from django.db import connections
from ...models import User, Firm, Position, City, Shop, KeyType, Product
from django.contrib.auth.models import Group
from django.db.models import Max


class Command(BaseCommand):
    def handle(self, *args, **options):
        uids = []
        sids = []
        mysql_conn = connections['old']
        cur = mysql_conn.cursor()
        cur.execute('SELECT * FROM `companies`')
        pg_cursor = connections['default'].cursor()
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
            s = Shop.objects.update_or_create(
                id=r['ID'],
                defaults={'city': city, 'name': r['NAME_SHOP'],
                          'phone': r['PHONE'], 'sort': r['SORT'],
                          'sort_orders': r['SORT_ZAYAVKI'],
                          'time_on': r['TIME_ON'], 'time_off': r['TIME_OFF'],
                          'firm_id': r['ID_COMPANI']
                          }
                                          )[0]
            sids.append(s.id)
        grp = Group.objects.get(name='Мастера')
        User.objects.all().delete()
        cur.execute('SELECT * FROM `users` ORDER BY `users`.`ID` ASC')
        for r in cur.fetchall():
            pos_name = r[9]
            if pos_name:
                pos = Position.objects.get_or_create(name=pos_name)[0]
            else:
                pos = None

            u = User.objects.update_or_create(
                id=r[0],
                defaults={'firm_id': r[3], 'username': r[1],
                          'is_staff': r[5], 'edit_keys': r[6],
                          'sort': r[7], 'sort_sheet': r[8],
                          'can_work_minsk': bool(r[10]),
                          'can_work_region': bool(r[11]),
                          'phone': r[12], 'position': pos}
                                          )[0]
            u.groups.add(grp)
            uids.append(u.id)
        print('users ready')
        cur.execute('SELECT * FROM `keys_groups` order by id')
        key_types_x = {}
        for r in cur.fetchall():
            t = KeyType.objects.update_or_create(
                id=r[0], defaults={'name': r[1], 'is_active': bool(r[2]),
                                   'percent': r[3]})[0]
            key_types_x[str(t.id)] = t
        max_id = KeyType.objects.aggregate(n=Max('id'))['n'] + 1
        pg_cursor.execute("SELECT setval('app_keytype_id_seq', %s)", (max_id,))

        pg_cursor.fetchall()
        st = KeyType.objects.update_or_create(name='Услуги',
                                              defaults={'is_active': True, 'percent': 50}
                                              )[0]
        services_id = st.id
        key_types_x[str(st.id)] = st
        print('categories ready')
        cur.execute('SELECT * FROM `keys_sklad` ORDER BY `keys_sklad`.`ID` ASC')
        product_data = []
        for r in cur.fetchall():
            kt = key_types_x[str(r[1])]
            product_data.append([
                r[0],  # id
                r[1],  # group_id,
                r[2],  # sku
                r[6],  # stock_qty
                r[7],  # stock_reserve
                bool(r[8]),  # is_active
                bool(r[9]),  # stock_only
                r[5],  # price1
                r[3],  # price1_d
                r[4],  # price1_d2
                'G',
                kt.percent
            ])
        if len(product_data) > 0:
            Product.objects.all().delete()
            sql = 'INSERT INTO app_product (id, group_id, sku, stock_qty, ' \
                  'stock_reserve, is_active, stock_only, price1, price1_d, price1_d2, "type", ' \
                  'worker_percent) ' \
                  'VALUES {} ON CONFLICT DO NOTHING'
            fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)'] * len(product_data))
            sql = sql.format(fmt)
            values = []
            for x in product_data:
                values += x
            pg_cursor.execute(sql, values)
        print('products ready')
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
        print('stock ready')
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
        cur.execute('SELECT * FROM sheet_masters')
        n = 0
        values = []


        pg_cursor.close()







