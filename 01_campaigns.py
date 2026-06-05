"""
Campagnes — aanmaken, lezen, pauzeren, verwijderen.

Objectives:
  OUTCOME_LEADS       — leadgeneratie (meest gebruikt)
  OUTCOME_TRAFFIC     — websiteverkeer
  OUTCOME_ENGAGEMENT  — bereik en interactie
  OUTCOME_SALES       — conversies / verkoop
  OUTCOME_AWARENESS   — naamsbekendheid

Statussen: ACTIVE | PAUSED | DELETED | ARCHIVED
"""
from setup import get, post, delete, ACCOUNT_ID


# --- Aanmaken ---

def create_campaign(name: str, objective: str = "OUTCOME_LEADS") -> dict:
    return post(f"{ACCOUNT_ID}/campaigns", {
        "name": name,
        "objective": objective,
        "status": "PAUSED",
        "special_ad_categories": [],  # ["CREDIT", "EMPLOYMENT", "HOUSING"] indien van toepassing
    })


# --- Lezen ---

def list_campaigns(fields: str = "id,name,status,objective,daily_budget,lifetime_budget") -> dict:
    return get(f"{ACCOUNT_ID}/campaigns", {"fields": fields})


def get_campaign(campaign_id: str, fields: str = "id,name,status,objective") -> dict:
    return get(campaign_id, {"fields": fields})


# --- Updaten ---

def update_campaign_status(campaign_id: str, status: str) -> dict:
    # status: ACTIVE | PAUSED | DELETED | ARCHIVED
    return post(campaign_id, {"status": status})


def rename_campaign(campaign_id: str, new_name: str) -> dict:
    return post(campaign_id, {"name": new_name})


# --- Verwijderen ---

def delete_campaign(campaign_id: str) -> dict:
    return delete(campaign_id)


# --- Voorbeeld ---

if __name__ == "__main__":
    # Aanmaken
    result = create_campaign("Mijn Bedrijf — Leads NL — 2026", "OUTCOME_LEADS")
    print("Aangemaakt:", result)

    # Alle campagnes lezen
    campaigns = list_campaigns()
    for c in campaigns.get("data", []):
        print(c["id"], c["name"], c["status"])
