import yaml
import json
from pathlib import Path
from django.core.management.base import BaseCommand
from core.constants import SITES_DIR


class Command (BaseCommand):
	help = 'Генерирует JSON-схему для всех YAML-файлов (draft-07)'
	
	def add_arguments (self, parser):
		parser.add_argument (
			'--output', '-o', type = str, default = 'yaml_schema.json',
			help = 'Путь для сохранения JSON-схемы'
		)
	
	def handle (self, *args, **options):
		output = options ['output']
		schema_all = {}
		for site_dir in SITES_DIR.iterdir ():
			data_dir = site_dir / 'data'
			if not data_dir.is_dir ():
				continue
			for file in sorted (data_dir.glob ('*.yaml')):
				try:
					content = file.read_text (encoding = 'utf-8')
					data = yaml.safe_load (content) or {}
				except Exception as e:
					self.stderr.write (f"Ошибка чтения {file}: {e}")
					continue
				schema = {
					'$schema': 'http://json-schema.org/draft-07/schema#',
					'type': 'object',
					'properties': {},
					'required': list (data.keys ())
				}
				for k, v in data.items ():
					t = 'string'
					if isinstance (v, bool):
						t = 'boolean'
					elif isinstance (v, (int, float)):
						t = 'number'
					elif isinstance (v, list):
						t = 'array'
					elif isinstance (v, dict):
						t = 'object'
					elif v is None:
						t = 'null'
					schema ['properties'] [k] = {'type': t}
				key = f"{site_dir.name}/{file.name}"
				schema_all [key] = schema
		with open (output, 'w', encoding = 'utf-8') as f:
			json.dump (schema_all, f, ensure_ascii = False, indent = 2)
		self.stdout.write (self.style.SUCCESS (f"Схема сохранена в {output}"))
