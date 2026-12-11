from rest_framework.throttling import AnonRateThrottle


class ContactAnonRateThrottle(AnonRateThrottle):
    """Rate limit scoped strictly to POST /api/v1/contact/."""

    scope = "contact"
