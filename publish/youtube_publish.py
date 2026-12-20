"""Publish Season 1 (season1.py) to the Chuckle Street channel. GitHub only (workflow "Publish to YouTube"); the
sign-in key comes from the YOUTUBE_TOKEN secret (made once by auth_youtube.py on the owner's PC).

What a run does, safely repeatable:
  - refuses to touch any channel whose name doesn't contain "Chuckle" (wrong key = no damage)
  - channel: description, keywords, language, banner (publish/channel_banner.jpg), audience "not made for kids"
  - playlist "Mr. Bowly - Season 1" (made once, public)
  - uploads at most --max-uploads episodes that are not on the channel yet (matched by title), in order:
    private + publishAt (YouTube flips them public by itself), not made for kids, Film & Animation, English,
    thumbnail, added to the playlist
The daily API allowance is shared with the owner's other two channels, so a run uploads few videos and stops
politely when the allowance is used up; the next run carries on.

  python youtube_publish.py --videos DIR [--max-uploads 1] [--dry-run]
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import season1 as PLAN  # noqa: E402

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube"]
PKT = timezone(timedelta(hours=5))
FILM_AND_ANIMATION = "1"


class QuotaUsedUp(Exception):
    pass


def service():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    creds = Credentials.from_authorized_user_info(json.loads(os.environ["YOUTUBE_TOKEN"]), SCOPES)
    if not creds.valid:
        creds.refresh(Request())
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def call(request):
    """Execute one API request; turn "allowance used up" into QuotaUsedUp."""
    from googleapiclient.errors import HttpError

    try:
        return request.execute()
    except HttpError as e:
        if quota_error(e):
            raise QuotaUsedUp(str(e)) from e
        raise


def quota_error(e):
    try:
        reasons = {x.get("reason") for x in json.loads(e.content)["error"].get("errors", [])}
    except Exception:  # noqa: BLE001
        return False
    return bool(reasons & {"quotaExceeded", "uploadLimitExceeded", "dailyLimitExceeded", "rateLimitExceeded"})


def when(e):
    """publishAt for an episode: its Saturday slot, or ~20 minutes from now ("soon", or a slot already too close)."""
    soon = datetime.now(timezone.utc) + timedelta(minutes=20)
    if e["publish_at"] != "soon":
        slot = datetime.fromisoformat(e["publish_at"].replace("Z", "+00:00"))
        if slot > soon:
            return slot
    return soon


def iso(t):
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def pkt(t):
    return t.astimezone(PKT).strftime("%a %d %b %Y, %I:%M %p PKT")


def setup_channel(yt, ch, dry):
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    b = ch.get("brandingSettings", {})
    c = dict(b.get("channel", {}))
    image = dict(b.get("image", {}))
    changed = []
    for key, value in (("description", PLAN.CHANNEL_DESCRIPTION), ("keywords", PLAN.CHANNEL_KEYWORDS),
                       ("defaultLanguage", "en")):
        if c.get(key) != value:
            c[key] = value
            changed.append(key)
    banner = HERE / "channel_banner.jpg"
    if banner.exists() and not image.get("bannerExternalUrl") and not dry:
        try:
            image["bannerExternalUrl"] = call(yt.channelBanners().insert(
                media_body=MediaFileUpload(str(banner), mimetype="image/jpeg")))["url"]
            changed.append("banner")
        except HttpError as e:
            print(f"  banner not set ({e.resp.status}) - upload publish/channel_banner.jpg in YouTube Studio")
    if changed and not dry:
        body = {"id": ch["id"], "brandingSettings": {"channel": c, **({"image": image} if image else {})}}
        try:
            call(yt.channels().update(part="brandingSettings", body=body))
            print("  channel updated:", ", ".join(changed))
        except HttpError as e:
            print(f"  channel details not updated ({e.resp.status}): {e}")
    elif changed:
        print("  would update channel:", ", ".join(changed))
    if ch.get("status", {}).get("selfDeclaredMadeForKids") is not False and not dry:
        try:
            call(yt.channels().update(part="status", body={"id": ch["id"],
                                                            "status": {"selfDeclaredMadeForKids": False}}))
            print("  channel audience set: not made for kids")
        except HttpError as e:
            print(f"  channel audience not set ({e.resp.status}) - set it in Studio > Settings > Channel > Advanced")


def playlist(yt, dry):
    for p in call(yt.playlists().list(part="snippet", mine=True, maxResults=50)).get("items", []):
        if p["snippet"]["title"] == PLAN.PLAYLIST_TITLE:
            return p["id"]
    if dry:
        print("  would create playlist:", PLAN.PLAYLIST_TITLE)
        return None
    body = {"snippet": {"title": PLAN.PLAYLIST_TITLE, "description": PLAN.PLAYLIST_DESCRIPTION,
                        "defaultLanguage": "en"}, "status": {"privacyStatus": "public"}}
    pid = call(yt.playlists().insert(part="snippet,status", body=body))["id"]
    print("  playlist created:", PLAN.PLAYLIST_TITLE)
    return pid


def listing(yt, playlist_id):
    """{title: videoId} of a playlist (the channel's uploads list includes private and scheduled videos)."""
    from googleapiclient.errors import HttpError

    out, token = {}, None
    while True:
        try:
            r = call(yt.playlistItems().list(part="snippet", playlistId=playlist_id, maxResults=50,
                                             pageToken=token))
        except HttpError as e:
            if e.resp.status == 404:  # a brand-new channel has no uploads list yet
                return out
            raise
        for it in r.get("items", []):
            out[it["snippet"]["title"]] = it["snippet"]["resourceId"]["videoId"]
        token = r.get("nextPageToken")
        if not token:
            return out


def upload(yt, e, video, publish_at):
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    body = {
        "snippet": {"title": e["title"], "description": PLAN.description(e), "tags": PLAN.tags(e),
                    "categoryId": FILM_AND_ANIMATION, "defaultLanguage": "en"},
        "status": {"privacyStatus": "private", "publishAt": iso(publish_at), "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": False, "license": "youtube", "embeddable": True,
                   "publicStatsViewable": True},
    }
    request = yt.videos().insert(part="snippet,status", body=body,
                                 media_body=MediaFileUpload(str(video), mimetype="video/mp4", resumable=True,
                                                            chunksize=8 * 1024 * 1024))
    response, tries = None, 0
    while response is None:
        try:
            _, response = request.next_chunk()
        except HttpError as err:
            if quota_error(err):
                raise QuotaUsedUp(str(err)) from err
            if err.resp.status in (500, 502, 503, 504) and tries < 6:
                tries += 1
                time.sleep(min(2 ** tries, 60))
                continue
            raise
    return response["id"]


def main():
    ap = argparse.ArgumentParser(description="Publish Mr. Bowly Season 1 (GitHub only)")
    ap.add_argument("--videos", required=True, help="folder with the downloaded render artifacts")
    ap.add_argument("--max-uploads", type=int, default=1)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    from googleapiclient.http import MediaFileUpload

    yt = service()
    ch = call(yt.channels().list(part="id,snippet,brandingSettings,status,contentDetails", mine=True))["items"][0]
    name = ch["snippet"]["title"]
    print(f"channel: {name}")
    if "chuckle" not in name.lower():
        sys.exit("This sign-in key belongs to another channel - nothing was changed. Run auth_youtube.py again.")

    try:
        setup_channel(yt, ch, a.dry_run)
        pid = playlist(yt, a.dry_run)
        on_channel = listing(yt, ch["contentDetails"]["relatedPlaylists"]["uploads"])
        in_playlist = set(listing(yt, pid).values()) if pid else set()
        uploads = 0
        for e in PLAN.EPISODES:
            vid = on_channel.get(e["title"])
            if vid is None:
                if uploads >= a.max_uploads:
                    print(f"  Ep {e['ep']}: waiting for a later run")
                    continue
                found = sorted(Path(a.videos).rglob(e["file"]))
                if not found:
                    print(f"  Ep {e['ep']}: {e['file']} not downloaded - skipped")
                    continue
                t = when(e)
                if a.dry_run:
                    print(f"  Ep {e['ep']}: would upload {found[0].name} -> public {pkt(t)}")
                    continue
                vid = upload(yt, e, found[0], t)
                uploads += 1
                print(f"  Ep {e['ep']}: uploaded https://youtu.be/{vid} -> goes public {pkt(t)}")
                call(yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(HERE / e["thumbnail"]),
                                                                                 mimetype="image/jpeg")))
                print(f"  Ep {e['ep']}: thumbnail set")
            else:
                print(f"  Ep {e['ep']}: already on the channel (https://youtu.be/{vid})")
            if pid and vid not in in_playlist and not a.dry_run:
                call(yt.playlistItems().insert(part="snippet", body={"snippet": {
                    "playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}}))
                in_playlist.add(vid)
                print(f"  Ep {e['ep']}: added to the playlist")
    except QuotaUsedUp as q:
        print("Today's YouTube API allowance is used up (it is shared with the other two channels). "
              "The next run carries on from here.", q)


if __name__ == "__main__":
    main()
