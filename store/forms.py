from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from .models import Product

User = get_user_model()


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    is_farmer = forms.BooleanField(required=False, help_text='Register as a farmer (can add products)')

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2', 'is_farmer')


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ('name', 'category', 'subcategory', 'quantity', 'description', 'price', 'image', 'is_available')
