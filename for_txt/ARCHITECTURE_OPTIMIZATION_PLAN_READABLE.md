# План оптимизации архитектуры и кода

Версия Python/Django: **Python 3.12 / Django 5.1.7** (смотрим `requirements.txt` и `settings.py`).

---

## 1. Быстрый обзор текущего состояния

### Структура проекта
- `dl_proj/` — настройки Django (settings, urls, asgi / wsgi)
- `core/` — базовые модели, шаблоны, middleware, management-команды, утилиты
- `modules/` — независимые «плагины»; внутри могут быть свои шаблоны `mainpage`
- `_sites/` — набор лендингов; у каждого свои `templates` и `static`
- `static_build/`, `vite.config.js` — фронтенд-сборка (Vite)
- **База данных** — SQLite (`db.sqlite3`)

### Как всё запускается
- Локальный режим (`DEBUG=True`); секретный ключ лежит в репозитории
- Запуск: `python manage.py runserver`

### Важные библиотеки
- `ckeditor`, `adminsortable2`

### Проблемы инфраструктуры
- CI/CD отсутствует
- Тесты есть, но покрытие < 5 %
- Логирование только через простой middleware
- Пути к статике прописаны вручную

## 2. Узкие места и риски

| Категория            | Проблема                                        | Чем грозит                  |
|----------------------|-------------------------------------------------|-----------------------------|
| **Масштабируемость** | SQLite, нет репликации                          | сбои при > 1 процессе       |
|                      | Django раздаёт статику                          | перегрузка Gunicorn/uWSGI   |
|                      | Нет кэша                                        | высокая латентность         |
| **Производительность** | N+1-запросы, нет `select_related`/`prefetch`     | медленные страницы          |
|                      | Нет минификации фронтенда                       | долгие загрузки             |
| **Безопасность**     | `DEBUG=True`, ключ в гите                       | утечка данных               |
|                      | Не везде CSRF-теги                              | XSRF-атаки                  |
|                      | Широкий `ALLOWED_HOSTS`                         | host-header атаки           |
| **Кодовая база**     | Рус-англ имена, нет pre-commit-хуков            | высокий bus-factor          |

## 3. Пять ключевых действий (для pet-проекта)

1. **Хранить конфиги в `.env`**  
   Быстрая смена параметров без правки кода (`django-environ`).
2. **Перейти на PostgreSQL (опционально)**  
   Если хочется поиграть с SQL-фичами. Поднять контейнер через `docker compose`.
3. **Redis как «песочница» для кэша**  
   Попрактиковаться с `django-redis` и инвалидацией кэша.
4. **Автоформат и линт**  
   `pre-commit` (black, isort, flake8, djlint) — чистый код одним коммитом.
5. **Debug & тесты**  
   `django-debug-toolbar`, `pytest-django`, coverage ≥ 60 % для экспериментов.

## 4. Замечания к стилю кода

- Запустить `black` (отступы, длина строк < 120).
- Добавить `__str__` и `verbose_name` в моделях.
- Аннотации типов + `mypy --strict`.
- Все строки через `gettext_lazy` для i18n.
- ORM: использовать `select_related`/`prefetch_related`; вынести логику в менеджеры.
- Файлы > 300 строк — разделить по принципу SRP.
- Убрать побочные эффекты в импортах (см. `core/constants.py`).
- vite.config.js:
  - подробные комментарии и JSDoc
  - автоматический сбор точек входа (`getLandingEntrypoints`)
  - кастомная логика именования (entryFileNames, assetFileNames) и лог ассетов
  - настройки dev-server (порт 5173, open=false, strictPort=true) и alias `@`

## 5. Чек-лист внедрения (помечайте галочками)

| # | Действие | Команда | ☐ |
|---|----------|---------|---|
| 1 | Создать ветку | `git checkout -b feat/dev-improvements` | |
| 2 | Подключить `django-environ`, вынести секреты | `cp .env.example .env` | |
| 3 | Поднять `docker-compose` (Postgres + Redis) | `docker compose up -d` | |
| 4 | Прогнать миграции | `python manage.py migrate` | |
| 5 | Настроить Redis-кэш | см. diff ниже | |
| 6 | Установить pre-commit | `pre-commit install` | |
| 7 | Добавить Django Debug Toolbar | `pip install django-debug-toolbar` | |
| 8 | Запустить тесты | `pytest` | |
| 9 | Обновить документацию |  | |

### Пример diff для шага 5

```diff
- DEBUG = True
- SECRET_KEY = 'django-insecure-…'
- DATABASES = {
-   'default': {
-       'ENGINE': 'django.db.backends.sqlite3',
-       'NAME': BASE_DIR / 'db.sqlite3',
-   }
- }
+ import environ
+
+ env = environ.Env(DEBUG=(bool, False))
+ environ.Env.read_env(BASE_DIR / '.env')
+
+ DEBUG = env('DEBUG')
+ SECRET_KEY = env('SECRET_KEY')
+
+ DATABASES = {
+   'default': env.dj_db_url('DATABASE_URL'),
+ }
+
+ CACHES = {
+   'default': {
+     'BACKEND': 'django_redis.cache.RedisCache',
+     'LOCATION': env('REDIS_URL', default='redis://localhost:6379/1'),
+     'OPTIONS': {'CLIENT_CLASS': 'django_redis.client.DefaultClient'},
+   }
+ }
```

---

> Если нужно больше деталей — пингуйте 👋
