import base64
import json
from datetime import timedelta, datetime

import celery
from django.core import serializers
from django.db import transaction, IntegrityError
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.utils.formats import date_format
from sam_masters.services import XLS
from django.utils.decorators import method_decorator
from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic import TemplateView, RedirectView, ListView
from django.views.generic.edit import CreateView, DeleteView, UpdateView
from .forms import AuthenticationForm, ShopSelectForm, ProductAddForm, \
    SupplierForm, SupplierOrderForm
from django.urls import reverse, reverse_lazy
from django.db.models import Sum, F, Count
from django.db.models.expressions import RawSQL, Subquery, OuterRef, Value
from django.contrib import messages
from .models import Shop, User, ShopPassword, ShopStock, ProductRequest, \
    Product, GOOD, Order, AuthLog, ProductRequestItem, Supplier, SupplierOrder, \
    SupplierOrderItem, ProductRequestDocument, ShopUserAssign
from urllib.parse import urlencode
from django.utils.timezone import now, localtime
import secrets
import requests
import string
from django.http.response import HttpResponse, JsonResponse
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font
from urllib.parse import quote
from .serializers import ProductsRequestSerializer
import os
from django.conf import settings
from .constants import Group
from dateutil.relativedelta import relativedelta, MO
from django.db import connection

alphabet = string.ascii_uppercase + string.digits


def send_shop_sms(shop, message):
    url = 'https://userarea.sms-assistent.by/api/v1/send_sms/plain/?'
    query = {
        'user': 'SAM-MASTERS', 'password': 'HN2GDUdN',
        'recipient': shop.phone, 'message': message, 'sender': 'SAM-MASTERS'}
    res = requests.post(url + urlencode(query))
    # print()
    of = open(os.path.join(settings.BASE_DIR, 'sms-results.txt'), 'a')
    of.write('%s\t%s\n' % (res.status_code, res.text,))
    of.close()
    # return


@method_decorator(login_required, name="dispatch")
class HomeView(TemplateView):
    template_name = 'app/index.html'


class LoginView(LoginView):
    template_name = 'account/login.html'
    form_class = AuthenticationForm

    def get_initial(self):
        data = super().get_initial()
        shop_id = self.request.COOKIES.get('shop_id', None)
        if shop_id is not None:
            data['shop'] = shop_id
        return data

    def form_valid(self, form):
        # 1. Выполняем стандартную аутентификацию
        response = super().form_valid(form)

        # 2. Получаем аутентифицированного пользователя
        user = form.get_user()

        # 3. Логирование входа
        shop_id = self.request.COOKIES.get('shop_id')
        if shop_id:
            self.request.session['shop_id'] = shop_id
            current_time = localtime(now())
            today = current_time.date()

            if not AuthLog.objects.filter(
                    user=user,
                    shop_id=shop_id,
                    login_ts__date=today
            ).exists():
                AuthLog.objects.create(
                    user=user,
                    shop_id=shop_id,
                    login_ts=current_time,
                    logout_ts=None
                )

        # 4. Перенаправление на домашнюю страницу группы
        group_home_url = self.get_group_home_url(user)
        if group_home_url:
            return redirect(group_home_url)

        return response

    def get_group_home_url(self, user):
        """Возвращает URL домашней страницы для группы пользователя"""

        user_groups = list(user.groups.values_list('name', flat=True))

        for group in settings.GROUP_PRIORITY:
            if group in user_groups:
                return reverse(settings.HOME_PAGES_BY_GROUPS.get(group))

        return None


class LogoutView(LogoutView):
    def dispatch(self, request, *args, **kwargs):
        shop_id = request.session.get('shop_id')
        if request.user.is_authenticated and shop_id:
            current_time = localtime(now())  # Конвертируем в локальное время
            today = current_time.date()

            # Находим последнюю запись входа за сегодня
            log_entry = AuthLog.objects.filter(
                user=request.user,
                shop_id=shop_id,
                login_ts__date=today
            ).order_by('-login_ts').first()

            if log_entry:
                # Обновляем только время выхода
                log_entry.logout_ts = current_time
                log_entry.save()

        return super().dispatch(request, *args, **kwargs)


