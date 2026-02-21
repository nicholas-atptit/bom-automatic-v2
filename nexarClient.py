"""Resources for making Nexar requests."""
import requests
import base64
import json
import time
from typing import Dict, Any

NEXAR_URL = "https://api.nexar.com/graphql"
PROD_TOKEN_URL = "https://identity.nexar.com/connect/token"

class NexarRateLimitError(Exception):
    """Exception raised when Nexar API returns rate limit or quota errors."""
    pass

class NexarAPIError(Exception):
    """Exception raised for general Nexar API errors."""
    pass

def get_token(client_id: str, client_secret: str) -> Dict[str, Any]:
    """Return the Nexar token from the client_id and client_secret provided."""

    if not client_id or not client_secret:
        raise ValueError("client_id and/or client_secret are empty")

    try:
        response = requests.post(
            url=PROD_TOKEN_URL,
            data={
                "grant_type": "client_credentials",
                "client_id": client_id,
                "client_secret": client_secret
            },
            allow_redirects=False,
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise NexarAPIError(f"Failed to fetch token: {e}")

def decodeJWT(token: str) -> Dict[str, Any]:
    """Decode the JWT token strictly to extract the payload."""
    # Add padding if necessary
    payload = token.split(".")[1]
    padded = payload + "=" * ((4 - len(payload) % 4) % 4)
    return json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))

class NexarClient:
    def __init__(self, client_id: str, client_secret: str) -> None:
        self.id = client_id
        self.secret = client_secret
        self.s = requests.session()
        self.s.keep_alive = False

        self.token = get_token(self.id, self.secret)
        self.s.headers.update({"token": self.token.get('access_token', '')})
        self.exp = decodeJWT(self.token.get('access_token', '')).get('exp', 0)

    def check_exp(self) -> None:
        """Check if the token is expiring within 5 minutes and refresh if needed."""
        if self.exp < time.time() + 300:
            self.token = get_token(self.id, self.secret)
            self.s.headers.update({"token": self.token.get('access_token', '')})
            self.exp = decodeJWT(self.token.get('access_token', '')).get('exp', 0)

    def get_query(self, query: str, variables: Dict[str, Any]) -> Dict[str, Any]:
        """Return Nexar response for the query. Raises NexarRateLimitError on quota issues."""
        try:
            self.check_exp()
            r = self.s.post(
                NEXAR_URL,
                json={"query": query, "variables": variables},
                timeout=15
            )
            r.raise_for_status()
            response = r.json()
            
        except requests.exceptions.RequestException as e:
            raise NexarAPIError(f"Error while getting Nexar response: {e}")
        except json.JSONDecodeError:
            raise NexarAPIError("Nexar returned invalid JSON response")

        if "errors" in response:
            error_msgs = [err.get("message", "Unknown error") for err in response["errors"]]
            # Log errors
            for msg in error_msgs:
                print(f"Nexar GraphQL Error: {msg}")
            
            # If the error is likely a rate limit or "too many queries", raise a specific error
            # so the processor can cycle credentials.
            raise NexarRateLimitError(" | ".join(error_msgs))

        return response.get("data", {})
