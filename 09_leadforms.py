"""
Lead Forms (Instant Forms) — aanmaken en beheren.

Vereisten:
  - Page token met pages_manage_ads permissie
  - Privacy policy URL (gebruik de Google Doc link)
  - follow_up_action_url = bedankpagina na invullen

Vraag types (ingebouwd):
  FULL_NAME | FIRST_NAME | LAST_NAME | EMAIL | PHONE |
  COMPANY_NAME | JOB_TITLE | WORK_EMAIL | WORK_PHONE |
  GENDER | MARITAL_STATUS | RELATIONSHIP_STATUS |
  DATE_OF_BIRTH | CITY | STATE | PROVINCE | COUNTRY | ZIP

Custom vragen:
  type: CUSTOM + label (vrije tekst, max 50 chars)

Form types:
  MORE_VOLUME  — minder stappen, meer leads (default)
  HIGHER_INTENT — extra bevestigingsstap, betere kwaliteit
"""
import json
import requests
from setup import get, post, TOKEN, PAGE_ID

PRIVACY_URL = "https://jouwwebsite.nl/privacy"  # vervang met jouw eigen privacy policy URL


def create_leadform(
    name: str,
    questions: list[dict],
    follow_up_url: str = "https://jouwwebsite.nl",
    form_type: str = "MORE_VOLUME",
    locale: str = "nl_NL",
    intro_headline: str = None,
    intro_description: str = None,
) -> dict:
    data = {
        "access_token": TOKEN,
        "name": name,
        "questions": json.dumps(questions),
        "privacy_policy": json.dumps({
            "url": PRIVACY_URL,
            "link_text": "Privacybeleid",
        }),
        "follow_up_action_url": follow_up_url,
        "locale": locale,
        "block_display_for_non_targeted_viewer": "false",
    }
    if form_type == "HIGHER_INTENT":
        data["is_optimized_for_quality"] = "true"
    if intro_headline:
        data["context_card"] = json.dumps({
            "title": intro_headline,
            "style": "LIST_STYLE",
            "content": [intro_description] if intro_description else [],
        })
    r = requests.post(
        f"https://graph.facebook.com/v21.0/{PAGE_ID}/leadgen_forms",
        data=data,
    )
    r.raise_for_status()
    return r.json()


def list_leadforms() -> dict:
    return get(f"{PAGE_ID}/leadgen_forms", {
        "fields": "id,name,status,created_time,leads_count",
    })


def get_leadform(form_id: str) -> dict:
    return get(form_id, {
        "fields": "id,name,status,questions,privacy_policy,follow_up_action_url,leads_count",
    })


def get_leads(form_id: str, fields: str = "id,created_time,field_data") -> dict:
    return get(f"{form_id}/leads", {"fields": fields})


def archive_leadform(form_id: str) -> dict:
    return post(form_id, {"status": "ARCHIVED"})


# --- Vragensets ---

def questions_kennismaking() -> list[dict]:
    return [
        {"type": "FULL_NAME"},
        {"type": "EMAIL"},
        {"type": "PHONE"},
        {"type": "COMPANY_NAME"},
        {"type": "CUSTOM", "label": "Wat doe je nu handmatig dat je wil automatiseren?"},
    ]


def questions_kort() -> list[dict]:
    return [
        {"type": "FULL_NAME"},
        {"type": "EMAIL"},
        {"type": "PHONE"},
    ]


# --- Voorbeeld ---

if __name__ == "__main__":
    # Aanmaken
    result = create_leadform(
        name="Paauw AI — Gratis kennismaking — v1",
        questions=questions_kennismaking(),
        follow_up_url="https://jouwwebsite.nl",
        intro_headline="Gratis AI-kennismaking",
        intro_description="Ontdek in 30 minuten waar jouw bedrijf tijd bespaart met automatisering.",
    )
    print("Leadform aangemaakt:", result)

    # Leads ophalen
    form_id = result["id"]
    leads = get_leads(form_id)
    for lead in leads.get("data", []):
        fields = {f["name"]: f["values"][0] for f in lead.get("field_data", [])}
        print(lead["created_time"], fields)