class SMSRedirectView(RedirectView):
    def get_redirect_url(self, *args, **kwargs):
        shop_id = self.request.COOKIES.get('shop_id', None)
        if not shop_id:
            messages.error(self.request, 'Укажите магазин')
            return reverse('account_login')
        else:
            shop = Shop.objects.get(id=shop_id)
            # user = shop.workers.get(usershopassign__date=now().date())
            # raise Exception(shop_id, now().date())
            try:
                assign = ShopUserAssign.objects.get(date=now().date(), shop_id=shop_id)
                # raise Exception(shop_id, now().date())
            except (User.DoesNotExist, ShopUserAssign.DoesNotExist, AttributeError):
                messages.error(self.request, 'Ошибка графика работы')
                return reverse('account_login')
            user = assign.user
            try:
                pwd = ShopPassword.objects.get(shop=shop, date=now().date())
            except ShopPassword.DoesNotExist:
                password = ''.join(secrets.choice(alphabet) for i in range(8))
                pwd = ShopPassword.objects.create(shop=shop, password=password,
                                                  date=now().date())
                user.set_password(password)
            message = 'Ваши пароль для входа в систему: %s' % (pwd.password,)
            send_shop_sms(shop, message)
            messages.success(self.request,
                             'Пароль отправлен на телефон магазина')
            return reverse('account_login')


class WorkScheduleView(TemplateView):
    template_name = 'app/work_schedule.html'


class WorkScheduleMasterView(TemplateView):
    template_name = 'app/work_schedule_master.html'


class ScheduleConfigView(TemplateView):
    template_name = 'app/schedule_config.html'


class StockView(TemplateView):
    template_name = 'app/stock.html'


def stock_report(request, pk):
    shop = Shop.objects.get(id=pk)
    qs = ShopStock.objects.filter(shop_id=pk).select_related(
        'product', 'product__group', 'shop'
    ).order_by('product__group__name', 'product__sku')
    ts = now()
    response = HttpResponse(content_type='application/vnd.ms-excel')
    filename = 'Остатки-%s-%s.xlsx' % (
        shop.name, ts.strftime('%Y.%m.%d-%H:%M:%S'))

    response['Content-Disposition'] = "attachment; filename*=utf-8''%s" \
                                      % (
                                          quote(filename, safe='/', encoding=None,
                                                errors=None),
                                      )
    # response['Content-Disposition'] = "attachment; filename*=UTF-8''REPORT.xlsx"
    col_headers = ['Группа', "Артикул", "Количество"]
    col_widths = [40, 40, 10]
    wb = Workbook()
    ws = wb.active
    for i, h in enumerate(col_headers):
        col_name = get_column_letter(i + 1)
        ws.column_dimensions[col_name].width = col_widths[i]
        key = '%s1' % (col_name,)
        ws[key].font = Font(bold=True)
    ws.append(col_headers)
    for x in qs:
        ws.append(
            [
                x.product.group.name,
                x.product.sku,
                x.in_stock
            ]
        )
    wb.save(response)
    return response


class ProductsView(TemplateView):
    template_name = 'app/products.html'

    def get_context_data(self, *args, **kwargs):
        ctx = super().get_context_data(*args, **kwargs)
        return ctx


class ProductsRequestView(TemplateView):
    template_name = 'app/products_request.html'

    def get_context_data(self, *args, **kwargs):
        ctx = super().get_context_data(*args, **kwargs)
        shop_id = self.request.session.get('shop_id', 1)
        sunday = now() + timedelta(days=(6 - now().date().weekday()) % 7)
        sunday = sunday.replace(hour=19, minute=15, second=0, microsecond=0)

        ctx['products_request'] = None

        doc = (
                ProductRequestDocument.objects.filter(
                    ts__lte=sunday,
                    ts__gte=sunday - timedelta(days=7),
                    shop_id=shop_id,
                ).first()
                or
                ProductRequestDocument.objects.create(
                    ts=now(),
                    shop_id=shop_id
                )
        )

        if doc:
            product_req = ProductRequest.objects.filter(document=doc, )
            if product_req:
                ser = ProductsRequestSerializer(instance=product_req.first())
                ctx['products_request'] = json.loads(json.dumps(ser.data))

        return ctx


class ProductAcceptView(TemplateView):
    template_name = 'app/product_accept.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        return ctx


