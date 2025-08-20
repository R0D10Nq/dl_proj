import os
import yaml
from django.core.management.base import BaseCommand, CommandError
from core.models import Landing, Module, LandingModule, EList, EListItem
from django.conf import settings


class Command (BaseCommand):
	help = 'Экспортирует контент лендинга из БД в YAML-файлы (data/*.yaml, elists.yaml)'
	
	def add_arguments (self, parser):
		parser.add_argument ('landing_slug', type = str, help = 'Кодовое имя лендинга (slug, например: mia_clinic__ru)')
		parser.add_argument ('--outdir', type = str, default = None,
		                     help = 'Директория для экспорта (по умолчанию autodetect)')
	
	def handle (self, *args, **options):
		slug = options ['landing_slug']
		outdir = options ['outdir'] or os.path.join (settings.BASE_DIR, '_sites', slug)
		data_dir = os.path.join (outdir, 'data')
		elists_dir = os.path.join (outdir, 'elists')
		os.makedirs (data_dir, exist_ok = True)
		os.makedirs (elists_dir, exist_ok = True)
		
		try:
			landing = Landing.objects.get (name = slug)
		except Landing.DoesNotExist:
			raise CommandError (f"Лендинг с кодом {slug} не найден")
		
		# Экспорт блоков: каждый блок отдельным YAML-файлом
		for lm in LandingModule.objects.filter (landing = landing).order_by ('order'):
			block_name = lm.module.name
			block_data = lm.custom_data or {}
			block_path = os.path.join (data_dir, f'{block_name}.yaml')
			with open (block_path, 'w', encoding = 'utf-8') as f:
				yaml.dump (block_data, f, allow_unicode = True, sort_keys = False)
			self.stdout.write (self.style.SUCCESS (f"Экспортировано: {block_path}"))
		
		# Экспорт списков (elists.yaml)
		elists = {}
		for elist in EList.objects.filter (landing = landing):
			items = []
			for item in elist.items.order_by ('order'):
				if item.extra:
					merged = {'value': item.value}
					merged.update (item.extra)
					items.append (merged)
				else:
					items.append (item.value)
			elists [elist.name] = items
		elists_path = os.path.join (elists_dir, 'elists.yaml')
		with open (elists_path, 'w', encoding = 'utf-8') as f:
			yaml.dump (elists, f, allow_unicode = True, sort_keys = False)
		self.stdout.write (self.style.SUCCESS (f"Экспортировано: {elists_path}"))
		
		self.stdout.write (self.style.SUCCESS (f"Экспорт завершён для лендинга: {landing}"))
