import base64
import json
from lib2to3.fixes.fix_input import context
import re

import celery
from celery.bin.control import status
from django.db.models.functions import Coalesce
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.utils.formats import date_format
from openpyxl import Workbook
from openpyxl.utils import get_column_letter, column_index_from_string
from openpyxl.styles.borders import Border, Side
from openpyxl.worksheet.page import PageMargins
from openpyxl.styles import Font, Alignment, Color
from tempfile import NamedTemporaryFile
from django.http.response import FileResponse
import os
from django.conf import settings
from prompt_toolkit.shortcuts import confirm
from pyexpat.errors import messages
from rest_framework import viewsets, mixins
from rest_framework.decorators import permission_classes, action
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView
from rest_framework.renderers import BaseRenderer, JSONRenderer
from rest_framework.views import APIView
from rest_framework.response import Response

from app.serializers import (ProductSerializer, ShopSerializer, OrgClientSerializer, OrderSerializer, \
                             ProductAcceptSerializer, WasteSerializer, \
                             ProductRequestDocumentSerializer, UserSerializer, ProductCreateSerializer,
                             UserCreateSerializer,
                             KeyTypeEditSerializer, CitySerializer, PositionSerializer, ShopControlSerializer, \
                             ProductsRequestSerializer, ProductsRequestItemSerializer, SupplierOrderItemSerializer,
                             SupplierOrderSerializer)
from app.models import Product, Order, ShopUserAssign, Shop, User, UserShops, City, OrgClient, \
    ProductRequest, ProductRequestItem, Waste, ShopStock, ProductAccept, ProductRequestDocument, \
    KeyType, AuthLog, CARD, BANK, CACHE, Position, SupplierOrder, Supplier, UserShopAssign, SupplierOrderAccept, \
    SupplierOrderItem
from django.utils.timezone import now
from django.db.models import Sum, Q, F, Count
from django.db.models.expressions import RawSQL, Subquery, OuterRef
from django.db import connection, transaction
from decimal import Decimal, ROUND_HALF_UP
from datetime import timedelta, datetime
from functools import reduce
from operator import or_

from sam_masters.services import XLS
from .bl.permissions import IsAdminGroup
from .serializers import ShopReportSerializer
from openpyxl.cell.rich_text import TextBlock
from sam_masters.mail_sender import send_with_attachments
from openpyxl.cell.text import InlineFont
import locale
from openpyxl.styles.colors import Color
from openpyxl.styles import PatternFill
import sqlparse
from rest_framework.permissions import AllowAny, IsAuthenticated

blk = TextBlock
font_bold = InlineFont(b=True)
font_normal = InlineFont(b=False)
font_10 = Font('Calibri', size='10')
font_6 = Font('Calibri', size='6')
font_8 = Font('Calibri', size='8')
font_7 = Font('Calibri', size='8')
gray = c = Color(indexed=27)
locale.setlocale(locale.LC_ALL, 'ru_RU.UTF-8')


class CategoryProductsListAPIView(ListAPIView):
    serializer_class = ProductSerializer

    def get_queryset(self):
        cat_id = self.kwargs.get('category_id', 0)
        shop_id = self.request.session.get('shop_id', None)
        shop_only = self.request.query_params.get("shopOnly")
        category = KeyType.objects.get(id=cat_id)
        if shop_only:
            qs = Product.objects.filter(is_active=True, group__id=cat_id, shop_stock__shop_id=shop_id)
        else:
            qs = Product.objects.filter(is_active=True, group__id=cat_id)

        _type = self.request.GET.get('type', None)
        if _type in ['G', 'S']:
            qs = qs.filter(type=_type)
        return qs.order_by('sku')


class OrderView(APIView):
    def post(self, request, *args, **kwargs):
        data = request.data
        shop_id = self.request.session.get('shop_id', None)
        if data.get('paymentType', None) is None:
            return Response({'errors': ['payment_type']}, status=400)
        total_1 = 0
        total_2 = 0

        if int(data.get('quantity')) <= 0:
            return Response({'errors': ['quantity']}, status=400)
        product = data.get('item', None)
        if product is None:
            return Response({'errors': ['product']}, status=400)
        pid = product['id']
        try:
            product = Product.objects.get(id=pid)
            type = product.group.product_type
        except Product.DoesNotExist:
            return Response({'errors': ['product']}, status=400)
        price_type = data['priceType']
        price1 = price2 = 0

        # костыль для подсчета цен
        if price_type in ('S', 'D', 'D2'):
            suffix = '' if price_type == 'S' else '_d' if price_type == 'D' else '_d2'

            if type == 'S':
                price2 = getattr(product, f'price2{suffix}') or getattr(product, f'price1{suffix}')
                price1 = 0
            elif type == 'G':
                price1 = getattr(product, f'price1{suffix}') or getattr(product, f'price2{suffix}')
                price2 = 0

        total_1 += int(data['quantity']) * price1
        total_2 += int(data['quantity']) * price2
        worker_total = (total_1 + total_2) * product.group.percent / 100
        client = data.get('client', None)
        if client is not None:
            try:
                client = OrgClient.objects.get(id=client['id'])
            except OrgClient.DoesNotExist:
                return Response({'errors': ['client']}, status=400)
        order = Order.objects.create(
            client=client, product=product, price_type=price_type,
            price1=price1, price2=price2,
            worker_sub_total=worker_total, total1=total_1,
            total2=total_2, ts=now(), user=self.request.user,
            shop_id=shop_id, quantity=data['quantity'],
            payment_type=data.get('paymentType', None)
        )

        if product.service_id is None:
            stock = ShopStock.objects.get(product_id=product.id, shop_id=shop_id)

            # Уменьшаем количество только если товар (is_unlimited=False)
            if not product.group.is_unlimited:
                try:
                    stock.in_stock -= int(data['quantity'])
                except ValueError:
                    pass

                stock.save()
        return Response({'order': order.id})

    def delete(self, request, pk, *args, **kwargs):

        order = Order.objects.get(id=pk)
        stock = ShopStock.objects.get(product=order.product, shop=order.shop)
        wastes = Waste.objects.filter(order=order)
        bw = Order.objects.filter(waste_back_id=order.id)

        # возвращаем на склад
        stock.in_stock += order.quantity

        if bw.exists():
            # возвращаем на склад с учетом позиций брака/возврата при удалении главного ордера
            stock.in_stock -= bw.aggregate(total=Sum('quantity'))['total'] or 0
            bw.delete()

        if wastes.exists():
            wst = wastes.get()
            # возвращаем на склад при удалении ордера возврата/брака
            stock.in_stock -= (wst.back_qty + wst.waste_qty + order.quantity)
            stock.save()

        stock.save()
        order.delete()
        return Response('Ok')

    def put(self, request, pk, *args, **kwargs):
        try:
            order = Order.objects.get(id=pk)
            data = request.data

            if not any(key in data for key in ['waste', 'back', 'request']):
                return Response({'message': 'Не указан тип операции (waste/back/request)'}, status=400)

            def get_available_quantity(order):
                total_processed = Waste.objects.filter(
                    source_order=order
                ).aggregate(
                    total=Coalesce(Sum('waste_qty') + Sum('back_qty'), 0)
                )['total']
                return max(order.quantity - total_processed, 0)

            if 'waste' in data:
                try:
                    qty = int(data.get('waste', 0))
                    if qty <= 0:
                        return Response({'message': 'Количество брака должно быть больше 0'}, status=400)

                    available = get_available_quantity(order)
                    if qty > available:
                        return Response({
                            'message': f'Недостаточно товара для брака. Доступно: {available}',
                            'available': available
                        }, status=400)

                    self._create_waste_order(order, qty)
                    return Response('Ok')

                except ValueError:
                    return Response({'message': 'Неверное количество брака'}, status=400)

            elif 'back' in data:
                try:
                    qty = int(data.get('back', 0))
                    if qty <= 0:
                        return Response({'message': 'Количество возврата должно быть больше 0'}, status=400)

                    available = get_available_quantity(order)
                    if qty > available:
                        return Response({
                            'message': f'Недостаточно товара для возврата. Доступно: {available}',
                            'available': available
                        }, status=400)

                    self._create_return_order(order, qty)
                    return Response('Ok')

                except ValueError:
                    return Response({'message': 'Неверное количество возврата'}, status=400)

            elif 'request' in data:
                try:
                    qty = int(data.get('request', 0))
                    if qty <= 0:
                        return Response({'message': 'Количество заявки должно быть больше 0'}, status=400)

                    self._create_product_request(order, request.user, qty)
                    return Response('Ok')

                except ValueError:
                    return Response({'message': 'Неверное количество для заявки'}, status=400)

        except Order.DoesNotExist:
            return Response({'message': 'Заказ не найден'}, status=404)
        except Exception as e:
            return Response({'message': f'Ошибка сервера: {str(e)}'}, status=500)

    def _create_waste_order(self, order, qty):
        new_order = Order.objects.create(
            shop=order.shop,
            user=order.user,
            quantity=qty,
            product=order.product,
            price1=order.price1,
            price2=order.price2,
            price_type=order.price_type,
            client=order.client,
            total1=0,
            total2=0,
            worker_sub_total=0,
            payment_type=order.payment_type,
            waste_back_id=order.id,
        )
        waste = Waste.objects.create(
            order=new_order,
            source_order=order,  # Связь с исходным ордером
            ts=now(),
            waste_qty=qty
        )

        stock = ShopStock.objects.get(shop=order.shop, product=order.product)
        stock.in_stock += waste.waste_qty
        stock.save()

    def _create_return_order(self, order, qty):
        new_order = Order.objects.create(
            shop=order.shop,
            user=order.user,
            quantity=qty,
            product=order.product,
            price1=order.price1,
            price2=order.price2,
            price_type=order.price_type,
            client=order.client,
            total1=-order.price1 * qty,
            total2=-order.price2 * qty,
            worker_sub_total=-(order.price1 * qty + order.price2 * qty) * order.product.group.percent / 100,
            payment_type=order.payment_type,
            waste_back_id=order.id,
        )
        waste = Waste.objects.create(
            order=new_order,
            source_order=order,  # Связь с исходным ордером
            ts=now(),
            back_qty=qty,
            total1=order.price1 * qty,
            total2=order.price2 * qty
        )
        stock = ShopStock.objects.get(shop=order.shop, product=order.product)
        stock.in_stock += waste.back_qty
        stock.save()

    def _create_product_request(self, order, user, qty):
        sunday = now() + timedelta(days=(6 - now().date().weekday()) % 7)
        sunday = sunday.replace(hour=19, minute=15, second=0, microsecond=0)

        doc = ProductRequestDocument.objects.filter(
            ts__lte=sunday,
            ts__gte=sunday - timedelta(days=7),
            shop_id=order.shop_id,
        ).first() or ProductRequestDocument.objects.create(ts=now(), shop_id=order.shop_id)

        product_req = ProductRequest.objects.filter(document=doc).first() or ProductRequest.objects.create(
            ts=now(),
            shop=order.shop,
            user=user,
            document=doc,
        )

        item, created = ProductRequestItem.objects.get_or_create(request=product_req, item=order.product,
                                                                 defaults={'qty': qty},
                                                                 document=doc)
        if not created:
            item.qty += qty
            item.save()


