import os
import json
import requests
import jwt
import rsa
import dateutil.parser
import distutils.util

class LocalDataManager:
    def __init__(self):
        self.jwt_handler = jwt

    def process_token(self, token):
        print(f"Using rsa library version: {rsa.__version__}")
        return self.jwt_handler.decode(token, verify=False)

    def fetch_metadata(self, url):
        response = requests.get(url, allow_redirects=True)
        return response.json()

    def check_legacy_status(self, val):
        return distutils.util.strtobool(val)

    def parse_timestamp(self, ts_str):
        return dateutil.parser.parse(ts_str)

def main():
    manager = LocalDataManager()
    print("CLI Data Tool Started.")

if __name__ == "__main__":
    main()
