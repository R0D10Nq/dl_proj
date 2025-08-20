from django.core.management.base import BaseCommand
from django.conf import settings
from pathlib import Path

from core.models import Landing, Module, LandingModule, EList
from core.utils import load_all_yaml_data, load_elists


class Command (BaseCommand):
	help = 'Импорт данных из YAML-файлов в модели'
	
	def handle (self, *args, **options):
		base_dir = Path (settings.BASE_DIR)
		sites_dir = base_dir / '_sites'
		for landing_dir in sites_dir.iterdir ():
			if not landing_dir.is_dir ():
				continue
			landing_name = landing_dir.name
			data = load_all_yaml_data (landing_name)
			
			# Создаём или обновляем Landing
			landing, created = Landing.objects.update_or_create (
				name = landing_name,
				defaults = {
					'title': data.get ('title', landing_name),
					'description': data.get ('description', ''),
					'settings': data.get ('settings', {}),
					'is_active': data.get ('is_active', True),
				}
			)
			status = 'создан' if created else 'обновлён'
			self.stdout.write (self.style.SUCCESS (f'Landing {landing_name}: {status}'))
			
			# Модули
			modules_list = data.get ('modules', [])
			for idx, module_name in enumerate (modules_list):
				module_obj, module_created = Module.objects.get_or_create (
					name = module_name,
					defaults = {'title': module_name, 'description': '', 'default_data': {}}
				)
				lm, lm_created = LandingModule.objects.update_or_create (
					landing = landing, module = module_obj,
					defaults = {'order': idx, 'custom_data': {}}
				)
				lm_status = 'создан' if lm_created else 'обновлён'
				self.stdout.write (f'  Module {module_name}: {lm_status} (order={idx})')
			
			# ELists
			elists_data = load_elists (landing_name)
			for list_name, list_content in elists_data.items ():
				elist_obj, elist_created = EList.objects.update_or_create (
					landing = landing, name = list_name,
					defaults = {'data': list_content}
				)
				elist_status = 'создан' if elist_created else 'обновлён'
				self.stdout.write (f'  EList {list_name}: {elist_status}')
		
		self.stdout.write (self.style.SUCCESS ('Импорт из YAML завершён'))
