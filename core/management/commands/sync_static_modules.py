import shutil
import os
import yaml
from django.core.management.base import BaseCommand
from django.conf import settings
from core.constants import MODULES_DIR, MAINPAGE
from pathlib import Path


class Command (BaseCommand):
	help = 'Копирует статические файлы всех модулей в static_build/'
	
	def handle (self, *args, **options):
		base = Path (settings.BASE_DIR)
		modules_path = base / MODULES_DIR.name
		target_base = base / 'static_build'
		# Очищаем целевую папку
		if target_base.exists ():
			shutil.rmtree (target_base)
		# Копируем файлы
		for module_dir in modules_path.iterdir ():
			mainpage_dir = module_dir / MAINPAGE
			if not mainpage_dir.is_dir ():
				continue
			for item in mainpage_dir.iterdir ():
				# статические файлы и папки
				if item.suffix in ('.scss', '.js') or item.is_dir ():
					dest = target_base / module_dir.name / item.name
					if item.is_dir ():
						shutil.copytree (item, dest, dirs_exist_ok = True)
					else:
						dest.parent.mkdir (parents = True, exist_ok = True)
						shutil.copy2 (item, dest)
		self.stdout.write (self.style.SUCCESS ('Статик модули успешно синхронизированы'))
