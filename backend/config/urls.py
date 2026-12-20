"""Root URL configuration."""

from django.contrib import admin
from django.urls import include, path
from wagtail import urls as wagtail_urls
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.documents import urls as wagtaildocs_urls

from config.api import api_router
from core.views import BlogVisitTrackView

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("admin/", include(wagtailadmin_urls)),
    path("documents/", include(wagtaildocs_urls)),
    path("api/track/", BlogVisitTrackView.as_view(), name="blog-visit-track"),
    path("api/v2/", api_router.urls),
    path("api/v1/", include("core.urls")),
    path("api/v1/", include("telemetry.urls")),
    path("api/v1/", include("contact.urls")),
    path("", include(wagtail_urls)),
]
