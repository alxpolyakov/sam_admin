from django.core.management.base import BaseCommand
from django.db import connections
from datetime import datetime
from ...models import User, Firm, Position, City, Shop, KeyType, Product, ProductRequest, ProductRequestItem, \
    ProductRequestDocument, ShopStock, Order, OrgClient, BANK, CARD, CACHE
from django.contrib.auth.models import Group
from django.utils import timezone
from django.db.models import Max, F
from old.models import Shops, Users, KeysGroups, KeysSklad, KeysInShops
from django.utils.timezone import now
import pytz
TZ = 'Europe/Minsk'


class Command(BaseCommand):
    num_inserts = 0
    new_cursor = None
    old_cursor = None
    sids = []
    uids = []
    start = None
    key_types_x = {}
    pids = []
    services_id = None
    data = []

    def handle(self, *args, **options):
        self.start = now()
        self.init_db()
        # self.shops()
        # self.users()
        self.categories()
        self.products()
        # self.stock()
        self.services()
        # self.requests()
        # self.org()
        # self.orders()

    def users(self):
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
            self.uids.append(u.id)
        print('users ready', now()-self.start)

    def init_db(self):
        mysql_conn = connections['old']
        self.old_cursor = mysql_conn.cursor()
        self.new_cursor = connections['default'].cursor()

    def shops(self):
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
            self.sids.append(s.id)

    def categories(self):
        key_types_x = {}
        for r in KeysGroups.objects.all().using('old'):
            t = KeyType.objects.update_or_create(
                id=r.id, defaults={'name': r.name_group, 'is_active': r.active,
                                   'percent': r.procent_rabochego})[0]
            key_types_x[str(t.id)] = t
        self.new_cursor.execute('''SELECT setval(pg_get_serial_sequence('"app_keytype"','id'), coalesce(max("id"), 1), 
        max("id") IS NOT null) FROM "app_keytype"''')
        st = KeyType.objects.update_or_create(name='Услуги', defaults={'is_active': True, 'percent': 50})[0]
        self.services_id = st.id
        key_types_x[str(st.id)] = st

        print('categories ready', now() - self.start)

    def products(self):
        self.old_cursor.execute('SELECT * FROM `keys_sklad` ORDER BY `keys_sklad`.`ID` ASC')
        product_data = []
        for r in self.old_cursor.fetchall():
            product_data.append([
                r[0],  # id
                r[1],  # group_id,
                r[2],  # sku
                r[6],  # stock_qty
                r[7],  # stock_reserve
                bool(r[8]),  # is_active
                bool(r[9]),  # stock_only
                r[5],  # price1
                r[3] if r[3] > 0 else r[5],  # price1_d
                r[4] if r[4] > 0 else r[5],  # price1_d2
                0,  # price2
                0,  # price2_d
                0,  # price2_d2
                'G',
            ])
        if len(product_data) > 0:
            sql = 'INSERT INTO app_product (id, group_id, sku, stock_qty, ' \
                  'stock_reserve, is_active, stock_only, price1, price1_d, price1_d2, ' \
                  'price2, price2_d, price2_d2, "type") ' \
                  'VALUES {} ON CONFLICT (id) DO UPDATE SET price1=EXCLUDED.price1, price1_d=EXCLUDED.price1_d, '\
                  'price1_d2=EXCLUDED.price1_d2, price2=0, price2_d=0, price2_d2=0, stock_qty=EXCLUDED.stock_qty'
            fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)'] * len(product_data))
            sql = sql.format(fmt)
            values = []
            for x in product_data:
                values += x
            self.new_cursor.execute(sql, values)
        self.pids = product_data
        print('products ready', now()-self.start)

    def stock(self):
        self.old_cursor.execute('SELECT ID, ID_SHOP, KOL FROM `keys_in_shops`')
        values = []
        n = 0
        product_ids = list(Product.objects.values_list('id', flat=True))
        shop_ids = list(Shop.objects.values_list('id', flat=True))
        ShopStock.objects.all().delete()
        n = 0
        for x in KeysInShops.objects.using('old').values_list('id', 'id_shop', 'kol'):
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
        sql = 'INSERT INTO app_shopstock (product_id, shop_id, in_stock) VALUES {} ON CONFLICT DO NOTHING'
        sql = sql.format(fmt)
        if n > 0:
            self.new_cursor.execute(sql, values)
        print('stock ready', now() - self.start)

    def services(self):
        self.old_cursor.execute('SELECT * FROM uslugi')
        values = []
        n = 0
        for x in self.old_cursor.fetchall():
            r = [
                self.services_id,  # group_id
                x[0],  # service_id
                x[1],  # sku
                x[2],  # price1
                x[3] if x[3] > 0 else x[2],  # price1_d
                x[4] if x[4] > 0 else x[2],  # price1_d2
                True,  # is_active
                'S',
                False  # stock_only
            ]
            values += r
            n += 1

        sql = 'INSERT INTO app_product (group_id, service_id, sku, price1, price1_d, ' \
              'price1_d2, is_active, "type", stock_only) ' \
              'VALUES {} ON CONFLICT DO NOTHING RETURNING (service_id, id)'
        fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s, %s, %s)'] * n)
        sql = sql.format(fmt)
        self.new_cursor.execute(sql, values)
        print('Services ready', now() - self.start)

    def requests(self):
        self.old_cursor.execute('SELECT * FROM sheet_masters')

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
            _d = dict(
                id=r['ID'],
                request_id=r['NOMER_ZAKAZA'],
                item_id=r['ID_KEY'] if r['ID_KEY'] in pids else None,
                qty=r['KOL'],
                is_sent_to_shop=bool(r['SEND_FROM_SKALD']),
                is_received=bool(r['OPRIHODOVONA']),
                supplier_notified=True,
                comment=r['COMENT'],
                is_sent_to_supplier=bool(r['SEND_TO_PASTOVSCHIK']),
                is_sent_from_storage=bool(r['SEND_FROM_SKALD'])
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

        print('REQUESTS READY', now()-self.start)
        sql = 'INSERT INTO app_productrequestitem (id, request_id, item_id, qty, is_sent_to_shop, ' \
              'is_received, ' \
              'supplier_notified, comment, is_sent_to_supplier, is_sent_from_storage) VALUES {} ' \
              'ON CONFLICT(id) DO UPDATE SET is_sent_to_supplier=EXCLUDED.is_sent_to_supplier, ' \
              'is_sent_from_storage=EXCLUDED.is_sent_from_storage'
        fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)'] * len(items_data))
        sql = sql.format(fmt)
        values = []
        for x in items_data:
            values += x
        self.new_cursor.execute(sql, values)
        print('REQUEST ITEMS READY', now()-self.start)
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
        self.new_cursor.execute("UPDATE app_productrequestdocument SET is_sent='f'")
        self.old_cursor.execute('SELECT DISTINCT NOMER_ZAKAZA FROM zayavki WHERE SEND_FROM_SKALD=1')
        sent = []
        for r in self.old_cursor.fetchall():
            sent.append(r[0])
        self.new_cursor.execute("UPDATE app_productrequestdocument SET is_sent='t' WHERE id = ANY (%s)", (sent,))
        print('requests ready', now()-self.start)

    def org(self):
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

    def process_db(self, *args, **options):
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
        print('schedule ready', now()-self.start)

        self.old_cursorclose()
        self.new_cursor.close()

    def orders(self):
        uids = list(User.objects.values_list('id', flat=True))
        pids = list(Product.objects.values_list('id', flat=True))

        self.old_cursor.execute('SELECT * FROM log_work ORDER BY ID')
        for r in self.old_cursor.fetchall():
            r = list(r)
            dt = datetime(r[1].year, r[1].month, r[1].day, r[2].hour, r[2].minute, r[2].second,
                          tzinfo=pytz.timezone(TZ))
            if r[18] >= 100000000:
                try:
                    client = OrgClient.objects.get(unp=r[18]).id
                except OrgClient.DoesNotExist:
                    client = None
                except OrgClient.MultipleObjectsReturned:
                    client = OrgClient.objects.filter(unp=r[18]).order_by('id').first().id
            elif 0 < r[18] < 100000000:
                try:
                    client = OrgClient.objects.get(id=r[18]).id
                except OrgClient.DoesNotExist:
                    client = None
            else:
                client = None

            if r[11] == 'B':
                payment_type = BANK
            elif r[11] == 'K':
                payment_type = CARD
            elif r[11] == 'N':
                payment_type = CACHE
            else:
                payment_type = None

            if r[5] == 0:
                continue

            total1 = 0
            total2 = 0
            price1 = 0
            price2 = 0
            if r[4] == 'K':
                total1 = r[15]
                price1 = total1 / r[5]

            row = [
                r[0],  # id
                client,  # client_id
                payment_type,  # payment_type
                dt,  # ts
                total1,
                total2,
                r[8],  # shop_id
                r[9] if r[9] in uids else None,  # user_id
                r[3] if r[3] in pids else None,  # product_id
                r[12],  # price_type
                price1,
                price2,
                r[5],  # quantity
                r[15]  # worker_sub_total
            ]
            self.data.append(row)
            if len(self.data) == 10000:
                self._insert_orders()
        if len(self.data) > 0:
            self._insert_orders()
        goods_pid = list(Product.objects.filter(group__product_type='G').values_list('id', flat=True))
        qs = Order.objects.filter(product_id__in=goods_pid)
        # qs.update(price1=F('price1') + F('price2'))
        # qs.update(price2=0)
        # service_pid = list(Product.objects.filter(group__product_type='S').values_list('id', flat=True))
        # qs = Order.objects.filter(product_id__in=service_pid)
        # qs.update(price2=F('price1') + F('price2'))
        print('job complete', now() - self.start)

    def _insert_orders(self):
        sql = 'INSERT INTO app_order (id, client_id, payment_type, ts, total1, total2, shop_id, user_id, product_id, ' \
              'price_type, price1, price2, quantity, worker_sub_total) VALUES {} ON CONFLICT DO NOTHING'
        fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)'] * len(self.data))
        sql = sql.format(fmt)
        values = []
        for r in self.data:
            values += r
        self.new_cursor.execute(sql, values)
        self.num_inserts += 1
        self.data = []
        print(self.num_inserts)







