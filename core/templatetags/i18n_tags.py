from django import template
from django.utils.translation import gettext as _
from datetime import date, datetime

register = template.Library ()


@register.simple_tag (takes_context = True)
def i18n_yaml (context, key):
	"""
	Ищет перевод для context[key] через gettext, иначе возвращает оригинал.
	"""
	val = context.get (key)
	if not val:
		return ''
	return _ (str (val))


@register.filter
def date_localize (value, fmt = '%d %B %Y'):
	"""
	Форматирует дату (date/datetime) в локали пользователя.
	fmt: формат в стиле strftime.
	"""
	if not isinstance (value, (date, datetime)):
		return value
	return value.strftime (fmt)
