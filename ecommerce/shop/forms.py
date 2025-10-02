from django import forms

from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from shop.models import Category,Product

class SignupForm(UserCreationForm):
    class Meta:
        model=User
        fields=['username','password1','password2','email']

class LoginForm(forms.Form):
    name=forms.CharField(max_length=50)
    password=forms.CharField()


class CategoryForm(forms.ModelForm):
    class Meta:
        model=Category
        fields="__all__"


class ProductForm(forms.ModelForm):
    class Meta:
        model=Product
        fields=['name','description','image','price','stock','category']