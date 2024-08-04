from django.core.management.base import BaseCommand
from django.db import connections
from ...models import User, Firm, Position, City, Shop, KeyType, Product, ProductRequest, ProductRequestItem, \
    ProductRequestDocument
from django.contrib.auth.models import Group
from django.utils import timezone
from django.db.models import Max


class Command(BaseCommand):
    pg_cursor = None
    cur = None

    def handle(self, *args, **options):
        uids = []
        sids = []
        mysql_conn = connections['old']
        self.cur = mysql_conn.cursor()
        self.cur.execute('SELECT * FROM `companies`')
        self.pg_cursor = connections['default'].cursor()
        for r in self.cur.fetchall():
            Firm.objects.update_or_create(id=r[0], defaults={'name': r[1]})

        self.cur.execute('SHOW COLUMNS FROM shops')
        shop_cols = []
        for r in self.cur.fetchall():
            shop_cols.append(r[0])
        print(shop_cols)
        self.cur.execute('SELECT * FROM `shops` ORDER BY `shops`.`ID` ASC')
        minsk = City.objects.get_or_create(id=1, defaults=dict(name='Минск', is_capital=True))[0]
        for r in self.cur.fetchall():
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
        grp = Group.objects.get_or_create(name='Мастера')[0]
        User.objects.all().delete()
        self.cur.execute('SELECT * FROM `users` ORDER BY `users`.`ID` ASC')
        for r in self.cur.fetchall():
            pos_name = r[9]
            if pos_name:
                pos = Position.objects.get_or_create(name=pos_name)[0]
            else:
                pos = None

            u = User.objects.update_or_create(
                id=r[0],
                defaults={'firm_id': r[3], 'username': r[1],
                          'is_staff': r[5], 'edit_keys': r[6],
                          'sort': r[7], 'sort_schedule': r[8],
                          'can_work_minsk': bool(r[10]),
                          'can_work_region': bool(r[11]),
                          'phone': r[12], 'position': pos}
                                          )[0]
            u.groups.add(grp)
            uids.append(u.id)
        print('users ready')
        self.cur.execute('SELECT * FROM `keys_groups` order by id')
        key_types_x = {}
        for r in self.cur.fetchall():
            t = KeyType.objects.update_or_create(
                id=r[0], defaults={'name': r[1], 'is_active': bool(r[2]),
                                   'percent': r[3]})[0]
            key_types_x[str(t.id)] = t
        max_id = KeyType.objects.aggregate(n=Max('id'))['n'] + 1
        self.pg_cursor.execute("SELECT setval('app_keytype_id_seq', %s)", (max_id,))

        self.pg_cursor.fetchall()
        st = KeyType.objects.update_or_create(name='Услуги',
                                              defaults={'is_active': True, 'percent': 50}
                                              )[0]
        services_id = st.id
        key_types_x[str(st.id)] = st
        print('categories ready')
        self.cur.execute('SELECT * FROM `keys_sklad` ORDER BY `keys_sklad`.`ID` ASC')
        product_data = []
        for r in self.cur.fetchall():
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
            self.pg_cursor.execute(sql, values)
            
        print('products ready')
        self.cur.execute('SELECT ID, ID_SHOP, KOL FROM `keys_in_shops`')
        values = []
        n = 0
        product_ids = list(Product.objects.values_list('id', flat=True))
        shop_ids = list(Shop.objects.values_list('id', flat=True))

        for x in self.cur.fetchall():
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
            self.pg_cursor.execute(sql, values)
        print('stock ready')
        self.cur.execute('SELECT * FROM uslugi')
        values = []
        n = 0
        for x in self.cur.fetchall():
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
        self.pg_cursor.execute('''SELECT setval(pg_get_serial_sequence('"app_product"','id'), 
        coalesce(max("id"), 1), max("id") IS NOT null) FROM "app_product";''')

        sql = 'INSERT INTO app_product (group_id, service_id, sku, price2, price2_d, ' \
              'price2_d2, is_active, worker_percent, "type", stock_only) ' \
              'VALUES {} ON CONFLICT DO NOTHING RETURNING (service_id, id)'
        fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)'] * n)
        sql = sql.format(fmt)
        self.pg_cursor.execute(sql, values)
        print('Services ready')
        self.cur.execute('SELECT * FROM sheet_masters')
        n = 0
        values = []

        uids = list(User.objects.values_list('id', flat=True))
        sids = list(Shop.objects.values_list('id', flat=True))
        pids = list(Product.objects.values_list('id', flat=True))
        ProductRequestItem.objects.all().delete()
        ProductRequest.objects.all().delete()
        ProductRequestDocument.objects.all().delete()
        self.cur.execute('SHOW COLUMNS FROM zayavki')
        keys = [x[0] for x in self.cur.fetchall()]
        self.cur.execute('SELECT * from zayavki ORDER BY NOMER_ZAKAZA ASC, ID')
        old_num = None
        requests_data = []
        items_data = []
        for _row in self.cur.fetchall():
            r = dict(zip(keys, _row))
            if old_num != r['NOMER_ZAKAZA']:
                ts = r['DATE']
                ts = ts.replace(tzinfo=timezone.utc)
                old_num = r['NOMER_ZAKAZA']
                # req = ProductRequest.objects.create(
                #     id=r['NOMER_ZAKAZA'],
                #     ts=ts,
                #     shop_id=r['ID_SHOP'] if r['ID_SHOP'] in sids else None,
                #     user_id=r['ID_MASTER'] if r['ID_MASTER'] in uids else None,
                #     is_created=True,
                #     mail_log=r['MAIL_REPORT']
                # )
                _d = dict(
                    id=r['NOMER_ZAKAZA'],
                    ts=ts,
                    shop_id=r['ID_SHOP'] if r['ID_SHOP'] in sids else None,
                    user_id=r['ID_MASTER'] if r['ID_MASTER'] in uids else None,
                    is_created=True,
                    mail_log=r['MAIL_REPORT'],
                    is_received=bool(r['OPRIHODOVONA'])
                )
                requests_data.append(
                    list(_d.values())
                )
            if r['ID_KEY'] not in pids:
                continue
            # item = ProductRequestItem.objects.create(
            #     id=r['ID'],
            #     request_id=r['NOMER_ZAKAZA'],
            #     item_id=r['ID_KEY'],
            #     qty=r['KOL'],
            #     is_sent=bool(r['SEND_FROM_SKALD']),
            #     is_received=bool(r['OPRIHODOVONA']),
            #     supplier_notified=bool(r['SEND_TO_PASTOVSCHIK']),
            #     comment=r['COMENT']
            # )
            # print(item.id)
            _d = dict(
                id=r['ID'],
                request_id=r['NOMER_ZAKAZA'],
                item_id=r['ID_KEY'] if r['ID_KEY'] in pids else None,
                qty=r['KOL'],
                is_sent=bool(r['SEND_FROM_SKALD']),
                is_received=bool(r['OPRIHODOVONA']),
                supplier_notified=True,
                comment=r['COMENT']

            )
            items_data.append(list(_d.values()))
        print('INSERTING')

        sql = 'INSERT INTO app_productrequest (id, ts, shop_id, user_id, is_created, mail_log, is_received) VALUES {}'
        fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s)'] * len(requests_data))
        sql = sql.format(fmt)
        values = []
        for x in requests_data:
            values += x
        self.pg_cursor.execute(sql, values)

        print('REQUESTS READY')
        sql = 'INSERT INTO app_productrequestitem (id, request_id, item_id, qty, is_sent, ' \
              'is_received, ' \
              'supplier_notified, comment) VALUES {}'
        fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s, %s)'] * len(items_data))
        sql = sql.format(fmt)
        values = []
        for x in items_data:
            values += x
        self.pg_cursor.execute(sql, values)
        print('REQUEST ITEMS READY')
        values = []
        c = 0
        for r in ProductRequest.objects.all():
            values += [r.id, r.shop_id, r.ts]
            c += 1
        sql = 'INSERT INTO app_productrequestdocument (id, shop_id, ts) VALUES {}'
        fmt = ', '.join(['(%s, %s, %s)'] * c)
        sql = sql.format(fmt)
        self.pg_cursor.execute(sql, values)

        self.pg_cursor.execute('UPDATE app_productrequestitem SET document_id=request_id')
        self.pg_cursor.execute('UPDATE app_productrequest SET document_id=id')
        self.cur.execute('SELECT * FROM `beznal_companies`')
        values = []
        n = 0
        for r in self.cur.fetchall():
            values += [
                r[0],  # id
                r[1],  # code_1c
                r[2],  # name
                r[3],  # unp
                r[4],  # address_legal
                r[5],  # address_postal
                r[6],  # phone
                r[7]  # email
            ]
            n += 1
        # app_orgclient

        sql = 'INSERT INTO app_orgclient (id, code_1c, name, unp, address_legal, address_postal, phone, email) ' \
              'VALUES {} ON CONFLICT DO NOTHING'
        fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s, %s)'] * n)
        sql = sql.format(fmt)
        self.pg_cursor.execute(sql, values)
        print('clients')
        uids = list(User.objects.values_list('id', flat=True))
        self.cur.execute(
            'SELECT DISTINCT ID_MASTER, ID_SHOP FROM `sheet_masters` '
            'WHERE ID_SHOP !=0 AND ID_MASTER in %s', (uids,)
        )

        values = []
        n = 0
        for x in self.cur.fetchall():
            r = list(x)
            if r[1] == 2222:
                r[1] = -2
            if r[1] == 1111:
                r[1] = -1
            values += r
            n += 1
        sql = 'INSERT INTO app_user_shops (user_id, shop_id) VALUES {} ON CONFLICT DO NOTHING '
        Shop.objects.get_or_create(name='Выходной', id=-1, sort=9999, time_on='00:00:00', time_off='00:00:00')
        Shop.objects.get_or_create(name='Отпуск', id=-2, sort=9999, time_on='00:00:00', time_off='00:00:00')
        Shop.objects.get_or_create(name='Больничный', id=-3, sort=9999, time_on='00:00:00', time_off='00:00:00')
        fmt = ', '.join(['(%s, %s)'] * n)
        sql = sql.format(fmt)
        self.pg_cursor.execute(sql, values)
        self.pg_cursor.execute("UPDATE app_productrequestdocument SET is_sent='f'")
        self.cur.execute('SELECT DISTINCT NOMER_ZAKAZA FROM zayavki WHERE SEND_FROM_SKALD=1')
        sent = []
        for r in self.cur.fetchall():
            sent.append(r[0])
        self.pg_cursor.execute("UPDATE app_productrequestdocument SET is_sent='t' WHERE id = ANY (%s)", (sent,))

        self.cur.close()
        self.pg_cursor.close()







