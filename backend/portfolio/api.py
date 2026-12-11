"""Model-scoped Wagtail API v2 viewsets."""

from wagtail.api.v2.views import PagesAPIViewSet

from portfolio.models import BlogPostPage, CertificationPage, ProjectPage


class ProjectsAPIViewSet(PagesAPIViewSet):
    model = ProjectPage

    extra_fields = [field.name for field in ProjectPage.api_fields]
    body_fields = PagesAPIViewSet.body_fields + extra_fields
    listing_default_fields = PagesAPIViewSet.listing_default_fields + extra_fields

    def get_queryset(self):
        qs = super().get_queryset().prefetch_related(
            "tags",
            "gallery_images__image",
            "gallery_images__image__renditions",
        )
        if "order" not in self.request.query_params:
            return qs.order_by("display_order", "id")
        return qs


class CertificationsAPIViewSet(PagesAPIViewSet):
    model = CertificationPage

    extra_fields = [field.name for field in CertificationPage.api_fields]
    body_fields = PagesAPIViewSet.body_fields + extra_fields
    listing_default_fields = PagesAPIViewSet.listing_default_fields + extra_fields

    def get_queryset(self):
        qs = (
            super()
            .get_queryset()
            .select_related("document", "thumbnail")
            .prefetch_related("tags", "thumbnail__renditions")
        )
        if "order" not in self.request.query_params:
            return qs.order_by("category_rank", "display_order", "id")
        return qs


class BlogAPIViewSet(PagesAPIViewSet):
    model = BlogPostPage

    extra_fields = [field.name for field in BlogPostPage.api_fields]
    meta_fields = PagesAPIViewSet.meta_fields + ["last_published_at"]
    body_fields = PagesAPIViewSet.body_fields + extra_fields
    listing_default_fields = PagesAPIViewSet.listing_default_fields + [
        "last_published_at",
        *extra_fields,
    ]

    def get_queryset(self):
        qs = (
            super()
            .get_queryset()
            .select_related("cover_image")
            .prefetch_related("tags", "cover_image__renditions")
        )
        if "order" not in self.request.query_params:
            return qs.order_by("-published_date", "-first_published_at", "id")
        return qs