class ReportView(APIView):
    dateFrom = None
    dateTo = None

    def get(self, request, *args, **kwargs):
        date_from = request.GET.get('dateFrom', datetime.now().date())
        date_to = request.GET.get('dateTo', datetime.now().date())

        self.dateTo = date_to
        self.dateFrom = date_from

        qs = (Order.objects.filter(ts__date__gte=date_from, ts__date__lte=date_to, product__isnull=False)
              .select_related('product', 'product__group', 'user')
              .annotate(waste_qty=Sum('waste__waste_qty'), back_qty=Sum('waste__back_qty')))

        area = request.GET.get('area', 'shop')
        if area == 'shop':
            qs = qs.filter(shop_id=request.session.get('shop_id'))
        elif area == 'user':
            qs = qs.filter(user=request.user)
        if request.GET.get('sort', None) is None:
            qs = qs.order_by('-ts')
        else:
            qs = qs.order_by(request.GET.get('sort', None))
        ser = OrderSerializer(qs, many=True)
        res = {
            'orders': ser.data,
            'workerTotal': Decimal(0),
            'cacheTotal1': Decimal(0),
            'cardTotal1': Decimal(0),
            'bankTotal1': Decimal(0),
            'cacheTotal2': Decimal(0),
            'cardTotal2': Decimal(0),
            'bankTotal2': Decimal(0),
            'total1': Decimal(0),
            'total2': Decimal(0),
            'serviceTotal': Decimal(0),
            'goodsTotal': Decimal(0),
            'items': []
        }
        cnt = 0
        for idx, item in enumerate(qs):
            res['total1'] += Decimal(item.total1)
            res['total2'] += Decimal(item.total2)
            res['goodsTotal'] += item.total1
            res['serviceTotal'] += item.total2
            res['workerTotal'] += Decimal(item.worker_sub_total)
            # res['orders'][idx]['price'] = Decimal()
            if item.payment_type == 'N':
                res['cacheTotal1'] += Decimal(item.total1)
                res['cacheTotal2'] += Decimal(item.total2)
            elif item.payment_type == 'B':
                res['bankTotal1'] += Decimal(item.total1)
                res['bankTotal2'] += Decimal(item.total2)
            elif item.payment_type == 'K':
                res['cardTotal1'] += Decimal(item.total1)
                res['cardTotal2'] += Decimal(item.total2)
            z = dict(OrderSerializer(instance=item).data)
            del z['waste']
            res['items'].append({
                'type': 'item',
                'item': z,
                'n': cnt
            })
            for w in item.waste.order_by('-ts'):
                ws = WasteSerializer(instance=w)
                res['items'].append(
                    {
                        'n': cnt,
                        'type': 'waste',
                        'item': ser.data[idx],
                        'waste': ws.data
                    }
                )
                cnt += 1
            cnt += 1

        keys = ['workerTotal',
                'cacheTotal1',
                'cardTotal1',
                'bankTotal1',
                'cacheTotal2',
                'cardTotal2',
                'bankTotal2',
                'total1',
                'total2',
                'serviceTotal',
                'goodsTotal']
        for k in keys:
            res[k] = float(res[k])

        if request.GET.get('export', None) == 'excel':
            return self.export_to_excel(res)
        return Response(res)

    def export_to_excel(self, report):
        def fd_(value):
            """Форматирует Decimal с 2 знаками после запятой"""
            if value is None:
                return ''
            try:
                return str(Decimal(value).quantize(Decimal('0.00'), rounding=ROUND_HALF_UP))
            except:
                return ''

        shop_name = report['orders'][0]['shop']['name'] if report['orders'] else "Отчет"
        current_date = datetime.now().strftime('%Y-%m-%d')

        wb = Workbook()
        ws = wb.active

        # Заголовок отчета
        title = f"Отчет по заказам с {self.dateFrom} по {self.dateTo} - {shop_name} - (сформирован {current_date})"
        ws['A1'].value = title
        ws['A1'].font = Font(bold=True, size=14)

        # Заголовки групп столбцов во 2-й строке
        ws.merge_cells('F2:G2')
        ws['F2'].value = "Услуги"
        ws['F2'].alignment = Alignment(horizontal='center')
        ws['F2'].font = Font(bold=True)

        ws.merge_cells('H2:I2')
        ws['H2'].value = "Продажи"
        ws['H2'].alignment = Alignment(horizontal='center')
        ws['H2'].font = Font(bold=True)

        ws['J2'].value = "З/П"
        ws['J2'].alignment = Alignment(horizontal='center')
        ws['J2'].font = Font(bold=True)

        # Заголовки столбцов в 3-й строке
        col_headers = ['№', 'Группа', 'Наименование', 'Вид оплаты', 'Кол-во', 'Цена', 'Сумма',
                       'Цена', 'Сумма', 'З/П', 'Мастер', 'Мастерская', 'Дата', 'Время']
        col_widths = [5, 35, 50, 15, 5, 8, 8, 8, 8, 7, 30, 45, 12, 10]

        # Настройка ширины столбцов
        for i, width in enumerate(col_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        # Настройка отступов страницы
        ws.page_margins = PageMargins(left=0.2, right=0.2, top=0.6, bottom=0.6, header=0.2, footer=0.3)

        # Стили для заголовков
        thin = Side(border_style="thin", color="000000")
        fill = PatternFill(fill_type='solid', start_color='00CCCCCC', end_color='00CCCCCC')
        border = Border(top=thin, left=thin, right=thin, bottom=thin)

        # Запись заголовков в 3-ю строку
        for col_num, header in enumerate(col_headers, 1):
            cell = ws.cell(row=3, column=col_num, value=header)
            cell.font = Font(size=10)
            cell.fill = fill
            cell.border = border

        PT = {
            "N": 'Наличные',
            "B": 'Безналичный',
            "K": 'Карточка',
        }

        # Запись данных заказов
        row_num = 4
        for idx, item in enumerate(report['orders']):
            waste = item['waste_qty']
            waste_ = f'\nБрак: {waste}' if waste is not None and int(waste) > 0 else ''
            back = item['back_qty']
            back_ = f'\nВозврат: {back}' if back is not None and int(back) > 0 else ''

            ws.cell(row=row_num, column=1, value=idx + 1)
            ws.cell(row=row_num, column=2, value=item['product']['group_name'])
            ws.cell(row=row_num, column=3, value=item['name'])
            ws.cell(row=row_num, column=4, value=PT.get(item['payment_type'], '') + waste_ + back_)
            ws.cell(row=row_num, column=5, value=item['quantity'])
            ws.cell(row=row_num, column=6,
                    value=fd_(item['price']) if item['type'] == 'S' and item['price'] != 0 else '')
            ws.cell(row=row_num, column=7,
                    value=fd_(item['total']) if item['type'] == 'S' and item['total'] != 0 else '')
            ws.cell(row=row_num, column=8,
                    value=fd_(item['price']) if item['type'] == 'G' and item['price'] != 0 else '')
            ws.cell(row=row_num, column=9,
                    value=fd_(item['total']) if item['type'] == 'G' and item['total'] != 0 else '')
            ws.cell(row=row_num, column=10,
                    value='' if Decimal(item['worker_sub_total']) == 0 else fd_(item['worker_sub_total']))
            ws.cell(row=row_num, column=11, value=item['user']['username'])
            ws.cell(row=row_num, column=12, value=item['shop']['name'])
            ws.cell(row=row_num, column=13, value=item['ts'].split('T')[0])
            ws.cell(row=row_num, column=14, value=item['ts'].split('T')[1].split('.')[0])

            # Применение стилей к строке
            for col_num in range(1, 15):
                ws.cell(row=row_num, column=col_num).font = Font(size=10)
                ws.cell(row=row_num, column=col_num).border = border
                ws.cell(row=row_num, column=col_num).alignment = Alignment(vertical='top', wrap_text=True)

            row_num += 1

        # Добавляем пустую строку перед итогами
        row_num += 1

        # Итоговые строки (убедимся, что они не попадают в объединенные ячейки)
        # Услуги - Наличные
        ws.cell(row=row_num, column=6, value="∑ нал").font = Font(bold=True)
        ws.cell(row=row_num, column=7,
                value=fd_(report['cacheTotal2']) if report['cacheTotal2'] != 0 else '').font = Font(bold=True)
        # Продажи - Наличные
        ws.cell(row=row_num, column=8, value="∑ нал").font = Font(bold=True)
        ws.cell(row=row_num, column=9,
                value=fd_(report['cacheTotal1']) if report['cacheTotal1'] != 0 else '').font = Font(bold=True)
        row_num += 1

        # Услуги - Карта
        ws.cell(row=row_num, column=6, value="∑ карта").font = Font(bold=True)
        ws.cell(row=row_num, column=7,
                value=fd_(report['cardTotal2']) if report['cardTotal2'] != 0 else '').font = Font(bold=True)
        # Продажи - Карта
        ws.cell(row=row_num, column=8, value="∑ карта").font = Font(bold=True)
        ws.cell(row=row_num, column=9,
                value=fd_(report['cardTotal1']) if report['cardTotal1'] != 0 else '').font = Font(bold=True)
        row_num += 1

        # Услуги - Безнал
        ws.cell(row=row_num, column=6, value="∑ безнал").font = Font(bold=True)
        ws.cell(row=row_num, column=7,
                value=fd_(report['bankTotal2']) if report['bankTotal2'] != 0 else '').font = Font(bold=True)
        # Продажи - Безнал
        ws.cell(row=row_num, column=8, value="∑ безнал").font = Font(bold=True)
        ws.cell(row=row_num, column=9,
                value=fd_(report['bankTotal1']) if report['bankTotal1'] != 0 else '').font = Font(bold=True)
        row_num += 1

        # Общие итоги
        ws.cell(row=row_num, column=6, value="Итого").font = Font(bold=True)
        ws.cell(row=row_num, column=7, value=fd_(report['total2']) if report['total2'] != 0 else '').font = Font(
            bold=True)
        ws.cell(row=row_num, column=8, value="Итого").font = Font(bold=True)
        ws.cell(row=row_num, column=9, value=fd_(report['total1']) if report['total1'] != 0 else '').font = Font(
            bold=True)
        ws.cell(row=row_num, column=10,
                value=fd_(report['workerTotal']) if report['workerTotal'] != 0 else '').font = Font(bold=True)
        row_num += 1

        # Всего
        ws.cell(row=row_num, column=6, value="Всего").font = Font(bold=True)
        ws.cell(row=row_num, column=7,
                value=fd_(report['total2'] + report['total1']) if (report['total2'] + report[
                    'total1']) != 0 else '').font = Font(bold=True)

        # Сохранение во временный файл
        with NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
            tmp_file_name = tmp_file.name
            wb.save(tmp_file_name)

        report_name = f"{shop_name}-{current_date}.xlsx"

        # Подготовка ответа
        response = JsonResponse({
            'filename': report_name,
            'file': base64.b64encode(open(tmp_file_name, 'rb').read()).decode('utf-8'),
        })

        response['X-File-Delete'] = tmp_file_name

        return response


class WorkScheduleView(APIView):
    _message = None

    def _check(self):
        default_shops = [
            {'id': -3, 'sort': 1000, 'sort_orders': 1000, 'name': 'больничный'},
            {'id': -2, 'sort': 1000, 'sort_orders': 1000, 'name': 'отпуск'},
            {'id': -1, 'sort': 1000, 'sort_orders': 1000, 'name': 'выходной'},
        ]

        for shop_data in default_shops:
            shop, created = Shop.objects.get_or_create(
                id=shop_data['id'],
                defaults={'name': shop_data['name']}
            )
            if not created:
                if shop.name != shop_data['name']:
                    shop.name = shop_data['name']
                    shop.save()

    def _date_range(self, request):
        date_from = request.GET.get('dateFrom', now().date().strftime('%Y-%m-%d'))
        date_from = datetime.strptime(date_from, '%Y-%m-%d')
        date_to = request.GET.get('dateTo', (now() + timedelta(days=7)).date().strftime('%Y-%m-%d'))
        date_to = datetime.strptime(date_to, '%Y-%m-%d')
        # Проверяем, чтобы диапазон дат не превышал один месяц
        if (date_to - date_from).days > 31:
            return Response({'message': "Диапазон дат не может превышать один месяц"})

        return date_from, date_to

    def get(self, request, *args, **kwargs):
        try:
            date_from, date_to = self._date_range(request)
        except ValidationError as e:
            return Response({'message': str(e)}, status=400)

        # Получаем параметры из запроса
        is_capital = request.GET.get('is_capital', None)
        city_id = request.GET.get('city_id', None)

        # Преобразуем is_capital в булево значение
        if is_capital is not None and is_capital != '':
            is_capital = is_capital.lower() == 'true'

        # Получаем диапазон дат
        date_from, date_to = self._date_range(request)
        current = date_from

        shops_query = Shop.objects.filter(schedule=True).order_by('sort').exclude(id__lte=0)
        if is_capital is not None:
            shops_query = shops_query.filter(city__is_capital=is_capital)
        if city_id:
            shops_query = shops_query.filter(city_id=city_id)

        shops = shops_query.all()

        # Формируем список дат
        dates = []
        while current <= date_to:
            _d = current.strftime('%d %b, %a')
            dates.append(
                {
                    'text': _d,
                    'dow': int(current.strftime('%w')),
                    'string': current.strftime('%Y-%m-%d')
                }
            )
            current += timedelta(days=1)

        # Фильтруем пользователей
        users_query = (User.objects
                       .exclude(is_superuser=True)
                       .filter(sort_schedule__isnull=False, is_active=True)
                       .distinct()
                       .order_by('username'))

        if is_capital is not None:
            users_query = users_query.filter(city__is_capital=is_capital)
        if city_id:
            users_query = users_query.filter(city_id=city_id)

        users = users_query.all()
        user_serializer = UserSerializer(users, many=True, context={'date_from': date_from, 'date_to': date_to})
        shop_serializer = ShopSerializer(shops, many=True)

        res = {
            'shop_x': {shop.id: {'id': shop.id, 'name': shop.name, 'sort': shop.sort} for shop in shops if
                       shop.schedule},
            'shops': shop_serializer.data,
            'dates': dates,
            'users': user_serializer.data,
            'users_x': {user['id']: user for user in user_serializer.data},
            'message': self._message
        }

        return Response(res)

    def post(self, request, *args, **kwargs):
        self._check()

        rows = request.data
        user_id = request.user.id
        user = User.objects.get(id=user_id)
        user_groups = user.groups.values_list('id', flat=True)

        if 2 not in user_groups:
            return Response({'message': 'Отсутствуют права на изменения графика'}, status=400)

        date_from, date_to = self._date_range(request)
        to_del = []

        # Удаляем записи, где shop_id равен None
        for x in rows:
            if x['shop_id'] is None:
                to_del.append(Q(user_id=x['user_id'], date=x['date']))

        if to_del:
            to_del = list(set(to_del))
            _qs = ShopUserAssign.objects.filter(reduce(or_, to_del))
            _qs.delete()

        objects_to_create = []
        for x in rows:
            if x['shop_id'] is not None:
                objects_to_create.append(
                    ShopUserAssign(
                        user_id=x['user_id'],
                        shop_id=x['shop_id'],
                        date=x['date']
                    )
                )

        with transaction.atomic():
            ShopUserAssign.objects.bulk_create(
                objects_to_create,
                update_conflicts=True,
                update_fields=['shop_id'],
                unique_fields=['user_id', 'date', 'shop_id']
            )

        self._message = 'Изменения сохранены'
        return self.get(request, *args, **kwargs)


class ShopStockAPIview(APIView):
    def get(self, request, pk, *args, show_all=True, **kwargs):
        shop = Shop.objects.get(id=pk)
        subquery = Subquery(
            ShopStock.objects
            .filter(shop_id=shop, product=OuterRef('id'))
            .values("in_stock")
        )

        return Response(
            Product.objects
            .prefetch_related("shop_stock", "group__name")
            .order_by('group__name', 'sku')
            .values('id', 'group', 'sku')
            .annotate(in_stock=Coalesce(Sum(subquery), 0))
            .annotate(group_name=F("group__name"))
            .filter(in_stock__gte=show_all)
            .order_by("group_name", "sku", "-in_stock")
        )

    def post(self, request, *args, **kwargs):
        rows = request.data
        show_all = None
        if isinstance(request.data, dict):
            show_all = request.data.get('show_all', None)
        if show_all is not None:
            return self.get(request, *args, show_all=show_all, **kwargs)
        else:
            values = []
            sql = 'INSERT INTO app_shopstock (shop_id, product_id, in_stock) VALUES {} ' \
                  'ON CONFLICT (shop_id, product_id) DO UPDATE SET in_stock=EXCLUDED.in_stock'
            fmt = ', '.join(['(%s, %s, %s)'] * len(rows))
            sql = sql.format(fmt)
            for x in rows:
                values += list(x.values())
            cur = connection.cursor()
            cur.execute(sql, values)
            cur.close()
            return self.get(request, *args, **kwargs)


class OrgClientSearchView(ListAPIView):
    def get_queryset(self):
        q = self.request.GET.get('q', None)
        if q is None:
            return OrgClient.objects.none()
        if len(q) < 4:
            return OrgClient.objects.none()
        return OrgClient.objects.filter(Q(name__icontains=q) | Q(unp__icontains=q))

    serializer_class = OrgClientSerializer


class ProductSearchView(ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = []

    def get_queryset(self):
        shop_id = self.request.session.get('shop_id')
        q = self.request.GET.get('q', '')
        if len(q) < 3:
            return []
        shop = Shop.objects.get(id=shop_id)
        if shop.sort != 0:
            product_ids = ShopStock.objects.filter(shop_id=shop_id).values_list('product_id', flat=True).distinct()
            qs = (Product.objects.filter(sku__icontains=q, is_active=True, id__in=product_ids)
                  .select_related('group')
                  .order_by('sku')
                  .distinct())
        else:
            qs = (Product.objects.filter(sku__icontains=q)
                  .select_related('group')
                  .order_by('sku')
                  .distinct())

        if self.request.GET.get('type', None) in ['G', 'S']:
            qs = qs.filter(type=self.request.GET.get('type', None))
        if 'stock' in self.request.GET:
            qs = qs.annotate(in_stock=RawSQL(
                'SELECT st.in_stock FROM app_shopstock AS st '
                'WHERE st.product_id=app_product.id AND st.shop_id=%s',
                (shop_id,)
            ),
                group_name=F('group__name'),
                shop_id=RawSQL('SELECT %s AS shop_id', (shop_id,)))
            if 'checkStock' in self.request.GET:
                qs = qs.filter(in_stock__gt=0)
        area = self.request.GET.get('area', None)
        if area in ['workspace', 'unprocessed']:
            qs = qs.filter(group__is_internal=False)
        elif area == 'storage':
            qs = qs.filter(stock_only=True)
        elif area == 'suppliers':
            qs = qs.filter(stock_only=False)
        print(qs.query)
        return qs


class ProductListEditView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = ProductSerializer

    def get(self, request, *args, **kwargs):
        res = super().get(request, *args, **kwargs)
        return res

    def get_queryset(self):
        cat_id = self.request.GET.get('cat_id', None)
        qs = Product.objects.order_by('group__name', 'sku')
        if cat_id is not None:
            qs = qs.filter(group_id=cat_id)
        return qs

    def post(self, request, *args, **kwargs):
        shop_id = self.request.session.get('shop_id', None)
        for x in request.data:
            pid = x.pop('id')
            in_stock = x['shop_stock']
            del x['shop_stock']
            del x['group_name']
            del x['is_discounted']
            del x['is_unlimited']
            Product.objects.filter(id=pid).update(**x)
            ShopStock.objects.update_or_create(shop_id=shop_id, product_id=pid, defaults={'in_stock': in_stock})

        return Response({'ok': True})

    def put(self, request, *args, **kwargs):
        data = {
            'sku': request.data.get('sku', None),
            'group': request.data.get('group', None, ),
            'price1': 0,
            'price1_d': 0,
            'price1_d2': 0,
            'price2': 0,
            'price2_d': 0,
            'price2_d2': 0,
            'type': request.data.get('type', None, ),
            'is_active': True

        }
        if data['type'] == 'S':
            data['price2'] = request.data.get('price', None, )
            data['price2_d'] = request.data.get('price_d', None, )
            data['price2_d2'] = request.data.get('price_d2', None, )
        elif data['type'] == 'G':
            data['price1'] = request.data.get('price', None, )
            data['price1_d'] = request.data.get('price_d', None, )
            data['price1_d2'] = request.data.get('price_d2', None, )
        ser = ProductCreateSerializer(data=data)
        if ser.is_valid():
            item = ser.save()

            stock = int(request.data.get('in_stock', '0'))
            if stock:
                shop_id = self.request.session.get('shop_id', None)
                ShopStock.objects.create(shop_id=shop_id, product_id=item.id, in_stock=stock)
            return Response({'id': item.id, 'ok': True})
        return Response({'ok': False, 'errors': ser.errors}, status=400)


class ProductsRequestView(APIView):
    def get(self, request, *args, **kwargs):
        shop_id = self.request.session.get('shop_id', 1)
        sunday = now() + timedelta(days=(6 - now().date().weekday()) % 7)
        sunday = sunday.replace(hour=19, minute=15, second=0, microsecond=0)

        doc = ProductRequestDocument.objects.filter(
            ts__lte=sunday,
            ts__gte=sunday - timedelta(days=7),
            shop_id=shop_id,
        ).order_by('items__item__sku')
        if doc:
            product_req = ProductRequest.objects.filter(document=doc.first())
            if product_req:
                ser = ProductsRequestSerializer(instance=product_req.first())
                return Response(ser.data)
        return Response({})

    def post(self, request, *args, **kwargs):
        data = request.data
        shop_id = self.request.session.get('shop_id')

        # Вычисляем следующее воскресенье в 19:15
        now = timezone.now()
        sunday = now + timedelta(days=(6 - now.weekday()) % 7)
        sunday = sunday.replace(hour=19, minute=15, second=0, microsecond=0)

        # Ищем или создаем запрос на продукты
        product_req = ProductRequest.objects.filter(
            ts__range=(sunday - timedelta(days=7), sunday),
            shop_id=shop_id,
        ).first()

        if not product_req:
            product_req = ProductRequest.objects.create(
                ts=now,
                shop_id=shop_id,
                user=request.user
            )

        # Ищем или создаем документ для запроса
        doc, created = ProductRequestDocument.objects.get_or_create(
            ts__range=(sunday - timedelta(days=7), sunday),
            shop_id=shop_id,
            defaults={'ts': now, 'shop_id': shop_id}
        )

        # Привязываем документ к запросу (важно делать это всегда, а не только при создании product_req)
        product_req.document = doc
        product_req.save()

        # Получаем текущие элементы заявки только если документ не только что создан
        current_items = []
        if not created:
            current_items = ProductRequestItem.objects.filter(
                document=doc,
            )

        # Собираем ID записей из отправленного запроса
        sent_item_record_ids = []
        if data and isinstance(data.get('items'), list):
            for item in filter(lambda x: x and isinstance(x, dict), data['items']):
                if 'id' in item:  # Если у элемента есть ID записи (не товара)
                    sent_item_record_ids.append(item['id'])

        # Удаляем элементы, которых нет в отправленном запросе (только если документ не новый)
        deleted_count = 0
        deleted_products = []
        if not created:
            for current_item in current_items:
                if current_item.id not in sent_item_record_ids:
                    deleted_products.append({
                        'id': current_item.id,
                        'sku': current_item.item.sku,
                        'qty': current_item.qty
                    })
                    current_item.delete()
                    deleted_count += 1

        # Обрабатываем товары из запроса
        if data and isinstance(data.get('items'), list):
            for item_data in data['items']:
                if not item_data or not isinstance(item_data, dict):
                    continue

                item_id = item_data.get('item', {}).get('id')
                if not item_id:
                    continue

                qty = item_data.get('qty', 0)
                comment = item_data.get('comment', '')

                if item_data.get('id'):
                    # Обновляем существующий элемент
                    try:
                        item = ProductRequestItem.objects.get(id=item_data['id'], document=doc)
                        item.qty = qty
                        item.comment = comment
                        item.save()
                    except ProductRequestItem.DoesNotExist:
                        continue
                else:
                    # Создаем новый элемент
                    try:
                        ProductRequestItem.objects.create(
                            item=Product.objects.get(id=item_id),
                            request=product_req,
                            qty=qty,
                            document=doc,
                            comment=comment
                        )
                    except Product.DoesNotExist:
                        continue

        # Помечаем запрос как созданный
        product_req.is_created = True
        product_req.save()

        # Сериализуем результат для ответа
        serializer = ProductRequestDocumentSerializer(
            doc,
            context={'request': request, 'shop_id': shop_id}
        )

        return Response({
            'success': True,
            'id': product_req.id,
            'data': serializer.data,
            'deleted_count': deleted_count,
            'deleted_products': deleted_products,
            'document_created': created  # Добавил информацию о создании документа
        })


class ProductRequestsListAPIView(APIView):
    def get(self, request, *args, **kwargs):
        date_from = request.GET.get('dateFrom', now().date())
        date_to = request.GET.get('dateTo', now().date())
        shop_id = self.request.session.get('shop_id', None)
        shop = Shop.objects.get(id=shop_id)
        qs = ProductRequestDocument.objects.filter(ts__date__gte=date_from, ts__date__lte=date_to) \
            .prefetch_related('items', 'items__item', 'items__item__shop_stock', 'items__item__group') \
            .order_by('-ts')
        if shop.sort > 0:
            qs = qs.filter(shop_id=shop_id)

        ser = ProductRequestDocumentSerializer(qs, many=True,
                                               context={'request': request, 'shop_id': shop_id})
        data = json.loads(json.dumps(ser.data))
        for r in data:
            c = 1
            r['items'] = []
            for x in r['product_requests']:
                # print(x['items'][0])
                # x['items'] = sorted(x['items'], key=lambda d: (d['item']['group_name'], d['item']['sku'],))
                for z in x['items']:
                    z['number'] = c
                    c += 1
                    r['items'].append(z)
            r['items'] = sorted(r['items'], key=lambda d: (d['item']['group_name'], d['item']['sku'],))
        return Response(data)

    def post(self, request, *args, **kwargs):
        doc = ProductRequestDocument.objects.get(id=request.data['request'])
        if doc.is_equipped is False:
            return Response({'message': 'Заявка еще не сформирована!'}, status=400)
        if doc.accepted_at:
            return Response({'message': 'Заявка уже оприходована'}, status=400)
        shop_id = int(self.request.session.get('shop_id', None))
        if doc.shop_id != shop_id:
            return Response({'message': 'Incorrect shop %s' % (shop_id,)}, status=400)

        for x in request.data['items']:
            item = ProductRequestItem.objects.get(id=x['id'])
            item.qty = int(x['accepted_qty'])
            item.save()
            sr = ShopStock.objects.get_or_create(shop_id=shop_id, product=item.item,
                                                 defaults={'in_stock': 0})[0]
            sr.in_stock += x['accepted_qty']
            sr.save()
        doc.accepted_at = now()
        doc.accepted_by = request.user
        doc.save()
        return Response({'message': 'Заявка оприходована'}, status=200)

    @permission_classes([IsAuthenticated, ])
    def delete(self, request, pk, *args, **kwargs):
        item = ProductRequestItem.objects.get(id=pk)
        doc = item.document
        if doc.accepted_by and 'Администраторы' not in request.user.get_group_names():
            return Response({'message': 'Нельзя внести изменения в приходованную заявку!'}, status=400)

        item.delete()
        return Response({'result': 'Ok'})

    @permission_classes([IsAuthenticated, ])
    def put(self, request, *args, **kwargs):
        try:
            doc = ProductRequestDocument.objects.prefetch_related("product_requests").get(id=request.data['request'])

            if doc.accepted_by and 'Администраторы' not in request.user.get_group_names():
                return Response({'message': 'Нельзя внести изменения в приходованную заявку!'}, status=400)

            shop_id = int(self.request.session.get('shop_id', None))

            # Проверяем, что все количества положительные
            for item in request.data['items']:
                if int(item['qty']) < 0:
                    return Response({'message': 'Количество не может быть отрицательным!'}, status=400)

            # Группируем товары по ID для обновления
            product_items = {}
            for item in request.data['items']:
                qty = int(item['qty'])
                if item["id"] in product_items:
                    product_items[item["id"]]["qty"] += qty
                else:
                    product_items[item["id"]] = {}
                    product_items[item["id"]]["qty"] = qty
                product_items[item["id"]]["comment"] = item.get("comment", "")

            # Обновляем товары в базе данных
            for item_id, value in product_items.items():
                (
                    ProductRequestItem.objects
                    .filter(id=item_id)
                    .update(qty=value["qty"], comment=value["comment"])
                )

            return Response({'message': 'Сохранено', 'result': True}, status=200)

        except ProductRequestDocument.DoesNotExist:
            return Response({'message': 'Документ не найден!'}, status=404)
        except KeyError as e:
            return Response({'message': f'Отсутствует обязательное поле: {str(e)}'}, status=400)
        except Exception as e:
            return Response({'message': f'Произошла ошибка: {str(e)}'}, status=500)


class ProductRequestItemView(APIView):
    def put(self, request, pk, *args, **kwargs):
        row = ProductRequestItem.objects.get(id=pk)
        doc = row.document

        if doc.accepted_by:
            return Response({'message': 'Нельзя внести изменения в приходованную заявку!'}, status=400)

        try:
            row.qty = int(request.data.get('qty', None))
            row.comment = str(request.data.get('comment', ' '))
        except ValueError:
            return Response({'result': 'error'}, status=400)
        row.save()
        return Response({'result': 'Ok'})


class ProductAcceptListView(APIView):
    def get(self, request, *args, **kwargs):
        date_from = request.GET.get('dateFrom', now().date())
        date_to = request.GET.get('dateTo', now().date())
        shop_id = int(self.request.session.get('shop_id', None))
        qs = ProductAccept.objects.filter(
            shop_id=shop_id, ts__date__lte=date_to, ts__gte=date_from
        ).exclude(product__isnull=True).order_by('-ts')
        # ser = ProductAcceptSerializer(qs, many=True)

        res = {}
        for x in qs:
            _k = x.ts.strftime('%Y.%m.%d')
            if _k not in res:
                res[_k] = []
            ser = ProductAcceptSerializer(instance=x)
            res[_k].append(ser.data)
        data = []
        for k in res:
            data.append(
                {
                    'date': k,
                    'items': res[k]
                }
            )
        return Response(data)


class ProductAcceptAPIView(APIView):
    def post(self, request, *args, **kwargs):
        shop_id = self.request.session.get('shop_id', None)
        for x in request.data:
            z = ProductAccept.objects.create(
                user=request.user,
                shop_id=shop_id,
                ts=now(),
                product_id=x['id'],
                qty=x['qty']
            )
            sr = ShopStock.objects.get_or_create(
                shop_id=shop_id, product_id=z.product_id, defaults={'in_stock': 0})[0]
            sr.in_stock += int(z.qty)
            sr.save()
        return Response({'result': 'Ok'})


class LoginControlView(APIView):
    def get(self, request, *args, **kwargs):
        dt = request.GET.get('date', now().strftime('%Y-%m-%d'))

        shops = Shop.objects.filter(id__gt=0, schedule=True).exclude(sort=0).order_by('sort')

        assignments = ShopUserAssign.objects.filter(date=dt).select_related('user')
        auth_logs = AuthLog.objects.filter(login_ts__date=dt).select_related('user')

        assign_x = {su.shop_id: su for su in assignments}
        login_x = {log.shop_id: log for log in auth_logs}

        serializer = ShopControlSerializer(
            shops,
            many=True,
            context={
                'assign_x': assign_x,
                'login_x': login_x,
                'request': request
            }
        )
        res = sorted(serializer.data, key=lambda x: x['delta'])
        return Response(res)


class ShopListAPIView(APIView):
    def get(self, request, *args, **kwargs):
        qs = Shop.objects.filter(id__gt=0).order_by('sort')
        is_capital = request.query_params.get('is_capital', None)
        city = request.query_params.get('city', None)
        if is_capital:
            qs = qs.filter(city__is_capital=is_capital.lower() in ['true', '1'])
        if city:
            qs = qs.filter(city_id=int(city))

        ser = ShopSerializer(qs, many=True)
        return Response(ser.data)

    def post(self, request, *args, **kwargs):
        errors = []
        for x in request.data:
            shop = Shop.objects.get(id=x['id'])
            ser = ShopSerializer(data=x, instance=shop, partial=True)
            if ser.is_valid(raise_exception=False):
                ser.save()
            else:
                errors.append({'id': x['id'], 'errors': ser.errors})
        if len(errors) == 0:
            return Response({'success': True})
        return Response(errors, status=400)

    def put(self, request, *args, **kwargs):
        data = request.data
        new_city = data.get('new_city', None)
        if new_city is not None:
            new_city = City.objects.create(name=new_city)
            data['city'] = new_city.id
        del data['new_city']
        ser = ShopSerializer(data=data)
        if ser.is_valid():
            s = ser.save()
            return Response({'id': s.id})
        return Response({'errors': ser.errors})


class UserListAPIView(APIView):
    def get(self, request, *args, **kwargs):
        qs = User.objects.exclude(is_superuser=True).order_by('username')
        if request.GET.get('task') != 'edit':
            qs = qs.filter(sort_schedule__isnull=False)
        if request.GET.get('task', None) == 'schedule-config':
            qs = User.objects.exclude(is_superuser=True).order_by('sort_schedule', 'username')
        is_capital = request.GET.get('is_capital', None)
        if is_capital is not None and is_capital != '':
            is_capital = is_capital.lower() == 'true'
            qs = qs.filter(Q(city__is_capital=is_capital)).distinct()
        else:
            qs = qs.distinct()

        filter_state = request.GET.get('state', None)
        if filter_state == '1':
            qs = qs.filter(is_active=True)
        elif filter_state == '2':
            qs = qs.filter(is_active=False)
        ser = UserSerializer(qs, many=True)
        return Response(ser.data)

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        data = request.data

        if isinstance(data, dict):
            data = [data]

        try:
            updated_users = []
            for user_data in data:
                user_id = user_data.get('id')
                if not user_id:
                    raise ValueError("Отсутствует ID пользователя")

                user = User.objects.get(id=user_id)

                user_serializer = UserSerializer(user, data=user_data, partial=True)
                if not user_serializer.is_valid():
                    raise ValueError(f"Ошибка валидации данных пользователя {user_id}: {user_serializer.errors}")

                user_serializer.save()

                shops = list(set(user_data.get('shops', [])))  # Удаляем дубликаты

                existing_shops = set(UserShops.objects.filter(user=user).values_list('shop_id', flat=True))
                if shops:
                    new_shops = set(shops) - existing_shops
                    new_user_shops = [UserShops(user=user, shop_id=shop_id) for shop_id in new_shops]
                    UserShops.objects.bulk_create(new_user_shops, ignore_conflicts=True)
                    UserShops.objects.filter(user=user).exclude(shop_id__in=shops).delete()
                else:
                    # Если shops пуст, удаляем все связанные мастерские
                    UserShops.objects.filter(user=user).delete()

                updated_users.append(user_serializer.data)

            return Response({'ok': True, 'updated_users': updated_users})

        except User.DoesNotExist:
            return Response({'error': f'Пользователь с ID {user_id} не найден'}, status=404)
        except ValueError as e:
            return Response({'error': str(e)}, status=400)
        except Exception as e:
            return Response({'error': f"Произошла ошибка: {str(e)}"}, status=500)

    def put(self, request, *args, **kwargs):
        ser = UserCreateSerializer(data=request.data)
        if ser.is_valid():
            item = ser.save()
            return Response({'success': True, 'id': item.id})

    def delete(self, request, pk, *args, **kwargs):
        try:
            user = User.objects.get(pk=pk)

            related_tables = [
                ('AuthLog', AuthLog.objects.filter(user=user)),
                ('UserShops', UserShops.objects.filter(user=user)),
                ('UserShopAssign', UserShopAssign.objects.filter(user=user)),
                ('ShopUserAssign', ShopUserAssign.objects.filter(user=user)),
                ('Order', Order.objects.filter(user=user)),
                ('ProductRequest', ProductRequest.objects.filter(user=user)),
                ('ProductAccept', ProductAccept.objects.filter(user=user)),
                ('SupplierOrderAccept', SupplierOrderAccept.objects.filter(accepted_by=user)),
            ]

            related_data = []
            for model_name, queryset in related_tables:
                count = queryset.count()
                if count > 0:
                    related_data.append(f"{model_name}: {count} записей")

            if related_data:
                return Response({
                    'message': f'Обнаружены связанные данные: {related_data}. Удалите сначала связанные данные или измените их связи'
                }, status=400)

            user.delete()
            return Response({'message': 'Пользователь удален'}, status=204)

        except User.DoesNotExist:
            return Response({'message': 'Пользователь не найден'}, status=404)


class UserSortView(APIView):
    def post(self, request, *args, **kwargs):
        data = []
        values = []
        for x in request.data:
            data.append([x['id'], x['sort_schedule']])
        if len(data) > 0:
            sql = 'UPDATE app_user AS u SET sort_schedule=u2.sort_schedule ' \
                  'FROM (VALUES {}) AS u2 (id, sort_schedule) WHERE u.id=u2.id'

            fmt = ',\n'.join(['(%s, %s)'] * len(data))
            sql = sql.format(fmt)
            for x in data:
                values += x
            cur = connection.cursor()
            # print(cur.mogrify(sql, values).decode())
            cur.execute(sql, values)
        return Response({'ok': True})


class ReportCardsView(APIView):
    def get(self, request, *args, **kwargs):

        date_from = request.GET.get('dateFrom', now().date().strftime('%Y-%m-%d'))
        date_from = datetime.strptime(date_from, '%Y-%m-%d')
        city_id = request.GET.get('city', None)
        date_to = request.GET.get('dateTo', now().date().strftime('%Y-%m-%d'))
        date_to = datetime.strptime(date_to, '%Y-%m-%d')
        if request.GET.get('report', None) == 'excel':
            return self.download_report(date_from, date_to, city_id)
        return Response(
            self.get_data(date_from, date_to, city_id)
        )

    def get_data(self, date_from, date_to, city_id):
        days = []
        current = date_from
        while current <= date_to:
            days.append(current.strftime('%Y-%m-%d'))
            current += timedelta(days=1)
        qs = AuthLog.objects.filter(
            login_ts__date__gte=date_from, login_ts__date__lte=date_to, user__show_report=True,
        ).select_related('shop', 'user', ).order_by('user', 'login_ts')
        # print(qs.count(), User.objects.order_by('username').count())
        users_x = {u.id: u for u in User.objects.filter(show_report=True).order_by('username')}
        shops_x = {s.id: s for s in Shop.objects.all()}
        users_qs = User.objects.filter(show_report=True).order_by('username').select_related('position', 'firm')
        if city_id is not None:
            users_qs = users_qs.filter(shops__city_id=city_id).distinct()
            qs = qs.filter(user__shops__city_id=city_id).distinct()
        res = {u.id: {
            'id': u.id,
            'username': u.username,
            'firm_name': u.firm.name if u.firm is not None else None,
            'duty': u.position.name if u.position is not None else None,
            'data': {
                _: {
                    'login_ts': None,
                    'logout_ts': None,
                    'duration': 0,
                    'processed': False
                } for _ in days
            },
            'total_days': 0,
            'total_hours': 0,
            'total_seconds': 0
        } for u in users_qs}
        for x in qs:
            if x.login_ts is None:
                continue
            dt = x.login_ts.strftime('%Y-%m-%d')
            res[x.user_id]['data'][dt]['login_ts'] = x.login_ts
            if x.logout_ts is not None:
                logout_ts = x.logout_ts
            else:
                logout_ts = x.login_ts.replace(
                    hour=x.shop.time_off.hour, minute=x.shop.time_off.minute,
                    second=x.shop.time_off.second
                )
            if res[x.user_id]['data'][dt]['processed']:
                continue
            res[x.user_id]['data'][dt]['logout_ts'] = logout_ts
            res[x.user_id]['data'][dt]['duration'] = 11 * 3600
            res[x.user_id]['total_days'] += 1
            res[x.user_id]['total_seconds'] += 11 * 3600
            res[x.user_id]['data'][dt]['processed'] = True
        for k in res:
            res[k]['total_hours'] = res[k]['total_seconds'] // 3600
        return {
            'users': list(res.values()),
            'days': [_.split('-')[-1] for _ in days]
        }

    def download_report(self, date_from, date_to, city_id):
        data = self.get_data(date_from, date_to, city_id)
        if city_id is None:
            city_name = 'Все города'
        else:
            city = City.objects.get(id=city_id)
            city_name = city.name

        wb = Workbook()
        ws = wb.active
        ws.cell(column=column_index_from_string('V'), row=1).value = 'УТВЕРЖДАЮ'
        ws.cell(column=column_index_from_string('V'), row=2).value = \
            'Директор ЧУП "САМ-МАСТЕРС"_____________А.А.Шаповал'
        ws.cell(column=column_index_from_string('V'), row=3).value = 'г. %s' % (city_name,)
        ws.cell(column=1, row=5).value = 'Табель работы с %s по %s' \
                                         % (date_from.strftime('%Y.%m.%d'), date_to.strftime('%Y.%m.%d'))
        ws.cell(column=1, row=6).value = '№'
        ws.cell(column=2, row=6).value = 'ФИО'
        ws.cell(column=3, row=6).value = 'Должность'
        for i, d in enumerate(data['days']):
            ws.cell(column=4 + i, row=6).value = d
        ws.column_dimensions['A'].width = 3
        ws.column_dimensions['B'].width = 35
        ws.column_dimensions['C'].width = 16.9
        for i, d in enumerate(data['days']):
            col = get_column_letter(i + 4)
            ws.column_dimensions[col].width = 3
        n = 1
        i += 1
        col = get_column_letter(i + 4)
        ws.column_dimensions[col].width = 10
        ws.cell(column=i + 4, row=6).value = 'Итого часов'
        ws.cell(column=i + 5, row=6).value = 'Итого дней'

        total_hours = 0
        total_days = 0
        for u in data['users']:
            ws.cell(column=1, row=6 + n).value = n
            ws.cell(column=2, row=6 + n).value = u['username']
            ws.cell(column=3, row=6 + n).value = u['duty']
            for j, z in enumerate(u['data']):
                hours = u['data'][z]['duration'] / 3600
                if hours != 0:
                    ws.cell(column=4 + j, row=6 + n).value = u['data'][z]['duration'] / 3600
                else:
                    ws.cell(column=4 + j, row=6 + n).value = 'В'
            ws.cell(column=5 + j, row=6 + n).value = u['total_hours']
            ws.cell(column=6 + j, row=6 + n).value = u['total_days']
            total_hours += u['total_hours']
            total_days += u['total_days']
            n += 1
        ws.cell(column=6 + j - 1, row=6 + n).value = total_hours
        ws.cell(column=6 + j, row=6 + n).value = total_days
        ws.cell(column=2, row=6 + n).value = "Итого:"

        for r in range(1, 4):
            ws.merge_cells(
                start_row=r, start_column=column_index_from_string('V'),
                end_row=r, end_column=6 + j
            )

        ws.set_printer_settings(ws.PAPERSIZE_A4, ws.ORIENTATION_LANDSCAPE)
        ws.page_setup.fitToWidth = True
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToHeight = False
        page_margins = PageMargins(left=0.2, right=0.2, top=0.6, bottom=0.6,
                                   header=0.2, footer=0.3)
        ws.page_margins = page_margins

        all_border = Border(left=Side(style='thin'), right=Side(style='thin'),
                            top=Side(style='thin'), bottom=Side(style='thin'))
        bottom_border = Border(left=Side(style='thin'), right=Side(style='thin'),
                               top=Side(style='thin'))
        font_style = Font(size="10")

        for r in range(6, 6 + n):
            for c in range(1, 6 + j + 1):
                ws.cell(row=r, column=c).border = all_border
                ws.cell(row=r, column=c).font = font_style

        for c in range(1, 6 + j + 1):
            ws.cell(row=6 + n, column=c).border = bottom_border
            ws.cell(row=6 + n, column=c).font = font_style

        tmp_file = NamedTemporaryFile()
        tmp_file.close()
        wb.save(tmp_file.name)
        report_name = 'Табель.%s.%s-%s.xlsx' % (city_name, date_from.strftime('%Y.%m.%d'), date_to.strftime('%Y.%m.%d'))
        fp = open(tmp_file.name, 'rb')
        resp = FileResponse(fp, as_attachment=True, filename=report_name)
        os.remove(tmp_file.name)
        return resp


class ReportWorkersView(APIView):
    date_from = None
    date_to = None

    def get_data(self, request):
        date_from = request.GET.get('dateFrom', now().date().strftime('%Y-%m-%d'))
        date_from = datetime.strptime(date_from, '%Y-%m-%d')
        date_to = request.GET.get('dateTo', now().date().strftime('%Y-%m-%d'))
        date_to = datetime.strptime(date_to, '%Y-%m-%d')
        self.date_from = date_from
        date_kwargs = {
            'order__ts__date__gte': date_from,
            'order__ts__date__lte': date_to,
        }
        self.date_to = date_to

        wid = request.GET.get('workers', '').split(',')
        # print(workers.query)
        workers = User.objects.filter(
            id__in=wid
        ).annotate(
            sub_total=F('order__total1') + F('order__total2')
        ).annotate(
            cache=Sum('sub_total', filter=Q(order__payment_type=CACHE, **date_kwargs)),
            bank=Sum('sub_total', filter=Q(order__payment_type=BANK, **date_kwargs)),
            card=Sum('sub_total', filter=Q(order__payment_type=CARD, **date_kwargs)),
            total=Sum('sub_total', filter=Q(**date_kwargs)),
            salary=Sum('order__worker_sub_total', filter=Q(**date_kwargs)),
            days=Count('order__ts__date', filter=Q(**date_kwargs), distinct=True)
        ).distinct().order_by('username')
        res = workers.values('id', 'username', 'total', 'cache', 'card', 'bank', 'days', 'salary')
        return res

    def get(self, request, *args, **kwargs):
        if request.GET.get('report', None) == 'excel':
            return self.create_report(request)
        res = self.get_data(request)
        # print(res.query)
        keys = ['total', 'cache', 'card', 'bank', 'salary']

        for x in res:
            for k in keys:
                if x[k] is None:
                    x[k] = 0
                x[k] = '%.2f' % x[k]
            if x['days'] is None:
                x['days'] = 0
        return Response(res)

    # noinspection DuplicatedCode
    def create_report(self, request):
        data = self.get_data(request)
        col_headers = ['№', 'ФИО', 'Наличные', 'Безнал', 'Карточка', 'Итого', 'Зарплата', 'Проработал дней']
        col_widths = [5, 40, 12, 12, 12, 12, 12, 12, 12]
        wb = Workbook()
        ws = wb.active
        keys = ['cache', 'bank', 'card', 'total', 'salary', 'days']
        alignment = ws.cell(1, 1).alignment.copy()
        alignment.wrapText = True
        ws.row_dimensions[1].height = 32
        bold = Font(name='Calibri', bold=True)
        for i, x in enumerate(col_headers):
            ws.cell(1, i + 1).value = x
            ws.cell(1, i + 1).font = bold
            ws.column_dimensions[get_column_letter(i + 1)].width = col_widths[i]
            ws.cell(1, i + 1).alignment = alignment
        n = 2
        totals = {_: 0 for _ in keys}
        for x in data:
            ws.cell(n, 1).value = n - 1
            ws.cell(n, 2).value = x['username']
            # total = 0
            if x['cache'] is not None and x['cache'] > 0:
                print(x)
            for i, k in enumerate(keys):
                val = x[k] if x[k] is not None else 0
                totals[k] += val
                ws.cell(n, i + 3).value = val
                if i < len(keys) - 1:
                    ws.cell(n, i + 3).number_format = '0.00'
            n += 1
        ws.cell(n, 2).font = bold
        ws.cell(n, 2).value = 'Итого:'
        for i, k in enumerate(keys):
            ws.cell(n, i + 2).value = totals[k]
            if i < len(keys) - 1:
                ws.cell(n, i + 2).number_format = '0.00'

        top_border = Border(top=Side(style='thin'), bottom=Side(style='thin'))
        lc_top_border = Border(top=Side(style='thin'), left=Side(style='thin'), bottom=Side(style='thin'))
        lc_bottom_border = Border(bottom=Side(style='thin'), left=Side(style='thin'))
        rc_top_border = Border(top=Side(style='thin'), right=Side(style='thin'), bottom=Side(style='thin'))
        rc_bottom_border = Border(bottom=Side(style='thin'), right=Side(style='thin'))
        bottom_border = Border(bottom=Side(style='thin'))
        left_border = Border(left=Side(style='thin'))
        right_border = Border(right=Side(style='thin'))
        for i in range(len(col_headers)):
            if i == 0:
                ws.cell(1, i + 1).border = lc_top_border
                ws.cell(n, i + 1).border = lc_bottom_border
            elif i == len(col_headers) - 1:
                ws.cell(1, i + 1).border = rc_top_border
                ws.cell(n, i + 1).border = rc_bottom_border
            else:
                ws.cell(1, i + 1).border = top_border
                ws.cell(n, i + 1).border = bottom_border
        for i in range(2, n):
            ws.cell(i, 1).border = left_border
            ws.cell(i, len(col_headers)).border = right_border

        ws.set_printer_settings(ws.PAPERSIZE_A4, ws.ORIENTATION_PORTRAIT)
        ws.page_setup.fitToWidth = True
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToHeight = False
        ws.print_options.gridLines = True
        page_margins = PageMargins(left=0.2, right=0.2, top=0.6, bottom=0.6,
                                   header=0.2, footer=0.3)
        ws.page_margins = page_margins

        tmp_file = NamedTemporaryFile()
        tmp_file.close()

        wb.save(tmp_file.name)
        report_name = 'Отчет по мастерам за %s-%s.xlsx' % (
            self.date_from.strftime('%Y.%m.%d'), self.date_to.strftime('%Y.%m.%d')
        )
        fp = open(tmp_file.name, 'rb')
        resp = FileResponse(fp, as_attachment=True, filename=report_name)
        os.remove(tmp_file.name)
        return resp


class ReportShopsView(APIView):
    def get_data(self, request):
        sid = request.GET.get('shops', '').split(',')
        date_from = request.GET.get('dateFrom', now().date().strftime('%Y-%m-%d'))
        date_from = datetime.strptime(date_from, '%Y-%m-%d')
        date_to = request.GET.get('dateTo', now().date().strftime('%Y-%m-%d'))
        date_to = datetime.strptime(date_to, '%Y-%m-%d')
        date_kwargs = {
            'order__ts__date__gte': date_from,
            'order__ts__date__lte': date_to,
        }
        qs = Shop.objects.filter(id__in=sid, show_report=True).annotate(

        ).annotate(
            cache=Sum(F('order__total1') + F('order__total2'),
                      filter=Q(order__payment_type=CACHE, **date_kwargs)),
            bank=Sum(F('order__total1') + F('order__total2'),
                     filter=Q(order__payment_type=BANK, **date_kwargs)),
            card=Sum(F('order__total1') + F('order__total2'),
                     filter=Q(order__payment_type=CARD, **date_kwargs)),
            total=Sum(F('order__total1') + F('order__total2'), filter=Q(**date_kwargs)),
            goods=Sum('order__total1', filter=Q(**date_kwargs)),
            services=Sum('order__total2', filter=Q(**date_kwargs)),
        ).order_by('sort').distinct()
        ser = ShopReportSerializer(qs, many=True)
        keys = ['total', 'cache', 'bank', 'card', 'goods', 'services']
        res = json.loads(json.dumps(ser.data))
        for x in res:
            for k in keys:
                if x[k] is None:
                    x[k] = 0
        return res

    def get(self, request, *args, **kwargs):
        if request.GET.get('report', None) == 'excel':
            return self.excel_report(request, *args, **kwargs)
        res = self.get_data(request)
        return Response(res)

    def excel_report(self, request, *args, **kwargs):
        date_from = request.GET.get('dateFrom', now().date().strftime('%Y-%m-%d'))
        date_from = datetime.strptime(date_from, '%Y-%m-%d')
        date_to = request.GET.get('dateTo', now().date().strftime('%Y-%m-%d'))
        date_to = datetime.strptime(date_to, '%Y-%m-%d')
        wb = Workbook()
        ws = wb.active
        col_headers = ["№", "Мастерская", "Итого", "Наличные", "Безнал", "Карточка", "Услуги", "Продажа"]

        bold = Font(name='Calibri', bold=True)
        for i, x in enumerate(col_headers):
            ws.cell(1, i + 1).value = x
            ws['%s1' % (get_column_letter(i + 1))].font = bold
        keys = ['total', 'cache', 'bank', 'card', 'services', 'goods']
        result = {_: 0 for _ in keys}
        n = 2
        qs = self.get_data(request)
        for x in qs:
            # print(x)
            ws.cell(n, 1).value = n - 1
            ws.cell(n, 2).value = '%s-%s' % (x['sort'], x['name'],)
            for i, k in enumerate(keys):
                val = float(x[k]) if x[k] is not None else 0
                result[k] += val
                ws.cell(n, i + 3).value = val
                ws.cell(n, i + 3).number_format = '0.00'
            n += 1
        for i, k in enumerate(keys):
            ws.cell(n, i + 3).value = result[k]
            ws.cell(n, i + 3).number_format = '0.00'
        ws.cell(n, 2).value = "Итого:"
        ws.cell(n, 2).font = bold
        col_widths = [5, 62, 11, 11, 11, 11, 11, 11, 11]
        for i, x in enumerate(col_widths):
            ws.column_dimensions[get_column_letter(i + 1)].width = x

        ws.set_printer_settings(ws.PAPERSIZE_A4, ws.ORIENTATION_PORTRAIT)
        ws.page_setup.fitToWidth = True
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToHeight = False
        top_border = Border(top=Side(style='thin'), bottom=Side(style='thin'))
        lc_top_border = Border(top=Side(style='thin'), left=Side(style='thin'), bottom=Side(style='thin'))
        lc_bottom_border = Border(bottom=Side(style='thin'), left=Side(style='thin'))
        rc_top_border = Border(top=Side(style='thin'), right=Side(style='thin'), bottom=Side(style='thin'))
        rc_bottom_border = Border(bottom=Side(style='thin'), right=Side(style='thin'))
        bottom_border = Border(bottom=Side(style='thin'))
        left_border = Border(left=Side(style='thin'))
        right_border = Border(right=Side(style='thin'))
        for i in range(len(col_headers)):
            if i == 0:
                ws.cell(1, i + 1).border = lc_top_border
                ws.cell(n, i + 1).border = lc_bottom_border
            elif i == len(col_headers) - 1:
                ws.cell(1, i + 1).border = rc_top_border
                ws.cell(n, i + 1).border = rc_bottom_border
            else:
                ws.cell(1, i + 1).border = top_border
                ws.cell(n, i + 1).border = bottom_border
        for i in range(2, n):
            ws.cell(i, 1).border = left_border
            ws.cell(i, len(col_headers)).border = right_border

        page_margins = PageMargins(left=0.2, right=0.2, top=0.6, bottom=0.6,
                                   header=0.2, footer=0.3)
        ws.page_margins = page_margins
        ws.print_options.gridLines = True
        tmp_file = NamedTemporaryFile()
        tmp_file.close()

        wb.save(tmp_file.name)
        report_name = 'Отчет по мастерским за %s-%s.xlsx' % (
            date_from.strftime('%Y.%m.%d'), date_to.strftime('%Y.%m.%d'))
        # print(len(report_name))
        fp = open(tmp_file.name, 'rb')
        resp = FileResponse(fp, as_attachment=True, filename=report_name)
        os.remove(tmp_file.name)
        return resp


class ReportShopView(APIView):
    def get(self, request, pk, *args, **kwargs):
        date_from = request.GET.get('dateFrom', now().date().strftime('%Y-%m-%d'))
        date_from = datetime.strptime(date_from, '%Y-%m-%d')
        date_to = request.GET.get('dateTo', now().date().strftime('%Y-%m-%d'))
        date_to = datetime.strptime(date_to, '%Y-%m-%d')

        qs = Order.objects.filter(ts__date__gte=date_from,
                                  ts__date__lte=date_to, shop_id=pk
                                  ).annotate(
            date=F('ts__date'), master=F('user__username'), uid=F('user__id')
        ).values('date', 'master', 'uid').distinct().annotate(
            goods=Sum('total1'),
            services=Sum('total2'),
            total=Sum(F('total1') + F('total2')),
            cache=Sum(F('total1') + F('total2'), filter=Q(payment_type=CACHE)),
            bank=Sum(F('total1') + F('total2'), filter=Q(payment_type=BANK)),
            card=Sum(F('total1') + F('total2'), filter=Q(payment_type=CARD)),
            salary=Sum('worker_sub_total')
        ).values('date', 'master', 'uid', 'goods', 'services', 'total', 'cache',
                 'bank', 'card', 'salary')
        keys = ['cache', 'bank', 'card', 'salary', 'goods', 'services', 'total']
        total = {k: 0 for k in keys}
        for x in qs:
            for k in keys:
                if x[k] is None:
                    x[k] = 0
                total[k] += x[k]

        return Response({'data': qs, 'total': total})


class GroupViewSet(viewsets.ModelViewSet):
    queryset = KeyType.objects.order_by('name')
    serializer_class = KeyTypeEditSerializer

    @action(detail=False, methods=['post'])
    def save_all(self, request, *args, **kwargs):
        try:
            with transaction.atomic():
                updated_count = 0
                for group_data in request.data:
                    group = self.get_queryset().get(id=group_data['id'])
                    serializer = self.get_serializer(instance=group, data=group_data)
                    serializer.is_valid(raise_exception=True)
                    serializer.save()
                    updated_count += 1

                return Response({
                    'message': f'Успешно сохранено {updated_count} групп',
                    'updated_count': updated_count
                }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {'error': f'Ошибка при массовом сохранении: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        update_products = False

        # Проверяем, изменился ли тип продукта
        if request.data.get('product_type') != instance.product_type:
            update_products = True

        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        # Обновляем связанные продукты при изменении типа
        if update_products:
            self._update_products_type(instance)

        return Response(serializer.data)

    def _update_products_type(self, group):
        """Обновляет тип и цены для всех продуктов группы"""
        products = group.products.all()
        for product in products:
            product.type = group.product_type
            # Меняем цены местами
            p1 = product.price1
            p1_d = product.price1_d
            p1_d2 = product.price1_d2
            p2 = product.price2
            p2_d = product.price2_d
            p2_d2 = product.price2_d2

            product.price1 = p2
            product.price2 = p1
            product.price1_d = p2_d
            product.price2_d = p1_d
            product.price1_d2 = p2_d2
            product.price2_d2 = p1_d2
            product.save()


class ProductsBalanceReport(APIView):
    def get(self, request, *args, **kwargs):
        shops = request.GET.get('shops').split(',')
        date_from = request.GET.get('dateFrom', now().date().strftime('%Y-%m-%d'))
        date_from = datetime.strptime(date_from, '%Y-%m-%d')
        date_to = request.GET.get('dateTo', now().date().strftime('%Y-%m-%d'))
        date_to = datetime.strptime(date_to, '%Y-%m-%d')
        text = []
        for s in Shop.objects.filter(id__in=shops):
            text.append(s.name)
        text[-1] += 'c %s по %s' % (date_from.strftime('%Y.%m.%d'), date_to.strftime('%Y.%m.%d'),)
        num_lines = len(text)
        text = ',\n'.join(text)
        wb = Workbook()
        ws = wb.active
        qs2 = ProductAccept.objects.filter(
            ts__date__gte=date_from, ts__date__lte=date_to, shop_id__in=shops
        ).values('product__group__name').annotate(total=Sum('qty'), name=F('product__group__name')).filter(total__gt=0)
        qs1 = Order.objects.filter(ts__date__gte=date_from, ts__date__lte=date_to, shop_id__in=shops) \
            .values('product__group__name').annotate(
            total=Sum('quantity') + Sum('waste__waste_qty') + Sum('waste__back_qty'),
            name=F('product__group__name')
        ).values('name', 'total').filter(total__gt=0)

        all_border = Border(left=Side(style='thin'), right=Side(style='thin'),
                            top=Side(style='thin'), bottom=Side(style='thin'))
        ws.cell(1, 1).value = 'Расход по мастерским: %s' % (text,)
        ws.row_dimensions[1].height = 11.5 * num_lines
        ws.column_dimensions['A'].width = 50
        ws.column_dimensions['B'].width = 10
        n = 2
        for x in qs1:
            ws.cell(n, 1).value = x['name']
            ws.cell(n, 2).value = x['total']
            ws.cell(n, 1).border = all_border
            ws.cell(n, 2).border = all_border
            n += 1

        n += 2
        ws.cell(n, 1).value = 'Приход по мастерским: %s' % (text,)
        ws.row_dimensions[n].height = 11.5 * num_lines

        for x in qs2:
            n += 1
            ws.cell(n, 1).value = x['name']
            ws.cell(n, 2).value = x['total']
            ws.cell(n, 1).border = all_border
            ws.cell(n, 2).border = all_border

        page_margins = PageMargins(left=0.2, right=0.2, top=0.6, bottom=0.6,
                                   header=0.2, footer=0.3)
        ws.page_margins = page_margins
        ws.print_options.gridLines = True
        tmp_file = NamedTemporaryFile()
        tmp_file.close()

        wb.save(tmp_file.name)
        report_name = 'Приход-расход по мастерским за %s-%s.xlsx' % (
            date_from.strftime('%Y.%m.%d'), date_to.strftime('%Y.%m.%d')
        )
        # print(len(report_name))
        fp = open(tmp_file.name, 'rb')
        resp = FileResponse(fp, as_attachment=True, filename=report_name)
        os.remove(tmp_file.name)
        return resp


class ProductView(APIView):

    def get(self, request, pk, *args, **kwargs):
        shop_id = request.session.get('shop_id', 1)
        try:
            product = Product.objects.get(id=pk)
            stock_record = ShopStock.objects.filter(product=product, shop_id=shop_id).first()

            if not stock_record:
                return Response({'message': 'продукт не доступен'}, status=404)

            ser = ProductSerializer(product, context={'request': request})
            return Response(ser.data, status=200)

        except Product.DoesNotExist:
            return Response({'message': 'Продукт не найден'}, status=404)

    def post(self, request, pk, *args, **kwargs):
        ser = ProductSerializer(request.data)
        if ser.is_valid():
            ser.save()
            return Response({'id': pk})
        return Response(ser.errors, status=400)

    def delete(self, request, pk, *args, **kwargs):
        p = Product.objects.get(id=pk)
        qs = Order.objects.filter(product=p)
        if qs.exists():
            return Response({'message': 'Для данного продукта(услуги) оформлены продажи'}, status=400)
        p.delete()
        return Response({'success': True})


class CityView(APIView):
    serializer_class = CitySerializer

    def get_queryset(self):
        return City.objects.order_by('ordering')

    def get(self, request, *args, **kwargs):
        cities = self.get_queryset()
        serializer = self.serializer_class(cities, many=True)
        return Response(serializer.data, status=200)

    def put(self, request, *args, **kwargs):
        ser = self.serializer_class(data=request.data)
        if ser.is_valid():
            ser.save()
            return Response({'success': True})
        return Response(ser.errors, status=400)

    def delete(self, request, pk, *args, **kwargs):
        item = City.objects.get(id=pk)
        item.delete()
        return Response({'success': True})

    def post(self, request, *args, **kwargs):
        if isinstance(request.data, list):
            # Обработка списка городов
            cities = []
            for city_data in request.data:
                city = City.objects.get(id=city_data['id'])
                ser = self.serializer_class(data=city_data, instance=city)
                if ser.is_valid():
                    ser.save()
                    cities.append(ser.data)
                else:
                    return Response(ser.errors, status=400)
            return Response({'success': True, 'cities': cities})
        else:
            # Обработка одного города
            city = City.objects.get(id=request.data['id'])
            ser = self.serializer_class(data=request.data, instance=city)
            if ser.is_valid():
                ser.save()
                return Response({'success': True})
            return Response(ser.errors, status=400)


class PositionView(ListAPIView):
    serializer_class = PositionSerializer

    def get_queryset(self):
        return Position.objects.order_by('name')

    def put(self, request, *args, **kwargs):
        ser = PositionSerializer(data=request.data)
        if ser.is_valid():
            ser.save()
            return Response({'success': True})
        return Response(ser.errors, status=400)

    def post(self, request, pk, *args, **kwargs):
        item = Position.objects.get(id=pk)
        ser = PositionSerializer(data=request.data, instance=item)
        if ser.is_valid():
            ser.save()
            return Response({'success': True})
        return Response(ser.errors, status=400)

    def delete(self, request, pk, *args, **kwargs):
        item = Position.objects.get(id=pk)
        item.delete()
        return Response({'success': True})


def generate_report(data, title, return_file=False):
    wb = Workbook()
    ws = wb.active
    n = 4
    ws['A1'].value = title
    col_headers = ['№', 'Группа', 'Артикул', 'Кол', 'Примечание']
    col_widths = [2.7, 16, 55, 4, 20]
    for i, x in enumerate(col_widths):
        ws.column_dimensions[get_column_letter(i + 1)].width = x
    page_margins = PageMargins(left=0.2, right=0.2, top=0.6, bottom=0.6,
                               header=0.2, footer=0.3)
    ws.page_margins = page_margins
    thin = Side(border_style="thin", color="000000")
    fill = PatternFill(fill_type='solid', start_color='00CCCCCC', end_color='00CCCCCC')
    border = Border(top=thin, left=thin, right=thin, bottom=thin)
    if isinstance(data, dict):
        items = data['requests']
    elif isinstance(data, list):
        items = data
    for idx, r in enumerate(items):
        if r['shop']['sort'] == 0:
            continue
        ws['A%s' % (n,)] = 'Заявка № %s. %s-%s ' % (r['id'], r['shop']['sort'], r['shop']['name'],)
        n += 1
        for j, h in enumerate(col_headers):
            ws['%s%s' % (get_column_letter(j + 1), n)] = h
            ws['%s%s' % (get_column_letter(j + 1), n)].font = font_10
            ws['%s%s' % (get_column_letter(j + 1), n)].fill = fill
            ws['%s%s' % (get_column_letter(j + 1), n)].border = border
        n += 1
        for i, item in enumerate(r['items']):
            ws['A%s' % (n,)] = i + 1
            ws['B%s' % (n,)] = item['item']['group_name']
            ws['C%s' % (n,)] = item['item']['sku']
            ws['D%s' % (n,)] = item['qty']
            ws['E%s' % (n,)] = item['comment']
            for _ in range(1, 6):
                ws['%s%s' % (get_column_letter(_), n,)].font = font_10
                if _ == 2:
                    ws['%s%s' % (get_column_letter(_), n,)].font = font_7
                ws['%s%s' % (get_column_letter(_), n,)].border = border
            n += 1
        to_50 = 0
        if n % 50 != 0:
            next_50 = (n // 50 + 1) * 50

        if next_50 != 0 and len(r['items']) + 3 > next_50:
            n = next_50 + 1
        else:
            n += 2

    with NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
        tmp_file_name = tmp_file.name
        wb.save(tmp_file_name)
    if return_file:
        return tmp_file_name
    fp = open(tmp_file_name, 'rb')
    report_name = '%s.xlsx' % (title,)
    response = FileResponse(fp, as_attachment=True, filename=report_name)
    os.remove(tmp_file_name)
    return response


class SaveStockView(APIView):
    def post(self, request, pk, *args, **kwargs):
        product = Product.objects.get(id=pk)
        product.stock_qty = request.data.get('stock_qty', 0)
        product.save()
        ser = ProductSerializer(instance=product)
        return Response({'product': ser.data})


class StorageAdminView(APIView):
    new_only = False
    to_storage = False
    date_from = None
    date_to = None
    from_suppliers = None
    sent_only = False
    all = False
    report_title = ''

    def get_queryset(self):
        base_filters = {
            'product_requests__items__isnull': False,
            'ts__gte': self.date_from,
            'ts__date__lte': self.date_to
        }
        if self.from_suppliers is None:
            if self.all:
                qs = ProductRequestDocument.objects.filter(**base_filters)
            elif self.new_only:
                if self.to_storage:
                    raise NotImplementedError("Приемка на склад")
                # unprocessed
                qs = ProductRequestDocument.objects.filter(
                    product_requests__items__is_sent_to_supplier=False,
                    product_requests__items__is_sent_from_storage=False
                ).prefetch_related('product_requests', 'product_requests__items')

            else:
                if self.to_storage:
                    raise NotImplementedError("")
                base_filters['is_sent'] = True

                qs = ProductRequestDocument.objects.filter(**base_filters)

            if not self.all:
                qs = qs.exclude(shop__order=0)
        else:
            if self.new_only:
                # только новые
                sunday = now() + timedelta(days=(6 - now().date().weekday()) % 7)
                sunday = sunday.replace(hour=19, minute=15, second=0, microsecond=0).date()

                base_filters['ts__lte'] = sunday
                base_filters['ts__gte'] = sunday - timedelta(days=7)
            # все

            qs = ProductRequestDocument.objects.filter(**base_filters)
            if self.sent_only:
                qs = qs.filter(is_equipped=True)  # фильтрует отгруженные

        return qs.distinct().order_by('-ts')

    def get(self, request, *args, **kwargs):
        self.date_from = request.GET.get('dateFrom', now().date().strftime('%Y-%m-%d'))
        self.date_from = datetime.strptime(self.date_from, '%Y-%m-%d')
        self.date_to = request.GET.get('dateTo', now().date().strftime('%Y-%m-%d'))
        self.date_to = datetime.strptime(self.date_to, '%Y-%m-%d')

        store = Shop.objects.get(sort=0)
        context_ser = {
            'request': request,
            'shop_id': store.id,
        }
        qs = self.get_queryset()

        if self.from_suppliers != 'off':
            context_ser.update(
                {'is_stock': False if self.from_suppliers else True,
                 'from_suppliers': self.from_suppliers, })  # делим заявки

        ser = ProductRequestDocumentSerializer(
            qs,
            many=True,
            context=context_ser
        )
        # Фильтруем (пустые документы)
        data_ser = [d for d in ser.data if d is not None]

        data = json.loads(json.dumps(data_ser))

        for r in data:
            c = 1
            r['items'] = []
            for x in r['product_requests']:
                # print(r['id'], x)
                # print(x['items'][0])
                # x['items'] = sorted(x['items'], key=lambda d: (d['item']['group_name'], d['item']['sku'],))
                for z in x['items']:
                    z['number'] = c
                    z['user'] = x['user']
                    c += 1
                    r['items'].append(z)
            r['items'] = sorted(r['items'], key=lambda d: (d['item']['group_name'], d['item']['sku'],))
        if 'excel' in request.GET and self.report_title == 'processed':
            data = {'requests': data, 'date_from': self.date_from, 'date_to': self.date_to}
            title = 'Отгруженные заявки со склада с %s по %s' % (self.date_from, self.date_to,)
            return generate_report(data, title)
        elif 'excel' in request.GET and self.report_title == 'storage':
            data = {'requests': data, 'date_from': self.date_from, 'date_to': self.date_to}
            title = 'Заявки со склада с %s по %s' % (self.date_from, self.date_to,)
            return generate_report(data, title)
        elif 'excel' in request.GET and self.report_title == 'suppliers':
            title = 'Заявки поставщикам с %s по %s' % (self.date_from, self.date_to,)
            return generate_report(data, title)
        return Response(data)

    def equiping(self, data):
        doc = ProductRequestDocument.objects.get(id=data['id'])
        if doc.is_equipped:
            return Response({'message': 'Заявка уже собрана'}, status=400)

        doc.is_equipped = True
        doc.save()
        # Только складские позиции
        for x in data['items']:
            z = ProductRequestItem.objects.get(id=x['id'])
            if not z.item.stock_only:
                continue
            try:
                z.item.stock_qty -= int(x['qty'])
            except ValueError:
                pass
            if z.qty != x['qty'] or z.comment != x['comment']:
                z.qty = x['qty']
                z.comment = x['comment']
            z.save()
        return Response({'success': True})

    def post(self, request, *args, **kwargs):
        data = request.data
        if self.new_only:
            return self.equiping(data)
        else:
            pass

    @permission_classes([IsAuthenticated, IsAdminGroup])
    def delete(self, request, pk):
        product = ProductRequestItem.objects.get(id=pk)
        if product.document.is_equipped and 'Администраторы' not in request.user.get_group_names():
            return Response({'message': 'Нельзя удалить позицию после приходования'}, status=400)

        product.delete()
        return Response({'message': 'Позиция удалена'}, status=200)


class AddItemToDocView(APIView):
    def post(self, request, pk, **kwargs):
        product_id = request.data.get('productID', None)
        product = Product.objects.get(id=product_id)
        qty = int(request.data.get('qty', 1))
        comment = str(request.data.get('comment', ' '))

        doc = ProductRequestDocument.objects.get(id=pk) or ProductRequestDocument.objects.create(
            ts=now(),
            shop_id=request.session.get('shop_id', None),
        )
        if doc.accepted_by and 'Администраторы' not in request.user.get_group_names():
            return Response({'message': 'Нельзя внести изменения в приходованную заявку!'}, status=400)

        if not doc:
            return Response({'message': 'Мастерская не найдена'})

        product_req = ProductRequest.objects.filter(document=doc).first() or ProductRequest.objects.create(
            ts=now(),
            shop=doc.shop,
            user=request.user,
            document=doc,
        )

        # Ищем существующую позицию по продукту (без учета комментария)
        item = ProductRequestItem.objects.filter(
            request=product_req,
            item=product
        ).first()

        if item:
            # Обновляем существующую позицию - увеличиваем количество и обновляем комментарий
            item.qty += qty
            item.comment = comment
            item.save()
        else:
            # Создаем новую позицию
            item = ProductRequestItem.objects.create(
                request=product_req,
                item=product,
                document=doc,
                qty=qty,
                comment=comment
            )

        return Response({
            'success': True,
            'message': 'updated' if item else 'created',
            'qty': item.qty,
            'comment': item.comment
        })


class SendDoxToSuppliers(APIView):
    def post(self, request, **kwargs):
        date_from = request.data.get('dateFrom', None)
        date_to = request.data.get('dateTo', None)

        qs = ProductRequestDocument.objects.filter(
            ts__date__gte=date_from, ts__date__lte=date_to,
            id__in=request.data.get('documents', [])
        ).exclude(shop__order=0)
        store = Shop.objects.get(sort=0)
        ordered_items = {}
        for doc in qs:
            for item in doc.items.filter(item__stock_only=False):
                if item.item.id not in ordered_items:
                    ordered_items[item.item.id] = {
                        'product': item.item,
                        'quantity': 0,
                        'comment': item.comment
                    }
                ordered_items[item.item.id]['quantity'] += item.qty
        wb = Workbook()
        ws = wb.active
        n = 4
        for supplier in Supplier.objects.filter(send_email=True):
            supplier_order = SupplierOrder.objects.create(supplier=supplier, ts=now())
            title = 'Заявка на продукцию №%s от %s' % (supplier_order.id, now().date().strftime('%d.%m.%Y'),)
            ws['A1'].value = title
            col_headers = ['№', 'Группа', 'Артикул', 'Кол-во', 'Примечание']
            col_widths = [5, 28, 36, 7, 24]
            for i, x in enumerate(col_widths):
                ws.column_dimensions[get_column_letter(i + 1)].width = x
                ws.cell(2, i + 1).value = col_headers[i]
            page_margins = PageMargins(left=0.2, right=0.2, top=0.6, bottom=0.6,
                                       header=0.2, footer=0.3)
            ws.page_margins = page_margins
            thin = Side(border_style="thin", color="000000")
            border = Border(top=thin, left=thin, right=thin, bottom=thin)
            n = 1
            for item in ordered_items.values():
                ws.cell(n + 2, 1).value = n
                ws.cell(n + 2, 2).value = item['product'].group.name
                ws.cell(n + 2, 3).value = item['product'].sku
                ws.cell(n + 2, 4).value = item['quantity']
                ws.cell(n + 2, 5).value = item['comment']
                for _ in range(1, 6):
                    ws.cell(row=n + 2, column=_).border = border
                n += 1
            tmp_file = NamedTemporaryFile()
            tmp_file.close()
            wb.save(tmp_file.name)
            report_name = '%s.xlsx' % (title,)
            fp = open(tmp_file.name, 'rb')
            # resp = FileResponse(fp, as_attachment=True, filename=report_name)
            content = fp.read()
            fp.close()
            os.remove(tmp_file.name)
            result_filename = os.path.join(settings.BASE_DIR, 'orders', 'order-%s.xlsx' % (supplier_order.id,))
            supplier_order.filename = 'orders/order-%s.xlsx' % (supplier_order.id,)
            supplier_order.save()
            fp = open(result_filename, 'wb')
            fp.write(content)
            fp.close()
            for doc in qs:
                doc.supplier_orders.add(supplier_order)

            # send_order_to_supplier(supplier_order, )
            _title = f"Заявка №{supplier_order.id} от SAM Masters"
            send_with_attachments(
                subject=_title,
                template_name="emails/order_to_supplier.html",
                context={'title': _title, 'supplier_order': supplier_order},
                recipient=supplier.email,
                attachments=[
                    ('%s.xlsx' % (title,), content, "application/vnd.ms-excel")
                ]
            )
        return Response({'success': True})


class SupplierOrderViewSet(viewsets.ModelViewSet):
    queryset = SupplierOrder.objects.all().order_by('is_received', 'confirmed', '-id')
    serializer_class = SupplierOrderSerializer
    border = None
    worksheet = None
    workbook = None

    def get_queryset(self):
        queryset = super().get_queryset()

        # Фильтрация по датам, если они указаны
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')

        if date_from and date_to:
            queryset = queryset.filter(
                ts__date__gte=date_from,
                ts__date__lte=date_to
            )

        # Фильтрация только неподтвержденных заказов, если указан параметр new_only
        new_only = self.request.query_params.get('new_only')
        if new_only and new_only.lower() == 'true':
            queryset = queryset.filter(confirmed=False)

        return queryset

    @action(detail=True, methods=['post'], url_path='receive')
    def receive(self, request, pk=None):
        try:
            order = self.get_object()
        except SupplierOrder.DoesNotExist:
            return Response(
                {'message': 'Заказ не существует'},
                status=404)

        if order.is_received:
            return Response(
                {'message': 'Заказ уже был оприходован ранее'},
                status=400)

        with transaction.atomic():
            for item in order.supplierorderitem_set.all():
                item.item.stock_qty += item.qty
                item.item.save()

            order.is_received = True
            order.received_at = now()
            order.save()

            accept, created = SupplierOrderAccept.objects.update_or_create(
                order=order,
                defaults={
                    'ts': now(),
                    'accepted_by': request.user
                }
            )

        return Response(
            {'message': f'Заказ №{order.id} успешно оприходован'},
            status=200)

    @action(detail=True, methods=['get'], url_path='send-mail')
    def send_mail(self, request, pk=None):
        self._init_worksheet()
        order = self.get_object()
        tmp_file_name, xl_filename = self._fill_cells()
        items = order.supplierorderitem_set.filter(item__suppliers__isnull=False) \
            .values_list('item_id', flat=True).distinct()
        for supplier in Supplier.objects.filter(products__in=items, email__isnull=False).distinct():
            content = open(tmp_file_name, 'rb').read()
            send_with_attachments(
                subject=xl_filename,
                template_name="emails/order_to_supplier_attachments.html",
                context={'title': xl_filename, 'supplier_order': order},
                recipient=supplier.email,
                attachments=[
                    (xl_filename, content, "application/vnd.ms-excel",)
                ]
            )
        self._confirm_send_email(order)
        return Response({'message': 'Email для заказа №%s отправлен' % (order.id,)})

    @staticmethod
    def _confirm_send_email(order):
        """
        Подтверждаем что заявка отправлена на e-mail
        :param order:
        :return:
        """
        if order.confirmed:
            return Response(
                {'message': 'Заказ уже отправлен.'}, status=400)

        order.confirmed = True
        order.save()

    @action(detail=True, methods=['post'], url_path='add-item')
    def add_item(self, request, pk=None):
        order = self.get_object()

        if order.confirmed:
            return Response(
                {'message': 'Нельзя добавлять товары в подтвержденную заявку'},
                status=400
            )

        item_id = request.data.get('item_id')

        # Проверяем, есть ли уже такой товар в заказе
        existing_item = order.supplierorderitem_set.filter(item_id=item_id).first()
        if existing_item:
            # фронт отладишь для такого поведения - тогда складывай!
            return Response({'message': 'Позиция уже добавлена'}, status=400)

        serializer = SupplierOrderItemSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(order=order)
            return Response({'message': 'Товар добавлен', 'item': serializer.data}, status=200)

        return Response({'message': serializer.errors[0]}, status=400)

    @action(detail=True, methods=['delete'], url_path='delete-item/(?P<item_id>[^/.]+)')
    def delete_item(self, request, pk=None, item_id=None):
        order = self.get_object()
        try:
            item = order.supplierorderitem_set.get(id=item_id)
            item.delete()
            return Response(status=204)
        except SupplierOrderItem.DoesNotExist:
            return Response(
                {"message": "Item not found"},
                status=404
            )

    @action(detail=True, methods=['get'], url_path='download')
    def download(self, request, pk=None):
        self._init_worksheet()
        tmp_file_name, xl_filename = self._fill_cells()
        fp = open(tmp_file_name, 'rb')
        resp = FileResponse(fp, as_attachment=True, filename=xl_filename)
        return resp

    def _init_worksheet(self):
        order = self.get_object()
        wb = Workbook()
        ws = wb.active
        thin = Side(border_style="thin", color="000000")
        self.border = Border(top=thin, left=thin, right=thin, bottom=thin)
        col_headers = ['№', 'Группа', 'Артикул', 'Кол-во',
                       # 'Примечание'
                       ]
        # ws.cell(2, 1).value = 'Заявка на продукцию №%s от %s' % (order.id, order.ts.strftime('%d.%m.%Y'),)

        col_widths = [4, 30, 40, 7  # , 24
                      ]
        for i, x in enumerate(col_widths):
            ws.column_dimensions[get_column_letter(i + 1)].width = x
            ws.cell(5, i + 1).value = col_headers[i]
            ws.cell(5, i + 1).border = self.border
            # ws.cell(5, i + 1).font = Font(name='Calibri', bold=True)
            ws.cell(5, i + 1).fill = PatternFill(fill_type='solid', start_color='00CCCCCC', end_color='00CCCCCC')

        page_margins = PageMargins(left=0.2, right=0.2, top=0.6, bottom=0.6,
                                   header=0.2, footer=0.3)
        ws.page_margins = page_margins
        self.workbook = wb
        self.worksheet = ws

    def _fill_cells(self):
        order = self.get_object()
        self.worksheet['B2'].value = 'Заявка на продукцию'
        self.worksheet['B2'].alignment = Alignment(horizontal='right')
        self.worksheet['C2'].value = '№%s от %s' % (order.id, order.ts.strftime('%d.%m.%Y'),)
        self.worksheet['C2'].font = Font(bold=True, name='Calibri')
        self.worksheet['C3'].font = Font(bold=True, name='Calibri')
        self.worksheet['B3'].value = 'Мастерская:'
        self.worksheet['C3'].value = 'Склад'
        self.worksheet.cell(3, 2).alignment = Alignment(horizontal='right')
        self.worksheet.cell(2, 2).alignment = Alignment(horizontal='right')
        # self.worksheet['A1'].font = Font(name='Calibri', bold=True, size=14)
        nr = 6
        for row in order.supplierorderitem_set.all():
            # ['№', 'Группа', 'Артикул', 'Кол-во', 'Примечание']
            self.worksheet.cell(nr, 1).value = nr - 4
            self.worksheet.cell(nr, 2).value = row.item.group.name
            self.worksheet.cell(nr, 3).value = row.item.sku
            self.worksheet.cell(nr, 4).value = row.qty
            # self.worksheet.cell(nr, 5).value = row.note
            for col in range(1, 5):
                self.worksheet.cell(nr, col).border = self.border
            nr += 1

        with NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
            tmp_file_name = tmp_file.name
            tmp_file.close()

        self.workbook.save(tmp_file_name)

        supplier_name = order.supplier.name if order.supplier else 'Без поставщика'
        filename = 'Заявка поставщику {} №{} от {}.xlsx'.format(
            supplier_name,
            order.id,
            order.ts.strftime('%d.%m.%Y')
        )

        filename = re.sub(r'[\\/*?:"<>|]', '_', filename)

        return tmp_file_name, filename
