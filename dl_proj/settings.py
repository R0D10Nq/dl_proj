"""
Настройки Django для проекта dl_proj.

Сгенерированы через `django-admin startproject` (Django 5.1.7).
Документация:
- Руководство по настройкам: https://docs.djangoproject.com/en/5.1/topics/settings/
- Справочник настроек: https://docs.djangoproject.com/en/5.1/ref/settings/
"""

from pathlib import Path
import glob
import os
import environ

# Формируем пути внутри проекта через BASE_DIR / '<папка>'.
BASE_DIR = Path (__file__).resolve ().parent.parent

# Быстрый старт для разработки (не подходит для прода)
# Чеклист для деплоя и безопасности: https://docs.djangoproject.com/en/5.1/howto/deployment/checklist/

# ВАЖНО: держите SECRET_KEY в секрете и не коммитьте в репозиторий!
env = environ.Env(DEBUG=(bool, False))
environ.Env.read_env(BASE_DIR / '.env')

SECRET_KEY = env('SECRET_KEY')
DEBUG = env('DEBUG')

ALLOWED_HOSTS = [
	'localhost',
	'127.0.0.1',
	'mia-clinic-local.ru',
	'mainpage',
	'garant-implantaciya-local.ru',
	'mia-clinic2-local.ru',
	'dinastiyavrachey-allon4.blank.sinergium-local.ru',
]

# Определение компонентов приложения (INSTALLED_APPS, MIDDLEWARE и т.д.)

INSTALLED_APPS = [
	'django.contrib.admin',
	'django.contrib.auth',
	'django.contrib.contenttypes',
	'django.contrib.sessions',
	'django.contrib.messages',
	'django.contrib.staticfiles',
	# Кастомные приложения
	'core',
	# '_sites.skeleton',
	# '_sites.mia_clinic__ru',
	'_sites.mia_clinic_local__ru',
	'ckeditor',
	'ckeditor_uploader',
	'adminsortable2',
	'django_redis',
	'debug_toolbar',
	'whitenoise',  # Подключаем WhiteNoise для отдачи статических файлов
]

MIDDLEWARE = [
	'django.middleware.security.SecurityMiddleware',
	'whitenoise.middleware.WhiteNoiseMiddleware',  # Middleware для сжатия и отдачи статики через WhiteNoise
	'debug_toolbar.middleware.DebugToolbarMiddleware',
	'django.contrib.sessions.middleware.SessionMiddleware',
	'django.middleware.common.CommonMiddleware',
	'django.middleware.csrf.CsrfViewMiddleware',
	'django.contrib.auth.middleware.AuthenticationMiddleware',
	'django.contrib.messages.middleware.MessageMiddleware',
	'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

MIDDLEWARE += [
	'core.middleware_static_logger.StaticFilesLoggerMiddleware',
]

ROOT_URLCONF = 'dl_proj.urls'

TEMPLATES = [
	{
		'BACKEND': 'django.template.backends.django.DjangoTemplates',
		'DIRS': [
			os.path.join (BASE_DIR, '_sites', 'mainpage', 'templates'),
			os.path.join (BASE_DIR, '_sites', 'mia_clinic__ru', 'templates'),
			os.path.join (BASE_DIR, '_sites', 'mia_clinic_local__ru', 'templates'),
			
			os.path.join (BASE_DIR, 'modules'),
			os.path.join (BASE_DIR, '_sites', 'skeleton', 'templates'),
			os.path.join (BASE_DIR, 'core', 'templates'),
			# === Автоматически добавляем все modules/*/mainpage ===
			*[str (p) for p in (BASE_DIR / 'modules').glob ('*/mainpage')],
			# === Автоматически добавляем все _sites/*/templates ===
			*[str (p) for p in (BASE_DIR / '_sites').glob ('*/templates')],
		],
		'APP_DIRS': True,
		'OPTIONS': {
			'context_processors': [
				'django.template.context_processors.debug',
				'django.template.context_processors.request',
				'django.contrib.auth.context_processors.auth',
				'django.contrib.messages.context_processors.messages',
				'core.context_processors.global_settings',
			],
		},
	}
]

WSGI_APPLICATION = 'dl_proj.wsgi.application'

# Настройки базы данных
# Справочник: https://docs.djangoproject.com/ru/5.1/ref/settings/#databases

DATABASES = {
	'default': env.db_url('DATABASE_URL'),
}

# Конфигурация кеша Redis
CACHES = {
	'default': {
		# 'BACKEND': 'django_redis.cache.RedisCache',
		# 'LOCATION': env('REDIS_URL', default='redis://localhost:6379/1'),
		# 'OPTIONS': {'CLIENT_CLASS': 'django_redis.client.DefaultClient'},
		"BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "unique-snowflake",
	}
}

# Локализация и часовой пояс
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_L10N = True
USE_TZ = True
LOCALE_PATHS = [BASE_DIR / 'locale']

# Настройки статических файлов (CSS, JS, изображения)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Используем WhiteNoise для отдачи статики cжатой и с корректными заголовками кеширования
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# CKEditor settings
CKEDITOR_UPLOAD_PATH = "uploads/"
CKEDITOR_IMAGE_BACKEND = "pillow"
CKEDITOR_CONFIGS = {
	'default': {
		'toolbar': 'Custom',
		'toolbar_Custom': [
			['Bold', 'Italic', 'Underline', 'Strike', 'Link', 'Unlink'],
			['NumberedList', 'BulletedList', 'Blockquote'],
			['RemoveFormat', 'Source'],
			['Image', 'Table', 'HorizontalRule'],
			['Format', 'FontSize'],
			['TextColor', 'BGColor'],
			['Maximize'],
		],
		'height': 200,
		'width': 'auto',
		'language': 'ru',
		'extraPlugins': ','.join ([
			'uploadimage',
		]),
		'removePlugins': 'stylesheetparser',
		'allowedContent': True,
	}
}

from django.utils.translation import gettext_lazy as _

# Заголовки и названия админ-панели
ADMIN_SITE_HEADER = _('Управление лендингами')
ADMIN_SITE_TITLE = _('Админка MIA Clinic')
ADMIN_INDEX_TITLE = _('Добро пожаловать в систему управления контентом')

# Настройки для django-debug-toolbar
INTERNAL_IPS = ['127.0.0.1']

# Конфигурация логирования (форматтеры, хендлеры)
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{'
        }
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        }
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
}

# Валидация паролей (validators)
AUTH_PASSWORD_VALIDATORS = [
	{
		'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
	},
	{
		'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
	},
	{
		'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
	},
	{
		'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
	},
]

# Тип поля первичного ключа по умолчанию
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Настройки CKEditor
