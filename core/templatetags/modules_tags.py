from django import template
from django.template.loader import render_to_string
from django.utils.safestring import mark_safe
from core.utils import load_all_yaml_data

register = template.Library ()


@register.simple_tag (takes_context = True)
def render_modules (context, landing_name):
	"""
	Рендерит все модули для указанного лендинга.
	"""
	data = load_all_yaml_data (landing_name)
	modules = data.get ('modules', [])
	rendered = []
	for module in modules:
		tpl_path = f"{landing_name}/{module}/tpl.html"
		ctx = context.flatten ()
		ctx ['module'] = module
		ctx ['data'] = data.get (module, {})
		try:
			rendered.append (render_to_string (tpl_path, ctx))
		except Exception:
			continue
	return mark_safe (''.join (rendered))
