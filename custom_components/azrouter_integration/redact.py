# Copyright (c) 2024-2026 Martin Petera
"""Helpers to keep credentials out of the logs."""

from __future__ import annotations

import json
from typing import Any, Final
from urllib.parse import urlsplit, urlunsplit

from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.helpers.redact import async_redact_data

# Parts of key names that mark a value as secret, in any letter case. They also
# cover keys that other firmware versions may use.
_SECRET_KEY_PARTS: Final = ("pass", "pwd", "psk", "token", "secret", "key", "auth")


class _SecretKeys(frozenset[str]):
    """Set of secret key names that also contains any key that looks secret."""

    __slots__ = ()

    def __contains__(self, key: object) -> bool:
        """Return True if the value stored under the key must not be logged."""
        name = str(key).lower()
        return super().__contains__(name) or any(
            part in name for part in _SECRET_KEY_PARTS
        )


TO_REDACT: Final = _SecretKeys({CONF_USERNAME, CONF_PASSWORD})


def redact_data(data: Any) -> Any:
    """Return a copy of the data with the secret values masked."""
    return async_redact_data(data, TO_REDACT)


def redact_body(body: str, content_type: str) -> str:
    """
    Return a response body that is safe to log.

    Only JSON objects and arrays are shown, because only their secrets can be
    recognized. The login response, for example, is just the session token.
    """
    try:
        data = json.loads(body)
    except ValueError:
        data = None
    if not isinstance(data, dict | list):
        return f"<{len(body)} characters of {content_type}>"
    return json.dumps(redact_data(data), ensure_ascii=False)


def redact_url(url: str) -> str:
    """Return the URL without user info, query, and fragment."""
    parts = urlsplit(url)
    host = parts.netloc.rpartition("@")[2]
    return urlunsplit((parts.scheme, host, parts.path, "", ""))
