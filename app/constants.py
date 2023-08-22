from enum import Enum


class Group(Enum):
    admins = "Администраторы"
    editors = "Редакторы"
    workers = "Мастера"


GOOD = 'G'
SERVICE = 'S'

PRODUCT_TYPE_CHOICES = (
    (GOOD, 'Товар',),
    (SERVICE, 'Услуга',)
)