class JobReportView(TemplateView):
    template_name = 'app/job_report.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        return ctx


class RequestAcceptListView(TemplateView):
    template_name = 'app/request_accept_list.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        return ctx


class ProductRequestReport(TemplateView):
    template_name = 'app/product_request_report.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        return ctx


class LoginControlView(TemplateView):
    template_name = 'app/login_control.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        return ctx


def set_shop(request):
    if not request.method == 'POST':
        raise
    form = ShopSelectForm(request.POST)
    if form.is_valid():
        request.session['shop_id'] = form.cleaned_data['shop'].id
        return redirect(request.GET.get('next', '/'))


class WorkersListView(TemplateView):
    template_name = 'app/workers_list.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        return ctx


class ShopsListView(TemplateView):
    template_name = 'app/shops_list.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        return ctx


class ReportCardView(TemplateView):
    template_name = 'app/report_card.html'


class ReportShopsView(TemplateView):
    template_name = 'app/report_shops.html'


class ReportWorkersView(TemplateView):
    template_name = 'app/report_workers.html'


class ProductsBalanceReport(TemplateView):
    template_name = 'app/products_balance_report.html'


class StorageAdminView(TemplateView):
    new_only = None
    to_storage = None
    template_name = 'app/storage_admin.html'

    def get_context_data(self, **kwargs):
        res = super().get_context_data(**kwargs)
        res['new_only'] = self.new_only
        res['to_storage'] = self.to_storage
        return res


class ProductAddView(ListView):
    context_object_name = 'products'
    model = Product
    queryset = Product.objects.filter(stock_only=True).order_by('sku')
    template_name = 'app/product_add.html'
    messages = []

    def post(self, request, *args, **kwargs):
        try:
            product_id = request.POST.get('product')
            quantity = request.POST.get('quantity')

            if not product_id or not quantity:
                messages.error(request, 'Не указан продукт или количество')
                return self.get(request, *args, **kwargs)

            try:
                quantity = int(quantity)
                if quantity <= 0:
                    messages.error(request, 'Количество должно быть положительным числом')
                    return self.get(request, *args, **kwargs)

                shop = Shop.objects.get(name="Склад")
                product = Product.objects.get(id=product_id)

                # Обновляем количество продукта
                product.stock_qty = (product.stock_qty or 0) + quantity
                product.save()

                # Обновляем или создаем запись на складе
                stock, created = ShopStock.objects.get_or_create(
                    shop=shop,
                    product=product,
                    defaults={'in_stock': quantity}
                )

                if not created:
                    stock.in_stock = (stock.in_stock or 0) + quantity
                    stock.save()

                messages.success(
                    request,
                    f'{quantity} единиц {product.sku} добавлено. Остаток: {product.stock_qty}'
                )

            except (Shop.DoesNotExist, Product.DoesNotExist):
                messages.error(request, 'Указанный продукт или склад не найдены')
            except ValueError:
                messages.error(request, 'Количество должно быть числом')

        except Exception as e:
            messages.error(request, f'Произошла ошибка: {str(e)}')

        return self.get(request, *args, **kwargs)


class RequestStatisticsView(ListView):
    context_object_name = 'products'
    model = ProductRequestItem
    template_name = 'app/request_statistics.html'

    def dispatch(self, request, *args, **kwargs):
        today = datetime.now()
        start_month = today.replace(day=1)
        self.start_date = start_month
        self.end_date = today
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        date_start = request.POST.get('date_start', None)
        date_end = request.POST.get('date_end', None)
        if date_start is not None and date_end is not None:
            self.start_date = datetime.strptime(date_start, "%d.%m.%Y")
            self.end_date = datetime.strptime(date_end, "%d.%m.%Y")
        return self.get(request, *args, **kwargs)

    def get_context_data(self, *args, **kwargs):
        context = super().get_context_data(*args, **kwargs)
        context['date_start'] = self.start_date.strftime("%d.%m.%Y")
        context['date_end'] = self.end_date.strftime("%d.%m.%Y")
        return context

    def get_queryset(self):
        # статистика заявок о поставщика
        return ProductRequestItem.objects.filter(item__stock_only=False).select_related("request", "item",
                                                                                        "item__group").filter(
            request__ts__gte=datetime.date(self.start_date),
            request__ts__lte=datetime.date(self.end_date)
        ).values("item__group__name", "item__sku").annotate(
            total=Sum("qty")).order_by("-total")


