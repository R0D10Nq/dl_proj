from django.shortcuts import render
from pathlib import Path
import yaml


def load_yaml (path):
	if not Path (path).exists ():
		return {}
	with open (path, encoding = 'utf-8') as f:
		return yaml.safe_load (f) or {}


def mainpage (request):
	from modules.modules import MODULES
	tpls = [f"modules/{{m}}/{{ name }}/tpl.html" for m in MODULES]
	context = {
		"tpls": tpls,
		"header": load_yaml ("C:/dl_proj/_sites/example_local__ru/data/header.yaml"),
		"first_screen": load_yaml ("C:/dl_proj/_sites/example_local__ru/data/first-screen.yaml"),
	}
	return render (request, "example_local__ru/example_local__ru.html", context)
