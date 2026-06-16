# pyrefly: ignore [missing-import]
from googleapiclient.discovery import build
import os

def get_youtube_client():
    return build("youtube", "v3", developerKey=os.getenv("YOUTUBE_API_KEY"))

def get_latest_video(youtube, channel_id):
    # Get the uploads playlist ID for the channel
    channel_response = youtube.channels().list(
        part="contentDetails",
        id=channel_id
    ).execute()

    items = channel_response.get("items", [])
    if not items:
        return None

    uploads_playlist_id = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]

    # Get the latest video from the uploads playlist
    playlist_response = youtube.playlistItems().list(
        part="snippet",
        playlistId=uploads_playlist_id,
        maxResults=1
    ).execute()

    items = playlist_response.get("items", [])
    if not items:
        return None

    item = items[0]
    video_id = item["snippet"]["resourceId"]["videoId"]
    title = item["snippet"]["title"]
    channel_name = item["snippet"]["channelTitle"]

    # Get maxres thumbnail, fall back to high if not available
    thumbnails = item["snippet"]["thumbnails"]
    thumbnail = thumbnails.get("maxres", thumbnails.get("high", {}))["url"]

    return {
        "video_id": video_id,
        "title": title,
        "channel_name": channel_name,
        "thumbnail": thumbnail,
        "url": f"https://www.youtube.com/watch?v={video_id}"
    }