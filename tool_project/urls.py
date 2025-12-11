from django.contrib import admin
from django.urls import path, include # <--- Add 'include'
from django.conf import settings
from django.conf.urls.static import static
from inventory import views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # This single line adds urls for login, logout, password reset, etc.
    path('accounts/', include('django.contrib.auth.urls')),
    
    # We also need a custom path for Signing Up (Django doesn't provide this by default)
    path('accounts/signup/', views.signup, name='signup'),

    path('', views.tool_gallery, name='gallery'),
    path('tool/<int:tool_id>/', views.tool_detail, name='tool_detail'),
    
    # NEW PATH
    path('tool/add/', views.add_tool, name='add_tool'),
    
    # --- NEW DASHBOARD PATHS ---
    path('dashboard/', views.my_dashboard, name='dashboard'),
    path('dashboard/history/', views.request_history, name='request_history'), # <--- NEW
    path('tool/edit/<int:tool_id>/', views.edit_tool, name='edit_tool'),
    path('tool/delete/<int:tool_id>/', views.delete_tool, name='delete_tool'),
    
    # ... existing dashboard paths ...
    path('request/approve/<int:request_id>/', views.approve_request, name='approve_request'),
    path('request/deny/<int:request_id>/', views.deny_request, name='deny_request'),
    
    path('request/return/<int:request_id>/', views.return_tool, name='return_tool'),
    path('profile/', views.edit_profile, name='edit_profile'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)