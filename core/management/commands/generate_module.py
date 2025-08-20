from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from pathlib import Path
from core.constants import MODULES_DIR, MAINPAGE, MODULE_REQUIRED_FILES


class Command (BaseCommand):
	help = 'Создает scaffold нового модуля в modules/<name>/mainpage'
	
	def add_arguments (self, parser):
		parser.add_argument ('name', type = str, help = 'Имя нового модуля')
	
	def handle (self, *args, **options):
		module_name = options ['name']
		base = Path (settings.BASE_DIR)
		module_path = base / MODULES_DIR.name / module_name / MAINPAGE
		if module_path.exists ():
			raise CommandError (f'Модуль {module_name} уже существует: {module_path}')
		# Создаем структуру
		for filename, content in MODULE_REQUIRED_FILES:
			target = base / MODULES_DIR.name / module_name / MAINPAGE / filename
			if content is None:
				self.stdout.write (f'Создаем папку {target}')
				target.mkdir (parents = True, exist_ok = True)
			else:
				self.stdout.write (f'Создаем файл {target}')
				target.parent.mkdir (parents = True, exist_ok = True)
				target.write_text (content, encoding = 'utf-8')
		self.stdout.write (self.style.SUCCESS (f'Scaffold модуля {module_name} создан'))
