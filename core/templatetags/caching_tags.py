from django import template
from django.core.cache import cache
from django.template.loader import render_to_string
import time

register = template.Library ()


@register.simple_tag (takes_context = True)
def cache_block (context, key, timeout = 300, template_name = None, **kwargs):
	"""
	Кэширует рендер шаблона.
	key: ключ кэша.
	timeout: время жизни в секундах.
	template_name: путь к шаблону.
	"""
	cached = cache.get (key)
	if cached:
		return cached
	ctx = context.flatten ()
	ctx.update (kwargs)
	output = render_to_string (template_name, ctx)
	cache.set (key, output, timeout)
	return output


@register.tag (name = "cache_template")
def do_cache_template (parser, token):
	"""
	Тег для кэширования блока шаблона:
	{% cache_template key timeout %}...{% endcache_template %}
	"""
	bits = token.split_contents ()
	if len (bits) != 3:
		raise template.TemplateSyntaxError ("cache_template требует 2 аргумента: ключ и таймаут")
	_, key, timeout = bits
	nodelist = parser.parse (('endcache_template',))
	parser.delete_first_token ()
	return CacheTemplateNode (key, timeout, nodelist)


class CacheTemplateNode (template.Node):
	def __init__ (self, key, timeout, nodelist):
		self.key = template.Variable (key)
		self.timeout = template.Variable (timeout)
		self.nodelist = nodelist
	
	def render (self, context):
		cache_key = self.key.resolve (context)
		timeout = int (self.timeout.resolve (context))
		result = cache.get (cache_key)
		if result:
			return result
		result = self.nodelist.render (context)
		cache.set (cache_key, result, timeout)
		return result


@register.simple_tag (takes_context = True)
def perf_debug (context, template_name, **kwargs):
	"""
	Измеряет время рендеринга шаблона и выводит в HTML-комментарии.
	"""
	start = time.time ()
	ctx = context.flatten ()
	ctx.update (kwargs)
	output = render_to_string (template_name, ctx)
	duration = (time.time () - start) * 1000
	return f"<!-- [perf_debug] {template_name} рендер за {duration:.1f}ms -->{output}"
