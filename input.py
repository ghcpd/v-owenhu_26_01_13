"""Secure version of the original input.py with dependency-hardening and safe defaults.

Security hardening performed:
- Require JWT signature verification by default (no verify=False).
- Provide an explicit, opt-in unsafe decode path guarded by environment variable.
- Add URL validation, timeout, response-size limiting and private-IP (SSRF) protections for HTTP fetches.
- Replace deprecated `distutils.util.strtobool` with a small, well-tested parser.
- Add robust error handling and logging.

This module remains backwards-compatible (APIs preserved) but is secure by default.
"""
from __future__ import annotations

import ipaddress
import json
import logging
import os
import socket
import time
from typing import Any, Dict, Iterable, Optional
from urllib.parse import urlparse

import dateutil.parser
import jwt as pyjwt
import requests

logger = logging.getLogger(__name__)
logger.addHandler(logging.StreamHandler())
logger.setLevel(logging.INFO)

# Constants
_DEFAULT_REQUEST_TIMEOUT = 5  # seconds
_MAX_RESPONSE_BYTES = 1_048_576  # 1 MB
_ALLOW_UNSAFE_DECODE_ENV = "ALLOW_UNSAFE_JWT_DECODE"  # must be explicitly set to "1" to allow


class UnsafeOperationError(RuntimeError):
    pass


def _is_private_address(hostname: str) -> bool:
    """Resolve hostname and determine if it maps to a private/IP-local address.

    Returns True for RFC1918, loopback, link-local, multicast addresses.
    On DNS resolution failure, conservatively returns True (deny-by-default).
    """
    try:
        for res in socket.getaddrinfo(hostname, None):
            addr = res[4][0]
            ip = ipaddress.ip_address(addr)
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast:
                return True
        return False
    except Exception:
        # Fail-closed: if we cannot resolve, treat as private to avoid SSRF
        return True


def _safe_strtobool(val: str) -> bool:
    """Safe replacement for distutils.util.strtobool.

    Accepts: 'y', 'yes', 't', 'true', 'on', '1'  => True
             'n', 'no', 'f', 'false', 'off', '0' => False
    Raises ValueError for unknown values.
    """
    if not isinstance(val, str):
        raise ValueError("boolean value expected")
    v = val.strip().lower()
    if v in {"y", "yes", "t", "true", "on", "1"}:
        return True
    if v in {"n", "no", "f", "false", "off", "0"}:
        return False
    raise ValueError(f"invalid truth value: {val!r}")


