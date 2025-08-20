from django import template
from django.template.loader import render_to_string
from core.constants import MODULES_BASE_TEMPLATE

register = template.Library ()


@register.simple_tag (takes_context = True)
def render_module (context, module_name, **kwargs):
	"""
	Использование: {% render_module "hero" %}
	Ищет шаблон modules_base/<module_name>.html и рендерит его с текущим контекстом.
	Можно расширить для передачи параметров или выбора модуля из другого пакета.
	"""
	template_path = MODULES_BASE_TEMPLATE.format (module_name = module_name)
	# Объединяем текущий контекст и переданные параметры
	ctx = context.flatten ()
	ctx.update (kwargs)
	return render_to_string (template_path, ctx)
