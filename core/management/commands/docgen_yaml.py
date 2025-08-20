import yaml
from pathlib import Path
from django.core.management.base import BaseCommand
from core.constants import SITES_DIR


class Command (BaseCommand):
	help = 'Генерирует документацию по структуре YAML для всех сайтов в формате Markdown'
	
	def add_arguments (self, parser):
		parser.add_argument (
			'--output', '-o', type = str,
			help = 'Путь для сохранения Markdown-документации'
		)
	
	def handle (self, *args, **options):
		output = options.get ('output')
		lines: list [str] = []
		for site_dir in SITES_DIR.iterdir ():
			data_dir = site_dir / 'data'
			if not data_dir.is_dir ():
				continue
			lines.append (f"# Site: {site_dir.name}")
			for file in sorted (data_dir.glob ('*.yaml')):
				lines.append (f"## {file.name}")
				try:
					content = file.read_text (encoding = 'utf-8')
					data = yaml.safe_load (content) or {}
				except Exception as e:
					self.stderr.write (f"Ошибка загрузки {file}: {e}")
					continue
				for key in self._iter_keys (data):
					lines.append (f"- `{key}`")
				lines.append ("")
		doc = "\n".join (lines)
		if output:
			Path (output).write_text (doc, encoding = 'utf-8')
			self.stdout.write (f"Документация сохранена в {output}")
		else:
			self.stdout.write (doc)
	
	def _iter_keys (self, data: dict, prefix: str = ""):
		for k, v in data.items ():
			full = f"{prefix}{k}"
			yield full
			if isinstance (v, dict):
				yield from self._iter_keys (v, f"{full}.")
