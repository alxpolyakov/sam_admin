from django.core.management.base import BaseCommand
from django.db import connections
from ...models import User, Firm, Position, City, Shop, KeyType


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
        st = KeyType.objects.update_or_create(name='Услуги',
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
        if len(product_data) > 0:




