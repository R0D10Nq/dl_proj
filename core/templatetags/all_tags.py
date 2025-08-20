from django import template
from core.templatetags import image_tags, affiliates_tags
from core.utils import load_landing_data

register = template.Library ()

# Импортируем все теги и фильтры из image_tags и affiliates_tags
register.tags.update (image_tags.register.tags)
register.tags.update (affiliates_tags.register.tags)
register.filters.update (image_tags.register.filters)
register.filters.update (affiliates_tags.register.filters)

import datetime
import pytz
import calendar


@register.simple_tag
def working_status_class (landing_name = None) -> str:
	"""Возвращает CSS-класс статуса работы клиники (active/inactive) для блока-индикатора."""
	timezone_dict = {
		"UTC+2": "Europe/Kaliningrad",
		"UTC+3": "Europe/Moscow",
		"UTC+4": "Europe/Samara",
		"UTC+5": "Asia/Yekaterinburg",
		"UTC+6": "Asia/Omsk",
		"UTC+7": "Asia/Krasnoyarsk",
		"UTC+8": "Asia/Irkutsk",
		"UTC+9": "Asia/Yakutsk",
		"UTC+10": "Asia/Vladivostok",
		"UTC+11": "Asia/Magadan",
		"UTC+12": "Asia/Kamchatka",
	}
	# Получаем имя лендинга из параметра или по дефолту (например, из settings или request)
	if not landing_name:
		# Попробуем взять из env или settings, если не передано явно
		from django.conf import settings
		landing_name = getattr (settings, 'DEFAULT_LANDING', None)
		if not landing_name:
			return "indication indication_inactive"
	global_data = load_landing_data (landing_name)
	start = global_data.get ("working_hours", {}).get ("start")
	end = global_data.get ("working_hours", {}).get ("end")
	timezone = global_data.get ("working_hours", {}).get ("timezone")
	if not start or not end or not timezone:
		return "indication indication_inactive"
	company_timezone = timezone_dict.get (timezone, "Europe/Moscow")
	timezone_value = pytz.timezone (company_timezone)
	now = datetime.datetime.now (timezone_value)
	if ":" in start:
		start_time = now.replace (hour = int (start.split (":") [0]), minute = int (start.split (":") [1]), second = 0)
	else:
		start_time = now.replace (hour = int (start), minute = 0, second = 0)
	if ":" in end:
		end_time = now.replace (hour = int (end.split (":") [0]), minute = int (end.split (":") [1]), second = 0)
	else:
		end_time = now.replace (hour = int (end), minute = 0, second = 0)
	return "indication indication_active" if start_time <= now < end_time else "indication indication_inactive"
