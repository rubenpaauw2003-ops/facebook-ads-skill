"""
Ads — koppel een creative aan een ad set.

Een Ad is de combinatie van:
  - Ad Set  (targeting + budget)
  - Creative (afbeelding/video + tekst)

Preview formaten:
  DESKTOP_FEED_STANDARD | MOBILE_FEED_STANDARD |
  INSTAGRAM_STANDARD    | INSTAGRAM_STORY      |
  RIGHT_COLUMN_STANDARD
"""
from setup import get, post, delete, ACCOUNT_ID


def create_ad(
    name: str,
    adset_id: str,
    creative_id: str,
) -> dict:
    return post(f"{ACCOUNT_ID}/ads", {
        "name": name,
        "adset_id": adset_id,
        "creative": f'{{"creative_id": "{creative_id}"}}',
        "status": "PAUSED",
    })


def list_ads(adset_id: str = None) -> dict:
    fields = "id,name,status,adset_id,creative"
    if adset_id:
        return get(f"{adset_id}/ads", {"fields": fields})
    return get(f"{ACCOUNT_ID}/ads", {"fields": fields})


def get_ad(ad_id: str) -> dict:
    return get(ad_id, {"fields": "id,name,status,adset_id,creative,effective_status"})


def update_ad_status(ad_id: str, status: str) -> dict:
    # status: ACTIVE | PAUSED | DELETED | ARCHIVED
    return post(ad_id, {"status": status})


def delete_ad(ad_id: str) -> dict:
    return delete(ad_id)


def get_ad_preview(ad_id: str, ad_format: str = "MOBILE_FEED_STANDARD") -> dict:
    return get(f"{ad_id}/previews", {"ad_format": ad_format})


def get_creative_preview(creative_id: str, ad_format: str = "MOBILE_FEED_STANDARD") -> dict:
    return get(f"{creative_id}/previews", {"ad_format": ad_format})


# --- Voorbeeld ---

if __name__ == "__main__":
    ADSET_ID = "ADSET_ID_HIER"
    CREATIVE_ID = "CREATIVE_ID_HIER"

    result = create_ad(
        name="Paauw AI — Lead ad — v1",
        adset_id=ADSET_ID,
        creative_id=CREATIVE_ID,
    )
    print("Ad aangemaakt:", result)

    ad_id = result["id"]
    preview = get_ad_preview(ad_id, "INSTAGRAM_STANDARD")
    # preview bevat iframe HTML — open in browser om te bekijken
    print(preview)
