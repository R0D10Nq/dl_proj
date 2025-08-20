import logging
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger ("django.request")


class RequestLogMiddleware (MiddlewareMixin):
	def process_request (self, request):
		logger.info (f"Запрос: {request.method} {request.path} UA={request.META.get ('HTTP_USER_AGENT', '-')}")


class CORSMiddleware (MiddlewareMixin):
	def process_response (self, request, response):
		response ["Access-Control-Allow-Origin"] = "*"
		response ["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
		response ["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
		return response
