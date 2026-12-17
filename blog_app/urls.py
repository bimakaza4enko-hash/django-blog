from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('request/create/', views.create_request, name='create_request'),
    path('request/<int:pk>/delete/', views.delete_request, name='delete_request'),
    path('admin/requests/', views.admin_requests, name='admin_requests'),
    path('admin/request/<int:pk>/status/', views.admin_change_status, name='admin_change_status'),
    path('admin/categories/', views.admin_categories, name='admin_categories'),
    path('admin/category/<int:pk>/delete/', views.admin_delete_category, name='admin_delete_category'),
]
