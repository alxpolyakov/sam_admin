from django.contrib.auth.forms import AuthenticationForm, UsernameField
from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Shop, User, Product, Supplier, SupplierOrderItem
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth.validators import UnicodeUsernameValidator


class ShopChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return '%s - %s' % (obj.sort, obj.name,)


class ShopMultipleChoiceField(forms.ModelMultipleChoiceField):
    def label_from_instance(self, obj):
        return '%s - %s' % (obj.sort, obj.name,)


class AuthenticationForm(AuthenticationForm):
    username = UsernameField(widget=forms.TextInput(attrs={"autofocus": True}))
    shop = ShopChoiceField(queryset=Shop.objects.filter(id__gt=0).order_by('sort'),

                           label='Выберите мастерскую в которой вы будете работать')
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
    shop = ShopChoiceField(queryset=Shop.objects.filter(id__gt=0).order_by('sort'),
                           label='Выберите мастерскую')


class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')

    def clean(self):
        cleaned_data = super(CustomUserCreationForm, self).clean()
        username = cleaned_data.get('username')
        if ('@', '.', '-', '+') in username:
            self.add_error('username', 'Symbols @/./-/+ are not allowed in username.')
        return cleaned_data


# same for UserChangeForm


class CustomUserChangeForm(UserChangeForm):
    shops = ShopMultipleChoiceField(widget=forms.CheckboxSelectMultiple,
                                    queryset=Shop.objects.filter(id__gt=0).order_by('sort'),
                                    label='Доступные мастерские')
    username = forms.CharField(max_length=255)

    class Meta(UserChangeForm.Meta):
        model = User

    def clean_username(self):
        username = self.cleaned_data.get('username')
        # val = UnicodeUsernameValidator()
        # val.validate(username)
        return username

    def clean(self):
        cleaned_data = super(CustomUserChangeForm, self).clean()
        username = cleaned_data.get('username')
        return cleaned_data


class ProductAddForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = 'id', 'sku'


class SupplierForm(forms.ModelForm):
    required_css_class = "required"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for visible in self.visible_fields():
            if (hasattr(visible.field.widget, 'input_type') and
                    visible.field.widget.input_type == 'checkbox'):
                visible.field.widget.attrs['class'] = 'form-checkbox-input'
            else:
                visible.field.widget.attrs['class'] = 'form-control'

    def is_valid(self):
        data = super().is_valid()
        for i in (self.fields if '__all__' in self.errors else self.errors):
            attrs = self.fields[i].widget.attrs
            attrs.update({'class': attrs.get('class', '') + ' is-invalid'})
        return data

    class Meta:
        model = Supplier
        fields = "__all__"


class SupplierOrderForm(forms.ModelForm):
    required_css_class = "required"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for visible in self.visible_fields():
            if (hasattr(visible.field.widget, 'input_type') and
                    visible.field.widget.input_type == 'checkbox'):
                visible.field.widget.attrs['class'] = 'form-checkbox-input'
            else:
                visible.field.widget.attrs['class'] = 'form-control'

    def is_valid(self):
        data = super().is_valid()
        for i in (self.fields if '__all__' in self.errors else self.errors):
            attrs = self.fields[i].widget.attrs
            attrs.update({'class': attrs.get('class', '') + ' is-invalid'})
        return data

    class Meta:
        model = SupplierOrderItem
        fields = "__all__"
