import os
from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from pathlib import Path
from core.constants import MODULE_REQUIRED_FILES, MODULE_DEFAULTS
import yaml


class Command (BaseCommand):
	help = 'Создаёт структуру нового модуля (tpl.html, style.scss, script.js, images/, data.yaml) на базе MODULE_REQUIRED_FILES.'
	
	def add_arguments (self, parser):
		parser.add_argument ('name', type = str, help = 'Имя нового модуля (латиницей, без пробелов)')
	
	def handle (self, *args, **options):
		name = options ['name']
		base_dir = Path (settings.BASE_DIR) / 'modules' / name
		os.makedirs (base_dir, exist_ok = True)
		created = []
		for fname, content in MODULE_REQUIRED_FILES:
			fpath = base_dir / fname
			if fname == 'images':
				os.makedirs (fpath, exist_ok = True)
				created.append (str (fpath))
			elif fname == 'data.yaml':
				with open (fpath, 'w', encoding = 'utf-8') as f:
					yaml.dump (MODULE_DEFAULTS, f, allow_unicode = True, sort_keys = False)
				created.append (str (fpath))
			else:
				with open (fpath, 'w', encoding = 'utf-8') as f:
					f.write (content or '')
				created.append (str (fpath))
		self.stdout.write (self.style.SUCCESS (f"Модуль '{name}' создан: " + ', '.join (created)))
