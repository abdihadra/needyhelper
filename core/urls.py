from django.urls import path
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    # Public URLs
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # User URLs
    path('dashboard/', views.dashboard, name='dashboard'),
    path('needy/registration/', views.needy_registration, name='needy_registration'),
    path('helper/registration/', views.helper_registration, name='helper_registration'),
    path('needy/list/', views.needy_list, name='needy_list'),
    path('needy/<int:pk>/', views.needy_detail, name='needy_detail'),
    path('help/<int:needy_id>/', views.help_now, name='help_now'),
    
    # Admin URLs
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/needy/', views.admin_needy_list, name='admin_needy_list'),
    path('admin/needy/<int:needy_id>/approve/', views.admin_approve_needy, name='admin_approve_needy'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)