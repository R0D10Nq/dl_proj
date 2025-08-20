# автозагрузка all_tags для любого шаблона
from django.template.base import Template


def patch_template_library ():
	try:
		from core.templatetags import all_tags
	except ImportError:
		return  # если нет all_tags — ничего не делаем
	orig_init = Template.__init__
	
	def new_init (self, template_string, origin = None, name = None, engine = None):
		orig_init (self, template_string, origin = origin, name = name, engine = engine)
		# Автоматически регистрируем все теги из all_tags
		if hasattr (self, 'engine') and hasattr (self.engine, 'template_libraries'):
			self.engine.template_libraries ['all_tags'] = all_tags.register
	
	Template.__init__ = new_init


patch_template_library ()
