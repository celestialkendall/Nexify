# pyrefly: ignore [missing-import]
import discord
# pyrefly: ignore [missing-import]
from discord.ext import tasks
import os
import json
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv
# pyrefly: ignore [missing-import]
from youtube import get_youtube_client, get_latest_video
from config import YOUTUBE_CHANNELS, CHECK_INTERVAL

load_dotenv()

SEEN_VIDEOS_FILE = "seen_videos.json"

intents = discord.Intents.default()
client = discord.Client(intents=intents)
youtube = get_youtube_client()

def load_seen_videos():
    if os.path.exists(SEEN_VIDEOS_FILE):
        with open(SEEN_VIDEOS_FILE, "r") as f:
            return json.load(f)
    return {}

def save_seen_videos(data):
    with open(SEEN_VIDEOS_FILE, "w") as f:
        json.dump(data, f)

@client.event
async def on_ready():
    print(f"Logged in as {client.user}")
    check_youtube.start()

@tasks.loop(seconds=CHECK_INTERVAL)
async def check_youtube():
    channel = client.get_channel(1516258941171007629)
    seen = load_seen_videos()

    for yt_channel_id, info in YOUTUBE_CHANNELS.items():
        video = get_latest_video(youtube, yt_channel_id)
        if not video:
            continue

        if seen.get(yt_channel_id) == video["video_id"]:
            continue

        seen[yt_channel_id] = video["video_id"]
        save_seen_videos(seen)

        role = channel.guild.get_role(info["role_id"])
        role_mention = role.mention if role else ""

        await channel.send(f"{role_mention} {info['name']} just uploaded a new video!\n{video['url']}")

client.run(os.getenv("DISCORD_TOKEN"))