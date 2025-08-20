from django import template
from django.template.loader import render_to_string
from django.utils.safestring import mark_safe

register = template.Library ()


@register.simple_tag (takes_context = True)
def render_chunk (context, chunk_name, **kwargs):
	"""
	Рендерит шаблон chunk'а с текущим контекстом. Пример:
	{% render_chunk "contacts" foo=bar %}
	"""
	template_path = f"chunks/{chunk_name}.html"
	ctx = context.flatten ()
	ctx.update (kwargs)
	return render_to_string (template_path, ctx)


@register.simple_tag (takes_context = True)
def elist (context, name, key = None):
	"""
	Возвращает список elist по имени. Пример:
	{% for item in elist 'features' %} ... {% endfor %}
	Или: {% for review in elist 'reviews' %}
	Если указан key — возвращается только это поле из каждого элемента.
	"""
	elists = context.get ('elists') or {}
	items = elists.get (name, [])
	if key:
		return [i.get (key) for i in items if key in i]
	return items


@register.simple_tag (takes_context = True)
def ifchunk (context, chunk_name, *args, **kwargs):
	"""
	Условный рендер chunk'а: если chunk существует — рендерит, иначе пусто.
	Пример: {% ifchunk 'contacts' foo=bar %}
	"""
	from django.template import TemplateDoesNotExist
	template_path = f"chunks/{chunk_name}.html"
	ctx = context.flatten ()
	ctx.update (kwargs)
	try:
		return render_to_string (template_path, ctx)
	except TemplateDoesNotExist:
		return ''


@register.filter
def jsonify (val):
	"""
	Преобразует объект в JSON-строку для вывода в JS.
	{{ obj|jsonify }}
	"""
	import json
	return mark_safe (json.dumps (val, ensure_ascii = False))
