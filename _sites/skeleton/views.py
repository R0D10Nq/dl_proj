from django.shortcuts import render
from core.utils import load_landing_data, load_elists


# Create your views here.

def landing_example (request):
	"""View для тестового лендинга на базе skeleton/base.html"""
	data = load_landing_data ('skeleton')
	elists = load_elists ('skeleton')
	context = {**data, 'elists': elists}
	return render (request, 'skeleton/landing_example.html', context)
