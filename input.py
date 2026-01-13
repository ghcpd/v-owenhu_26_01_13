import os
import json
import logging
import requests
import jwt  # PyJWT
import dateutil.parser
from urllib.parse import urlparse
from typing import Optional

# Logger configuration
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

def safe_strtobool(val: str) -> bool:
    """Safely parse truthy/falsey strings without relying on deprecated distutils.

    Accepts (case-insensitive): 'y','yes','t','true','on','1' -> True
    and 'n','no','f','false','off','0' -> False. Raises ValueError otherwise.
    """
    if not isinstance(val, str):
        raise ValueError("Value must be a string")
    v = val.strip().lower()
    if v in ("y", "yes", "t", "true", "on", "1"):
        return True
    if v in ("n", "no", "f", "false", "off", "0"):
        return False
    raise ValueError(f"Invalid boolean value: {val}")


class LocalDataManager:
    def __init__(self, jwt_key: Optional[str] = None, jwt_algorithms: Optional[list] = None,
                 allowed_hosts: Optional[list] = None, request_timeout: int = 5):
        """Initialize with optional JWT verification key and allowed hosts for metadata fetching.

        - jwt_key: Public key (for RS*) or secret (for HS*) used to verify JWT signatures.
        - jwt_algorithms: list of allowed algorithms; defaults to a conservative whitelist.
        - allowed_hosts: if provided, fetch_metadata will only allow URLs whose hostname is in this list.
        """
        self.jwt_handler = jwt
        self.jwt_key = jwt_key
        self.jwt_algorithms = jwt_algorithms or ["RS256", "HS256"]
        self.allowed_hosts = set(allowed_hosts or [])
        self.request_timeout = request_timeout

    def process_token(self, token: str, verify: bool = True) -> dict:
        """Decode and optionally verify a JWT token.

        - By default verification is required and a verification key must be provided.
        - If verify=True and no jwt_key was configured, raises ValueError.
        - Only allows configured algorithms to mitigate alg none attacks.
        """
        if not isinstance(token, str):
            raise ValueError("Token must be a string")

        if verify:
            if not self.jwt_key:
                raise ValueError("JWT verification requested but no verification key provided")
            # Use trusted verification path; do not disable signature verification.
            try:
                payload = self.jwt_handler.decode(token, key=self.jwt_key, algorithms=self.jwt_algorithms)
                return payload
            except Exception as e:
                logger.exception("Failed to verify JWT")
                raise
        else:
            # Explicitly allow unverified decode only when requested (discouraged in production).
            logger.warning("Decoding JWT without verification (insecure); only use for debug or testing")
            return self.jwt_handler.decode(token, options={"verify_signature": False})

    def fetch_metadata(self, url: str) -> dict:
        """Fetch JSON metadata from a URL with safety checks.

        - Validates scheme (http/https) and optional host whitelist.
        - Uses a timeout to prevent blocking DoS.
        - Ensures the response is JSON before parsing.
        """
        if not isinstance(url, str):
            raise ValueError("URL must be a string")
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            raise ValueError("Only http/https URLs are allowed")
        if self.allowed_hosts and parsed.hostname not in self.allowed_hosts:
            raise ValueError("Hostname not in allowed hosts list")

        try:
            response = requests.get(url, allow_redirects=True, timeout=self.request_timeout)
            response.raise_for_status()
        except requests.RequestException:
            logger.exception("Failed to fetch metadata")
            raise

        ctype = response.headers.get("Content-Type", "")
        if "application/json" not in ctype.lower():
            # Be conservative: require JSON content type
            raise ValueError("Expected application/json response")

        return response.json()

    def check_legacy_status(self, val: str) -> bool:
        return safe_strtobool(val)

    def parse_timestamp(self, ts_str: str):
        return dateutil.parser.parse(ts_str)

def main():
    manager = LocalDataManager()
    print("CLI Data Tool Started.")

if __name__ == "__main__":
    main()