class OrderRequestView(ProductAddView):
    template_name = 'app/order_request.html'

    def get_queryset(self):
        qs = Product.objects.filter(stock_only=True).order_by('sku').select_related('group')
        return qs

    def post(self, request, *args, **kwargs):
        shop_id = request.POST.get("shop", None)
        products = request.POST.get("products", None)
        if all([shop_id, products, request.user]):
            shop = Shop.objects.get(id=shop_id)
            current_date = now().date()
            try:
                order = ProductRequest.objects.get(shop=shop, user=request.user,
                                                   ts__gte=current_date - timedelta(days=7))
            except ProductRequest.DoesNotExist:
                doc = ProductRequestDocument.objects.create(shop=shop, ts=now())

                order = ProductRequest.objects.create(shop=shop, user=request.user, ts=current_date,
                                                      document=doc)
            except ProductRequest.MultipleObjectsReturned:
                order = ProductRequest.objects.filter(shop=shop, user=request.user,
                                                      ts__gte=current_date - timedelta(days=7)
                                                      ).order_by('-id').first()

            for product_id, product in json.loads(products).items():
                ProductRequestItem.objects.create(
                    request=order,
                    item=Product.objects.get(id=product_id),
                    qty=product["quantity"]
                )
            return JsonResponse(
                {'success': True, 'order_id': order.document_id, 'shop': shop.name, 'shop_sort': shop.sort},
                status=201)
        return JsonResponse({'success': False}, status=400)


class StockOnDateView(ListView):
    context_object_name = 'products'
    template_name = 'app/stock_on_date.html'
    model = Product

    def dispatch(self, request, *args, **kwargs):
        self.from_date = datetime.now()
        self.workshops = Shop.objects.filter(name="Склад")
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        date_from = request.POST.get('date_from', None)
        workshops = request.POST.getlist('workshops', None)
        download = request.POST.get('download', None)
        if download is not None:
            values = [tuple(item.values()) for item in self.get_queryset()]
            xls = XLS(values, type="balance")
            title = f"Остатки на дату {date_from}"
            return HttpResponse(
                xls.get_balance(title),
                content_type='application/vnd.ms-excel',
                headers={
                    'Content-Disposition': f'attachment;filename=balance-{date_from}.xlsx'}
            )
        if workshops is not None:
            self.workshops = Shop.objects.filter(id__in=workshops).order_by('sort')
        if date_from is not None:
            self.from_date = datetime.strptime(date_from, "%d.%m.%Y")
        return self.get(request, *args, **kwargs)

    def get_context_data(self, *args, **kwargs):
        context = super().get_context_data(*args, **kwargs)
        context['date_from'] = self.from_date.strftime("%d.%m.%Y")
        context["selected_workshops"] = self.workshops
        context['workshops'] = Shop.objects.exclude(firm__isnull=True).order_by('sort', "-firm__name", "name")
        return context

    def get_queryset(self):
        ordered = Subquery(
            ProductRequestItem.objects
            .select_related("item__group_id", "request__shop_id", "item__group__name")
            .filter(
                item__group_id=OuterRef('product__group_id'),
                request__shop_id__in=self.workshops,
                request__ts__gte=datetime.date(self.from_date))
            .values("item__group_id")
            .annotate(total_ordered=Sum("qty"))
            .values("total_ordered")
        )

        qs = (
            ShopStock.objects
            .select_related("product__group_id", "product__group__name")
            .filter(product__type="G", shop_id__in=self.workshops)
            .values("product__group__name")
            .annotate(
                sub_total=Sum("in_stock"))
            .annotate(
                ordered=ordered)
            # .annotate(
            #    ordered=F(Coalesce("ordered", 0)) + F("su_total"))
            .order_by("product__group__name")
        )

        for group in qs:
            yield {
                "group_name": group["product__group__name"],
                "total": group["sub_total"] + (group["ordered"] or 0)
            }


