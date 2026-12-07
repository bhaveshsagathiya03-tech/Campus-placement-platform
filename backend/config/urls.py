from django.contrib import admin
from django.urls import path, re_path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.permissions import AllowAny

from apps.common.views import health
from apps.identity.views import me

public = {"authentication_classes": [], "permission_classes": [AllowAny]}

# API routes accept the URL with or without a trailing slash.
urlpatterns = [
    path("admin/", admin.site.urls),
    re_path(r"^api/v1/health/?$", health, name="health"),
    re_path(r"^api/v1/me/?$", me, name="me"),
    re_path(r"^api/v1/schema/?$", SpectacularAPIView.as_view(**public), name="schema"),
    re_path(
        r"^api/v1/docs/?$",
        SpectacularSwaggerView.as_view(url_name="schema", **public),
        name="docs",
    ),
]
