"""Wagtail StreamField blocks (PostgreSQL jsonb) and simple image rendition helper."""

from wagtail import blocks
from wagtail.images.blocks import ImageChooserBlock
from wagtail.rich_text import expand_db_html


def image_rendition_dict(
    image,
    main_spec: str = "width-1200|format-webp",
    thumb_spec: str = "fill-640x400|format-webp",
) -> dict | None:
    """Return a clean flat dict of original + WebP/thumb renditions for an Image."""
    if not image or not getattr(image, "file", None):
        return None

    main = image.get_rendition(main_spec)
    thumb = image.get_rendition(thumb_spec)
    return {
        "id": image.id,
        "title": image.title,
        "url": image.file.url,
        "width": image.width,
        "height": image.height,
        "alt": getattr(image, "default_alt_text", "") or image.title,
        "webp": {
            "url": main.url,
            "width": main.width,
            "height": main.height,
        },
        "thumb": {
            "url": thumb.url,
            "width": thumb.width,
            "height": thumb.height,
        },
    }


class APIRichTextBlock(blocks.RichTextBlock):
    """RichText block expanding internal Wagtail links/embeds for API v2 JSON."""

    def get_api_representation(self, value, context=None):
        raw_html = super().get_api_representation(value, context)
        return expand_db_html(raw_html) if raw_html else ""


class CodeBlock(blocks.StructBlock):
    """Syntax-tagged code block."""

    language = blocks.CharBlock(required=False, default="text", max_length=40)
    code = blocks.TextBlock(required=True)
    caption = blocks.CharBlock(required=False, max_length=255)


class APIImageChooserBlock(ImageChooserBlock):
    """Image block returning resolved URLs and WebP/thumb renditions."""

    def get_api_representation(self, value, context=None):
        return image_rendition_dict(value)


class ExternalLinkBlock(blocks.StructBlock):
    """Structured external link (Website, Live Demo, GitHub, Verify)."""

    label = blocks.CharBlock(max_length=60)
    url = blocks.URLBlock()
    icon = blocks.CharBlock(required=False, max_length=40)


class MetricBlock(blocks.StructBlock):
    """Key performance or impact metric."""

    label = blocks.CharBlock(max_length=80)
    value = blocks.CharBlock(max_length=80)
    context = blocks.CharBlock(required=False, max_length=160)


class KeyValueBlock(blocks.StructBlock):
    """Simple label/value evidence row."""

    label = blocks.CharBlock(max_length=80)
    value = blocks.CharBlock(max_length=255)


class CalloutBlock(blocks.StructBlock):
    """Highlighted prose callout."""

    variant = blocks.ChoiceBlock(
        choices=[("info", "Info"), ("tip", "Tip"), ("warning", "Warning")],
        default="info",
    )
    title = blocks.CharBlock(required=False, max_length=120)
    body = APIRichTextBlock()
