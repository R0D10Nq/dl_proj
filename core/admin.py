from django.contrib import admin
from adminsortable2.admin import SortableInlineAdminMixin, SortableAdminMixin
from .models import Landing, Module, LandingModule, EList, EListItem, SEO, Image
from ckeditor.widgets import CKEditorWidget
from django import forms
from django_json_widget.widgets import JSONEditorWidget
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe


class LandingModuleInline (SortableInlineAdminMixin, admin.TabularInline):
	model = LandingModule
	extra = 1
	fields = ("module", "order", "custom_data")
	autocomplete_fields = ["module"]
	ordering = ["order"]
	verbose_name = "Модуль"
	verbose_name_plural = "Модули"
	help_text = "Блоки, которые входят в лендинг. Можно менять порядок перетаскиванием."


class EListInline (admin.TabularInline):
	model = EList
	extra = 1
	fields = ("name", "data")
	verbose_name = "Список"
	verbose_name_plural = "Списки"
	help_text = "Списки для лендинга (например, преимущества, отзывы, FAQ)."


class EListItemInline (SortableInlineAdminMixin, admin.TabularInline):
	model = EListItem
	extra = 1
	fields = ("order", "value", "extra")
	ordering = ["order"]
	verbose_name = "Элемент списка"
	verbose_name_plural = "Элементы списка"
	help_text = "Элементы выбранного списка."


class ImageInline (admin.TabularInline):
	model = Image
	extra = 1
	fields = ("file", "alt", "title", "block", "image_preview")
	readonly_fields = ("image_preview",)
	help_text = "Изображения, связанные с лендингом или блоком."
	
	def image_preview (self, obj):
		if obj.file:
			return f'<img src="{obj.file.url}" style="max-height:50px;" />'
		return ""
	
	image_preview.short_description = "Превью"
	image_preview.allow_tags = True
	verbose_name = "Изображение"
	verbose_name_plural = "Изображения"


class LandingAdminForm (forms.ModelForm):
	class Meta:
		model = Landing
		fields = '__all__'
		widgets = {
			'description': CKEditorWidget (),
			'name': forms.TextInput (attrs = {'placeholder': 'mia_clinic__ru'}),
			'title': forms.TextInput (attrs = {'placeholder': 'MIA Clinic — Лечение за рубежом'}),
		}
		help_texts = {
			'name': 'slug/кодовое имя лендинга (например, mia_clinic__ru)',
			'title': 'Заголовок лендинга для отображения на сайте',
			'description': 'Описание лендинга. Поддерживает HTML-разметку.',
			'is_active': 'Активен ли лендинг? Отключенные лендинги не отображаются.',
			'settings': 'Дополнительные настройки (JSON).',
		}
	
	def preview_link (self):
		if self.instance and self.instance.pk:
			url = reverse ('universal_landing_preview', args = [self.instance.name])
			return format_html ('<a href="{}" target="_blank" class="button">Предпросмотр лендинга</a>', url)
		return mark_safe ('<span style="color: #999;">Сначала сохраните лендинг</span>')


class ModuleAdminForm (forms.ModelForm):
	class Meta:
		model = Module
		fields = '__all__'
		widgets = {
			'description': CKEditorWidget (),
			'name': forms.TextInput (attrs = {'placeholder': 'hero, reviews, form...'}),
			'title': forms.TextInput (attrs = {'placeholder': 'Заголовок блока'}),
		}
		help_texts = {
			'name': 'Название модуля',
			'title': 'Заголовок модуля',
			'description': 'Описание модуля. Поддерживает HTML-разметку.',
			'default_data': 'Дефолтные данные модуля (JSON).',
		}


class LandingModuleAdminForm (forms.ModelForm):
	class Meta:
		model = LandingModule
		fields = '__all__'
		widgets = {
			'custom_data': JSONEditorWidget (options = {'mode': 'tree', 'language': 'ru'}),
		}
		help_texts = {
			'module': 'Модуль',
			'order': 'Порядок модуля',
			'custom_data': 'Пользовательские данные модуля (JSON).',
		}


class EListAdminForm (forms.ModelForm):
	class Meta:
		model = EList
		fields = '__all__'
		widgets = {
			'data': JSONEditorWidget (options = {'mode': 'tree', 'language': 'ru'}),
		}
		help_texts = {
			'name': 'Название списка',
			'data': 'Данные списка (JSON).',
		}


