import os
import glob
import yaml
from django.core.management.base import BaseCommand, CommandError
from core.models import Landing, Module, LandingModule, EList, EListItem, SEO, Image
from django.utils.text import slugify
from django.conf import settings


class Command (BaseCommand):
	help = 'Импортирует контент лендинга из YAML-файлов (data/*.yaml, elists.yaml) в базу данных.'
	
	def add_arguments (self, parser):
		parser.add_argument ('landing_slug', type = str, help = 'Кодовое имя лендинга (slug, например: mia_clinic__ru)')
		parser.add_argument ('--data', type = str, default = None,
		                     help = 'Путь к папке data/ (по умолчанию autodetect)')
		parser.add_argument ('--elists', type = str, default = None,
		                     help = 'Путь к elists.yaml (по умолчанию autodetect)')
	
	def handle (self, *args, **options):
		slug = options ['landing_slug']
		base_path = os.path.join (settings.BASE_DIR, '_sites', slug, 'data')
		data_dir = options ['data'] or base_path
		elists_path = options ['elists'] or os.path.join (base_path.replace ('data', 'elists'), 'elists.yaml')
		
		if not os.path.isdir (data_dir):
			raise CommandError (f"Папка с блоками не найдена: {data_dir}")
		if not os.path.exists (elists_path):
			self.stdout.write (
				self.style.WARNING (f"Файл elists.yaml не найден: {elists_path} (будут импортированы только блоки)"))
		
		# Импорт лендинга
		landing, _ = Landing.objects.get_or_create (name = slug, defaults = {"title": slug, "description": ""})
		self.stdout.write (self.style.SUCCESS (f"Лендинг: {landing}"))
		
		# Импорт блоков из всех *.yaml в папке data/
		block_files = glob.glob (os.path.join (data_dir, '*.yaml'))
		if not block_files:
			raise CommandError (f"Нет ни одного блока (*.yaml) в папке: {data_dir}")
		for block_file in block_files:
			block_name = os.path.splitext (os.path.basename (block_file)) [0]
			with open (block_file, 'r', encoding = 'utf-8') as f:
				block_data = yaml.safe_load (f) or {}
			module, _ = Module.objects.get_or_create (name = block_name, defaults = {"title": block_name})
			lm, _ = LandingModule.objects.get_or_create (landing = landing, module = module, defaults = {
				"order": 0, "custom_data": block_data
			})
			lm.custom_data = block_data
			lm.save ()
			self.stdout.write (f"  Блок: {block_name}")
		
		# Импорт списков из elists.yaml
		if os.path.exists (elists_path):
			with open (elists_path, 'r', encoding = 'utf-8') as f:
				elists = yaml.safe_load (f)
			for elist_name, elist_items in elists.items ():
				elist, _ = EList.objects.get_or_create (landing = landing, name = elist_name)
				elist.items.all ().delete ()  # очищаем старые элементы
				for idx, item in enumerate (elist_items):
					if isinstance (item, dict):
						value = item.get ('value') or str (item)
						extra = {k: v for k, v in item.items () if k != 'value'}
					else:
						value = str (item)
						extra = {}
					EListItem.objects.create (elist = elist, order = idx, value = value, extra = extra)
				self.stdout.write (f"  Список: {elist_name} ({len (elist_items)} элементов)")
		
		self.stdout.write (self.style.SUCCESS (f"Импорт завершён для лендинга: {landing}"))
