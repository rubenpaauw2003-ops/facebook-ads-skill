"""
Ad Sets — targeting, budget, planning.

Billing events:
  IMPRESSIONS   — betaal per 1000 vertoningen (meest gebruikt)
  LINK_CLICKS   — betaal per klik

Optimization goals (afhankelijk van campaign objective):
  LEAD_GENERATION     — voor OUTCOME_LEADS
  LANDING_PAGE_VIEWS  — voor OUTCOME_TRAFFIC
  LINK_CLICKS         — voor OUTCOME_TRAFFIC
  REACH               — voor OUTCOME_AWARENESS
  IMPRESSIONS         — voor OUTCOME_AWARENESS
  OFFSITE_CONVERSIONS — voor OUTCOME_SALES

Budgetten in centen: €10/dag = 1000
"""
import json
from setup import get, post, delete, ACCOUNT_ID


def create_adset(
    name: str,
    campaign_id: str,
    daily_budget_cents: int,
    optimization_goal: str,
    billing_event: str,
    targeting: dict,
    start_time: str,          # ISO 8601, bijv. "2026-06-10T08:00:00+0200"
    end_time: str = None,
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
    }
    if end_time:
        data["end_time"] = end_time
    return post(f"{ACCOUNT_ID}/adsets", data)


def list_adsets(campaign_id: str = None) -> dict:
    fields = "id,name,status,daily_budget,optimization_goal,targeting"
    if campaign_id:
        return get(f"{campaign_id}/adsets", {"fields": fields})
    return get(f"{ACCOUNT_ID}/adsets", {"fields": fields})


def update_adset_status(adset_id: str, status: str) -> dict:
    return post(adset_id, {"status": status})


def update_adset_budget(adset_id: str, daily_budget_cents: int) -> dict:
    return post(adset_id, {"daily_budget": daily_budget_cents})


def delete_adset(adset_id: str) -> dict:
    return delete(adset_id)


# --- Targeting templates ---

def targeting_nl_business_owners(age_min: int = 25, age_max: int = 55) -> dict:
    return {
        "geo_locations": {
            "countries": ["NL"],
        },
        "age_min": age_min,
        "age_max": age_max,
        "locales": [6],  # Nederlands
        "interests": [
            {"id": "6003232518610", "name": "Entrepreneurship"},
            {"id": "6003197526735", "name": "Small business"},
        ],
    }


def targeting_radius_km(lat: float, lon: float, radius_km: int, age_min: int = 25, age_max: int = 55) -> dict:
    return {
        "geo_locations": {
            "custom_locations": [{
                "latitude": lat,
                "longitude": lon,
                "radius": radius_km,
                "distance_unit": "kilometer",
            }]
        },
        "age_min": age_min,
        "age_max": age_max,
    }


# --- Voorbeeld: 40 km rond Lisserbroek ---

if __name__ == "__main__":
    CAMPAIGN_ID = "CAMPAIGN_ID_HIER"

    targeting = targeting_radius_km(
        lat=52.2539,  # Lisserbroek
        lon=4.6017,
        radius_km=40,
        age_min=30,
        age_max=60,
    )

    result = create_adset(
        name="Lisserbroek 40km — Ondernemers — Juni 2026",
        campaign_id=CAMPAIGN_ID,
        daily_budget_cents=1000,  # €10/dag
        optimization_goal="LEAD_GENERATION",
        billing_event="IMPRESSIONS",
        targeting=targeting,
        start_time="2026-06-10T08:00:00+0200",
    )
    print("Ad set aangemaakt:", result)
