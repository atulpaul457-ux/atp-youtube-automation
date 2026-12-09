"""Upload the latest generated Short to the owner's YouTube channel.

Requires YOUTUBE_TOKEN_JSON secret containing OAuth user credentials JSON.
The script defaults to private visibility. Never commit credentials to the repository.
"""
from pathlib import Path
import json
import os
import sys

def main():
    video = Path("output/atp-daily-short.mp4")
    metadata_file = Path("output/daily-short.json")
    if not video.exists() or not metadata_file.exists():
        raise SystemExit("Missing generated MP4 or metadata. Run video generation first.")

    token_json = os.environ.get("YOUTUBE_TOKEN_JSON", "").strip()
    if not token_json:
        raise SystemExit("YOUTUBE_TOKEN_JSON secret is missing. Upload was not attempted.")
    try:
        token_info = json.loads(token_json)
    except json.JSONDecodeError as exc:
        raise SystemExit("YOUTUBE_TOKEN_JSON is not valid JSON.") from exc

    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    credentials = Credentials.from_authorized_user_info(
        token_info,
        scopes=["https://www.googleapis.com/auth/youtube.upload"]
    )
    if not credentials.valid and credentials.refresh_token:
        from google.auth.transport.requests import Request
        credentials.refresh(Request())

    if not credentials.valid:
        raise SystemExit("YouTube OAuth token is invalid or expired; re-authorize the channel.")

    with metadata_file.open(encoding="utf-8") as handle:
        metadata = json.load(handle)

    privacy = os.environ.get("YOUTUBE_PRIVACY", "private").lower()
    if privacy not in {"private", "unlisted", "public"}:
        raise SystemExit("Invalid privacy value. Use private, unlisted or public.")
    if privacy == "public" and os.environ.get("ALLOW_PUBLIC_UPLOAD", "").lower() != "yes":
        raise SystemExit("Public upload blocked. Set ALLOW_PUBLIC_UPLOAD=yes only after reviewing the video.")

    title = (metadata.get("title_hi") or "ATP Hindi Short")[:100]
    description = (metadata.get("description") or "")[:5000]
    hashtags = " ".join(metadata.get("hashtags", []))
    if hashtags and hashtags not in description:
        description = (description + "\n\n" + hashtags).strip()
    tags = metadata.get("tags", [])[:500]
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": "27",
            "defaultLanguage": "hi",
            "defaultAudioLanguage": "hi"
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False
        }
    }

    youtube = build("youtube", "v3", credentials=credentials)
    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=MediaFileUpload(str(video), mimetype="video/mp4", resumable=True)
    )
    response = None
    while response is None:
        _, response = request.next_chunk()
    video_id = response.get("id")
    if not video_id:
        raise SystemExit("YouTube API returned no video ID.")

    thumbnail = Path("output/thumbnail.jpg")
    if thumbnail.exists():
        try:
            youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(str(thumbnail), mimetype="image/jpeg")
            ).execute()
            print("Thumbnail uploaded.")
        except Exception as exc:
            print(f"Video uploaded but thumbnail was not accepted: {type(exc).__name__}")

    print(f"Upload complete. Video ID: {video_id}")
    print(f"Privacy: {privacy}")
    print(f"URL: https://www.youtube.com/watch?v={video_id}")

if __name__ == "__main__":
    main()