class EListItemAdminForm (forms.ModelForm):
	class Meta:
		model = EListItem
		fields = '__all__'
		widgets = {
			'extra': JSONEditorWidget (options = {'mode': 'tree', 'language': 'ru'}),
		}
		help_texts = {
			'order': 'Порядок элемента',
			'value': 'Значение элемента',
			'extra': 'Дополнительные данные элемента (JSON).',
		}


class SEOAdminForm (forms.ModelForm):
	class Meta:
		model = SEO
		fields = '__all__'
		widgets = {
			'meta_description': CKEditorWidget (),
		}
		help_texts = {
			'landing': 'Лендинг',
			'meta_title': 'Мета-заголовок',
			'meta_description': 'Мета-описание. Поддерживает HTML-разметку.',
			'meta_keywords': 'Мета-ключевые слова',
			'og_image': 'Изображение для социальных сетей',
		}


@admin.register (Landing)
class LandingAdmin (SortableAdminMixin, admin.ModelAdmin):
	form = LandingAdminForm
	change_list_template = "adminsortable2/change_list.html"
	list_display = ("name", "title", "is_active", "preview_link")
	search_fields = ("name", "title")
	list_filter = ("is_active",)
	inlines = [LandingModuleInline, EListInline, ImageInline]
	fieldsets = (
		(None, {"fields": ("name", "title", "description", "is_active", "preview_link")}),
		("Настройки", {"fields": ("settings",)}),
	)
	readonly_fields = ("preview_link",)
	verbose_name = "Лэндинг"
	verbose_name_plural = "Лэндинги"
	
	def preview_link (self, obj):
		url = reverse ('universal_landing_preview', args = [obj.name])
		return format_html ('<a href="{}" target="_blank" class="button">Предпросмотр лендинга</a>', url)
	
	preview_link.short_description = "Предпросмотр"
	preview_link.allow_tags = True


@admin.register (Module)
class ModuleAdmin (admin.ModelAdmin):
	form = ModuleAdminForm
	list_display = ("name", "title")
	search_fields = ("name", "title")
	fieldsets = (
		(None, {"fields": ("name", "title", "description")}),
		("Дефолтные данные", {"fields": ("default_data",)}),
	)
	verbose_name = "Модуль"
	verbose_name_plural = "Модули"


@admin.register (LandingModule)
class LandingModuleAdmin (SortableAdminMixin, admin.ModelAdmin):
	form = LandingModuleAdminForm
	list_display = ("landing", "module", "order")
	ordering = ("landing", "order")
	search_fields = ("landing__name", "module__name")
	verbose_name = "Модуль лэндинга"
	verbose_name_plural = "Модули лэндинга"


@admin.register (EList)
class EListAdmin (SortableAdminMixin, admin.ModelAdmin):
	form = EListAdminForm
	list_display = ("landing", "name")
	search_fields = ("landing__name", "name")
	fieldsets = (
		(None, {"fields": ("landing", "name")}),
		("Данные", {"fields": ("data",)}),
	)
	inlines = [EListItemInline]
	verbose_name = "Список"
	verbose_name_plural = "Списки"


@admin.register (EListItem)
class EListItemAdmin (SortableAdminMixin, admin.ModelAdmin):
	form = EListItemAdminForm
	list_display = ("elist", "order", "value")
	search_fields = ("elist__name", "value")
	ordering = ("elist", "order")
	verbose_name = "Элемент списка"
	verbose_name_plural = "Элементы списка"


@admin.register (SEO)
class SEOAdmin (admin.ModelAdmin):
	form = SEOAdminForm
	list_display = ("landing", "meta_title", "meta_description")
	search_fields = ("landing__name", "meta_title")
	fieldsets = (
		(None, {"fields": ("landing", "meta_title", "meta_description", "meta_keywords", "og_image")}),
	)
	verbose_name = "SEO"
	verbose_name_plural = "SEO"


@admin.register (Image)
class ImageAdmin (admin.ModelAdmin):
	list_display = ("landing", "file", "alt", "title", "block")
	search_fields = ("landing__name", "alt", "title")
	list_filter = ("landing", "block")
	readonly_fields = ("image_preview",)
	fieldsets = (
		(None, {"fields": ("landing", "file", "alt", "title", "block", "image_preview")}),
	)
	
	def image_preview (self, obj):
		if obj.file:
			return f'<img src="{obj.file.url}" style="max-height:100px;" />'
		return ""
	
	image_preview.short_description = "Превью"
	image_preview.allow_tags = True
	verbose_name = "Изображение"
	verbose_name_plural = "Изображения"
