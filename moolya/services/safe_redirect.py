"""Safe outbound redirect service.

Validates that merchant destination URLs match trusted retailer domains
to prevent open-redirect vulnerabilities.
"""

from urllib.parse import urlparse
from moolya.core.config import settings
from moolya.core.errors import ValidationError
from moolya.core.logging import logger


class SafeRedirectService:
    """Validates external merchant URLs against trusted domains."""

    @staticmethod
    def is_domain_allowed(target_url: str) -> bool:
        """Check if target URL belongs to an allowed merchant domain."""
        if not target_url:
            return False

        try:
            parsed = urlparse(target_url)
            if not parsed.scheme or parsed.scheme not in ["http", "https"]:
                return False

            hostname = (parsed.hostname or "").lower()
            allowed = [d.lower() for d in settings.ALLOWED_REDIRECT_DOMAINS]

            for d in allowed:
                # Match exact domain or valid subdomain
                if hostname == d or hostname.endswith(f".{d}"):
                    return True

            return False
        except Exception as e:
            logger.warning(f"Failed to parse redirect URL '{target_url}': {e}")
            return False

    @classmethod
    def validate_and_sanitize(cls, target_url: str) -> str:
        """Validate URL or raise ValidationError."""
        if not cls.is_domain_allowed(target_url):
            raise ValidationError(
                f"Untrusted redirect destination. Moolya only redirects to verified retailer platforms."
            )
        return target_url.strip()


safe_redirect_service = SafeRedirectService()
