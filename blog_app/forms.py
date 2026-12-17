import re

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

from .models import User, Category, Request, STATUS_NEW, STATUS_IN_PROGRESS, STATUS_COMPLETED


class UserRegistrationForm(UserCreationForm):
    full_name = forms.CharField(
        label='ФИО',
        max_length=254,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ФИО (кириллица)'}),
    )
    consent = forms.BooleanField(
        label='Согласие на обработку персональных данных',
        required=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'full_name', 'password1', 'password2', 'consent']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Логин (латиница, дефис)'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
        }

    def clean_username(self):
        username = self.cleaned_data.get('username', '')
        if not re.match(r'^[A-Za-z\-]+$', username):
            raise ValidationError('Логин может содержать только латинские буквы и дефис.')
        if User.objects.filter(username=username).exists():
            raise ValidationError('Пользователь с таким логином уже существует.')
        return username

    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name', '')
        if not re.match(r'^[А-Яа-яЁё\s\-]+$', full_name):
            raise ValidationError('ФИО должно содержать только кириллические буквы, дефис и пробелы.')
        return full_name

    def clean_email(self):
        email = self.cleaned_data.get('email', '')
        if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
            raise ValidationError('Введите корректный email-адрес.')
        if User.objects.filter(email=email).exists():
            raise ValidationError('Пользователь с таким email уже существует.')
        return email


class UserLoginForm(forms.Form):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите логин'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Введите пароль'})
    )


class RequestForm(forms.ModelForm):
    class Meta:
        model = Request
        fields = ['title', 'description', 'category', 'photo']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название заявки'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Описание', 'rows': 4}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'photo': forms.ClearableFileInput(attrs={'class': 'form-control-file'}),
        }

    def clean_photo(self):
        photo = self.cleaned_data.get('photo')
        if photo:
            ext = photo.name.split('.')[-1].lower()
            if ext not in ('jpg', 'jpeg', 'png', 'bmp'):
                raise ValidationError('Допустимые форматы: jpg, jpeg, png, bmp.')
            if photo.size > 2 * 1024 * 1024:
                raise ValidationError('Максимальный размер файла — 2 МБ.')
        return photo


class AdminStatusForm(forms.Form):
    status = forms.ChoiceField(
        choices=[
            (STATUS_IN_PROGRESS, 'Принято в работу'),
            (STATUS_COMPLETED, 'Выполнено'),
        ],
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    design_image = forms.FileField(
        required=False,
        widget=forms.ClearableFileInput(attrs={'class': 'form-control-file'}),
    )
    admin_comment = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Комментарий', 'rows': 3}),
    )

    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        design_image = cleaned_data.get('design_image')
        admin_comment = cleaned_data.get('admin_comment')

        if status == STATUS_COMPLETED and not design_image:
            raise ValidationError('Для статуса «Выполнено» обязательно прикрепить изображение дизайна.')
        if status == STATUS_IN_PROGRESS and not admin_comment:
            raise ValidationError('Для статуса «Принято в работу» обязательно указать комментарий.')
        return cleaned_data


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название категории'}),
        }
