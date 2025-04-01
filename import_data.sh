#!/usr/bin/env sh
python manage.py import_data
python manage.py categories_type
python manage.py accepts
python manage.py categories_type
python manage.py price_groups
python manage.py schedule
python manage.py supplier 'Товары по Поставщикам.xlsx'
python manage.py supplier_order
python manage.py waste
python manage.py xl_split


