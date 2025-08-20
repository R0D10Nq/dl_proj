from django.shortcuts import render
from core.utils import load_landing_data, load_elists


def garant_implantaciya_local__ru (request):
	data = load_landing_data ('garant_implantaciya_local__ru')
	elists = load_elists ('garant_implantaciya_local__ru')
	context = {**data, 'elists': elists}
	return render (request, 'garant_implantaciya_local__ru/garant_implantaciya_local__ru.html', context)
