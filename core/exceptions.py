import logging

from django.core.exceptions import PermissionDenied
from django.http import Http404
from rest_framework import exceptions as drf_exceptions
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Wraps DRF's default exception handler so every error response
    (validation errors, auth errors, 404s, permission errors, and
    unhandled server errors) comes back in one consistent shape:

        {
            "success": false,
            "message": "<human readable summary>",
            "errors": <field level detail or null>
        }
    """
    # Normalize a couple of Django-native exceptions into DRF equivalents
    # so they flow through the same handler instead of bubbling up as a
    # raw 500/Http404 HTML page.
    if isinstance(exc, Http404):
        exc = drf_exceptions.NotFound()
    elif isinstance(exc, PermissionDenied):
        exc = drf_exceptions.PermissionDenied()

    response = drf_exception_handler(exc, context)

    if response is not None:
        detail = response.data

        if isinstance(detail, dict):
            message = detail.get("detail", "Request failed.")
            errors = None if "detail" in detail and len(detail) == 1 else detail
        elif isinstance(detail, list):
            message = "Request failed."
            errors = detail
        else:
            message = str(detail)
            errors = None

        response.data = {
            "success": False,
            "message": message,
            "errors": errors,
        }
        return response

    # Unhandled exception -> DRF returned None -> let it become a 500,
    # but log it and return a safe, uniform payload instead of leaking
    # a stack trace.
    logger.exception("Unhandled exception in %s", context.get("view"))
    return Response(
        {
            "success": False,
            "message": "An unexpected error occurred. Please try again later.",
            "errors": None,
        },
        status=500,
    )
