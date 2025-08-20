from core.models import Landing


def global_settings (request):
	"""
	Добавляет в контекст шаблонов список активных лендингов.
	"""
	landings = Landing.objects.filter (is_active = True).values ('name', 'title')
	return {
		'global_landings': list (landings),
	}