class StockCurrentView(ListView):
    context_object_name = 'products'
    template_name = 'app/stock_current.html'
    model = Product
    workshop = None

    def dispatch(self, request, *args, **kwargs):
        first_shop_id = Shop.objects.get(name='Склад').id
        current_shop_id = request.GET.get('workshop', first_shop_id)
        self.workshop = Shop.objects.get(id=current_shop_id)
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        workshop = request.POST.get('workshop', None)
        download = request.POST.get('download', None)
        # print("WORKSHOP", workshop)
        if download is not None:
            values = [tuple(item.values()) for item in self.get_queryset()]
            xls = XLS(values, type="balance")
            title = f"Остатки "
            return HttpResponse(
                xls.get_balance(title),
                content_type='application/vnd.ms-excel',
                headers={
                    'Content-Disposition': f'attachment;filename=stock.xlsx'}
            )
        if workshop is not None:
            self.workshop = Shop.objects.get(id=workshop)

        if request.POST.get('save', None):
            data = []
            pids = request.POST.getlist('product_id', [])
            stock = request.POST.getlist('product_stock', [])
            for x in range(len(pids)):
                data.append([pids[x], stock[x], self.workshop.id])
            if len(data) and self.workshop.sort != 0:
                sql = 'INSERT INTO app_shopstock (product_id, in_stock, shop_id) VALUES {} ' \
                      'ON CONFLICT (product_id, shop_id) DO UPDATE SET in_stock=EXCLUDED.in_stock'
                fmt = ', '.join(['(%s, %s, %s)'] * len(data))
                sql = sql.format(fmt)
                values = []
                for x in data:
                    values += x
                cur = connection.cursor()
                cur.execute(sql, values)
            elif len(data) and self.workshop.sort == 0:
                for x in range(len(pids)):
                    data.append(ShopStock(product_id=pids[x], in_stock=stock[x], shop_id=self.workshop.id))
                ShopStock.objects.bulk_create(data, unique_fields=('product_id', 'shop_id'),
                                              update_fields=('in_stock',))
            messages.success('Остатки в мастерской %s - %s сохранены' % (self.workshop.sort, self.workshop.name,))
        return self.get(request, *args, **kwargs)

    def get_context_data(self, *args, **kwargs):
        context = super().get_context_data(*args, **kwargs)
        context["current_workshop"] = self.workshop
        context['workshops'] = Shop.objects.order_by('sort', "-firm__name", "name")
        return context

    def get_queryset(self):
        if self.workshop.sort > 0:
            return ShopStock.objects.select_related("product__group").filter(
                shop_id=self.workshop).order_by("product__group__name", "product__sku")
        return Product.objects.exclude(stock_qty=0).order_by('group__name', 'sku')


