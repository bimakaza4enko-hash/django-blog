from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404

from .forms import (
    UserRegistrationForm,
    UserLoginForm,
    RequestForm,
    AdminStatusForm,
    CategoryForm,
)
from .models import (
    User,
    Category,
    Request,
    STATUS_NEW,
    STATUS_IN_PROGRESS,
    STATUS_COMPLETED,
)


def is_admin(user):
    return user.is_staff or user.is_superuser


def index(request):
    completed = Request.objects.filter(status=STATUS_COMPLETED).order_by('-created_at')[:4]
    in_progress_count = Request.objects.filter(status=STATUS_IN_PROGRESS).count()
    return render(request, 'catalog/index.html', {
        'completed_requests': completed,
        'in_progress_count': in_progress_count,
    })


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Вы успешно зарегистрировались.')
            return redirect('profile')
    else:
        form = UserRegistrationForm()
    return render(request, 'authentication/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
            )
            if user is not None:
                login(request, user)
                messages.success(request, 'Вы успешно вошли в систему.')
                return redirect('profile')
            else:
                messages.error(request, 'Неправильное имя пользователя или пароль.')
    else:
        form = UserLoginForm()
    return render(request, 'authentication/login.html', {'form': form})


@login_required
def user_logout(request):
    logout(request)
    messages.success(request, 'Вы успешно вышли из системы.')
    return redirect('home')


@login_required
def profile(request):
    user_requests = Request.objects.filter(user=request.user).order_by('-created_at')
    status_filter = request.GET.get('status', '')
    if status_filter:
        user_requests = user_requests.filter(status=status_filter)
    return render(request, 'catalog/profile.html', {
        'user_requests': user_requests,
        'status_filter': status_filter,
    })


@login_required
def create_request(request):
    if request.method == 'POST':
        form = RequestForm(request.POST, request.FILES)
        if form.is_valid():
            req = form.save(commit=False)
            req.user = request.user
            req.status = STATUS_NEW
            req.save()
            messages.success(request, 'Заявка успешно создана.')
            return redirect('profile')
    else:
        form = RequestForm()
    return render(request, 'catalog/create_request.html', {'form': form})


@login_required
def delete_request(request, pk):
    req = get_object_or_404(Request, pk=pk, user=request.user)
    if not req.can_delete():
        messages.error(request, 'Невозможно удалить заявку со статусом «Принято в работу» или «Выполнено».')
        return redirect('profile')
    if request.method == 'POST':
        req.delete()
        messages.success(request, 'Заявка удалена.')
        return redirect('profile')
    return render(request, 'catalog/delete_request.html', {'request_obj': req})


@login_required
@user_passes_test(is_admin)
def admin_change_status(request, pk):
    req = get_object_or_404(Request, pk=pk)
    if req.status not in (STATUS_NEW,):
        messages.error(request, 'Статус можно изменить только для заявки со статусом «Новая».')
        return redirect('admin_requests')
    if request.method == 'POST':
        form = AdminStatusForm(request.POST, request.FILES)
        if form.is_valid():
            req.status = form.cleaned_data['status']
            if req.status == STATUS_COMPLETED:
                req.design_image = form.cleaned_data['design_image']
            if req.status == STATUS_IN_PROGRESS:
                req.admin_comment = form.cleaned_data['admin_comment']
            req.save()
            messages.success(request, 'Статус заявки обновлён.')
            return redirect('admin_requests')
    else:
        form = AdminStatusForm()
    return render(request, 'catalog/admin_change_status.html', {'form': form, 'request_obj': req})


@login_required
@user_passes_test(is_admin)
def admin_requests(request):
    all_requests = Request.objects.all().order_by('-created_at')
    status_filter = request.GET.get('status', '')
    if status_filter:
        all_requests = all_requests.filter(status=status_filter)
    return render(request, 'catalog/admin_requests.html', {
        'all_requests': all_requests,
        'status_filter': status_filter,
    })


@login_required
@user_passes_test(is_admin)
def admin_categories(request):
    categories = Category.objects.all()
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Категория добавлена.')
            return redirect('admin_categories')
    else:
        form = CategoryForm()
    return render(request, 'catalog/admin_categories.html', {'categories': categories, 'form': form})


@login_required
@user_passes_test(is_admin)
def admin_delete_category(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        Request.objects.filter(category=category).delete()
        category.delete()
        messages.success(request, 'Категория и её заявки удалены.')
        return redirect('admin_categories')
    return render(request, 'catalog/admin_delete_category.html', {'category': category})
