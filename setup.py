import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_VERSION = "v21.0"
BASE_URL = f"https://graph.facebook.com/{API_VERSION}"

TOKEN = os.getenv("META_ADS_API")
ACCOUNT_ID = os.getenv("META_ADS_ACCOUNT_ID")  # bijv. act_1234567890
PAGE_ID = os.getenv("META_PAGE_ID")
COMPANY_NAME = os.getenv("COMPANY_NAME", "Mijn Bedrijf")
WEBSITE_URL = os.getenv("WEBSITE_URL", "https://mijnwebsite.nl")
PRIVACY_URL = os.getenv("PRIVACY_URL", "")
FOLLOWUP_URL = os.getenv("FOLLOWUP_URL", WEBSITE_URL)


def get(endpoint: str, params: dict = None) -> dict:
    url = f"{BASE_URL}/{endpoint}"
    p = {"access_token": TOKEN}
    if params:
        p.update(params)
    r = requests.get(url, params=p)
    r.raise_for_status()
    return r.json()


def post(endpoint: str, data: dict = None, files: dict = None) -> dict:
    url = f"{BASE_URL}/{endpoint}"
    d = {"access_token": TOKEN}
    if data:
        d.update(data)
    r = requests.post(url, data=d, files=files)
    r.raise_for_status()
    return r.json()


def delete(endpoint: str) -> dict:
    url = f"{BASE_URL}/{endpoint}"
    r = requests.delete(url, params={"access_token": TOKEN})
    r.raise_for_status()
    return r.json()


if __name__ == "__main__":
    # Verificeer dat token en account werken
    result = get(f"{ACCOUNT_ID}", {"fields": "name,account_status,currency"})
    print(result)
