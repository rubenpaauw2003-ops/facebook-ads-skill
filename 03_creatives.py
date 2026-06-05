"""
Ad Creatives — de inhoud van een advertentie.

Types:
  - Afbeelding + link         (meest eenvoudig)
  - Video + link
  - Carousel (meerdere kaarten)
  - Collection (voor producten)

CTA opties:
  LEARN_MORE | SIGN_UP | CONTACT_US | GET_QUOTE |
  BOOK_NOW | DOWNLOAD | WATCH_MORE | APPLY_NOW

image_hash: upload eerst via 05_media.py, gebruik de hash die je terugkrijgt.
video_id:   upload eerst via 05_media.py, gebruik het ID dat je terugkrijgt.
"""
import json
from setup import get, post, delete, ACCOUNT_ID, PAGE_ID


def create_image_creative(
    name: str,
    page_id: str,
    image_hash: str,
    message: str,
    link_url: str,
    headline: str,
    description: str,
    cta: str = "LEARN_MORE",
) -> dict:
    story_spec = {
        "page_id": page_id,
        "link_data": {
            "image_hash": image_hash,
            "link": link_url,
            "message": message,
            "name": headline,
            "description": description,
            "call_to_action": {
                "type": cta,
                "value": {"link": link_url},
            },
        },
    }
    return post(f"{ACCOUNT_ID}/adcreatives", {
        "name": name,
        "object_story_spec": json.dumps(story_spec),
    })


def create_video_creative(
    name: str,
    page_id: str,
    video_id: str,
    thumbnail_url: str,
    message: str,
    headline: str,
    link_url: str,
    cta: str = "LEARN_MORE",
) -> dict:
    story_spec = {
        "page_id": page_id,
        "video_data": {
            "video_id": video_id,
            "image_url": thumbnail_url,
            "message": message,
            "title": headline,
            "call_to_action": {
                "type": cta,
                "value": {"link": link_url},
            },
        },
    }
    return post(f"{ACCOUNT_ID}/adcreatives", {
        "name": name,
        "object_story_spec": json.dumps(story_spec),
    })


def create_carousel_creative(
    name: str,
    page_id: str,
    message: str,
    link_url: str,
    cards: list[dict],  # [{"image_hash": ..., "name": ..., "description": ..., "link": ...}]
    cta: str = "LEARN_MORE",
) -> dict:
    child_attachments = []
    for card in cards:
        attachment = {
            "link": card.get("link", link_url),
            "name": card["name"],
            "description": card.get("description", ""),
            "call_to_action": {"type": cta},
        }
        if "image_hash" in card:
            attachment["image_hash"] = card["image_hash"]
        if "video_id" in card:
            attachment["video_id"] = card["video_id"]
        child_attachments.append(attachment)

    story_spec = {
        "page_id": page_id,
        "link_data": {
            "link": link_url,
            "message": message,
            "child_attachments": child_attachments,
            "multi_share_end_card": False,
        },
    }
    return post(f"{ACCOUNT_ID}/adcreatives", {
        "name": name,
        "object_story_spec": json.dumps(story_spec),
    })


def get_creative(creative_id: str) -> dict:
    return get(creative_id, {"fields": "id,name,status,object_story_spec"})


def delete_creative(creative_id: str) -> dict:
    return delete(creative_id)


# --- Voorbeeld ---

if __name__ == "__main__":
    IMAGE_HASH = "HASH_UIT_05_MEDIA"

    result = create_image_creative(
        name="Paauw AI — Afbeelding creative — v1",
        page_id=PAGE_ID,
        image_hash=IMAGE_HASH,
        message="Bespaar 5 uur per week met AI-automatisering. Gratis kennismaking.",
        link_url="https://jouwwebsite.nl",
        headline="AI-automatisering voor jouw bedrijf",
        description="Ontdek wat er mogelijk is in 30 minuten.",
        cta="GET_QUOTE",
    )
    print("Creative aangemaakt:", result)
