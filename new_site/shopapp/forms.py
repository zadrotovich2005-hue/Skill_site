from django import forms
from django.forms.models import ModelForm

from shopapp.models import Product,Order
from django.contrib.auth.models import Group

class ProductForms(forms.ModelForm):
    class Meta:
        model = Product
        fields = "name", "price", "description", "discount"

class OrderForms(forms.ModelForm):
    class Meta:
        model = Order
        fields = "delivery_address", "promocode", "user", "products"

class GroupForm(ModelForm):
    class Meta:
        model = Group
        fields = "name",