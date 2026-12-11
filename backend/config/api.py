"""Wagtail API v2 router configuration."""

from wagtail.api.v2.router import WagtailAPIRouter
from wagtail.api.v2.views import PagesAPIViewSet
from wagtail.documents.api.v2.views import DocumentsAPIViewSet
from wagtail.images.api.v2.views import ImagesAPIViewSet

from portfolio.api import BlogAPIViewSet, CertificationsAPIViewSet, ProjectsAPIViewSet

api_router = WagtailAPIRouter("wagtailapi")
api_router.register_endpoint("pages", PagesAPIViewSet)
api_router.register_endpoint("images", ImagesAPIViewSet)
api_router.register_endpoint("documents", DocumentsAPIViewSet)
api_router.register_endpoint("projects", ProjectsAPIViewSet)
api_router.register_endpoint("certifications", CertificationsAPIViewSet)
api_router.register_endpoint("blog", BlogAPIViewSet)
