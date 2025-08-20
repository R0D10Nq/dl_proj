from django import template
from django.utils.text import slugify as django_slugify
from django.utils.safestring import mark_safe

register = template.Library ()


@register.simple_tag (takes_context = True)
def seo_meta (context, title_key = 'title', description_key = 'description', image_key = 'image', default_title = '',
              default_description = ''):
	"""
	Генерирует meta-теги для SEO:
	- <title>
	- description
	- Open Graph (og:title, og:description, og:image)
	Параметры:
	  title_key        - ключ из context для заголовка
	  description_key  - ключ из context для описания
	  image_key        - ключ из context для URL изображения
	  default_title    - значение по умолчанию для title
	  default_description - значение по умолчанию для description
	Пример:
	  {% seo_meta 'title' 'description' 'image' %}
	"""
	title = context.get (title_key) or default_title
	description = context.get (description_key) or default_description
	image_url = context.get (image_key, '')
	tags = [
		f'<title>{title}</title>',
		f'<meta name="description" content="{description}" />',
		f'<meta property="og:title" content="{title}" />',
		f'<meta property="og:description" content="{description}" />',
	]
	if image_url:
		tags.append (f'<meta property="og:image" content="{image_url}" />')
	return mark_safe ("\n".join (tags))


@register.simple_tag (takes_context = True)
def breadcrumb (context, separator = ' / '):
	"""
	Строит "хлебные крошки" на основе текущего URL из context.request.path.
	separator - разделитель между звеньями.
	Пример:
	  {% breadcrumb ' > ' %}
	"""
	request = context.get ('request')
	if not request:
		return ''
	path = request.path.strip ('/')
	if not path:
		return mark_safe ('<a href="/">Главная</a>')
	parts = path.split ('/')
	crumbs = ['<a href="/">Главная</a>']
	cumulative = ''
	for part in parts:
		cumulative += f'/{part}'
		name = part.replace ('-', ' ').capitalize ()
		crumbs.append (f'<a href="{cumulative}/">{name}</a>')
	return mark_safe (separator.join (crumbs))


@register.filter
def url_slugify (value):
	"""
	Преобразует строку в SEO-дружественный slug.
	Использует django.utils.text.slugify.
	Пример: {{ "Привет Мир"|url_slugify }} -> "privet-mir"
	"""
	if not isinstance (value, str):
		return value
	return django_slugify (value)
