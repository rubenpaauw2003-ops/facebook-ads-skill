"""
Dynamic Creative — meerdere variaties automatisch testen.

Met asset_feed_spec kun je meerdere versies van tekst, afbeeldingen,
video's, headlines en CTAs opgeven. Meta test combinaties automatisch
en optimaliseert naar de beste performer.

Vereisten:
  - Campaign objective moet dynamic creative ondersteunen
  - Ad set: "dynamic_creative": True
  - Creative: asset_feed_spec in plaats van object_story_spec

Limieten per asset type:
  images/videos : max 10
  bodies (tekst): max 5
  titles        : max 5
  descriptions  : max 5
  cta types     : max 5
"""
import json
from setup import get, post, ACCOUNT_ID, PAGE_ID


def create_adset_dynamic(
    name: str,
    campaign_id: str,
    daily_budget_cents: int,
    optimization_goal: str,
    billing_event: str,
    targeting: dict,
    start_time: str,
) -> dict:
    data = {
        "name": name,
        "campaign_id": campaign_id,
        "daily_budget": daily_budget_cents,
        "optimization_goal": optimization_goal,
        "billing_event": billing_event,
        "targeting": json.dumps(targeting),
        "start_time": start_time,
        "status": "PAUSED",
        "dynamic_creative": "true",
    }
    return post(f"{ACCOUNT_ID}/adsets", data)


def create_dynamic_creative(
    name: str,
    page_id: str,
    link_url: str,
    bodies: list[str],           # tekstvariaties, max 5
    titles: list[str],           # headline variaties, max 5
    image_hashes: list[str] = None,
    video_ids: list[str] = None,
    cta_types: list[str] = None,
    descriptions: list[str] = None,
) -> dict:
    asset_feed = {
        "bodies": [{"text": b} for b in bodies],
        "titles": [{"text": t} for t in titles],
        "link_urls": [{"website_url": link_url}],
        "ad_formats": ["SINGLE_IMAGE"] if image_hashes else ["SINGLE_VIDEO"],
    }

    if image_hashes:
        asset_feed["images"] = [{"hash": h} for h in image_hashes]

    if video_ids:
        asset_feed["videos"] = [{"video_id": v} for v in video_ids]
        asset_feed["ad_formats"] = ["SINGLE_VIDEO"]

    if descriptions:
        asset_feed["descriptions"] = [{"text": d} for d in descriptions]

    if cta_types:
        asset_feed["call_to_action_types"] = cta_types

    return post(f"{ACCOUNT_ID}/adcreatives", {
        "name": name,
        "object_story_spec": json.dumps({"page_id": page_id, "link_data": {"link": link_url}}),
        "asset_feed_spec": json.dumps(asset_feed),
    })


# --- Voorbeeld: 3 tekstvariaties x 2 afbeeldingen = 6 combinaties ---

if __name__ == "__main__":
    from setup import ACCOUNT_ID

    targeting = {
        "geo_locations": {"countries": ["NL"]},
        "age_min": 30,
        "age_max": 60,
    }

    adset = create_adset_dynamic(
        name="Dynamic creative test — Juni 2026",
        campaign_id="CAMPAIGN_ID_HIER",
        daily_budget_cents=1500,
        optimization_goal="LEAD_GENERATION",
        billing_event="IMPRESSIONS",
        targeting=targeting,
        start_time="2026-06-10T08:00:00+0200",
    )
    print("Dynamic ad set:", adset)

    creative = create_dynamic_creative(
        name="Mijn Bedrijf — Dynamic — v1",
        page_id=PAGE_ID,
        link_url="https://jouwwebsite.nl",
        bodies=[
            "Bespaar 5 uur per week met AI-automatisering.",
            "Saaie taken automatiseren? Wij doen het voor je.",
            "AI die werkt terwijl jij slaapt.",
        ],
        titles=[
            "Gratis kennismaking — 30 minuten",
            "Ontdek wat AI voor jou kan doen",
        ],
        image_hashes=["HASH_1", "HASH_2"],
        cta_types=["GET_QUOTE", "LEARN_MORE"],
    )
    print("Dynamic creative:", creative)
