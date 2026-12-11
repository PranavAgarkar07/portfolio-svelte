"""Async django-q2 contact webhook task with Neon connection hygiene."""

import os

import httpx
from django.db import close_old_connections

from contact.models import ContactInquiry


def send_contact_webhook(inquiry_id: int) -> bool:
    """POST contact inquiry summary to CONTACT_WEBHOOK_URL."""
    close_old_connections()
    try:
        inquiry = ContactInquiry.objects.filter(pk=inquiry_id).first()
        if not inquiry:
            return False

        webhook_url = os.getenv("CONTACT_WEBHOOK_URL", "").strip()
        if not webhook_url:
            return False

        payload = {
            "id": inquiry.id,
            "name": inquiry.name,
            "email": inquiry.email,
            "subject": inquiry.subject or "Portfolio Contact",
            "message": inquiry.message,
            "content": (
                f"**New Portfolio Inquiry**\n"
                f"From: {inquiry.name} ({inquiry.email})\n"
                f"Subject: {inquiry.subject or 'Portfolio Contact'}\n\n"
                f"{inquiry.message}"
            ),
        }
        try:
            with httpx.Client(timeout=10.0) as client:
                resp = client.post(webhook_url, json=payload)
                resp.raise_for_status()
            inquiry.webhook_sent = True
            inquiry.webhook_error = ""
            inquiry.save(update_fields=["webhook_sent", "webhook_error"])
            return True
        except Exception as exc:
            inquiry.webhook_sent = False
            inquiry.webhook_error = str(exc)[:500]
            inquiry.save(update_fields=["webhook_sent", "webhook_error"])
            return False
    finally:
        close_old_connections()
