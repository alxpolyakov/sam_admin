from django.contrib.auth.forms import AuthenticationForm, UsernameField
from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Shop


class AuthenticationForm(AuthenticationForm):
    username = UsernameField(widget=forms.TextInput(attrs={"autofocus": True}))
    shop = forms.ModelChoiceField(queryset=Shop.objects.order_by('sort'),
                                  label='Выберите магазин в котором вы будете работать')
    password = forms.CharField(
        label=_("Password"),
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )

    def __int__(self, *args, **kwargs):
        shop_id = kwargs.pop('shop_id', None)
        super(AuthenticationForm, self).__int__(*args, **kwargs)
        if shop_id is not None:
            self.fields['shop'].initial = Shop.objects.get(id=shop_id)

    # def clean_shop(self):


class ShopSelectForm(forms.Form):
    shop = forms.ModelChoiceField(queryset=Shop.objects.order_by('sort'),
                                  label='Выберите магазин')
