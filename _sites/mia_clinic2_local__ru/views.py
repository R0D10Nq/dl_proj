import importlib.util
from django.shortcuts import render
from pathlib import Path
import yaml

DATA_DIR = Path (__file__).parent / 'data'

MODULES_FILE = DATA_DIR / 'modules.py'
HEADER_FILE = DATA_DIR / 'header.yaml'
FIRST_SCREEN_FILE = DATA_DIR / 'first-screen.yaml'


def load_modules ():
	spec = importlib.util.spec_from_file_location ('modules', MODULES_FILE)
	modules = importlib.util.module_from_spec (spec)
	spec.loader.exec_module (modules)
	return getattr (modules, 'MODULES', [])


def load_yaml (path):
	if not Path (path).exists ():
		return {}
	with open (path, encoding = 'utf-8') as f:
		return yaml.safe_load (f) or {}


def mainpage (request):
	modules = load_modules ()
	# Список путей к tpl.html для каждого модуля
	tpls = [f"../../modules/{m}/mainpage/tpl.html" for m in modules]
	context = {
		'modules': modules,
		'tpls': tpls,
		'header': load_yaml (HEADER_FILE),
		'first_screen': load_yaml (FIRST_SCREEN_FILE),
	}
	return render (request, 'mainpage/mainpage.html', context)
