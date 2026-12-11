from rest_framework import serializers


class ContactInquirySerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120, trim_whitespace=True)
    email = serializers.EmailField(max_length=254)
    subject = serializers.CharField(
        max_length=200, required=False, allow_blank=True, default="", trim_whitespace=True
    )
    message = serializers.CharField(min_length=10, max_length=5000, trim_whitespace=True)
    website = serializers.CharField(
        required=False, allow_blank=True, write_only=True, default=""
    )
