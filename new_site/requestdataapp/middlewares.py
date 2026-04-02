from http.client import responses
import time
from django.http import HttpResponse, HttpRequest



class ThrottleMiddleware:
    requests = {}
    THROTTLE_SECONDS = 0.01

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user_ip = request.META.get("REMOTE_ADDR")
        current_time = time.time()

        if user_ip in ThrottleMiddleware.requests:
            last_request_time = ThrottleMiddleware.requests[user_ip]

            if current_time - last_request_time < ThrottleMiddleware.THROTTLE_SECONDS:
                return HttpResponse(
                    "Too many requests. Please wait a little.",
                )

        ThrottleMiddleware.requests[user_ip] = current_time

        response = self.get_response(request)
        return response
