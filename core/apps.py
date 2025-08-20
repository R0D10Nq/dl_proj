from django.apps import AppConfig


class CoreConfig (AppConfig):
	default_auto_field = 'django.db.models.BigAutoField'
	name = 'core'
	
	def ready (self):
		from django.contrib import admin
		from django.conf import settings
		admin.site.site_header = getattr (settings, 'ADMIN_SITE_HEADER', 'Админка')
		admin.site.site_title = getattr (settings, 'ADMIN_SITE_TITLE', 'Админка')
		admin.site.index_title = getattr (settings, 'ADMIN_INDEX_TITLE', 'Админка')
