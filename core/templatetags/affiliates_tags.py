from django import template

register = template.Library ()


@register.simple_tag
def affiliates_count (affiliates_list = None):
	"""
	Возвращает количество филиалов (affiliates_list — список или QuerySet)
	Пример: {% affiliates_count affiliates_list=elist_affiliates.instance.list %}
	"""
	if affiliates_list is None:
		return 0
	try:
		return len (affiliates_list)
	except TypeError:
		return 0
