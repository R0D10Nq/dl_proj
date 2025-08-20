import json
from pathlib import Path
from django.core.management.base import BaseCommand
from django.conf import settings
from jsonschema import Draft7Validator, ValidationError


class Command (BaseCommand):
	help = 'Проверяет YAML-файлы на соответствие JSON-схеме'
	
	def add_arguments (self, parser):
		parser.add_argument (
			'--schema', '-s', type = str, default = 'yaml_schema.json',
			help = 'Путь к JSON-схеме, сгенерированной generate_yaml_schema'
		)
	
	def handle (self, *args, **options):
		schema_path = Path (options ['schema'])
		if not schema_path.exists ():
			self.stderr.write (f'Файл схемы не найден: {schema_path}')
			return
		schema_all = json.loads (schema_path.read_text (encoding = 'utf-8'))
		errors_found = False
		for key, schema in schema_all.items ():
			site, fname = key.split ('/')
			yaml_path = Path (settings.BASE_DIR) / '_sites' / site / 'data' / fname
			if not yaml_path.exists ():
				self.stderr.write (f'YAML не найден: {yaml_path}')
				continue
			data = None
			try:
				import yaml
				data = yaml.safe_load (yaml_path.read_text (encoding = 'utf-8')) or {}
			except Exception as e:
				self.stderr.write (f'Ошибка чтения {yaml_path}: {e}')
				errors_found = True
				continue
			validator = Draft7Validator (schema)
			for error in validator.iter_errors (data):
				path = ".".join (map (str, error.path)) or 'root'
				self.stderr.write (f'{key}: ошибка в {path} -> {error.message}')
				errors_found = True
		if not errors_found:
			self.stdout.write (self.style.SUCCESS ('Все YAML-файлы валидны по схеме.'))
