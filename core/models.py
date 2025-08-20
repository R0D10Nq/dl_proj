"""
Базовые модели для проекта. Используются для хранения и управления данными, если требуется.
"""
"""
Модели для управления лендингами, модулями и списками через Django admin.
"""
from django.db import models
from django.db.models import JSONField


class Landing (models.Model):
	name = models.CharField (max_length = 64, unique = True, verbose_name = "Кодовое имя лендинга",
	                         help_text = "slug/кодовое имя лендинга (например, mia_clinic__ru)")
	title = models.CharField (max_length = 256, verbose_name = "Заголовок лендинга", help_text = "Заголовок лендинга")
	description = models.TextField (blank = True, verbose_name = "Описание лендинга", help_text = "Описание лендинга")
	is_active = models.BooleanField (default = True, verbose_name = "Активен", help_text = "Активен ли лендинг")
	settings = JSONField (default = dict, blank = True, verbose_name = "Дополнительные настройки",
	                      help_text = "Дополнительные настройки (YAML/JSON)")
	created_at = models.DateTimeField (auto_now_add = True, verbose_name = "Дата создания")
	updated_at = models.DateTimeField (auto_now = True, verbose_name = "Дата обновления")
	
	class Meta:
		verbose_name = "Лендинг"
		verbose_name_plural = "Лендинги"
		ordering = ["name"]
	
	def __str__ (self):
		return self.title or self.name


class Module (models.Model):
	name = models.CharField (max_length = 64, verbose_name = "Имя модуля",
	                         help_text = "Имя модуля (hero, reviews, form и т.д.)")
	title = models.CharField (max_length = 128, blank = True, verbose_name = "Заголовок модуля",
	                          help_text = "Заголовок модуля")
	description = models.TextField (blank = True, verbose_name = "Описание модуля", help_text = "Описание модуля")
	default_data = JSONField (default = dict, blank = True, verbose_name = "Дефолтные данные",
	                          help_text = "Дефолтные данные для модуля (YAML/JSON)")
	
	class Meta:
		verbose_name = "Модуль"
		verbose_name_plural = "Модули"
		unique_together = ("name", "title")
	
	def __str__ (self):
		return self.title or self.name


class LandingModule (models.Model):
	landing = models.ForeignKey (Landing, on_delete = models.CASCADE, related_name = "modules",
	                             verbose_name = "Лендинг")
	module = models.ForeignKey (Module, on_delete = models.CASCADE, verbose_name = "Модуль")
	order = models.PositiveIntegerField (default = 0, verbose_name = "Порядок отображения",
	                                     help_text = "Порядок отображения")
	custom_data = models.JSONField (default = dict, blank = True, verbose_name = "Персональные данные",
	                                help_text = "Персональные данные для этого модуля на данном лендинге")
	
	class Meta:
		verbose_name = "Блок лендинга"
		verbose_name_plural = "Блоки лендинга"
		ordering = ["order"]
	
	def __str__ (self):
		return f"{self.landing}: {self.module}"


class EList (models.Model):
	landing = models.ForeignKey (Landing, on_delete = models.CASCADE, related_name = "elists", verbose_name = "Лендинг")
	name = models.CharField (max_length = 64, verbose_name = "Имя списка",
	                         help_text = "Имя списка (features, reviews, faq...)")
	data = models.JSONField (default = list, blank = True, verbose_name = "Данные списка",
	                         help_text = "Данные списка (список словарей)")
	
	class Meta:
		verbose_name = "Список (EList)"
		verbose_name_plural = "Списки (ELists)"
		unique_together = ("landing", "name")
		ordering = ["name"]
	
	def __str__ (self):
		return f"{self.landing}: {self.name}"


class EListItem (models.Model):
	elist = models.ForeignKey (EList, on_delete = models.CASCADE, related_name = "items", verbose_name = "Список")
	order = models.PositiveIntegerField (default = 0, verbose_name = "Порядок отображения",
	                                     help_text = "Порядок отображения")
	value = models.CharField (max_length = 512, verbose_name = "Значение элемента",
	                          help_text = "Значение элемента (текст)")
	extra = models.JSONField (default = dict, blank = True, verbose_name = "Дополнительные данные",
	                          help_text = "Дополнительные данные (например, для FAQ: вопрос/ответ)")
	
	class Meta:
		verbose_name = "Элемент списка"
		verbose_name_plural = "Элементы списков"
		ordering = ["order"]
	
	def __str__ (self):
		return f"{self.elist}: {self.value}"


class SEO (models.Model):
	landing = models.OneToOneField (Landing, on_delete = models.CASCADE, related_name = "seo", verbose_name = "Лендинг")
	meta_title = models.CharField (max_length = 255, blank = True, verbose_name = "Meta title",
	                               help_text = "Meta title для SEO")
	meta_description = models.TextField (blank = True, verbose_name = "Meta description",
	                                     help_text = "Meta description для SEO")
	meta_keywords = models.CharField (max_length = 512, blank = True, verbose_name = "Meta keywords",
	                                  help_text = "Meta keywords")
	og_image = models.ImageField (upload_to = "seo/og_images/", blank = True, null = True, verbose_name = "OG Image",
	                              help_text = "OG Image для соцсетей")
	
	class Meta:
		verbose_name = "SEO-данные"
		verbose_name_plural = "SEO-данные"
	
	def __str__ (self):
		return f"SEO для {self.landing}"


class Image (models.Model):
	landing = models.ForeignKey (Landing, on_delete = models.CASCADE, related_name = "images", verbose_name = "Лендинг")
	file = models.ImageField (upload_to = "landing/images/", verbose_name = "Файл изображения",
	                          help_text = "Файл изображения")
	alt = models.CharField (max_length = 255, blank = True, verbose_name = "Альтернативный текст",
	                        help_text = "Альтернативный текст (alt)")
	title = models.CharField (max_length = 255, blank = True, verbose_name = "Заголовок изображения",
	                          help_text = "Заголовок изображения (title)")
	block = models.ForeignKey (LandingModule, on_delete = models.SET_NULL, null = True, blank = True,
	                           related_name = "images", verbose_name = "Блок лендинга")
	
	class Meta:
		verbose_name = "Изображение"
		verbose_name_plural = "Изображения"
	
	def __str__ (self):
		return f"{self.landing}: {self.file.name}"


class Feedback (models.Model):
	name = models.CharField (max_length = 100, blank = True)
	email = models.EmailField (blank = True)
	message = models.TextField ()
	created_at = models.DateTimeField (auto_now_add = True)
	landing = models.ForeignKey (Landing, on_delete = models.CASCADE, null = True, blank = True)
	
	def __str__ (self):
		return f'Feedback from {self.name or self.email} at {self.created_at}'
