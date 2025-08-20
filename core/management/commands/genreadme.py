from django.core.management.base import BaseCommand
from pathlib import Path

README_TPL = """# {name}

- Шаблон: {template}
- Стили: {scss}
- JS: {js}

Описание:
{desc}

Пример использования:
{{% load render_module %}}
{{% render_module "{module}" %}}
"""


class Command (BaseCommand):
	help = 'Генерирует README для модуля или лендинга'
	
	def add_arguments (self, parser):
		parser.add_argument ('type', choices = ['module', 'landing'])
		parser.add_argument ('name')
		parser.add_argument ('--desc', default = 'Описание не указано')
	
	def handle (self, type, name, desc, **options):
		if type == 'module':
			base = Path ('modules/modules_base')
			template = base / 'templates' / 'modules_base' / f'{name}.html'
			scss = base / 'static' / 'modules_base' / f'{name}.scss'
			js = base / 'static' / 'modules_base' / f'{name}.js'
			out = base / f'README_{name}.md'
			module = name
		else:
			base = Path (f'_sites/{name}')
			template = base / 'templates' / name / f'{name}.html'
			scss = base / 'static' / name / 'index.scss'
			js = base / 'static' / name / 'index.js'
			out = base / 'README.md'
			module = name
		out.write_text (README_TPL.format (
			name = name,
			template = template,
			scss = scss,
			js = js,
			desc = desc,
			module = module
		), encoding = 'utf-8')
		self.stdout.write (self.style.SUCCESS (f'README создан: {out}'))