class LocalDataManager:
    """Manage local data operations with secure defaults.

    By default JWT processing requires a verification key (symmetric secret or
    public key) and explicit algorithms. Unsafe decoding (no signature
    verification) is only available when the environment variable
    ALLOW_UNSAFE_JWT_DECODE=1 is set and the caller uses `unsafe_decode`.
    """

    def __init__(
        self,
        jwt_verification_key: Optional[str] = None,
        jwt_algorithms: Optional[Iterable[str]] = ("HS256",),
        allow_local_requests: bool = False,
        requests_timeout: float = _DEFAULT_REQUEST_TIMEOUT,
    ) -> None:
        self._jwt_key = jwt_verification_key
        self._jwt_algorithms = tuple(jwt_algorithms) if jwt_algorithms else ()
        self._allow_local_requests = bool(allow_local_requests)
        self._requests_timeout = float(requests_timeout)

    # JWT handling ---------------------------------------------------------
    def process_token(self, token: str, *, key: Optional[str] = None, algorithms: Optional[Iterable[str]] = None) -> Dict[str, Any]:
        """Verify and decode a JWT.

        - By default requires a verification key (constructor or key param).
        - Caller may pass `algorithms` to restrict acceptable signing algorithms.
        - Raises ValueError / jwt exceptions on malformed/invalid tokens.
        """
        use_key = key or self._jwt_key
        algs = tuple(algorithms) if algorithms is not None else self._jwt_algorithms

        logger.debug("Processing JWT (verification enforced) | algs=%s", algs)
        if not use_key:
            raise ValueError("No JWT verification key provided; refusing to decode token without verification")

        # PyJWT >=2.x API
        try:
            payload = pyjwt.decode(token, use_key, algorithms=list(algs) if algs else None)
            return payload
        except Exception:
            logger.exception("JWT verification failed")
            raise

    def unsafe_decode(self, token: str) -> Dict[str, Any]:
        """Decode without verifying signature. THIS IS DANGEROUS.

        This method is intentionally hard to call: it requires an explicit
        environment variable to be set. It exists only for migration/debug.
        """
        if os.environ.get(_ALLOW_UNSAFE_DECODE_ENV) != "1":
            raise UnsafeOperationError(
                "unsafe JWT decode is disabled by default. Set ALLOW_UNSAFE_JWT_DECODE=1 to enable for debugging only"
            )

        logger.warning("Performing UNSAFE JWT decode (signature NOT verified)")
        # The `options` parameter allows explicit control over verification
        return pyjwt.decode(token, options={"verify_signature": False})

    # HTTP fetch with SSRF protections ------------------------------------
    def fetch_metadata(self, url: str, *, allow_localhost: Optional[bool] = None, timeout: Optional[float] = None) -> Dict[str, Any]:
        """Fetch JSON metadata from a URL with safe defaults.

        - Blocks non-http(s) schemes.
        - By default blocks private/loopback addresses (SSRF protection).
        - Caller can explicitly allow localhost-only via allow_localhost=True.
        - Uses a reasonable request timeout and response-size limit.
        """
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"}:
            raise ValueError("only http(s) URLs are allowed")

        allow_local = self._allow_local_requests if allow_localhost is None else bool(allow_localhost)

        hostname = parsed.hostname or ""
        if _is_private_address(hostname) and not allow_local:
            raise ValueError("refusing to fetch from private or loopback address")

        t = timeout or self._requests_timeout
        logger.debug("Fetching metadata %s (timeout=%s)", url, t)

        with requests.get(url, timeout=t, stream=True) as resp:
            resp.raise_for_status()
            # Defensive: limit total bytes read
            data = b""
            for chunk in resp.iter_content(8192):
                if not chunk:
                    break
                data += chunk
                if len(data) > _MAX_RESPONSE_BYTES:
                    raise ValueError("response too large")
            try:
                return json.loads(data.decode(resp.encoding or "utf-8"))
            except Exception:
                logger.exception("failed to parse metadata as JSON")
                raise

    # Small utility re-implementations -----------------------------------
    def check_legacy_status(self, val: str) -> bool:
        return _safe_strtobool(val)

    def parse_timestamp(self, ts_str: str):
        return dateutil.parser.parse(ts_str)


# Command-line helper for quick/manual validation (keeps original main behavior)
def _sample_run() -> int:
    """Run a minimal smoke sequence used by the automated tests.

    - Demonstrates safe JWT verification (requires env var/sample key)
    - Demonstrates fetch_metadata with explicit allow_localhost for testing
    """
    from argparse import ArgumentParser

    p = ArgumentParser(prog="input.py")
    p.add_argument("--run-samples", action="store_true", help="run built-in safety samples")
    args = p.parse_args()
    if not args.run_samples:
        print("CLI Data Tool Started.")
        return 0

    # Sample secret + tokens for local verification demo
    secret = os.environ.get("SAMPLE_JWT_SECRET", "s3cr3t-for-tests")
    manager = LocalDataManager(jwt_verification_key=secret, jwt_algorithms=("HS256",), allow_local_requests=False)

    # Create a valid token and a tampered token
    valid = pyjwt.encode({"sub": "tester", "iat": int(time.time())}, secret, algorithm="HS256")
    tampered = valid.rsplit(".", 1)[0] + ".bad-signature"

    print("VALID_DECODE_OK=", bool(manager.process_token(valid)))

    try:
        manager.process_token(tampered)
        print("TAMPERED_DECODE_OK=TRUE (unexpected)")
        return 2
    except Exception:
        print("TAMPERED_DECODE_OK=FALSE (expected)")

    # Fetch metadata from a localhost test (caller must explicitly allow localhost)
    print("FETCH_LOCAL_ALLOWED=", bool(manager.fetch_metadata(f"http://127.0.0.1:8000/", allow_localhost=True)))
    return 0


def main() -> int:
    try:
        return _sample_run()
    except Exception as exc:
        logger.exception("fatal error in main: %s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())