class RequestFromStockView(RequestStatisticsView):
    template_name = 'app/request_from_stock.html'
    model = ShopStock
    suppliers = None
    selected_suppliers = None
    orders = None

    def dispatch(self, request, *args, **kwargs):
        self.orders = []
        self.suppliers = Supplier.objects.order_by('name')
        self.selected_suppliers = Supplier.objects.filter(id=1)
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        selected_suppliers = request.POST.getlist('suppliers', None)
        if selected_suppliers is not None:
            self.selected_suppliers = Supplier.objects.filter(pk__in=selected_suppliers)
        else:
            self.selected_suppliers = Supplier.objects.filter(id=1)

        suppliers_ = request.POST.getlist('supplier', None)
        if suppliers_ is not None:
            self.orders = []
            for supplier_id in suppliers_:
                supplier = Supplier.objects.get(id=supplier_id)
                items = request.POST.getlist(
                    f'supplier[{supplier_id}][items]',
                    None
                )
                totals = request.POST.getlist(
                    f'supplier[{supplier_id}][qty]',
                    None
                )
                notes = request.POST.getlist(
                    f'supplier[{supplier_id}][note]',
                    None
                )
                if items and totals and len(items) == len(totals):
                    order = SupplierOrder.objects.create(
                        supplier=supplier,
                        ts=datetime.now()
                    )
                    for i, sku in enumerate(items):
                        SupplierOrderItem.objects.create(
                            order=order,
                            item=Product.objects.get(sku=sku),
                            qty=totals[i],
                            note=notes[i]
                        )
                self.orders.append({
                    "order": order,
                    "supplier": supplier
                })
        return super().post(request, *args, **kwargs)

    def get_context_data(self, *args, **kwargs):
        context = super().get_context_data(*args, **kwargs)
        context['suppliers'] = Supplier.objects.filter(is_active=True)
        context['selected_suppliers'] = self.selected_suppliers.values_list('id', flat=True)
        print(context['selected_suppliers'])
        context['orders'] = self.orders
        products = []
        qs = context['products'].filter(suppliers__id__in=[context['selected_suppliers'].values_list('id', flat=True)])
        print(qs.query)

        for p in qs:
            data = {
                'id': p.id,
                'group_name': p.group.name,
                'suppliers': json.dumps({s.id: s.name for s in p.suppliers.all()}),
                'sku': p.sku,
                "stock_qty": p.stock_qty,
                'note': None
            }
            products.append(data)

        context['products'] = products

        return context

    # def get_queryset(self):
    #     items = (
    #         ProductRequestItem.objects
    #         .select_related(
    #             "item__id",
    #             "item__group_id",
    #             "item__group__name",
    #             "item__suppliers")
    #         .filter(
    #             request__ts__gte=datetime.date(self.start_date),
    #             request__ts__lte=datetime.date(self.end_date),
    #             item__suppliers__in=self.suppliers)
    #         .values("item__id")
    #         .annotate(total_ordered=Sum("qty"))
    #         .values("item__id", "total_ordered")
    #     )
    #
    #     ordered = {item["item__id"]: item["total_ordered"] for item in items}
    #
    #     if not self.suppliers:
    #         self.suppliers = Supplier.objects.filter(is_active=True)
    #
    #     shop = Shop.objects.get(name="Склад")
    #
    #     products = (
    #         ShopStock.objects
    #         .select_related("shop", "product")
    #         .prefetch_related("product__suppliers")
    #         .filter(product__suppliers__in=self.suppliers, shop=shop, product__stock_only=True)
    #         .order_by('product__group__name', "product__sku")
    #         .distinct()
    #     )
    #
    #     for product in products:
    #         yield {
    #             "id": product.product.pk,
    #             "group_name": product.product.group.name,
    #             "suppliers": json.dumps({
    #                 supplier.id: supplier.name
    #                 for supplier in product.product.suppliers.all()}),
    #             "ordered": ordered.get(product.id, 0),
    #             "sku": product.product.sku,
    #             "stock_qty": product.product.stock_qty,
    #             'in_stock': product.in_stock
    #         }

    def get_queryset(self):
        qs = Product.objects.filter(stock_only=True).annotate(
            group_name=F('group__name')
        ).select_related('group').prefetch_related('suppliers').order_by('group__name', 'sku')
        return qs


class RequestsEquipView(TemplateView):
    from_suppliers = False
    template_name = 'app/storage_admin_requests_equip.html'

    def get_context_data(self, **kwargs):
        # print(self.from_suppliers)
        ctx = super().get_context_data(**kwargs)
        ctx['from_suppliers_js'] = json.dumps(self.from_suppliers)
        ctx['from_suppliers'] = self.from_suppliers
        return ctx


class SuppliersView(ListView):
    context_object_name = 'suppliers'
    template_name = 'app/suppliers.html'
    model = Supplier


class SupplierAddView(CreateView):
    context_object_name = 'supplier'
    form_class = SupplierForm
    template_name = 'app/supplier.html'
    model = Supplier
    success_url = reverse_lazy("suppliers")


class SupplierUpdateView(UpdateView):
    context_object_name = 'supplier'
    form_class = SupplierForm
    template_name = 'app/supplier.html'
    model = Supplier
    success_url = reverse_lazy("suppliers")


class SupplierDeleteView(DeleteView):
    model = Supplier
    success_url = reverse_lazy("suppliers")


