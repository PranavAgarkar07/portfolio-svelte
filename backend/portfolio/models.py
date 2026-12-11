"""Headless Wagtail Page models for Projects, Certifications, and Blog posts."""

import os

from django.conf import settings
from django.db import models
from django.http import HttpResponse, HttpResponseRedirect
from django.utils.html import escape
from modelcluster.contrib.taggit import ClusterTaggableManager
from modelcluster.fields import ParentalKey
from taggit.models import TaggedItemBase
from wagtail import blocks
from wagtail.admin.panels import FieldPanel, InlinePanel
from wagtail.api import APIField
from wagtail.fields import StreamField
from wagtail.models import Orderable, Page

from portfolio.blocks import (
    APIImageChooserBlock,
    APIRichTextBlock,
    CalloutBlock,
    CodeBlock,
    ExternalLinkBlock,
    KeyValueBlock,
    MetricBlock,
)
from portfolio.serializers import (
    DocumentMetaField,
    ImageRenditionSummaryField,
    ProjectGalleryImageSerializer,
    TagListField,
)


def _frontend_base_url() -> str:
    configured = os.getenv("FRONTEND_BASE_URL", "").strip()
    if configured:
        return configured.rstrip("/")
    return "http://localhost:5173" if settings.DEBUG else "https://agarkar.tech"


class HeadlessRedirectMixin:
    """Redirect Wagtail 'View live' requests to the Svelte frontend instead of 500ing."""

    def get_frontend_path(self) -> str:
        return "/"

    def serve(self, request, *args, **kwargs):
        target = f"{_frontend_base_url()}{self.get_frontend_path()}"
        if getattr(request, "is_preview", False):
            title = escape(self.title)
            safe_target = escape(target)
            return HttpResponse(
                f"<html><body style='font-family:sans-serif;padding:24px'>"
                f"<h2>{title}</h2>"
                f"<p>Headless Wagtail preview. Live view renders on the Svelte frontend:</p>"
                f"<p><a href='{safe_target}' target='_blank' rel='noopener'>{safe_target}</a></p>"
                f"</body></html>",
                content_type="text/html; charset=utf-8",
            )
        return HttpResponseRedirect(target)


class ProjectsIndexPage(HeadlessRedirectMixin, Page):
    subpage_types = ["portfolio.ProjectPage"]
    max_count = 1

    def get_frontend_path(self) -> str:
        return "/#projects"


class ProjectPageTag(TaggedItemBase):
    content_object = ParentalKey(
        "portfolio.ProjectPage",
        related_name="tagged_items",
        on_delete=models.CASCADE,
    )


class ProjectPage(HeadlessRedirectMixin, Page):
    """Portfolio project with ordered screenshot gallery, tags, URLs, and jsonb StreamField."""

    parent_page_types = ["portfolio.ProjectsIndexPage"]
    subpage_types = []

    def get_frontend_path(self) -> str:
        return f"/#project={self.slug}"

    description = models.TextField()
    featured = models.BooleanField(default=False)
    series_tag = models.CharField(max_length=120, blank=True)
    github_stars_seed = models.PositiveIntegerField(default=0)
    is_live = models.BooleanField(default=False)
    live_url = models.URLField(blank=True)
    live_label = models.CharField(max_length=60, blank=True, default="Website")
    repo_url = models.URLField(blank=True)
    display_order = models.PositiveIntegerField(default=0)
    tags = ClusterTaggableManager(through=ProjectPageTag, blank=True)
    details = StreamField(
        [
            ("prose", APIRichTextBlock()),
            ("metric", MetricBlock()),
            ("link", ExternalLinkBlock()),
            ("code", CodeBlock()),
            ("callout", CalloutBlock()),
        ],
        blank=True,
    )

    content_panels = Page.content_panels + [
        FieldPanel("description"),
        FieldPanel("featured"),
        FieldPanel("series_tag"),
        FieldPanel("github_stars_seed"),
        FieldPanel("is_live"),
        FieldPanel("live_url"),
        FieldPanel("live_label"),
        FieldPanel("repo_url"),
        FieldPanel("display_order"),
        FieldPanel("tags"),
        FieldPanel("details"),
        InlinePanel("gallery_images", label="Screenshots"),
    ]

    api_fields = [
        APIField("description"),
        APIField("featured"),
        APIField("series_tag"),
        APIField("github_stars_seed"),
        APIField("is_live"),
        APIField("live_url"),
        APIField("live_label"),
        APIField("repo_url"),
        APIField("display_order"),
        APIField("tags", serializer=TagListField()),
        APIField("gallery_images", serializer=ProjectGalleryImageSerializer(many=True)),
        APIField("details"),
    ]


class ProjectGalleryImage(Orderable):
    """Ordered project screenshot linking a Wagtail Image."""

    page = ParentalKey(
        ProjectPage,
        on_delete=models.CASCADE,
        related_name="gallery_images",
    )
    image = models.ForeignKey(
        "wagtailimages.Image",
        on_delete=models.CASCADE,
        related_name="+",
    )
    alt = models.CharField(max_length=255, blank=True)
    caption = models.CharField(max_length=255, blank=True)

    panels = [
        FieldPanel("image"),
        FieldPanel("alt"),
        FieldPanel("caption"),
    ]


