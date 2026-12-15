import threading

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from contact.models import ContactInquiry
from contact.serializers import ContactInquirySerializer
from contact.tasks import send_contact_webhook
from contact.throttles import ContactAnonRateThrottle


def dispatch_contact_webhook(inquiry_id: int) -> None:
    """Fire contact webhook asynchronously in a background daemon thread."""
    threading.Thread(
        target=send_contact_webhook,
        args=(inquiry_id,),
        daemon=True,
    ).start()


class ContactCreateView(APIView):
    """Rate-limited contact intake persisting to Neon and queueing async webhook."""

    authentication_classes = []
    permission_classes = []
    throttle_classes = [ContactAnonRateThrottle]

    def post(self, request):
        serializer = ContactInquirySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if serializer.validated_data.get("website"):
            resp = Response({"status": "accepted"}, status=status.HTTP_202_ACCEPTED)
            resp["Cache-Control"] = "no-store"
            return resp

        inquiry = ContactInquiry.objects.create(
            name=serializer.validated_data["name"],
            email=serializer.validated_data["email"],
            subject=serializer.validated_data.get("subject", ""),
            message=serializer.validated_data["message"],
        )
        dispatch_contact_webhook(inquiry.id)

        resp = Response({"id": inquiry.id, "status": "queued"}, status=status.HTTP_201_CREATED)
        resp["Cache-Control"] = "no-store"
        return resp
