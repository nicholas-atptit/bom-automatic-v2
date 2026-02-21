"""Nexar API client module.

Handles OAuth2 authentication, JWT management, and GraphQL queries
against the Nexar component search API.
"""

import base64
import json
import time
from typing import Any, Dict

import requests


# ==============================================================================
# API Endpoints
# ==============================================================================
NEXAR_URL = "https://api.nexar.com/graphql"
PROD_TOKEN_URL = "https://identity.nexar.com/connect/token"


# ==============================================================================
# Custom Exceptions
# ==============================================================================
class NexarRateLimitError(Exception):
    """Raised when Nexar API returns rate limit or quota errors."""
    pass


class NexarAPIError(Exception):
    """Raised for general Nexar API errors (network, auth, bad response)."""
    pass


# ==============================================================================
# Helper Functions
# ==============================================================================
def get_token(client_id: str, client_secret: str) -> Dict[str, Any]:
    """Fetch an OAuth2 access token from Nexar identity server."""
    if not client_id or not client_secret:
        raise ValueError("client_id and/or client_secret are empty")

    try:
        response = requests.post(
            url=PROD_TOKEN_URL,
            data={
                "grant_type": "client_credentials",
                "client_id": client_id,
                "client_secret": client_secret,
            },
            allow_redirects=False,
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise NexarAPIError(f"Failed to fetch token: {e}")


def decode_jwt(token: str) -> Dict[str, Any]:
    """Decode a JWT token payload (without signature verification)."""
    try:
        payload = token.split(".")[1]
        padded = payload + "=" * ((4 - len(payload) % 4) % 4)
        return json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))
    except (IndexError, ValueError, json.JSONDecodeError):
        return {}


# ==============================================================================
# Main Client Class
# ==============================================================================
class NexarClient:
    """Manages a persistent HTTP session to the Nexar GraphQL API."""

    def __init__(self, client_id: str, client_secret: str) -> None:
        self.id = client_id
        self.secret = client_secret
        self.session = requests.Session()
        self.session.keep_alive = False

        self.token = get_token(self.id, self.secret)
        self.session.headers.update({"token": self.token.get("access_token", "")})
        self.exp = decode_jwt(self.token.get("access_token", "")).get("exp", 0)

    def _refresh_if_expiring(self) -> None:
        """Refresh the token if it expires within the next 5 minutes."""
        if self.exp < time.time() + 300:
            self.token = get_token(self.id, self.secret)
            self.session.headers.update({"token": self.token.get("access_token", "")})
            self.exp = decode_jwt(self.token.get("access_token", "")).get("exp", 0)

    def get_query(self, query: str, variables: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a GraphQL query. Raises NexarRateLimitError on quota issues."""
        try:
            self._refresh_if_expiring()
            r = self.session.post(
                NEXAR_URL,
                json={"query": query, "variables": variables},
                timeout=15,
            )
            r.raise_for_status()
            response = r.json()
        except requests.exceptions.RequestException as e:
            raise NexarAPIError(f"Error while getting Nexar response: {e}")
        except json.JSONDecodeError:
            raise NexarAPIError("Nexar returned invalid JSON response")

        if "errors" in response:
            error_msgs = [err.get("message", "Unknown error") for err in response["errors"]]
            for msg in error_msgs:
                print(f"Nexar GraphQL Error: {msg}")
            raise NexarRateLimitError(" | ".join(error_msgs))

        return response.get("data", {})
