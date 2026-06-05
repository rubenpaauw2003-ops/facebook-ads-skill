"""
Captions — ondertitels voor video-advertenties.

Twee methodes:
  1. Auto-generated: Meta genereert automatisch ondertitels
  2. SRT upload: je levert een .srt bestand aan

SRT formaat:
  1
  00:00:00,000 --> 00:00:03,500
  Dit is de eerste ondertitel.

  2
  00:00:03,500 --> 00:00:07,000
  En dit de tweede.

Taal codes (ISO 639-1): nl | en | de | fr | es

Voor captions werkt je altijd met de video_id (na upload via 05_media.py).
De caption wordt gekoppeld aan het creatief via object_story_spec video_data.
"""
import json
import requests
from setup import get, post, ACCOUNT_ID, PAGE_ID, TOKEN, BASE_URL


def enable_auto_captions(creative_id: str) -> dict:
    """
    Schakel automatische ondertitels in op een bestaand creatief.
    Werkt alleen als het creatief een video bevat.
    """
    return post(creative_id, {
        "object_story_spec": json.dumps({
            "video_data": {
                "auto_gen_subvideo_tags": ["sub_video_auto_gen_caption"],
            }
        })
    })


def upload_caption_srt(video_id: str, srt_file_path: str, locale: str = "nl_NL") -> dict:
    url = f"{BASE_URL}/{video_id}/captions"
    with open(srt_file_path, "rb") as f:
        r = requests.post(url, data={
            "access_token": TOKEN,
            "captions_file": f.read().decode("utf-8"),
            "default_locale": locale,
        })
    r.raise_for_status()
    return r.json()


def get_video_captions(video_id: str) -> dict:
    return get(f"{video_id}/captions")


def delete_video_captions(video_id: str, locale: str) -> dict:
    url = f"{BASE_URL}/{video_id}/captions"
    r = requests.delete(url, params={
        "access_token": TOKEN,
        "locale": locale,
    })
    r.raise_for_status()
    return r.json()


def create_video_creative_with_captions(
    name: str,
    page_id: str,
    video_id: str,
    thumbnail_url: str,
    message: str,
    headline: str,
    link_url: str,
    cta: str = "LEARN_MORE",
    auto_captions: bool = True,
) -> dict:
    video_data = {
        "video_id": video_id,
        "image_url": thumbnail_url,
        "message": message,
        "title": headline,
        "call_to_action": {
            "type": cta,
            "value": {"link": link_url},
        },
    }
    if auto_captions:
        video_data["auto_gen_subvideo_tags"] = ["sub_video_auto_gen_caption"]

    story_spec = {
        "page_id": page_id,
        "video_data": video_data,
    }
    return post(f"{ACCOUNT_ID}/adcreatives", {
        "name": name,
        "object_story_spec": json.dumps(story_spec),
    })


def generate_srt_from_transcript(transcript: list[dict]) -> str:
    """
    Hulpfunctie: zet een transcript om naar SRT-formaat.
    transcript = [{"start": 0.0, "end": 3.5, "text": "Dit is ondertitel 1."}, ...]
    """
    def format_time(seconds: float) -> str:
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds % 1) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    lines = []
    for i, item in enumerate(transcript, 1):
        lines.append(str(i))
        lines.append(f"{format_time(item['start'])} --> {format_time(item['end'])}")
        lines.append(item["text"])
        lines.append("")
    return "\n".join(lines)


# --- Voorbeeld ---

if __name__ == "__main__":
    VIDEO_ID = "VIDEO_ID_HIER"
    THUMBNAIL = "https://voorbeeld.nl/thumbnail.jpg"

    # Optie 1: creative met automatische captions
    result = create_video_creative_with_captions(
        name="Paauw AI — Video met captions — v1",
        page_id=PAGE_ID,
        video_id=VIDEO_ID,
        thumbnail_url=THUMBNAIL,
        message="AI-automatisering voor ondernemers. Gratis kennismaking.",
        headline="Bespaar 5 uur per week",
        link_url="https://jouwwebsite.nl",
        cta="GET_QUOTE",
        auto_captions=True,
    )
    print("Creative met captions:", result)

    # Optie 2: SRT bestand uploaden
    srt = generate_srt_from_transcript([
        {"start": 0.0, "end": 3.0, "text": "Hoeveel uur ben jij kwijt aan herhalende taken?"},
        {"start": 3.0, "end": 6.5, "text": "Met AI-automatisering doe je dat in seconden."},
        {"start": 6.5, "end": 10.0, "text": "Plan een gratis kennismaking via jouwwebsite.nl"},
    ])

    with open("captions.srt", "w", encoding="utf-8") as f:
        f.write(srt)

    upload_result = upload_caption_srt(VIDEO_ID, "captions.srt", locale="nl_NL")
    print("SRT geupload:", upload_result)
