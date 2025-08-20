"""
Конфигурация маршрутизации URL для проекта dl_proj.

Список `urlpatterns` сопоставляет пути (routes) с представлениями (views).
Подробнее в официальной документации: https://docs.djangoproject.com/ru/5.1/topics/http/urls/

Примеры:
  Функциональные представления:
    1. `from my_app import views`
    2. `path('', views.home, name='home')`
  Классовые представления:
    1. `from other_app.views import Home`
    2. `path('', Home.as_view(), name='home')`
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
import debug_toolbar
from core.views import universal_landing, api_feedback, api_data, universal_landing_preview
from core.views import api_preview_save

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/feedback/', api_feedback, name='api_feedback'),
    path('api/data/<str:landing_name>/', api_data, name='api_data'),
    path('api/preview/<str:landing_name>/', api_preview_save, name='api_preview_save'),
    path('preview/<str:landing_name>/', universal_landing_preview, name='universal_landing_preview'),
    # Универсальный маршрут для мультилендинговости по домену
    path('', universal_landing, name='universal_landing'),
]

if settings.DEBUG:
    urlpatterns = [
        path('__debug__/', include(debug_toolbar.urls)),
    ] + urlpatterns
