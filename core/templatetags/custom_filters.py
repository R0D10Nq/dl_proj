from django import template
from django.utils.safestring import mark_safe
import markdown as md
from django.template.defaultfilters import truncatewords
from django.utils import timezone

register = template.Library ()


@register.filter
def markdown (text):
	"""Преобразует Markdown в HTML"""
	if not text:
		return ''
	html = md.markdown (text)
	return mark_safe (html)


@register.filter
def truncate_words (text, num):
	"""Усекает текст по указанному числу слов"""
	try:
		return truncatewords (text, int (num))
	except Exception:
		return text


@register.filter
def pretty_date (value, date_format = "%d.%m.%Y"):
	"""Форматирует дату в человекочитаемый вид"""
	if hasattr (value, 'strftime'):
		return value.strftime (date_format)
	return value


@register.filter
def currency (value, symbol = '₽'):
	"""Форматирует число как валюту с двумя знаками"""
	try:
		val = float (value)
		return f"{val:,.2f} {symbol}"
	except Exception:
		return value
