"""Simple DRF serializers for Wagtail API v2 fields."""

from rest_framework import serializers

from portfolio.blocks import image_rendition_dict


class TagListField(serializers.Field):
    """Serialize ClusterTaggableManager relation as sorted tag name strings."""

    def to_representation(self, value):
        if value is None:
            return []
        return list(value.all().order_by("name").values_list("name", flat=True))


class ImageRenditionSummaryField(serializers.Field):
    """Serialize a Wagtail Image FK using the shared image_rendition_dict helper."""

    def __init__(
        self,
        main_spec: str = "width-1200|format-webp",
        thumb_spec: str = "fill-640x400|format-webp",
        **kwargs,
    ):
        self.main_spec = main_spec
        self.thumb_spec = thumb_spec
        super().__init__(**kwargs)

    def to_representation(self, value):
        return image_rendition_dict(
            value,
            main_spec=self.main_spec,
            thumb_spec=self.thumb_spec,
        )


class ProjectGalleryImageSerializer(serializers.Serializer):
    """Serialize ordered project gallery screenshot entries."""

    id = serializers.IntegerField(read_only=True)
    sort_order = serializers.IntegerField(read_only=True)
    alt = serializers.CharField(read_only=True)
    caption = serializers.CharField(read_only=True)
    image = ImageRenditionSummaryField(read_only=True)


class DocumentMetaField(serializers.Field):
    """Serialize Wagtail Document FK cleanly as {id, title, url} or None."""

    def to_representation(self, value):
        if not value or not getattr(value, "file", None):
            return None
        return {
            "id": value.id,
            "title": value.title,
            "url": value.file.url,
        }
