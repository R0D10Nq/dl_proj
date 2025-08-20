"""
core/constants.py — все ключевые имена, шаблоны путей и магические строки для ядра платформы
"""
from pathlib import Path
from django.conf import settings

# Базовые директории
BASE_DIR = Path (settings.BASE_DIR)
MODULES_DIR = BASE_DIR / 'modules'
SITES_DIR = BASE_DIR / '_sites'

# Стандартные имена
MODULES = 'modules'
MAINPAGE = 'mainpage'
DATA = 'data'
ELISTS = 'elists.yaml'
TEMPLATES = 'templates'
STATIC = 'static'
IMAGES = 'images'

# Файлы модулей
TPL_HTML = 'tpl.html'
STYLE_SCSS = 'style.scss'
SCRIPT_JS = 'script.js'
DATA_YAML = 'data.yaml'

# Шаблоны путей
MODULE_LANDING_PATH = MODULES_DIR / '{module}' / '{landing}' / '{filename}'
MODULE_MAINPAGE_PATH = MODULES_DIR / '{module}' / MAINPAGE / '{filename}'
SITE_DATA_PATH = SITES_DIR / '{landing}' / DATA / 'data.yaml'
SITE_ELISTS_PATH = SITES_DIR / '{landing}' / DATA / ELISTS

# Шаблон для template tag render_module
MODULES_BASE_TEMPLATE = 'modules_base/{module_name}.html'

# CORS
CORS_ALLOW_ORIGIN = '*'
CORS_ALLOW_METHODS = 'GET, POST, OPTIONS'
CORS_ALLOW_HEADERS = 'Content-Type, Authorization'

# --- Файлы и шаблоны для автогенерации модулей ---
MODULE_REQUIRED_FILES = [
	("tpl.html", "<!-- Модульный шаблон -->\n"),
	("style.scss", "// Стили модуля\n"),
	("script.js", "// JS модуля\n"),
	("images", None),  # Папка для картинок
	("data.yaml", "# YAML-данные модуля\n"),
]

MODULE_DEFAULTS = {
	'title': 'Заголовок',
	'nav_links': [],
	'description': 'Описание',
}
