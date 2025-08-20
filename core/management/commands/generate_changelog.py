import subprocess
from django.core.management.base import BaseCommand


class Command (BaseCommand):
	help = 'Генерирует CHANGELOG.md на основе git-логов'
	
	def add_arguments (self, parser):
		parser.add_argument (
			'--output', '-o', type = str, default = 'CHANGELOG.md',
			help = 'Путь для сохранения файла CHANGELOG'
		)
		parser.add_argument (
			'--since', '-s', type = str, default = None,
			help = 'Показывать коммиты начиная с указанного тега или даты (например "v1.0.0" или "2025-01-01")'
		)
	
	def handle (self, *args, **options):
		output = options ['output']
		since = options.get ('since')
		cmd = ['git', 'log', '--pretty=format:* %h %s (%an, %ad)', '--date=short']
		if since:
			cmd.insert (2, f'--since={since}')
		try:
			log = subprocess.check_output (cmd, universal_newlines = True)
		except subprocess.CalledProcessError as e:
			self.stderr.write (f'Ошибка при получении git-журнала: {e}')
			return
		header = '# CHANGELOG\n\n'
		with open (output, 'w', encoding = 'utf-8') as f:
			f.write (header + log)
		self.stdout.write (self.style.SUCCESS (f'CHANGELOG сохранён в {output}'))
