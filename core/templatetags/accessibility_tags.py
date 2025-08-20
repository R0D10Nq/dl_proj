from django import template
from django.utils.safestring import mark_safe

register = template.Library ()


@register.filter
def a11y_attrs (data):
	"""
	Добавляет ARIA-атрибуты из словаря `data`.
	Использование:
	  <div {{ data|a11y_attrs }}></div>
	"""
	if not isinstance (data, dict):
		return ''
	parts = []
	for key, val in data.items ():
		parts.append (f'aria-{key}="{val}"')
	return mark_safe (' '.join (parts))


@register.simple_tag
def sr_only (content):
	"""
	Оборачивает контент в <span class="sr-only"> для скрин-ридеров.
	"""
	return mark_safe (f'<span class="sr-only">{content}</span>')
