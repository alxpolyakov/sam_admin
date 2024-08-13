from django.db import models


class BeznalCompanies(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    code_1c = models.CharField(db_column='CODE_1C', max_length=50, blank=True, null=True)  # Field name made lowercase.
    name = models.CharField(db_column='NAME', max_length=255, blank=True, null=True)  # Field name made lowercase.
    unp = models.CharField(db_column='UNP', max_length=50, blank=True, null=True)  # Field name made lowercase.
    adress_ur = models.CharField(db_column='ADRESS_UR', max_length=255, blank=True, null=True)  # Field name made lowercase.
    adress_post = models.CharField(db_column='ADRESS_POST', max_length=255, blank=True, null=True)  # Field name made lowercase.
    phone = models.CharField(db_column='PHONE', max_length=50, blank=True, null=True)  # Field name made lowercase.
    e_mail = models.CharField(db_column='E_MAIL', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'beznal_companies'


class BeznalCompaniesTest(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    code_1c = models.CharField(db_column='CODE_1C', max_length=50, db_collation='utf8mb3_bin', blank=True, null=True)  # Field name made lowercase.
    name = models.CharField(db_column='NAME', max_length=255, blank=True, null=True)  # Field name made lowercase.
    unp = models.CharField(db_column='UNP', max_length=50, db_collation='utf8mb3_bin', blank=True, null=True)  # Field name made lowercase.
    adress_ur = models.CharField(db_column='ADRESS_UR', max_length=255, db_collation='utf8mb3_bin', blank=True, null=True)  # Field name made lowercase.
    adress_post = models.CharField(db_column='ADRESS_POST', max_length=255, db_collation='utf8mb3_bin', blank=True, null=True)  # Field name made lowercase.
    phone = models.CharField(db_column='PHONE', max_length=50, db_collation='utf8mb3_bin', blank=True, null=True)  # Field name made lowercase.
    e_mail = models.CharField(db_column='E_MAIL', max_length=50, db_collation='utf8mb3_bin', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'beznal_companies_test'


class Companies(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    name = models.CharField(db_column='NAME', max_length=200)  # Field name made lowercase.
    adres = models.TextField(db_column='ADRES')  # Field name made lowercase.
    rekviziti = models.TextField(db_column='REKVIZITI')  # Field name made lowercase.
    director = models.CharField(db_column='DIRECTOR', max_length=200)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'companies'


class DiscontPartners(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    name = models.CharField(db_column='NAME', max_length=50, blank=True, null=True)  # Field name made lowercase.
    email_for_report = models.CharField(db_column='EMAIL_FOR_REPORT', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'discont_partners'


class Grodno(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    art = models.CharField(db_column='ART', max_length=255)  # Field name made lowercase.
    kol = models.IntegerField(db_column='KOL')  # Field name made lowercase.
    id_group = models.IntegerField(db_column='ID_GROUP')  # Field name made lowercase.
    res = models.CharField(db_column='RES', max_length=5)  # Field name made lowercase.
    price = models.IntegerField(db_column='PRICE')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'grodno'


class Grodno2(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    art = models.CharField(db_column='ART', max_length=255)  # Field name made lowercase.
    kol = models.IntegerField(db_column='KOL')  # Field name made lowercase.
    id_group = models.IntegerField(db_column='ID_GROUP')  # Field name made lowercase.
    res = models.CharField(db_column='RES', max_length=5)  # Field name made lowercase.
    price = models.IntegerField(db_column='PRICE')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'grodno2'


class KeysGroups(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    name_group = models.CharField(db_column='NAME_GROUP', max_length=200)  # Field name made lowercase.
    active = models.IntegerField(db_column='ACTIVE')  # Field name made lowercase.
    procent_rabochego = models.IntegerField(db_column='PROCENT_RABOCHEGO')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'keys_groups'


class KeysInShops(models.Model):
    id_index = models.AutoField(db_column='ID_INDEX', primary_key=True)  # Field name made lowercase.
    id = models.ForeignKey('KeysSklad', db_column='ID', on_delete=models.CASCADE)  # Field name made lowercase.
    id_shop = models.ForeignKey('Shops', db_column='ID_SHOP', on_delete=models.CASCADE)  # Field name made lowercase.
    kol = models.IntegerField(db_column='KOL')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'keys_in_shops'


class KeysSklad(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    group_id = models.ForeignKey('KeysGroups', db_column='GROUP_ID', on_delete=models.CASCADE)  # Field name made lowercase.
    artikul = models.CharField(db_column='ARTIKUL', max_length=100)  # Field name made lowercase.
    price_discont = models.FloatField(db_column='PRICE_DISCONT')  # Field name made lowercase.
    price_discont2 = models.FloatField(db_column='PRICE_DISCONT2')  # Field name made lowercase.
    price = models.FloatField(db_column='PRICE')  # Field name made lowercase.
    kol = models.IntegerField(db_column='KOL')  # Field name made lowercase.
    kol_rezerv = models.IntegerField(db_column='KOL_REZERV')  # Field name made lowercase.
    active = models.IntegerField(db_column='ACTIVE')  # Field name made lowercase.
    olny_sklad = models.IntegerField(db_column='OLNY_SKLAD')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'keys_sklad'


class LimitKeysInShops(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    id_key = models.IntegerField(db_column='ID_KEY')  # Field name made lowercase.
    id_shop = models.IntegerField(db_column='ID_SHOP')  # Field name made lowercase.
    limit = models.IntegerField(db_column='LIMIT')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'limit_keys_in_shops'


class LogAutorization(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    id_master = models.IntegerField(db_column='ID_MASTER')  # Field name made lowercase.
    id_shop = models.IntegerField(db_column='ID_SHOP')  # Field name made lowercase.
    date_logout = models.DateTimeField(db_column='DATE_LOGOUT')  # Field name made lowercase.
    date_login = models.DateTimeField(db_column='DATE_LOGIN')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'log_autorization'


class LogDel(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    date = models.DateField(db_column='DATE', blank=True, null=True)  # Field name made lowercase.
    time = models.TimeField(db_column='TIME')  # Field name made lowercase.
    id_master = models.IntegerField(db_column='ID_MASTER')  # Field name made lowercase.
    id_shop = models.IntegerField(db_column='ID_SHOP')  # Field name made lowercase.
    data_del = models.TextField(db_column='DATA_DEL', db_collation='utf8mb3_latvian_ci', blank=True, null=True)  # Field name made lowercase.
    blouser_info = models.TextField(db_column='BLOUSER_INFO', db_collation='utf16_latvian_ci', blank=True, null=True)  # Field name made lowercase.
    name_master = models.CharField(db_column='NAME_MASTER', max_length=200, db_collation='utf8mb3_latvian_ci', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'log_del'


class LogPrihod(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    id_shop = models.IntegerField(db_column='ID_SHOP')  # Field name made lowercase.
    id_master = models.IntegerField(db_column='ID_MASTER')  # Field name made lowercase.
    id_key = models.IntegerField(db_column='ID_KEY')  # Field name made lowercase.
    kol = models.IntegerField(db_column='KOL')  # Field name made lowercase.
    date_prihod = models.DateTimeField(db_column='DATE_PRIHOD')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'log_prihod'


class LogWork(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    date = models.DateField(db_column='DATE')  # Field name made lowercase.
    time = models.TimeField(db_column='TIME')  # Field name made lowercase.
    id_work = models.IntegerField(db_column='ID_WORK')  # Field name made lowercase.
    type_work = models.CharField(db_column='TYPE_WORK', max_length=1)  # Field name made lowercase.
    kol = models.IntegerField(db_column='KOL')  # Field name made lowercase.
    kol_brak = models.IntegerField(db_column='KOL_BRAK')  # Field name made lowercase.
    kol_vozvrat = models.IntegerField(db_column='KOL_VOZVRAT')  # Field name made lowercase.
    id_shop = models.IntegerField(db_column='ID_SHOP')  # Field name made lowercase.
    id_master = models.IntegerField(db_column='ID_MASTER')  # Field name made lowercase.
    delete = models.IntegerField(db_column='DELETE')  # Field name made lowercase.
    type_pay = models.CharField(db_column='TYPE_PAY', max_length=1)  # Field name made lowercase.
    type_price = models.CharField(db_column='TYPE_PRICE', max_length=2)  # Field name made lowercase.
    discont_cart_number = models.CharField(db_column='DISCONT_CART_NUMBER', max_length=50)  # Field name made lowercase.
    discont_parner_id = models.IntegerField(db_column='DISCONT_PARNER_ID')  # Field name made lowercase.
    zp_raba = models.FloatField(db_column='ZP_RABA')  # Field name made lowercase.
    cash_in_kassa = models.FloatField(db_column='CASH_IN_KASSA')  # Field name made lowercase.
    viruchka = models.FloatField(db_column='VIRUCHKA')  # Field name made lowercase.
    beznal_componi_id = models.IntegerField(db_column='BEZNAL_COMPONI_ID')  # Field name made lowercase.
    sim_card_id = models.BigIntegerField(db_column='SIM_CARD_ID')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'log_work'


class Pass(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    pass_decode = models.CharField(db_column='PASS_DECODE', max_length=5)  # Field name made lowercase.
    id_master = models.IntegerField(db_column='ID_MASTER', blank=True, null=True)  # Field name made lowercase.
    id_shop = models.IntegerField(db_column='ID_SHOP', blank=True, null=True)  # Field name made lowercase.
    date_create = models.DateTimeField(db_column='DATE_CREATE', blank=True, null=True)  # Field name made lowercase.
    password = models.CharField(db_column='PASSWORD', max_length=50, blank=True, null=True)  # Field name made lowercase.
    ip_adress = models.CharField(db_column='IP_ADRESS', max_length=200)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'pass'


class Rynair(models.Model):
    price_1 = models.FloatField(db_column='PRICE_1')  # Field name made lowercase.
    price_2 = models.FloatField(db_column='PRICE_2')  # Field name made lowercase.
    last_update = models.DateTimeField(db_column='LAST_UPDATE')  # Field name made lowercase.
    timer = models.IntegerField(db_column='TIMER', primary_key=True)  # Field name made lowercase.
    price_kreslo = models.CharField(db_column='PRICE_KRESLO', max_length=50)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'rynair'


class Settings(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    name = models.CharField(db_column='NAME', max_length=50, blank=True, null=True)  # Field name made lowercase.
    value = models.CharField(db_column='VALUE', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'settings'


class SheetMasters(models.Model):
    id_master = models.IntegerField(db_column='ID_MASTER', blank=True, null=True)  # Field name made lowercase.
    id_shop = models.IntegerField(db_column='ID_SHOP', blank=True, null=True)  # Field name made lowercase.
    date = models.DateField(db_column='DATE', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'sheet_masters'


class Shops(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    name_shop = models.CharField(db_column='NAME_SHOP', max_length=250)  # Field name made lowercase.
    id_compani = models.IntegerField(db_column='ID_COMPANI')  # Field name made lowercase.
    phone = models.CharField(db_column='PHONE', max_length=200)  # Field name made lowercase.
    sort = models.IntegerField(db_column='SORT')  # Field name made lowercase.
    sort_zayavki = models.IntegerField(db_column='SORT_ZAYAVKI')  # Field name made lowercase.
    time_on = models.TimeField(db_column='TIME_ON')  # Field name made lowercase.
    time_off = models.TimeField(db_column='TIME_OFF')  # Field name made lowercase.
    minsk_or_region = models.IntegerField(db_column='MINSK_OR_REGION')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'shops'


class Test(models.Model):
    date_time = models.CharField(max_length=200)

    class Meta:
        managed = False
        db_table = 'test'


class Users(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    name = models.CharField(db_column='NAME', max_length=200)  # Field name made lowercase.
    pass_field = models.CharField(db_column='PASS', max_length=100)  # Field name made lowercase. Field renamed because it was a Python reserved word.
    id_compani = models.IntegerField(db_column='ID_COMPANI')  # Field name made lowercase.
    active = models.IntegerField(db_column='ACTIVE')  # Field name made lowercase.
    admin = models.IntegerField(db_column='ADMIN')  # Field name made lowercase.
    edit_keys = models.IntegerField(db_column='EDIT_KEYS')  # Field name made lowercase.
    sort = models.IntegerField(db_column='SORT')  # Field name made lowercase.
    sort_sheet = models.IntegerField(db_column='SORT_SHEET')  # Field name made lowercase.
    dolznost = models.CharField(db_column='DOLZNOST', max_length=255)  # Field name made lowercase.
    can_work_minsk = models.IntegerField(db_column='CAN_WORK_MINSK')  # Field name made lowercase.
    can_work_region = models.IntegerField(db_column='CAN_WORK_REGION')  # Field name made lowercase.
    phone = models.CharField(db_column='PHONE', max_length=50)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'users'


class Uslugi(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    name_uslugi = models.CharField(db_column='NAME_USLUGI', max_length=255)  # Field name made lowercase.
    price = models.FloatField(db_column='PRICE')  # Field name made lowercase.
    price_discont = models.FloatField(db_column='PRICE_DISCONT')  # Field name made lowercase.
    price_discont2 = models.FloatField(db_column='PRICE_DISCONT2')  # Field name made lowercase.
    active = models.IntegerField(db_column='ACTIVE')  # Field name made lowercase.
    procent_rabochego = models.IntegerField(db_column='PROCENT_RABOCHEGO')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'uslugi'


class Zayavki(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    id_key = models.IntegerField(db_column='ID_KEY')  # Field name made lowercase.
    kol = models.IntegerField(db_column='KOL')  # Field name made lowercase.
    kol_by_sklad = models.IntegerField(db_column='KOL_BY_SKLAD')  # Field name made lowercase.
    id_shop = models.IntegerField(db_column='ID_SHOP')  # Field name made lowercase.
    id_master = models.IntegerField(db_column='ID_MASTER')  # Field name made lowercase.
    date = models.DateTimeField(db_column='DATE')  # Field name made lowercase.
    nomer_zakaza = models.IntegerField(db_column='NOMER_ZAKAZA')  # Field name made lowercase.
    send_to_pastovschik = models.IntegerField(db_column='SEND_TO_PASTOVSCHIK')  # Field name made lowercase.
    send_from_skald = models.IntegerField(db_column='SEND_FROM_SKALD')  # Field name made lowercase.
    oprihodovona = models.IntegerField(db_column='OPRIHODOVONA')  # Field name made lowercase.
    mail_report = models.TextField(db_column='MAIL_REPORT')  # Field name made lowercase.
    coment = models.TextField(db_column='COMENT')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'zayavki'


class ZayavkiFromSklad(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    send_to_pastovschik = models.IntegerField(db_column='SEND_TO_PASTOVSCHIK', blank=True, null=True)  # Field name made lowercase.
    date = models.DateTimeField(db_column='DATE', blank=True, null=True)  # Field name made lowercase.
    nomer_zakaza = models.IntegerField(db_column='NOMER_ZAKAZA', blank=True, null=True)  # Field name made lowercase.
    id_key = models.IntegerField(db_column='ID_KEY', blank=True, null=True)  # Field name made lowercase.
    kol = models.IntegerField(db_column='KOL', blank=True, null=True)  # Field name made lowercase.
    oprihodovona = models.IntegerField(db_column='OPRIHODOVONA', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'zayavki_from_sklad'
