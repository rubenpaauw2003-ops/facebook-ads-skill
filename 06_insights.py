"""
Insights — prestaties ophalen.

date_preset opties:
  today | yesterday | last_7d | last_14d | last_28d | last_30d |
  last_90d | this_month | last_month | this_quarter | last_year

level opties:
  account | campaign | adset | ad

breakdowns:
  age | gender | device_platform | publisher_platform |
  platform_position | region | country | dma

Veelgebruikte metrics:
  impressions, reach, frequency, clicks, unique_clicks, ctr,
  spend, cpm, cpc, cpp, actions, action_values,
  cost_per_action_type, cost_per_unique_click,
  video_play_actions, video_p25_watched_actions,
  video_p50_watched_actions, video_p75_watched_actions,
  video_p100_watched_actions

Note: 'reach' werkt niet in combinatie met breakdowns + start_time (Meta beleid per juni 2025).
"""
from setup import get, ACCOUNT_ID


def get_account_insights(
    fields: str = "impressions,reach,clicks,spend,cpm,cpc,ctr,actions",
    date_preset: str = "last_7d",
    level: str = "account",
) -> dict:
    return get(f"{ACCOUNT_ID}/insights", {
        "fields": fields,
        "date_preset": date_preset,
        "level": level,
    })


def get_campaign_insights(
    campaign_id: str,
    fields: str = "campaign_name,impressions,clicks,spend,cpm,cpc,ctr,actions,cost_per_action_type",
    date_preset: str = "last_7d",
) -> dict:
    return get(f"{campaign_id}/insights", {
        "fields": fields,
        "date_preset": date_preset,
    })


def get_adset_insights(
    adset_id: str,
    fields: str = "adset_name,impressions,clicks,spend,cpm,cpc,ctr,actions",
    date_preset: str = "last_7d",
) -> dict:
    return get(f"{adset_id}/insights", {
        "fields": fields,
        "date_preset": date_preset,
    })


def get_ad_insights(
    ad_id: str,
    fields: str = "ad_name,impressions,clicks,spend,cpm,cpc,ctr,actions",
    date_preset: str = "last_7d",
) -> dict:
    return get(f"{ad_id}/insights", {
        "fields": fields,
        "date_preset": date_preset,
    })


def get_insights_by_date_range(
    object_id: str,
    since: str,  # "2026-06-01"
    until: str,  # "2026-06-07"
    fields: str = "campaign_name,adset_name,ad_name,impressions,clicks,spend,actions",
    level: str = "ad",
    daily: bool = False,
) -> dict:
    params = {
        "fields": fields,
        "time_range": f'{{"since":"{since}","until":"{until}"}}',
        "level": level,
    }
    if daily:
        params["time_increment"] = "1"
    return get(f"{object_id}/insights", params)


def get_insights_by_breakdown(
    object_id: str,
    breakdown: str,  # "age" | "gender" | "device_platform" | "publisher_platform"
    fields: str = "impressions,clicks,spend,cpm,cpc",
    date_preset: str = "last_7d",
) -> dict:
    return get(f"{object_id}/insights", {
        "fields": fields,
        "date_preset": date_preset,
        "breakdowns": breakdown,
    })


def get_video_insights(
    ad_id: str,
    date_preset: str = "last_7d",
) -> dict:
    fields = (
        "ad_name,impressions,reach,spend,"
        "video_play_actions,video_p25_watched_actions,"
        "video_p50_watched_actions,video_p75_watched_actions,"
        "video_p100_watched_actions,video_avg_time_watched_actions"
    )
    return get(f"{ad_id}/insights", {
        "fields": fields,
        "date_preset": date_preset,
    })


def get_lead_insights(
    campaign_id: str,
    date_preset: str = "last_7d",
) -> dict:
    fields = "campaign_name,impressions,clicks,spend,actions,cost_per_action_type"
    result = get(f"{campaign_id}/insights", {
        "fields": fields,
        "date_preset": date_preset,
        "level": "campaign",
    })
    # filter leads uit actions
    for row in result.get("data", []):
        actions = row.get("actions", [])
        leads = [a for a in actions if a["action_type"] == "lead"]
        row["leads"] = leads[0]["value"] if leads else 0
    return result


# --- Voorbeeld ---

if __name__ == "__main__":
    # Account-niveau overzicht
    overview = get_account_insights(date_preset="last_30d")
    print("Account:", overview)

    # Uitsplitsing per dag voor een campagne
    CAMPAIGN_ID = "CAMPAIGN_ID_HIER"
    daily = get_insights_by_date_range(
        CAMPAIGN_ID,
        since="2026-06-01",
        until="2026-06-07",
        level="campaign",
        daily=True,
    )
    for row in daily.get("data", []):
        print(row.get("date_start"), row.get("impressions"), row.get("spend"))
