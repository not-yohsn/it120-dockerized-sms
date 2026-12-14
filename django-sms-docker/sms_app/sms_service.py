"""
SMS sending implemented with the STRATEGY design pattern.

The Strategy pattern lets the application choose an SMS-sending behavior at
runtime without the calling code (the Django view) knowing or caring which
provider is used. Each provider is an interchangeable "strategy" that implements
the same SMSProvider interface, so a new provider can be added or swapped by
configuration alone, with no change to the view.

Components:
    SMSProvider      - the Strategy interface (abstract base class).
    TextBeeProvider  - concrete strategy: sends through the TextBee gateway
                       (your own Android phone + SIM).
    ConsoleProvider  - concrete strategy: logs the message instead of sending it,
                       so the app runs for development, demos, and grading with no
                       SIM or credentials.
    get_provider()   - selects the strategy named by settings.SMS_PROVIDER.
    send_sms()       - the Context entry point the view calls; it delegates to the
                       selected strategy and always returns an SMSResult.

TextBee request:  POST https://api.textbee.dev/api/v1/gateway/send-sms
                  header x-api-key, JSON body {recipients, message, deviceId?}
"""

import json
import logging
import urllib.error
import urllib.request
from abc import ABC, abstractmethod

from django.conf import settings

logger = logging.getLogger(__name__)

TEXTBEE_URL = "https://api.textbee.dev/api/v1/gateway/send-sms"


class SMSResult:
    """Plain result object so the view never sees exceptions or provider internals."""

    def __init__(self, success, sid="", error=""):
        self.success = success
        self.sid = sid
        self.error = error


# --------------------------------------------------------------------------- #
# Strategy interface
# --------------------------------------------------------------------------- #
class SMSProvider(ABC):
    """Strategy interface. Every concrete provider implements send()."""

    @abstractmethod
    def send(self, recipient, body):
        """Send one message and return an SMSResult. Must never raise."""
        raise NotImplementedError


# --------------------------------------------------------------------------- #
# Concrete strategy 1: TextBee gateway
# --------------------------------------------------------------------------- #
class TextBeeProvider(SMSProvider):
    """Send through the TextBee API using credentials from settings (env vars)."""

    def send(self, recipient, body):
        if not settings.TEXTBEE_API_KEY:
            return SMSResult(
                success=False,
                error="SMS service is not configured. Set TEXTBEE_API_KEY in the "
                      ".env file before sending.",
            )

        payload = {"recipients": [recipient], "message": body}
        if settings.TEXTBEE_DEVICE_ID:
            payload["deviceId"] = settings.TEXTBEE_DEVICE_ID

        data = json.dumps(payload).encode()
        headers = {
            "x-api-key": settings.TEXTBEE_API_KEY,
            "Content-Type": "application/json",
        }

        try:
            request = urllib.request.Request(TEXTBEE_URL, data=data, headers=headers)
            with urllib.request.urlopen(request, timeout=20) as response:
                result = json.loads(response.read().decode())
        except urllib.error.HTTPError as exc:
            return SMSResult(success=False, error=_extract_error(exc))
        except Exception:
            return SMSResult(
                success=False,
                error="Could not reach the SMS provider. Check your connection "
                      "and try again.",
            )

        details = result.get("data", {}) if isinstance(result, dict) else {}
        if details.get("success"):
            return SMSResult(success=True, sid=str(details.get("smsBatchId", "")))

        return SMSResult(
            success=False,
            error=details.get("message") or details.get("error") or "message rejected",
        )


# --------------------------------------------------------------------------- #
# Concrete strategy 2: Console (development / demo / grading)
# --------------------------------------------------------------------------- #
class ConsoleProvider(SMSProvider):
    """Log the message instead of sending it. Lets the app run without a SIM."""

    def send(self, recipient, body):
        logger.info("[ConsoleProvider] SMS to %s: %s", recipient, body)
        print(f"[ConsoleProvider] SMS to {recipient}: {body}")
        return SMSResult(success=True, sid=f"console-{recipient}")


# --------------------------------------------------------------------------- #
# Strategy selection + Context entry point
# --------------------------------------------------------------------------- #
PROVIDERS = {
    "textbee": TextBeeProvider,
    "console": ConsoleProvider,
}


def get_provider():
    """Return the strategy instance named by settings.SMS_PROVIDER (default textbee)."""
    name = getattr(settings, "SMS_PROVIDER", "textbee").lower()
    provider_cls = PROVIDERS.get(name, TextBeeProvider)
    return provider_cls()


def send_sms(recipient, body):
    """Context entry point used by the view. Delegates to the selected strategy."""
    return get_provider().send(recipient, body)


def _extract_error(http_error):
    """Pull a readable message out of an HTTP error body, no secrets exposed."""
    try:
        body = json.loads(http_error.read().decode())
        msg = body.get("error") or body.get("message")
        if msg:
            return f"Provider error: {msg}"
    except Exception:
        pass
    return f"Provider error (HTTP {http_error.code})."