class OrderRequestToSupplierView(ListView):
    context_object_name = 'orders'
    template_name = 'app/order-request-to-supplier.html'
    model = SupplierOrder

    def dispatch(self, request, *args, **kwargs):
        today = datetime.now()
        start_month = today.replace(day=1)
        self.start_date = start_month
        self.end_date = today
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        date_start = request.POST.get('date_start', None)
        date_end = request.POST.get('date_end', None)
        if date_start is not None and date_end is not None:
            self.start_date = datetime.strptime(date_start, "%d.%m.%Y")
            self.end_date = datetime.strptime(date_end, "%d.%m.%Y")
        return self.get(request, *args, **kwargs)

    def get_context_data(self, *args, **kwargs):
        context = super().get_context_data(*args, **kwargs)
        context['date_start'] = self.start_date.strftime("%d.%m.%Y")
        context['date_end'] = self.end_date.strftime("%d.%m.%Y")
        return context

    def get_queryset(self):
        return SupplierOrder.objects.select_related("supplier").filter(
            ts__gte=datetime.date(self.start_date),
            ts__lte=datetime.date(self.end_date)
        ).order_by("-id")
        # .values("item__group__name", "item__sku").annotate(
        # total=Sum("qty")).order_by("-total"))


class OrderRequestToSupplierEditView(UpdateView):
    context_object_name = 'order'
    form_class = SupplierOrderForm
    template_name = 'app/order-request-to-supplier-edit.html'
    model = SupplierOrder
    success_url = reverse_lazy("order-request-to-supplier")

    def dispatch(self, request, *args, **kwargs):
        self.notification = {
            "show": False,
            "type": "",
            "message": "",
        }
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        product_id = request.POST.get('product_id', None)
        quantity = request.POST.get('quantity', None)
        items_id = request.POST.getlist('items_id', None)
        items_qty = request.POST.getlist('items_qty', None)
        item_id = request.POST.get('item_id', None)
        download = request.POST.get('download', None)
        send = request.POST.get('send', None)
        confirmed = request.POST.get('confirmed', None)

        order = self.get_object()

        if item_id is not None:
            SupplierOrderItem.objects.filter(id=item_id).delete()

        if product_id is not None and quantity is not None:
            item = Product.objects.get(id=product_id)
            SupplierOrderItem.objects.update_or_create(
                order=order,
                item=item,
                qty=quantity
            )

        if items_id is not None and items_qty is not None:
            for item_id, qty in zip(items_id, items_qty):
                SupplierOrderItem.objects.filter(id=item_id).update(qty=qty)

        if download is not None or send is not None:
            values = (
                SupplierOrderItem
                .objects.select_related("item")
                .filter(order=order)
                .values_list("item__sku", "qty")
            )
            xls = XLS(values)
            for_supplier = f" для {order.supplier.name}" if order.supplier else ""
            title = f"Заявка №{order.id}{for_supplier} от {date_format(order.ts)}"

            if download is not None:
                return HttpResponse(
                    xls.get_file(title),
                    content_type='application/vnd.ms-excel',
                    headers={
                        'Content-Disposition': f'attachment;filename=order-{order.id}.xlsx'}
                )
            if send is not None:
                celery.current_app.send_task(
                    "app.tasks.send_order_to_supplier",
                    (
                        order.id,
                        base64.b64encode(xls.get_file(title)),
                        order.supplier.email,
                    ),
                )

        if confirmed is not None:
            self.notification["show"] = True
            try:
                shop = Shop.objects.get(name="Склад")
                with transaction.atomic():
                    order.confirmed = True
                    order.save()
                    for item_id, qty in zip(items_id, items_qty):
                        product = SupplierOrderItem.objects.get(id=item_id).item
                        stock, created = ShopStock.objects.get_or_create(shop=shop, product=product)
                        stock.in_stock = (stock.in_stock or 0) + int(qty)
                        stock.save()
                self.notification["type"] = "success"
                self.notification["message"] = "Остатки для склада успешно обновлены"
            except IntegrityError:
                self.notification["type"] = "danger"
                self.notification["message"] = "Ошибка синхронизации остатков"

        return self.get(request, *args, **kwargs)

    def get_context_data(self, *args, **kwargs):
        context = super().get_context_data(*args, **kwargs)
        context["items"] = SupplierOrderItem.objects.select_related("item").filter(order=self.get_object())
        context["products"] = Product.objects.filter(suppliers__in=[self.get_object().supplier]).order_by("sku")
        context["notification"] = self.notification
        return context


class StorageRefillReportView(TemplateView):
    template_name = 'app/report_storage_refill.html'


def robots_txt(request):
    return HttpResponse("User-agent: *\nDisallow: /", content_type="text/plain")
