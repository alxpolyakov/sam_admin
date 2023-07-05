from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic import TemplateView, RedirectView
from .forms import AuthenticationForm, ShopSelectForm
from django.urls import reverse
from django.contrib import messages
from .models import Shop, User, ShopPassword
from urllib.parse import urlencode
from django.utils.timezone import now
import secrets
import requests
import string

alphabet = string.ascii_uppercase + string.digits


def send_shop_sms(shop, message):
    url = 'https://userarea.sms-assistent.by/api/v1/send_sms/plain/?'
    query = {
        'user': 'SAM-MASTERS', 'password': 'HN2GDUdN',
        'recipient': shop.phone, 'message': message, 'sender': 'SAM-MASTERS'}
    res = requests.post(url+urlencode(query))
    print(res.status_code, res.text)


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

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        return data

    def form_valid(self, form):
        self.request.session['shop_id'] = self.request.COOKIES.get('shop_id', None)
        return super(LoginView, self).form_valid(form)


class LogoutView(LogoutView):
    pass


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
                user = shop.workers.get(usershopassign__date=now().date())
                # raise Exception(shop_id, now().date())
            except User.DoesNotExist:
                messages.error(self.request, 'Ошибка графика работы')
                return reverse('account_login')
            try:
                pwd = ShopPassword.objects.get(shop=shop, date=now().date())
            except ShopPassword.DoesNotExist:
                password = ''.join(secrets.choice(alphabet) for i in range(10))
                pwd = ShopPassword.objects.create(shop=shop, password=password, date=now().date())
                user.set_password(password)
            message = 'Ваши пароль для входа в систему: %s' % (pwd.password,)
            send_shop_sms(shop, message)
            messages.success(self.request, 'Пароль отправлен на телефон магазина')
            return reverse('account_login')


class WorkScheduleView(TemplateView):
    template_name = 'app/work_schedule.html'


class StockView(TemplateView):
    template_name = 'app/stock.html'

