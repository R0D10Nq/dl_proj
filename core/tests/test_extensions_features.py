import json
from django.test import SimpleTestCase
from django.template import Context, Template
from core.templatetags.yaml_helpers import yaml_get, yaml_humanize, yaml_merge, yaml_to_json
from core.templatetags.seo_tags import url_slugify, seo_meta, breadcrumb
from core.utils import validate_yaml, reload_yaml, find_unused_yaml_keys


class UtilsTest (SimpleTestCase):
	def test_validate_yaml_valid (self):
		schema = {
			"type": "object",
			"properties": {"a": {"type": "string"}},
			"required": ["a"]
		}
		data = {"a": "value"}
		errors = validate_yaml (data, schema)
		self.assertEqual (errors, [])
	
	def test_validate_yaml_invalid (self):
		schema = {
			"type": "object",
			"properties": {"a": {"type": "string"}},
			"required": ["a"]
		}
		data = {}
		errors = validate_yaml (data, schema)
		self.assertTrue (len (errors) > 0)
	
	def test_reload_yaml_and_find_unused_keys (self):
		import tempfile
		import yaml
		tf = tempfile.NamedTemporaryFile ('w+', suffix = '.yaml', delete = False)
		yaml.dump ({'x': 1, 'y': {'z': 2}}, tf)
		tf.close ()
		data = reload_yaml (tf.name)
		self.assertEqual (data.get ('x'), 1)
		# used only x
		unused = find_unused_yaml_keys (data, {'x'})
		self.assertIn ('y', unused)


class TemplateTagsTest (SimpleTestCase):
	def test_yaml_helpers_filters (self):
		self.assertEqual (yaml_get ({'a': 'b'}, 'a'), 'b')
		self.assertEqual (yaml_get ({}, 'a'), '')
		self.assertEqual (yaml_humanize (True), 'Да')
		self.assertEqual (yaml_humanize (False), 'Нет')
		self.assertEqual (yaml_humanize (None), '-')
		self.assertEqual (yaml_humanize (123), '123')
		merged = yaml_merge ({'a': 1}, {'b': 2})
		self.assertEqual (merged, {'a': 1, 'b': 2})
		js = yaml_to_json ({'k': 'v'})
		self.assertIsInstance (js, str)
		self.assertIn ('"k"', js)
	
	def test_seo_tags_and_filters (self):
		# url_slugify
		slug = url_slugify ('Привет Мир')
		self.assertEqual (slug, 'privet-mir')
		# seo_meta in template
		tpl = '{% load seo_tags %}{% seo_meta "T" "D" "" %}'
		rendered = Template (tpl).render (Context ({'T': 'Заголовок', 'D': 'Описание'}))
		self.assertIn ('<title>Заголовок</title>', rendered)
		self.assertIn ('og:description', rendered)
		# breadcrumb
		tpl2 = '{% load seo_tags %}{% breadcrumb " > " %}'
		ctx = Context ({'request': type ('R', (), {'path': '/a/b'}) ()})
		out = Template (tpl2).render (ctx)
		self.assertIn ('Главная', out)

# TODO: добавить тесты для других тегов/фич по мере необходимости
