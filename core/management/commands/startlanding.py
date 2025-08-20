import os
from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from pathlib import Path

SKELETON_DIR = Path (settings.BASE_DIR) / '_sites' / 'skeleton'
MODULES_BASE_DIR = Path (settings.BASE_DIR) / 'modules' / 'modules_base'

TEMPLATE_LANDING = '''{%% extends "skeleton/base.html" %%}

{%% block title %%}{{ title|default:"Лендинг" }}{%% endblock %%}

{%% block content %%}
    <h2>{{ subtitle|default:"Добро пожаловать!" }}</h2>
    <p>{{ hero_text|default:"Это новый лендинг на базе skeleton." }}</p>
    {%% load render_module %%}
    {%% render_module "hero" %%}
{%% endblock %%}
'''

TEMPLATE_DATA_YAML = '''title: "Заголовок лендинга"
subtitle: "Подзаголовок лендинга"
hero_text: "Текст для hero-блока"
'''

TEMPLATE_ELISTS_YAML = '''features:
  - title: "Преимущество 1"
    description: "Описание преимущества 1."
reviews:
  - author: "Имя Фамилия"
    text: "Ваш отзыв о платформе."
'''


class Command (BaseCommand):
	help = 'Создаёт структуру нового лендинга (шаблон, data.yaml, elists.yaml) по skeleton.'
	
	def add_arguments (self, parser):
		parser.add_argument ('name', type = str, help = 'Имя нового лендинга (латиницей, без пробелов)')
	
	def handle (self, *args, **options):
		name = options ['name']
		base_dir = Path (settings.BASE_DIR) / '_sites' / name
		tpl_dir = base_dir / 'templates' / name
		data_dir = base_dir / 'data'
		os.makedirs (tpl_dir, exist_ok = True)
		os.makedirs (data_dir, exist_ok = True)
		# Шаблон лендинга
		tpl_path = tpl_dir / f'{name}.html'
		with open (tpl_path, 'w', encoding = 'utf-8') as f:
			f.write (TEMPLATE_LANDING)
		# data.yaml
		data_path = data_dir / 'data.yaml'
		with open (data_path, 'w', encoding = 'utf-8') as f:
			f.write (TEMPLATE_DATA_YAML)
		# elists.yaml
		elists_path = data_dir / 'elists.yaml'
		with open (elists_path, 'w', encoding = 'utf-8') as f:
			f.write (TEMPLATE_ELISTS_YAML)
		# views.py
		views_path = base_dir / 'views.py'
		view_code = f'''from django.shortcuts import render\nfrom core.utils import load_landing_data, load_elists\n\ndef {name}(request):\n    data = load_landing_data('{name}')\n    elists = load_elists('{name}')\n    context = {{**data, 'elists': elists}}\n    return render(request, '{name}/{name}.html', context)\n'''
		with open (views_path, 'w', encoding = 'utf-8') as f:
			f.write (view_code)
		# url-фрагмент
		url_fragment = f"from _sites.{name}.views import {name}\npath('{name}/', {name}, name='{name}'),"
		self.stdout.write (self.style.SUCCESS (f'Лендинг {name} создан:'))
		self.stdout.write (f'- {tpl_path}')
		self.stdout.write (f'- {data_path}')
		self.stdout.write (f'- {elists_path}')
		self.stdout.write (self.style.SUCCESS (f'views.py создан: {views_path}'))
		self.stdout.write (self.style.WARNING ('Добавь в urls.py:'))
		self.stdout.write (url_fragment)
