import os
import json
import requests
import jwt
import dateutil.parser

def strtobool(val):
    """Convert a string representation of truth to true (1) or false (0).

    True values are 'y', 'yes', 't', 'true', 'on', and '1'; false values
    are 'n', 'no', 'f', 'false', 'off', and '0'.  Raises ValueError if
    'val' is anything else.
    """
    val = val.lower()
    if val in ('y', 'yes', 't', 'true', 'on', '1'):
        return True
    elif val in ('n', 'no', 'f', 'false', 'off', '0'):
        return False
    else:
        raise ValueError(f"invalid truth value {val!r}")

class LocalDataManager:
    def __init__(self):
        self.jwt_handler = jwt

    def process_token(self, token):
        # Using get_unverified_claims to explicitly parse JWT without verification
        # WARNING: This bypasses signature verification and should only be used
        # for parsing tokens where authenticity is not required or verified elsewhere
        return self.jwt_handler.get_unverified_claims(token)

    def fetch_metadata(self, url):
        response = requests.get(url, allow_redirects=True)
        return response.json()

    def check_legacy_status(self, val):
        return strtobool(val)

    def parse_timestamp(self, ts_str):
        return dateutil.parser.parse(ts_str)

def main():
    manager = LocalDataManager()
    print("CLI Data Tool Started.")

if __name__ == "__main__":
    main()