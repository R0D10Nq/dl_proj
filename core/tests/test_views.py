import pytest
from django.test import Client


@pytest.fixture
def client ():
	return Client ()


@pytest.mark.django_db
def test_universal_landing_existing (monkeypatch, client):
	# Mock get_existing_landings to include 'mainpage'
	from core.views import get_existing_landings
	monkeypatch.setattr ('core.views.get_existing_landings', lambda: ['mainpage'])
	response = client.get ('/', HTTP_HOST = 'mainpage')
	assert response.status_code == 200
	# Should use landing template
	templates = [t.name for t in response.templates]
	assert 'mainpage/mainpage.html' in templates or 'mainpage.html' in templates


@pytest.mark.django_db
def test_universal_landing_fallback (client):
	response = client.get ('/', HTTP_HOST = 'no_such_site')
	assert response.status_code == 200
	templates = [t.name for t in response.templates]
	# Вернуться к mainpage
	assert 'mainpage/mainpage.html' in templates
