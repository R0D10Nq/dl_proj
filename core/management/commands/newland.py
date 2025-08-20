import os
from django.core.management.base import BaseCommand
from django.conf import settings
from pathlib import Path

BASE_TEMPLATE = '''<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>{% block title %}{{ header.logo_text|default:"Лендинг" }}{% endblock %}</title>
    {% load static %}
    <link rel="stylesheet" href="{% static '{{ name }}/style.css' %}">
    {% block head_extra %}{% endblock %}
</head>
<body>
    {% block content %}{% endblock %}
    {% block scripts_extra %}{% endblock %}
</body>
</html>
'''

MAIN_TEMPLATE = '''{% extends "{{ name }}/base.html" %}
{% load static %}
{% block content %}
  {% for tpl in tpls %}
    {% include tpl %}
  {% endfor %}
{% endblock %}
'''

README = '''# {{ name }}

Стартовый лендинг создан автоматически.

- Шаблон: templates/{{ name }}/{{ name }}.html
- Базовый шаблон: templates/{{ name }}/base.html
- Данные: data/*.yaml
- View: views.py

1. Добавь модули в modules.py.
2. Создай/добавь tpl.html для нужных модулей.
3. Заполни data/*.yaml.
4. Проверь маршрут в urls.py.
'''

VIEW_CODE = '''from django.shortcuts import render
from pathlib import Path
import yaml

def load_yaml(path):
    if not Path(path).exists():
        return {}
    with open(path, encoding='utf-8') as f:
        return yaml.safe_load(f) or {}

def mainpage(request):
    from modules.modules import MODULES
    tpls = [f"modules/{{m}}/{{ name }}/tpl.html" for m in MODULES]
    context = {
        "tpls": tpls,
        "header": load_yaml("{data_dir}/header.yaml"),
        "first_screen": load_yaml("{data_dir}/first-screen.yaml"),
    }
    return render(request, "{name}/{name}.html", context)
'''

DATA_HEADER = 'logo_text: "Логотип"\nmenu: []\nphone: ""\n'
DATA_FIRST_SCREEN = 'title: "Заголовок"\nsubtitle: "Подзаголовок"\ndescription: "Описание"\ncta: ""\n'


class Command (BaseCommand):
	help = 'Создаёт структуру нового лендинга (шаблоны, data, views)'
	
	def add_arguments (self, parser):
		parser.add_argument ('name', type = str, help = 'Имя нового лендинга (латиницей, без пробелов)')
	
	def handle (self, *args, **options):
		name = options ['name']
		base_dir = Path (settings.BASE_DIR) / '_sites' / name
		tpl_dir = base_dir / 'templates' / name
		data_dir = base_dir / 'data'
		os.makedirs (tpl_dir, exist_ok = True)
		os.makedirs (data_dir, exist_ok = True)
		# base.html
		with open (tpl_dir / 'base.html', 'w', encoding = 'utf-8') as f:
			f.write (BASE_TEMPLATE.replace ('{{ name }}', name))
		# mainpage.html
		with open (tpl_dir / f'{name}.html', 'w', encoding = 'utf-8') as f:
			f.write (MAIN_TEMPLATE.replace ('{{ name }}', name))
		# README.md
		with open (base_dir / 'README.md', 'w', encoding = 'utf-8') as f:
			f.write (README.replace ('{{ name }}', name))
		# views.py
		view_code = VIEW_CODE.replace ('{name}', name).replace ('{data_dir}', str (data_dir).replace ('\\', '/'))
		with open (base_dir / 'views.py', 'w', encoding = 'utf-8') as f:
			f.write (view_code)
		# data/header.yaml
		with open (data_dir / 'header.yaml', 'w', encoding = 'utf-8') as f:
			f.write (DATA_HEADER)
		# data/first-screen.yaml
		with open (data_dir / 'first-screen.yaml', 'w', encoding = 'utf-8') as f:
			f.write (DATA_FIRST_SCREEN)
		self.stdout.write (self.style.SUCCESS (f'Лендинг {name} создан:'))
		self.stdout.write (f'- {tpl_dir / (name + ".html")}')
		self.stdout.write (f'- {tpl_dir / "base.html"}')
		self.stdout.write (f'- {data_dir / "header.yaml"}')
		self.stdout.write (f'- {data_dir / "first-screen.yaml"}')
		self.stdout.write (f'- {base_dir / "views.py"}')
		add_url = input ('Добавить маршрут в urls.py? [да/нет]: ').strip ().lower ()
		if add_url.startswith ('д'):
			url_line = f"from _sites.{name}.views import mainpage as {name}_view\npath('{name}/', {name}_view, name='{name}'),\n"
			urls_py = Path (settings.BASE_DIR) / 'core' / 'urls.py'
			with open (urls_py, 'a', encoding = 'utf-8') as f:
				f.write ('\n' + url_line)
			self.stdout.write (self.style.SUCCESS ('Маршрут добавлен в core/urls.py'))
		self.stdout.write ('Готово! Следуй инструкции из README.md')
