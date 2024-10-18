from django.core.management.base import BaseCommand
from django.db import connections
from openpyxl import load_workbook
from ...models import User, Firm, Position, City, Shop, KeyType, Product, ProductRequest, ProductRequestItem, \
    ProductRequestDocument, ShopStock
from django.contrib.auth.models import Group
from django.utils import timezone
from django.db.models import Max
from old.models import Shops, Users, KeysGroups, KeysSklad, KeysInShops


class Command(BaseCommand):
    new_cursor = None
    old_cursor = None

    def handle(self, *args, **options):
        uids = []
        sids = []
        mysql_conn = connections['old']
        self.old_cursor = mysql_conn.cursor()
        self.new_cursor = connections['default'].cursor()
        for r in Shops.objects.all().using('old'):
            Firm.objects.update_or_create(id=r.id, defaults={'name': r.name_shop})
        minsk = City.objects.get_or_create(id=1, defaults=dict(name='Минск', is_capital=True))[0]
        for r in Shops.objects.all().using('old'):
            if r.minsk_or_region == 1:
                city = minsk
            else:
                try:
                    parts = r.name_shop.split(' г. ')
                    city_name, adr = parts[1].split(', ', 2)
                    city = City.objects.get_or_create(name=city_name,  is_capital=False)[0]
                except:
                    city = None
            s = Shop.objects.update_or_create(
                id=r.id,
                defaults={'city': city, 'name': r.name_shop,
                          'phone': r.phone, 'sort': r.sort,
                          'sort_orders': r.sort_zayavki,
                          'time_on': r.time_on, 'time_off': r.time_off,
                          'firm_id': r.id_compani
                          }
                                          )[0]
            sids.append(s.id)
        grp = Group.objects.get_or_create(name='Мастера')[0]
        for r in Users.objects.all().using('old'):
            pos_name = r.dolznost
            if pos_name:
                pos = Position.objects.get_or_create(name=pos_name)[0]
            else:
                pos = None

            u = User.objects.update_or_create(
                id=r.id,
                defaults={'firm_id': r.id_compani, 'username': r.name,
                          'is_staff': r.admin, 'edit_keys': r.edit_keys,
                          'sort': r.sort, 'sort_schedule': r.sort_sheet,
                          'can_work_minsk': r.can_work_minsk,
                          'can_work_region': r.can_work_region,
                          'phone': r.phone, 'position': pos}
                                          )[0]
            u.groups.add(grp)
            uids.append(u.id)
        print('users ready')

        key_types_x = {}
        for r in KeysGroups.objects.all().using('old'):
            t = KeyType.objects.update_or_create(
                id=r.id, defaults={'name': r.name_group, 'is_active': r.active,
                                   'percent': r.procent_rabochego})[0]
            key_types_x[str(t.id)] = t
        st = KeyType.objects.get_or_create(name='Услуги', defaults={'is_active': True, 'percent': 50})[0]

        services_id = st.id
        key_types_x[str(st.id)] = st

        print('categories ready')

        for r in KeysSklad.objects.all().using('old'):
            kt = key_types_x[str(r[1])]
            Product.objects.update_or_create(id=r.id,
                                             defaults={
                                                 'group_id': r.group_id.id, 'sku': r.artikul,
                                                 'stock_qty': r.kol, 'stock_reserve': r.kol_rezerv,
                                                 'stock_only': r.olny_sklad, 'price1': r.price,
                                                 'price1_d': r.price_discont, 'price1_d2': r.price_discont2,
                                                 'is_active': r.active, 'percent': kt.percent, 'type': 'G'})

        print('products ready')
        self.old_cursor.execute('SELECT ID, ID_SHOP, KOL FROM `keys_in_shops`')
        values = []
        n = 0
        product_ids = list(Product.objects.values_list('id', flat=True))
        shop_ids = list(Shop.objects.values_list('id', flat=True))
        ShopStock.objects.all().delete()
        pairs = []
        for x in KeysInShops.objects.using('old').values_list('id', 'id_shop', 'kol'):
            if x[0] not in product_ids:
                continue
            if x[1] not in shop_ids:
                continue
            if [x[0], x[1]] not in pairs:
                values += [
                    x[0],  # product_id
                    x[1],  # shop_id,
                    x[2],  # in_stock
                ]
                pairs.append([x[0], x[1]])
        fmt = ', '.join(['(%s, %s, %s)'] * len(pairs))
        sql = 'INSERT INTO app_shopstock (product_id, shop_id, in_stock) VALUES {} '
        sql = sql.format(fmt)
        if n > 0:
            self.new_cursor.execute(sql, values)
        print('stock ready')
        return
        self.old_cursor.execute('SELECT * FROM uslugi')
        values = []
        n = 0
        for x in self.old_cursor.fetchall():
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
              'VALUES {} ON CONFLICT DO NOTHING RETURNING (service_id, id)'
        fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)'] * n)
        sql = sql.format(fmt)
        self.new_cursor.execute(sql, values)
        print('Services ready')
        self.old_cursor.execute('SELECT * FROM sheet_masters')
        n = 0
        values = []

        uids = list(User.objects.values_list('id', flat=True))
        sids = list(Shop.objects.values_list('id', flat=True))
        pids = list(Product.objects.values_list('id', flat=True))
        ProductRequestItem.objects.all().delete()
        ProductRequest.objects.all().delete()
        ProductRequestDocument.objects.all().delete()
        self.old_cursor.execute('SHOW COLUMNS FROM zayavki')
        keys = [x[0] for x in self.old_cursor.fetchall()]
        self.old_cursor.execute('SELECT * from zayavki ORDER BY NOMER_ZAKAZA ASC, ID')
        old_num = None
        requests_data = []
        items_data = []
        for _row in self.old_cursor.fetchall():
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
                is_sent_to_shop=bool(r['SEND_FROM_SKALD']),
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
        self.new_cursor.execute(sql, values)

        print('REQUESTS READY')
        sql = 'INSERT INTO app_productrequestitem (id, request_id, item_id, qty, is_sent_to_shop, ' \
              'is_received, ' \
              'supplier_notified, comment) VALUES {}'
        fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s, %s)'] * len(items_data))
        sql = sql.format(fmt)
        values = []
        for x in items_data:
            values += x
        self.new_cursor.execute(sql, values)
        print('REQUEST ITEMS READY')
        values = []
        c = 0
        for r in ProductRequest.objects.all():
            values += [r.id, r.shop_id, r.ts]
            c += 1
        sql = 'INSERT INTO app_productrequestdocument (id, shop_id, ts) VALUES {}'
        fmt = ', '.join(['(%s, %s, %s)'] * c)
        sql = sql.format(fmt)
        self.new_cursor.execute(sql, values)

        self.new_cursor.execute('UPDATE app_productrequestitem SET document_id=request_id')
        self.new_cursor.execute('UPDATE app_productrequest SET document_id=id')
        self.old_cursor.execute('SELECT * FROM `beznal_companies`')
        values = []
        n = 0
        for r in self.old_cursor.fetchall():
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
        self.new_cursor.execute(sql, values)
        print('clients')
        uids = list(User.objects.values_list('id', flat=True))
        self.old_cursor.execute(
            'SELECT DISTINCT ID_MASTER, ID_SHOP FROM `sheet_masters` '
            'WHERE ID_SHOP !=0 AND ID_MASTER in %s', (uids,)
        )

        values = []
        n = 0
        for x in self.old_cursor.fetchall():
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
        self.new_cursor.execute(sql, values)
        self.new_cursor.execute("UPDATE app_productrequestdocument SET is_sent='f'")
        self.old_cursor.execute('SELECT DISTINCT NOMER_ZAKAZA FROM zayavki WHERE SEND_FROM_SKALD=1')
        sent = []
        for r in self.old_cursor.fetchall():
            sent.append(r[0])
        self.new_cursor.execute("UPDATE app_productrequestdocument SET is_sent='t' WHERE id = ANY (%s)", (sent,))

        self.old_cursorclose()
        self.new_cursor.close()