class CertificationsIndexPage(HeadlessRedirectMixin, Page):
    subpage_types = ["portfolio.CertificationPage"]
    max_count = 1

    def get_frontend_path(self) -> str:
        return "/#certifications"


class CertificationPageTag(TaggedItemBase):
    content_object = ParentalKey(
        "portfolio.CertificationPage",
        related_name="tagged_items",
        on_delete=models.CASCADE,
    )


class CertificationPage(HeadlessRedirectMixin, Page):
    """Certificate entry with category metadata, verification link, PDF Document, and jsonb details."""

    parent_page_types = ["portfolio.CertificationsIndexPage"]
    subpage_types = []

    def get_frontend_path(self) -> str:
        return "/#certifications"

    issuer = models.CharField(max_length=200)
    date = models.CharField(max_length=32, blank=True)
    category = models.CharField(max_length=80)
    category_label = models.CharField(max_length=120)
    category_rank = models.PositiveSmallIntegerField(default=99)
    kind = models.CharField(
        max_length=16,
        choices=[("pdf", "PDF"), ("image", "Image")],
        default="pdf",
    )
    document = models.ForeignKey(
        "wagtaildocs.Document",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    thumbnail = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    note = models.CharField(max_length=255, blank=True)
    credential_url = models.URLField(blank=True)
    tags = ClusterTaggableManager(through=CertificationPageTag, blank=True)
    is_verified = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)
    bundle_id = models.CharField(max_length=120, blank=True)
    bundle_label = models.CharField(max_length=160, blank=True)
    bundle_master = models.BooleanField(default=False)
    details = StreamField(
        [
            ("evidence", KeyValueBlock()),
            ("prose", APIRichTextBlock()),
            ("link", ExternalLinkBlock()),
        ],
        blank=True,
    )

    content_panels = Page.content_panels + [
        FieldPanel("issuer"),
        FieldPanel("date"),
        FieldPanel("category"),
        FieldPanel("category_label"),
        FieldPanel("category_rank"),
        FieldPanel("kind"),
        FieldPanel("document"),
        FieldPanel("thumbnail"),
        FieldPanel("note"),
        FieldPanel("credential_url"),
        FieldPanel("tags"),
        FieldPanel("is_verified"),
        FieldPanel("display_order"),
        FieldPanel("bundle_id"),
        FieldPanel("bundle_label"),
        FieldPanel("bundle_master"),
        FieldPanel("details"),
    ]

    @property
    def file_url(self) -> str:
        if self.document and getattr(self.document, "file", None):
            return self.document.file.url
        if self.kind == "image" and self.thumbnail and getattr(self.thumbnail, "file", None):
            return self.thumbnail.file.url
        return ""

    @property
    def image_url(self) -> str:
        if self.thumbnail and getattr(self.thumbnail, "file", None):
            return self.thumbnail.file.url
        return ""

    api_fields = [
        APIField("issuer"),
        APIField("date"),
        APIField("category"),
        APIField("category_label"),
        APIField("category_rank"),
        APIField("kind"),
        APIField("file_url"),
        APIField("image_url"),
        APIField("document", serializer=DocumentMetaField()),
        APIField(
            "thumbnail",
            serializer=ImageRenditionSummaryField(
                main_spec="width-480|format-webp",
                thumb_spec="width-480|format-webp",
            ),
        ),
        APIField("note"),
        APIField("credential_url"),
        APIField("tags", serializer=TagListField()),
        APIField("is_verified"),
        APIField("display_order"),
        APIField("bundle_id"),
        APIField("bundle_label"),
        APIField("bundle_master"),
        APIField("details"),
    ]


class BlogIndexPage(HeadlessRedirectMixin, Page):
    subpage_types = ["portfolio.BlogPostPage"]
    max_count = 1

    def get_frontend_path(self) -> str:
        return "/blog/"


class BlogPostPageTag(TaggedItemBase):
    content_object = ParentalKey(
        "portfolio.BlogPostPage",
        related_name="tagged_items",
        on_delete=models.CASCADE,
    )


class BlogPostPage(HeadlessRedirectMixin, Page):
    """Blog post with cover image, tags, and PostgreSQL jsonb StreamField body."""

    parent_page_types = ["portfolio.BlogIndexPage"]
    subpage_types = []

    def get_frontend_path(self) -> str:
        return f"/blog/{self.slug}/"

    excerpt = models.TextField(blank=True)
    author_name = models.CharField(max_length=120, blank=True)
    cover_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    published_date = models.DateField(null=True, blank=True)
    tags = ClusterTaggableManager(through=BlogPostPageTag, blank=True)
    body = StreamField(
        [
            ("prose", APIRichTextBlock()),
            ("markdown", blocks.TextBlock()),
            ("code", CodeBlock()),
            ("image", APIImageChooserBlock()),
            ("callout", CalloutBlock()),
        ],
        blank=True,
    )

    content_panels = Page.content_panels + [
        FieldPanel("excerpt"),
        FieldPanel("author_name"),
        FieldPanel("cover_image"),
        FieldPanel("published_date"),
        FieldPanel("tags"),
        FieldPanel("body"),
    ]

    api_fields = [
        APIField("excerpt"),
        APIField("author_name"),
        APIField("cover_image", serializer=ImageRenditionSummaryField()),
        APIField("published_date"),
        APIField("tags", serializer=TagListField()),
        APIField("body"),
    ]
