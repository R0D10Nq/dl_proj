from django import template
from django.utils.safestring import mark_safe

register = template.Library ()


@register.simple_tag
def responsive_image (src, alt = '', css_class = '', avif_src = None, webp_src = None):
	"""
	Генерирует тег <picture> с вариантами AVIF, WebP и fallback.
	src: URL основного изображения.
	avif_src: URL для формата AVIF.
	webp_src: URL для формата WebP.
	css_class: CSS-класс для <img>.
	"""
	parts = ['<picture>']
	if avif_src:
		parts.append (f'<source srcset="{avif_src}" type="image/avif">')
	if webp_src:
		parts.append (f'<source srcset="{webp_src}" type="image/webp">')
	parts.append (f'<img src="{src}" alt="{alt}" class="{css_class}">')
	parts.append ('</picture>')
	return mark_safe ('\n'.join (parts))


@register.simple_tag
def img_tag (src, **kwargs):
	"""
	Генерирует <img> с поддержкой любых атрибутов и src (строка или словарь с url/width/height)
	Пример: {% img_tag header.logo class="logo" width=header.width height=header.height alt="Логотип" %}
	Если src — dict: {'url': ..., 'width': ..., 'height': ...}
	"""
	alt = kwargs.pop ('alt', '')
	css_class = kwargs.pop ('class', '')
	without_lazy = kwargs.pop ('without_lazy', False)
	# src может быть строкой или dict
	if isinstance (src, dict):
		url = src.get ('url', '')
		width = src.get ('width')
		height = src.get ('height')
	else:
		url = src
		width = kwargs.get ('width')
		height = kwargs.get ('height')
	attrs = [f'src="{url}"']
	if alt:
		attrs.append (f'alt="{alt}"')
	if css_class:
		attrs.append (f'class="{css_class}"')
	if width:
		attrs.append (f'width="{width}"')
	if height:
		attrs.append (f'height="{height}"')
	if not without_lazy:
		attrs.append ('loading="lazy"')
	# Остальные kwargs как есть
	for k, v in kwargs.items ():
		attrs.append (f'{k}="{v}"')
	return mark_safe (f'<img {' '.join (attrs)} />')


@register.filter
def lazy_load (html):
	"""
	Добавляет loading="lazy" к первому тегу <img> в HTML.
	"""
	if not isinstance (html, str):
		return html
	return html.replace ('<img', '<img loading="lazy"', 1)


@register.filter
def srcset_from_yaml (data):
	"""
	Формирует атрибут srcset на основе списка словарей {'url': ..., 'width': ...}.
	"""
	if not isinstance (data, list):
		return ''
	parts = []
	for item in data:
		url = item.get ('url')
		width = item.get ('width')
		if url and width:
			parts.append (f'{url} {width}w')
	return ', '.join (parts)
