"""
Media upload — afbeeldingen en video's.

Afbeeldingen:
  - Upload geeft een image_hash terug
  - Die hash gebruik je in 03_creatives.py

Video's:
  - Klein bestand (< 1GB): directe upload
  - Groot bestand: chunked upload (start_upload -> upload_chunks -> finish_upload)
  - Upload geeft een video_id terug
  - Video moet eerst verwerkt worden door Meta voordat je hem kunt gebruiken
    (check status via get_video_status)
"""
import os
import time
import requests
from setup import get, post, ACCOUNT_ID, TOKEN, BASE_URL


# --- Afbeeldingen ---

def upload_image(file_path: str) -> dict:
    # Geeft {"images": {"filename": {"hash": "...", "url": "..."}}} terug
    with open(file_path, "rb") as f:
        return post(f"{ACCOUNT_ID}/adimages", files={"filename": f})


def list_images(fields: str = "hash,name,url,width,height,created_time") -> dict:
    return get(f"{ACCOUNT_ID}/adimages", {"fields": fields})


# --- Video's (directe upload, < 1GB) ---

def upload_video(file_path: str, title: str = None) -> dict:
    url = f"https://graph-video.facebook.com/{BASE_URL.split('/')[-1]}/{ACCOUNT_ID}/advideos"
    data = {"access_token": TOKEN}
    if title:
        data["title"] = title
    with open(file_path, "rb") as f:
        r = requests.post(url, data=data, files={"source": f})
    r.raise_for_status()
    return r.json()  # {"id": "video_id"}


def get_video_status(video_id: str) -> dict:
    return get(video_id, {"fields": "id,title,status,length,thumbnails"})


def wait_for_video_ready(video_id: str, timeout_seconds: int = 300) -> bool:
    start = time.time()
    while time.time() - start < timeout_seconds:
        status = get_video_status(video_id)
        video_status = status.get("status", {}).get("video_status")
        if video_status == "ready":
            return True
        if video_status == "error":
            raise RuntimeError(f"Video verwerking mislukt: {status}")
        print(f"Video status: {video_status} — wachten...")
        time.sleep(10)
    raise TimeoutError(f"Video niet klaar na {timeout_seconds} seconden")


def get_video_thumbnails(video_id: str) -> dict:
    return get(f"{video_id}/thumbnails", {"fields": "id,uri,height,width,is_preferred"})


# --- Video's (chunked upload, voor grote bestanden) ---

def upload_video_chunked(file_path: str, title: str = None) -> str:
    file_size = os.path.getsize(file_path)

    # Stap 1: start
    start_resp = requests.post(
        f"https://graph-video.facebook.com/v21.0/{ACCOUNT_ID}/advideos",
        data={
            "access_token": TOKEN,
            "upload_phase": "start",
            "file_size": file_size,
        }
    )
    start_resp.raise_for_status()
    start_data = start_resp.json()
    upload_session_id = start_data["upload_session_id"]
    video_id = start_data["video_id"]
    chunk_size = start_data.get("end_offset", 10 * 1024 * 1024)  # default 10MB

    # Stap 2: chunks uploaden
    offset = 0
    with open(file_path, "rb") as f:
        while offset < file_size:
            chunk = f.read(int(chunk_size))
            chunk_resp = requests.post(
                f"https://graph-video.facebook.com/v21.0/{ACCOUNT_ID}/advideos",
                data={
                    "access_token": TOKEN,
                    "upload_phase": "transfer",
                    "upload_session_id": upload_session_id,
                    "start_offset": offset,
                    "video_file_chunk": chunk,
                },
                files={"video_file_chunk": chunk}
            )
            chunk_resp.raise_for_status()
            offset = int(chunk_resp.json().get("start_offset", offset + len(chunk)))

    # Stap 3: finish
    finish_data = {
        "access_token": TOKEN,
        "upload_phase": "finish",
        "upload_session_id": upload_session_id,
    }
    if title:
        finish_data["title"] = title

    finish_resp = requests.post(
        f"https://graph-video.facebook.com/v21.0/{ACCOUNT_ID}/advideos",
        data=finish_data
    )
    finish_resp.raise_for_status()
    return video_id


# --- Voorbeeld ---

if __name__ == "__main__":
    # Afbeelding uploaden
    img_result = upload_image("creative.jpg")
    hash_value = list(img_result["images"].values())[0]["hash"]
    print("Image hash:", hash_value)

    # Video uploaden en wachten tot verwerkt
    vid_result = upload_video("reel.mp4", title="Paauw AI reel v1")
    video_id = vid_result["id"]
    print("Video ID:", video_id)

    wait_for_video_ready(video_id)
    print("Video klaar voor gebruik")
