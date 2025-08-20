import csv
import yaml
from pathlib import Path
from django.core.management.base import BaseCommand
from core.constants import SITES_DIR


class Command (BaseCommand):
	help = 'Экспортирует содержимое YAML в CSV для аналитики'
	
	def add_arguments (self, parser):
		parser.add_argument (
			'--output-dir', '-o', type = str, default = 'yaml_csv_exports',
			help = 'Каталог для сохранения CSV-файлов'
		)
	
	def handle (self, *args, **options):
		output_dir = Path (options ['output_dir'])
		output_dir.mkdir (parents = True, exist_ok = True)
		for site_dir in SITES_DIR.iterdir ():
			data_dir = site_dir / 'data'
			if not data_dir.is_dir ():
				continue
			for yaml_file in sorted (data_dir.glob ('*.yaml')):
				try:
					content = yaml_file.read_text (encoding = 'utf-8')
					data = yaml.safe_load (content) or {}
				except Exception as e:
					self.stderr.write (f'Ошибка чтения {yaml_file}: {e}')
					continue
				# flatten nested dicts
				flat: dict [str, str] = {}
				
				def _flatten (d, prefix = ''):
					for k, v in d.items ():
						key = f"{prefix}{k}" if prefix else k
						if isinstance (v, dict):
							_flatten (v, key + '.')
						elif isinstance (v, list):
							flat [key] = ','.join (str (x) for x in v)
						else:
							flat [key] = str (v)
				
				_flatten (data)
				csv_path = output_dir / f"{site_dir.name}_{yaml_file.stem}.csv"
				with csv_path.open ('w', newline = '', encoding = 'utf-8') as f:
					writer = csv.writer (f)
					writer.writerow (['key', 'value'])
					for fk, fv in flat.items ():
						writer.writerow ([fk, fv])
				self.stdout.write (self.style.SUCCESS (f'CSV сохранён: {csv_path}'))
