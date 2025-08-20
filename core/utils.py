import yaml
from django.conf import settings
from pathlib import Path
import os
from core.constants import SITE_DATA_PATH, SITE_ELISTS_PATH
from functools import lru_cache

"""
Вспомогательные функции для работы с YAML, генерации блоков и других общих задач.
Используется во всех лендингах и модулях.
"""


def load_landing_data (landing_name: str) -> dict:
	"""
	Загружает YAML-файл с данными для лендинга из _sites/<landing_name>/data/data.yaml
	Возвращает словарь с данными или пустой dict, если файл не найден.
	"""
	data_path = SITE_DATA_PATH.with_name (SITE_DATA_PATH.name.format (landing = landing_name))
	if not data_path.exists ():
		return {}
	with open (data_path, encoding = 'utf-8') as f:
		return yaml.safe_load (f) or {}


@lru_cache (maxsize = None)
def load_elists (landing_name: str) -> dict:
	"""Загружает списки (elists) из YAML для лендинга."""
	data_path = SITE_ELISTS_PATH.with_name (SITE_ELISTS_PATH.name.format (landing = landing_name))
	if not data_path.exists ():
		return {}
	with open (data_path, encoding = 'utf-8') as f:
		return yaml.safe_load (f) or {}


@lru_cache (maxsize = None)
def load_all_yaml_data (landing_slug: str) -> dict:
	"""
	Загружает все YAML-файлы из _sites/<landing_slug>/data/ и возвращает dict для контекста шаблона.
	Ключи — имена файлов без .yaml, дефисы заменяются на подчёркивания.
	"""
	data_dir = os.path.join (settings.BASE_DIR, '_sites', landing_slug, 'data')
	context = {}
	if not os.path.isdir (data_dir):
		return context
	for fname in os.listdir (data_dir):
		if fname.endswith ('.yaml'):
			key = fname [:-5].replace ('-', '_')
			with open (os.path.join (data_dir, fname), encoding = 'utf-8') as f:
				context [key] = yaml.safe_load (f)
	return context


def validate_yaml (data: dict, schema: dict) -> list [str]:
	"""
	Валидирует словарь `data` по JSON-схеме `schema`.
	Возвращает список ошибок (пустой, если данные валидны).
	"""
	try:
		from jsonschema import Draft7Validator
	except ImportError:
		raise ImportError ("Установите пакет jsonschema: pip install jsonschema")
	validator = Draft7Validator (schema)
	errors: list [str] = []
	for error in validator.iter_errors (data):
		path = ".".join (map (str, error.path)) or "root"
		errors.append (f"{path}: {error.message}")
	return errors


def reload_yaml (path: str) -> dict:
	"""
	Перезагружает YAML-файл с диска без кеширования (полезно в режиме разработки).
	"""
	import yaml
	from pathlib import Path
	p = Path (path)
	if not p.exists ():
		return {}
	with p.open (encoding = 'utf-8') as f:
		return yaml.safe_load (f) or {}


def find_unused_yaml_keys (data: dict, used_keys: set [str], parent: str = "") -> list [str]:
	"""
	Рекурсивно находит ключи в `data`, которых нет в `used_keys`.
	Возвращает пути до неиспользуемых ключей.
	"""
	unused: list [str] = []
	for key, val in data.items ():
		full = f"{parent}.{key}" if parent else key
		if full not in used_keys:
			unused.append (full)
		if isinstance (val, dict):
			unused.extend (find_unused_yaml_keys (val, used_keys, full))
	return unused
