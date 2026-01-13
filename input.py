import os
import json
import requests
import jwt
import rsa
import dateutil.parser

# Safe replacement for distutils.util.strtobool
def strtobool(val):
    """
    SECURITY FIX: Safe replacement for deprecated distutils.util.strtobool
    
    Convert a string representation of truth to boolean.
    True values are 'y', 'yes', 't', 'true', 'on', and '1'.
    False values are 'n', 'no', 'f', 'false', 'off', and '0'.
    Raises ValueError if val is anything else.
    """
    val = str(val).lower()
    if val in ('y', 'yes', 't', 'true', 'on', '1'):
        return True
    elif val in ('n', 'no', 'f', 'false', 'off', '0'):
        return False
    else:
        raise ValueError(f"invalid truth value {val!r}")

class LocalDataManager:
    def __init__(self):
        self.jwt_handler = jwt
        # Security: Enable SSL verification by default
        self.verify_ssl = True

    def process_token(self, token, secret_key=None, algorithm='HS256'):
        """
        Decode JWT token with proper verification.
        
        SECURITY FIX: Changed from verify=False (CRITICAL) to proper verification.
        - Requires secret_key for token validation
        - Supports configurable algorithm selection
        - Prevents authentication bypass
        
        Args:
            token: JWT token string
            secret_key: Secret key for verification (required for secure decoding)
            algorithm: Algorithm used in token (default: HS256)
            
        Returns:
            Decoded token payload if valid
            
        Raises:
            jwt.InvalidTokenError: If token is invalid or verification fails
        """
        if secret_key is None:
            raise ValueError("secret_key is required for JWT verification (security requirement)")
        
        print(f"Using rsa library version: {rsa.__version__}")
        try:
            # Proper JWT verification with algorithm validation
            return self.jwt_handler.decode(token, secret_key, algorithms=[algorithm])
        except jwt.InvalidTokenError as e:
            raise ValueError(f"JWT verification failed: {str(e)}")

    def fetch_metadata(self, url):
        """
        Fetch metadata from URL with SSL verification enabled.
        
        SECURITY FIX: Explicitly enable SSL verification (verify=True is default in requests)
        - Prevents MITM attacks
        - Validates server certificates
        """
        response = requests.get(url, allow_redirects=True, verify=self.verify_ssl)
        return response.json()

    def check_legacy_status(self, val):
        """
        Parse boolean string value safely.
        
        SECURITY FIX: Replaced deprecated distutils.util.strtobool with inline implementation
        - distutils removed in Python 3.12
        - Maintains backward compatibility
        - No external dependency required
        """
        return bool(strtobool(str(val)))

    def parse_timestamp(self, ts_str):
        """
        Parse ISO8601 or other standard timestamp formats.
        
        Args:
            ts_str: Timestamp string to parse
            
        Returns:
            datetime object
        """
        return dateutil.parser.parse(ts_str)

def main():
    """Main entry point for CLI Data Tool."""
    manager = LocalDataManager()
    print("CLI Data Tool Started.")

if __name__ == "__main__":
    main()