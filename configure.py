"""
Eenmalige setup — haalt account ID en page ID automatisch op via je token,
en vraagt bedrijfsinfo op die wordt gebruikt in campagnes en lead forms.
Vereiste in .env: META_ADS_API=<jouw system user token>
"""
import os
import sys
import requests
from dotenv import load_dotenv

load_dotenv()

API_VERSION = "v21.0"
BASE_URL = f"https://graph.facebook.com/{API_VERSION}"
TOKEN = os.getenv("META_ADS_API")

if not TOKEN:
    print("FOUT: META_ADS_API ontbreekt in .env")
    print("Voeg toe: META_ADS_API=<jouw system user token>")
    sys.exit(1)


def api_get(endpoint: str, params: dict = None) -> dict:
    p = {"access_token": TOKEN}
    if params:
        p.update(params)
    r = requests.get(f"{BASE_URL}/{endpoint}", params=p)
    r.raise_for_status()
    return r.json()


def fetch_account_id() -> str:
    data = api_get("me/adaccounts", {"fields": "id,name,account_status"})
    accounts = data.get("data", [])
    if not accounts:
        print("FOUT: geen advertentieaccounts gevonden voor dit token.")
        print("Zorg dat je ad account is toegevoegd als asset aan de systeemgebruiker.")
        sys.exit(1)
    if len(accounts) == 1:
        return accounts[0]["id"]
    print("Meerdere advertentieaccounts gevonden:")
    for i, a in enumerate(accounts):
        print(f"  [{i}] {a['name']} ({a['id']})")
    choice = int(input("Welk account wil je gebruiken? [nummer]: "))
    return accounts[choice]["id"]


def fetch_page_id() -> str:
    data = api_get("me/accounts", {"fields": "id,name"})
    pages = data.get("data", [])
    if not pages:
        print("FOUT: geen Facebook-pagina's gevonden voor dit token.")
        print("Zorg dat je pagina is toegevoegd als asset aan de systeemgebruiker.")
        sys.exit(1)
    if len(pages) == 1:
        return pages[0]["id"]
    print("Meerdere pagina's gevonden:")
    for i, p in enumerate(pages):
        print(f"  [{i}] {p['name']} ({p['id']})")
    choice = int(input("Welke pagina wil je gebruiken? [nummer]: "))
    return pages[choice]["id"]


def write_to_env(key: str, value: str):
    env_path = ".env"
    lines = []
    found = False
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            lines = f.readlines()
        for i, line in enumerate(lines):
            if line.startswith(f"{key}="):
                lines[i] = f"{key}={value}\n"
                found = True
                break
    if not found:
        lines.append(f"{key}={value}\n")
    with open(env_path, "w") as f:
        f.writelines(lines)


def ask(prompt: str, optional: bool = False) -> str:
    suffix = " (optioneel, enter om over te slaan)" if optional else ""
    value = input(f"{prompt}{suffix}: ").strip()
    return value


if __name__ == "__main__":
    print("Meta Ads — eenmalige setup")
    print("-" * 40)

    # API-gegevens automatisch ophalen
    print("\n[1/2] Account ID ophalen via de API...")
    account_id = fetch_account_id()
    write_to_env("META_ADS_ACCOUNT_ID", account_id)
    print(f"      Opgeslagen: {account_id}")

    print("\n[2/2] Page ID ophalen via de API...")
    page_id = fetch_page_id()
    write_to_env("META_PAGE_ID", page_id)
    print(f"      Opgeslagen: {page_id}")

    # Bedrijfsinfo opvragen
    print("\n--- Bedrijfsinfo ---")
    print("Deze gegevens worden gebruikt in campagnenamen, creatives en lead forms.\n")

    company = ask("Bedrijfsnaam")
    if company:
        write_to_env("COMPANY_NAME", company)

    website = ask("Website URL (bijv. https://mijnbedrijf.nl)")
    if website:
        write_to_env("WEBSITE_URL", website)

    privacy = ask("Privacy policy URL (nodig voor lead forms)", optional=True)
    if privacy:
        write_to_env("PRIVACY_URL", privacy)

    followup = ask("Bedankpagina URL na formulierinvulling", optional=True)
    if followup:
        write_to_env("FOLLOWUP_URL", followup)

    print()
    print("Setup compleet. Je kunt nu Claude Code loslaten op je advertentieaccount.")
    print("Typ bijvoorbeeld: 'Maak een leadgen campagne aan met €10 dagbudget.'")

