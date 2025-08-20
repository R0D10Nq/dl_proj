"""
Набор кастомных template tags и фильтров для удобной работы с YAML-данными и динамическими блоками в Django-шаблонах.
"""
import json
from django import template
from django.template.loader import render_to_string

register = template.Library ()


@register.filter
def yaml_get (data, key):
	"""
	Безопасно достаёт значение по ключу из словаря (YAML-данные).
	Если ключа нет — возвращает пустую строку.
	"""
	if isinstance (data, dict):
		return data.get (key, "")
	return ""


@register.simple_tag (takes_context = True)
def include_block (context, block_name):
	"""
	Динамически подключает шаблон блока по имени (например, из YAML).
	Пример: {% include_block 'm-first-screen/mia_clinic__ru' %}
	"""
	return render_to_string (f"modules/{block_name}/tpl.html", context.flatten ())


@register.filter
def yaml_humanize (value):
	"""
	Преобразует булевы, None и числа в человекочитаемый вид.
	"""
	if value is True:
		return "Да"
	if value is False:
		return "Нет"
	if value is None:
		return "-"
	return str (value)


@register.simple_tag
def yaml_merge (*dicts):
	"""
	Объединяет несколько YAML-словарей (например, общий + лендинговый).
	Позволяет использовать: {% yaml_merge dict1 dict2 as merged %}
	"""
	result = {}
	for d in dicts:
		if isinstance (d, dict):
			result.update (d)
	return result


@register.filter
def yaml_to_json (data):
	"""
	Преобразует YAML-структуру в JSON для передачи в JS.
	"""
	try:
		return json.dumps (data, ensure_ascii = False)
	except Exception:
		return '{}'
