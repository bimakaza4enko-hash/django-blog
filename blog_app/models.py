import re

from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


def validate_cyrillic(value):
    if not re.match(r'^[А-Яа-яЁё\s\-]+$', value):
        raise ValidationError('ФИО должно содержать только кириллические буквы, дефис и пробелы.')


def validate_image_format(value):
    ext = value.name.split('.')[-1].lower()
    if ext not in ('jpg', 'jpeg', 'png', 'bmp'):
        raise ValidationError('Допустимые форматы: jpg, jpeg, png, bmp.')
    if value.size > 2 * 1024 * 1024:
        raise ValidationError('Максимальный размер файла — 2 МБ.')


class User(AbstractUser):
    full_name = models.CharField(
        max_length=254,
        verbose_name='ФИО',
        validators=[validate_cyrillic],
    )

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email', 'full_name']

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.full_name or self.username


class Category(models.Model):
    name = models.CharField(max_length=255, unique=True, verbose_name='Название категории')

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name


STATUS_NEW = 'new'
STATUS_IN_PROGRESS = 'in_progress'
STATUS_COMPLETED = 'completed'

STATUS_CHOICES = [
    (STATUS_NEW, 'Новая'),
    (STATUS_IN_PROGRESS, 'Принято в работу'),
    (STATUS_COMPLETED, 'Выполнено'),
]


class Request(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Заказчик')
    title = models.CharField(max_length=255, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, verbose_name='Категория')
    photo = models.FileField(upload_to='requests/', validators=[validate_image_format], verbose_name='Фото помещения')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW, verbose_name='Статус')
    created_at = models.DateTimeField(default=timezone.now, verbose_name='Дата добавления')
    design_image = models.FileField(upload_to='designs/', blank=True, null=True, verbose_name='Изображение дизайна')
    admin_comment = models.TextField(blank=True, null=True, verbose_name='Комментарий администратора')

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} ({self.get_status_display()})'

    def can_delete(self):
        return self.status == STATUS_NEW
