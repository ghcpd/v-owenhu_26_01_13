import os
import json
import requests
import jwt
import dateutil.parser
from typing import Any, Dict
from datetime import datetime


def _parse_bool(value: str) -> bool:
    """Safely parse common boolean string values.

    This replaces use of distutils.util.strtobool which is deprecated and
    may be removed from future Python versions.
    """
    if not isinstance(value, str):
        raise ValueError("boolean value must be a string")

    v = value.strip().lower()
    truthy = {"y", "yes", "true", "t", "1"}
    falsy = {"n", "no", "false", "f", "0"}

    if v in truthy:
        return True
    if v in falsy:
        return False
    raise ValueError(f"unrecognized boolean value: {value!r}")


class LocalDataManager:
    """Small utility class for token handling and metadata fetching.

    Security-focused changes:
    - Removed unused and potentially risky `rsa` dependency.
    - Require explicit JWT verification using a provided public key.
    - Harden requests usage (timeouts and status checks).
    - Replace deprecated `distutils.util.strtobool` with a safe parser.
    """

    def __init__(self, jwt_module: Any = jwt):
        self.jwt_handler = jwt_module

    def process_token(self, token: str, public_key: str | None = None, *,
                      algorithms: list[str] | None = None) -> Dict[str, Any]:
        """Decode and verify a JWT.

        - Signature verification is mandatory. If no public_key is provided the
          method will look for the `JWT_PUBLIC_KEY` environment variable and
          refuse to decode without a key.
        - The allowed algorithms list must be explicit to avoid algorithm
          substitution attacks.
        """
        if public_key is None:
            public_key = os.environ.get("JWT_PUBLIC_KEY")

        if not public_key:
            raise RuntimeError("JWT public key is required for token verification")

        if algorithms is None:
            # Restrict algorithms to a safe default (RSA family). Do not allow
            # the none algorithm or automatic algorithm selection.
            algorithms = ["RS256"]

        try:
            # PyJWT >=2.x: supply the key and explicit algorithms.
            payload = self.jwt_handler.decode(
                token,
                key=public_key,
                algorithms=algorithms,
                options={"verify_signature": True},
            )
            return payload
        except Exception as exc:
            # Surface clear errors to callers; do not silently ignore verification
            # failures (which would be insecure).
            raise RuntimeError("failed to verify JWT") from exc

    def fetch_metadata(self, url: str, timeout: int = 5) -> Dict[str, Any]:
        """Fetch JSON metadata with a conservative timeout and status check.

        A short timeout reduces the risk of resource exhaustion and prevents
        hanging requests during automated checks.
        """
        response = requests.get(url, allow_redirects=True, timeout=timeout)
        response.raise_for_status()
        try:
            return response.json()
        except ValueError as exc:
            raise RuntimeError("invalid JSON in metadata response") from exc

    def check_legacy_status(self, val: str) -> bool:
        return _parse_bool(val)

    def parse_timestamp(self, ts_str: str) -> datetime:
        return dateutil.parser.parse(ts_str)


def main() -> None:
    manager = LocalDataManager()
    print("CLI Data Tool Started.")


if __name__ == "__main__":
    main()