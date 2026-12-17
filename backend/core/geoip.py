"""Lightweight background IP geolocation using httpx (no extra dependencies)."""

import ipaddress
import threading

import httpx
from django.db import close_old_connections

from core.models import VisitorIP

GEOIP_ENDPOINT_TEMPLATE = "https://ipwho.is/{ip}"
_GEO_LOOKUP_SEMAPHORE = threading.BoundedSemaphore(4)


def is_public_routable_ip(ip_str: str) -> bool:
    """Return True only for globally routable public IPv4/IPv6 addresses."""
    if not ip_str:
        return False
    try:
        ip_obj = ipaddress.ip_address(ip_str.strip())
    except ValueError:
        return False
    return ip_obj.is_global


def _safe_float(value) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def lookup_and_save_ip_location(visitor_id: int, *, force: bool = False) -> bool:
    """Fetch nearest city/region/country/lat-lon for a VisitorIP and persist once."""
    close_old_connections()
    try:
        visitor = VisitorIP.objects.filter(pk=visitor_id).first()
        if not visitor or (visitor.geo_looked_up and not force):
            return False

        if not is_public_routable_ip(visitor.ip_address):
            VisitorIP.objects.filter(pk=visitor.pk).update(geo_looked_up=True)
            return False

        try:
            with httpx.Client(timeout=3.0) as client:
                resp = client.get(GEOIP_ENDPOINT_TEMPLATE.format(ip=visitor.ip_address))
                resp.raise_for_status()
                data = resp.json()
        except Exception:
            return False

        if not isinstance(data, dict) or data.get("success") is False:
            VisitorIP.objects.filter(pk=visitor.pk).update(geo_looked_up=True)
            return False

        connection_info = data.get("connection") or {}
        VisitorIP.objects.filter(pk=visitor.pk).update(
            country=str(data.get("country") or "")[:100],
            country_code=str(data.get("country_code") or "")[:8],
            region=str(data.get("region") or "")[:100],
            city=str(data.get("city") or "")[:100],
            latitude=_safe_float(data.get("latitude")),
            longitude=_safe_float(data.get("longitude")),
            isp=str(connection_info.get("isp") or connection_info.get("org") or "")[:160],
            geo_looked_up=True,
        )
        return True
    finally:
        close_old_connections()


def dispatch_ip_geo_lookup(visitor_id: int) -> None:
    """Run nearest-location IP lookup in a bounded, non-blocking daemon thread."""
    if not _GEO_LOOKUP_SEMAPHORE.acquire(blocking=False):
        return

    def _run() -> None:
        try:
            lookup_and_save_ip_location(visitor_id)
        finally:
            _GEO_LOOKUP_SEMAPHORE.release()

    try:
        threading.Thread(target=_run, daemon=True).start()
    except RuntimeError:
        _GEO_LOOKUP_SEMAPHORE.release()
