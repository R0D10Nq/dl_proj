import os
import shutil
import re
import yaml
from pathlib import Path
from django.core.management.base import BaseCommand
from django.conf import settings


class Command (BaseCommand):
	help = 'Клонирует лендинг и все модули ленда.'
	
	def prompt (self, question):
		return input (question).strip ().lower ()
	
	def handle (self, *args, **options):
		src = self.prompt ('Название лендинга, который нужно клонировать: ')
		dst = self.prompt ('Название нового лендинга: ')
		clear_data = self.prompt ('Очистить данные (data/*.yaml)? [да/нет]: ')
		clear_mode = None
		if clear_data.startswith ('д'):
			print ('Варианты очистки:')
			print ('1. Реализовать через словарь “ключей по умолчанию”')
			print ('2. Оставить только ключи, значения пустые')
			print ('3. Сделать “умную” очистку: для списков — пустой список, для строк — пусто, для чисел — 0')
			clear_mode = self.prompt ('Выбери режим очистки (1/2/3): ')
		add_url = self.prompt ('Добавить маршрут в urls.py? [да/нет]: ')
		
		src_dir = Path (settings.BASE_DIR) / '_sites' / src
		dst_dir = Path (settings.BASE_DIR) / '_sites' / dst
		if dst_dir.exists ():
			self.stdout.write (self.style.ERROR ('Такой лендинг уже существует!'))
			return
		shutil.copytree (src_dir, dst_dir)
		# Рекурсивно заменить все вхождения src -> dst в файлах и именах файлов
		text_exts = {'.py', '.html', '.yaml', '.yml', '.txt', '.md', '.css', '.js'}
		for root, dirs, files in os.walk (dst_dir):
			for name in files:
				file_path = Path (root) / name
				# Переименовать файл если надо
				if src in name:
					new_name = name.replace (src, dst)
					file_path.rename (Path (root) / new_name)
					file_path = Path (root) / new_name
				# Только для текстовых файлов
				if file_path.suffix.lower () in text_exts:
					try:
						with open (file_path, 'r', encoding = 'utf-8') as f:
							content = f.read ()
						content = re.sub (src, dst, content)
						with open (file_path, 'w', encoding = 'utf-8') as f:
							f.write (content)
					except Exception as e:
						print (f'Не удалось обработать файл {file_path}: {e}')
		# Переименовать папки
		for root, dirs, files in os.walk (dst_dir, topdown = False):
			for name in dirs:
				dir_path = Path (root) / name
				if src in name:
					new_name = name.replace (src, dst)
					dir_path.rename (Path (root) / new_name)
		# Очистка данных
		if clear_data.startswith ('д'):
			data_dir = dst_dir / 'data'
			for fname in os.listdir (data_dir):
				if fname.endswith ('.yaml'):
					path = data_dir / fname
					with open (path, encoding = 'utf-8') as f:
						data = yaml.safe_load (f) or {}
					if clear_mode == '1':
						# Словарь ключей по умолчанию (оставить только ключи, значения из шаблона)
						for key in data:
							data [key] = ''
					elif clear_mode == '2':
						# Оставить только ключи, значения пустые
						for key in data:
							data [key] = ''
					elif clear_mode == '3':
						# Умная очистка
						def smart_clear (val):
							if isinstance (val, dict):
								return {k: smart_clear (v) for k, v in val.items ()}
							elif isinstance (val, list):
								return []
							elif isinstance (val, str):
								return ''
							elif isinstance (val, bool):
								return False
							elif isinstance (val, int) or isinstance (val, float):
								return 0
							else:
								return None
						
						data = smart_clear (data)
					with open (path, 'w', encoding = 'utf-8') as f:
						yaml.dump (data, f, allow_unicode = True)
		# Клонирование модулей
		# 1. Получить список модулей из modules.py/data исходного ленда
		modules_py = src_dir / 'data' / 'modules.py'
		modules = []
		if modules_py.exists ():
			try:
				with open (modules_py, 'r', encoding = 'utf-8') as f:
					code = f.read ()
					# Примитивный парсер списка MODULES = [ ... ]
					m = re.search (r'MODULES\s*=\s*\[(.*?)\]', code, re.S)
					if m:
						modules = [x.strip ().strip ('"\'') for x in m.group (1).split (',') if x.strip ()]
			except Exception as e:
				print (f'Не удалось прочитать modules.py: {e}')
		modules_dir = Path (settings.BASE_DIR) / 'modules'
		for mod in modules:
			src_mod_dir = modules_dir / mod / src
			dst_mod_dir = modules_dir / mod / dst
			if src_mod_dir.exists ():
				shutil.copytree (src_mod_dir, dst_mod_dir)
				# Рекурсивно переименовать внутри файлов и имён
				for root, dirs, files in os.walk (dst_mod_dir):
					for name in files:
						file_path = Path (root) / name
						if src in name:
							new_name = name.replace (src, dst)
							file_path.rename (Path (root) / new_name)
							file_path = Path (root) / new_name
						# Только для текстовых файлов
						if file_path.suffix.lower () in text_exts:
							try:
								with open (file_path, 'r', encoding = 'utf-8') as f:
									content = f.read ()
								content = re.sub (src, dst, content)
								with open (file_path, 'w', encoding = 'utf-8') as f:
									f.write (content)
							except Exception as e:
								print (f'Не удалось обработать файл {file_path}: {e}')
				for root, dirs, files in os.walk (dst_mod_dir, topdown = False):
					for name in dirs:
						dir_path = Path (root) / name
						if src in name:
							new_name = name.replace (src, dst)
							dir_path.rename (Path (root) / new_name)
		# Добавить маршрут в urls.py
		if add_url.startswith ('д'):
			url_line = f"from _sites.{dst}.views import mainpage as {dst}_view\npath('{dst}/', {dst}_view, name='{dst}'),\n"
			urls_py = Path (settings.BASE_DIR) / 'core' / 'urls.py'
			with open (urls_py, 'a', encoding = 'utf-8') as f:
				f.write ('\n' + url_line)
			self.stdout.write (self.style.SUCCESS ('Маршрут добавлен в core/urls.py'))
		# --- Автоматически добавить хост в ALLOWED_HOSTS ---
		settings_py = Path (settings.BASE_DIR) / 'dl_proj' / 'settings.py'
		if settings_py.exists ():
			try:
				with open (settings_py, 'r', encoding = 'utf-8') as f:
					settings_content = f.read ()
				# Найти ALLOWED_HOSTS = [ ... ]
				import re
				m = re.search (r'ALLOWED_HOSTS\s*=\s*\[(.*?)\]', settings_content, re.S)
				if m:
					allowed_hosts_str = m.group (1)
					# Выделить все строки
					hosts = [x.strip ().strip ("'\"") for x in allowed_hosts_str.split (',') if x.strip ()]
					# Добавить новый хост, если его нет
					new_host = dst.replace ('_', '-').replace ('__', '.')
					if new_host not in hosts:
						hosts.append (new_host)
						# Собрать обратно ALLOWED_HOSTS
						hosts_lines = ',\n\t'.join ([f"'{h}'" for h in hosts])
						new_allowed = f'ALLOWED_HOSTS = [\n\t{hosts_lines},\n]'
						# Заменить в settings_content
						settings_content = re.sub (r'ALLOWED_HOSTS\s*=\s*\[.*?\]', new_allowed, settings_content,
						                           flags = re.S)
						with open (settings_py, 'w', encoding = 'utf-8') as f:
							f.write (settings_content)
						self.stdout.write (
							self.style.SUCCESS (f'Хост {new_host} добавлен в ALLOWED_HOSTS в settings.py'))
			except Exception as e:
				print (f'Не удалось автоматически добавить хост в ALLOWED_HOSTS: {e}')
		self.stdout.write (self.style.SUCCESS (f'Лендинг {dst} склонирован из {src}'))
