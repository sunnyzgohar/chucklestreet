"""Publish Season 1 (season1.py) to the Chuckle Street channel. GitHub only (workflow "Publish to YouTube"); the
sign-in key comes from the YOUTUBE_TOKEN secret (made once by auth_youtube.py on the owner's PC).

What a run does, safely repeatable:
  - refuses to touch any channel whose name doesn't contain "Chuckle" (wrong key = no damage)
  - channel: description, keywords, language, trailer for new visitors (Ep 1), banner (publish/channel_banner.jpg),
    audience "not made for kids"; titles + descriptions in 10 more languages (translations.py) for channel and videos
  - playlist "Mr. Bowly - Season 1" (made once, public)
  - uploads at most --max-uploads episodes that are not on the channel yet (matched by title), in order:
    private (+ publishAt when the slot is 2+ hours away), not made for kids, Film & Animation, English,
    thumbnail, added to the playlist
  - a still-private episode whose slot was moved in season1.py gets YouTube's schedule moved to match
  - SAFETY NET: every uploaded episode whose slot has passed must be public; if YouTube's schedule didn't do it,
    this run does (and re-checks). Anything it can't fix makes the run fail, so GitHub emails the owner.
The daily API allowance is shared with the owner's other two channels, so a run uploads few videos and stops
politely when the allowance is used up; the next run carries on.

  python youtube_publish.py --videos DIR [--max-uploads 1] [--dry-run] [--self-test]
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


# YouTube's own publishAt is only trusted with a long lead: Ep 1 was scheduled 20 minutes after its upload
# (2026-12-21) and silently stayed private (processing/checks still running), while the owner's other channels,
# scheduled 2+ hours ahead, publish fine. Closer than LEAD = no publishAt; the safety net below publishes instead.
LEAD = timedelta(hours=2)
# How long after its slot a video may still be "processing" before that counts as a failure.
GRACE = timedelta(hours=2)
# status fields a videos.update may send back (the rest are read-only) - same list as the Grandma pipeline
WRITABLE_STATUS = ("privacyStatus", "embeddable", "license", "publicStatsViewable",
                   "selfDeclaredMadeForKids", "containsSyntheticMedia")


def slot(e):
    """When an episode should be public. "soon" = as soon as YouTube has processed it."""
    if e["publish_at"] == "soon":
        return datetime(2000, 1, 1, tzinfo=timezone.utc)
    return datetime.fromisoformat(e["publish_at"].replace("Z", "+00:00"))


def youtube_schedule(e):
    """The publishAt to hand YouTube at upload, or None when the slot is too close to trust YouTube with it."""
    t = slot(e)
    return t if t - datetime.now(timezone.utc) >= LEAD else None


def iso(t):
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def pkt(t):
    return t.astimezone(PKT).strftime("%a %d %b %Y, %I:%M %p PKT")


def setup_channel(yt, ch, dry, trailer=None, replace_banner=False):
    """Channel page: description, keywords, language, trailer for new visitors (Ep 1), banner, audience."""
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    b = ch.get("brandingSettings", {})
    c = dict(b.get("channel", {}))
    image = dict(b.get("image", {}))
    changed = []
    wanted = [("description", PLAN.CHANNEL_DESCRIPTION), ("keywords", PLAN.CHANNEL_KEYWORDS),
              ("defaultLanguage", "en")]
    if trailer:
        wanted.append(("unsubscribedTrailer", trailer))
    for key, value in wanted:
        if c.get(key) != value:
            c[key] = value
            changed.append(key)
    # The banner goes up when the channel has none, or on request (--apply-banner) after publish/channel_banner.png
    # was replaced - 21 Dec: the brand-only N3-C banner replaced the launch-day Bowly street banner.
    banner = HERE / "channel_banner.png"
    if banner.exists() and (replace_banner or not image.get("bannerExternalUrl")) and not dry:
        try:
            image["bannerExternalUrl"] = call(yt.channelBanners().insert(
                media_body=MediaFileUpload(str(banner), mimetype="image/png")))["url"]
            changed.append("banner")
        except HttpError as e:
            print(f"  banner not set ({e.resp.status}) - upload publish/channel_banner.png in YouTube Studio")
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
    names = [PLAN.PLAYLIST_TITLE] + list(getattr(PLAN, "PLAYLIST_OLD_TITLES", []))
    for p in call(yt.playlists().list(part="snippet", mine=True, maxResults=50)).get("items", []):
        sn = p["snippet"]
        if sn["title"] in names:
            if (sn["title"], sn.get("description", "")) != (PLAN.PLAYLIST_TITLE, PLAN.PLAYLIST_DESCRIPTION):
                if dry:
                    print("  would rename / re-describe the playlist:", PLAN.PLAYLIST_TITLE)
                else:                                  # (SEO, 22 Dec: playlists are searched too)
                    call(yt.playlists().update(part="snippet", body={"id": p["id"], "snippet": {
                        "title": PLAN.PLAYLIST_TITLE, "description": PLAN.PLAYLIST_DESCRIPTION,
                        "defaultLanguage": sn.get("defaultLanguage", "en")}}))
                    print("  playlist title/description updated:", PLAN.PLAYLIST_TITLE)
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


def vid_of(on_channel, e):
    """An episode's video on the channel - by its title, or by a title it had before (renamed for SEO, 22 Dec):
    the same video, never a reason to upload it again."""
    for title in [e["title"]] + list(e.get("old_titles", [])):
        if title in on_channel:
            return on_channel[title]
    return None


def upload(yt, e, video, publish_at, urls=None, playlist_url=None):
    return upload_video(yt, video, e["title"], PLAN.description(e, urls, playlist_url), PLAN.tags(e), publish_at)


def sync_descriptions(yt, uploaded, playlist_url, dry):
    """Keep every episode's description up to date with working links to the previous/next episode and the
    season playlist (links appear as the other episodes get uploaded)."""
    info = statuses(yt, list(uploaded.values()))
    # link only episodes viewers can open: a scheduled (still private) one shows as "coming soon" instead
    urls = {ep: f"https://youtu.be/{vid}" for ep, vid in uploaded.items()
            if info.get(vid, {}).get("status", {}).get("privacyStatus") == "public"}
    for e in PLAN.EPISODES:
        vid = uploaded.get(e["ep"])
        sn = info.get(vid, {}).get("snippet")
        if not sn:
            continue
        want = PLAN.description(e, urls, playlist_url)
        retitle = sn.get("title") != e["title"]
        same_tags = {t.lower() for t in sn.get("tags", [])} == {t.lower() for t in PLAN.tags(e)}   # (YouTube
        if sn.get("description") == want and not retitle and same_tags:                           # reorders them)
            continue
        if dry:
            print(f"  Ep {e['ep']}: would update the " + ("TITLE, " if retitle else "") + "description and tags")
            have, tg = sn.get("description", ""), sn.get("tags", [])
            if have != want:                     # (why: the first difference, with a little context)
                i = next((k for k, (x, y) in enumerate(zip(have, want)) if x != y), min(len(have), len(want)))
                print(f"    description differs at {i}: YouTube {have[max(0, i - 30):i + 30]!r} | "
                      f"ours {want[max(0, i - 30):i + 30]!r} (lengths {len(have)} / {len(want)})")
            if not same_tags:
                print(f"    tags: YouTube-only {sorted(set(tg) - set(PLAN.tags(e)))} | ours-only "
                      f"{sorted(set(PLAN.tags(e)) - set(tg))} | same set, other order: {set(tg) == set(PLAN.tags(e))}")
            continue
        snippet = {"title": e["title"], "description": want, "tags": PLAN.tags(e),
                   "categoryId": sn.get("categoryId", FILM_AND_ANIMATION), "defaultLanguage": sn.get("defaultLanguage", "en")}
        call(yt.videos().update(part="snippet", body={"id": vid, "snippet": snippet}))
        print(f"  Ep {e['ep']}: " + (f"title -> \"{e['title']}\"; " if retitle else "") + "description and tags updated")


def upload_video(yt, video, title, description, tags, publish_at):
    """Resumable upload: PRIVATE, + publishAt when given; not made for kids, Film & Animation, English."""
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    status = {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False,
              "license": "youtube", "embeddable": True, "publicStatsViewable": True}
    if publish_at is not None:
        status["publishAt"] = iso(publish_at)
    body = {
        "snippet": {"title": title, "description": description, "tags": tags,
                    "categoryId": FILM_AND_ANIMATION, "defaultLanguage": "en"},
        "status": status,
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


def localize(yt, ch, uploaded, dry):
    """Titles + descriptions in 10 more languages (translations.py) for every uploaded episode and the channel.
    The show has no dialogue, so it works everywhere; YouTube shows these to viewers in those languages."""
    import translations as TR
    from googleapiclient.errors import HttpError

    problems = []
    if uploaded:
        items = call(yt.videos().list(part="snippet,localizations", id=",".join(uploaded.values()))).get("items", [])
        have = {it["id"]: it for it in items}
        for ep, vid in uploaded.items():
            want = TR.video_localizations(ep)
            long_titles = [lang for lang, v in want.items() if len(v["title"]) > 100]
            if long_titles:
                problems.append(f"Ep {ep}: translated title over 100 characters: {long_titles}")
                continue
            item = have.get(vid, {})
            current = item.get("localizations", {})
            if all(current.get(lang) == v for lang, v in want.items()):
                continue
            if dry:
                print(f"  Ep {ep}: would add titles and descriptions in {len(want)} languages")
                continue
            merged = {**current, **want}
            try:
                call(yt.videos().update(part="localizations", body={"id": vid, "localizations": merged}))
            except HttpError:  # some videos want the snippet (with its defaultLanguage) sent along
                sn = item["snippet"]
                snippet = {k: sn[k] for k in ("title", "description", "tags", "categoryId") if k in sn}
                snippet["defaultLanguage"] = sn.get("defaultLanguage", "en")
                call(yt.videos().update(part="snippet,localizations",
                                        body={"id": vid, "snippet": snippet, "localizations": merged}))
            print(f"  Ep {ep}: titles and descriptions added in {len(want)} languages")
    # The channel's translations come back under region codes ("es" is stored as "es_ES", "pt" as "pt_BR"),
    # so match on the language part and update the stored key, or each run would re-send them all.
    want = TR.channel_localizations(ch["snippet"]["title"])
    current = dict(ch.get("localizations", {}))
    stale = []
    for lang, v in want.items():
        key = next((k for k in current if k == lang or k.split("_")[0].split("-")[0] == lang), lang)
        if current.get(key) != v:
            current[key] = v
            stale.append(lang)
    if stale:
        if dry:
            print(f"  would update the channel description in: {', '.join(stale)}")
        else:
            try:
                call(yt.channels().update(part="localizations", body={"id": ch["id"], "localizations": current}))
                print(f"  channel description updated in: {', '.join(stale)}")
            except HttpError as e:
                print(f"  channel translations not set ({e.resp.status}): {e}")
    return problems


def statuses(yt, ids):
    """{videoId: item with status + processingDetails} - one request for up to 50 videos (1 quota unit)."""
    if not ids:
        return {}
    r = call(yt.videos().list(part="status,processingDetails,snippet", id=",".join(ids)))
    return {it["id"]: it for it in r.get("items", [])}


def make_public(yt, vid, item):
    """The safety net: flip a due episode to public ourselves, keeping its other status settings, then re-check."""
    st = {k: item["status"][k] for k in WRITABLE_STATUS if k in item["status"]}
    st.setdefault("selfDeclaredMadeForKids", False)
    st["privacyStatus"] = "public"  # (publishAt is left out: it only applies to private videos)
    resp = call(yt.videos().update(part="status", body={"id": vid, "status": st}))
    if resp.get("status", {}).get("privacyStatus") == "public":
        return True
    # A read straight after the update can still return the old state (seen 21 Dec on Short 1, which WAS public):
    # look again a few times over about a minute before calling it a failure.
    for wait in (5, 10, 20, 30):
        time.sleep(wait)
        if statuses(yt, [vid])[vid]["status"]["privacyStatus"] == "public":
            return True
    return False


def reschedule(yt, uploaded, dry):
    """Plans change (owner, 22 Dec: one episode a DAY instead of a week): a still-private episode whose YouTube
    schedule no longer matches its slot in season1.py gets the slot as its new publishAt - only while the slot is
    2+ hours away (closer than that, or already due, the safety net below publishes it itself)."""
    info = statuses(yt, list(uploaded.values()))
    for e in PLAN.EPISODES:
        item = info.get(uploaded.get(e["ep"]))
        if item is None or item["status"]["privacyStatus"] == "public" or e["publish_at"] == "soon":
            continue
        want = youtube_schedule(e)
        have = item["status"].get("publishAt")
        have_t = datetime.fromisoformat(have.replace("Z", "+00:00")) if have else None
        if want is None or have_t == want:
            continue
        was = pkt(have_t) if have_t else "no YouTube schedule"
        if dry:
            print(f"  Ep {e['ep']}: would move YouTube's schedule ({was}) to {pkt(want)}")
            continue
        st = {k: item["status"][k] for k in WRITABLE_STATUS if k in item["status"]}
        st.setdefault("selfDeclaredMadeForKids", False)
        st["privacyStatus"] = "private"
        st["publishAt"] = iso(want)
        resp = call(yt.videos().update(part="status", body={"id": item["id"], "status": st}))
        print(f"  Ep {e['ep']}: YouTube schedule moved ({was}) -> {pkt(want)}"
              + ("" if resp.get("status", {}).get("publishAt") else " (not confirmed - the safety net still covers it)"))


def safety_net(yt, uploaded, dry):
    """Every uploaded episode whose slot has passed must be public. Returns the list of problems (empty = all good)."""
    now = datetime.now(timezone.utc)
    info = statuses(yt, list(uploaded.values()))
    problems = []
    print("status:")
    for e in PLAN.EPISODES:
        vid = uploaded.get(e["ep"])
        if vid is None:
            print(f"  Ep {e['ep']}: not uploaded yet")
            continue
        item = info.get(vid)
        if item is None:
            problems.append(f"Ep {e['ep']}: video {vid} not found on the channel")
            continue
        privacy = item["status"]["privacyStatus"]
        processed = item.get("processingDetails", {}).get("processingStatus", "succeeded") == "succeeded"
        due = now >= slot(e)
        when_txt = "as soon as processed" if e["publish_at"] == "soon" else pkt(slot(e))
        if privacy == "public":
            print(f"  Ep {e['ep']}: PUBLIC  https://youtu.be/{vid}")
        elif not due:
            yt_at = item["status"].get("publishAt")
            how = (f"YouTube has it scheduled ({pkt(datetime.fromisoformat(yt_at.replace('Z', '+00:00')))})"
                   if yt_at else "no YouTube schedule - this safety net publishes it")
            print(f"  Ep {e['ep']}: {privacy}, due {when_txt}; {how}")
        elif not processed:
            msg = f"Ep {e['ep']}: due {when_txt} but YouTube is still processing it"
            # measure from the later of its slot and its upload ("soon" episodes have a slot in the year 2000)
            uploaded_at = datetime.fromisoformat(item["snippet"]["publishedAt"].replace("Z", "+00:00"))
            if now - max(slot(e), uploaded_at) > GRACE:
                problems.append(msg + f" ({GRACE} after its slot)")
            else:
                print(f"  {msg} - the next run tries again")
        elif dry:
            print(f"  Ep {e['ep']}: {privacy} but due {when_txt} - would make it PUBLIC now")
        elif make_public(yt, vid, item):
            print(f"  Ep {e['ep']}: was {privacy} although due {when_txt} -> made PUBLIC by the safety net "
                  f"https://youtu.be/{vid}")
        else:
            problems.append(f"Ep {e['ep']}: due {when_txt}, still {privacy} after trying to make it public")
    return problems


def shorts_stage(yt, on_channel, shorts_dir, max_shorts, dry):
    """Daily Shorts (shorts_plan.py): upload the next Short for today's 7:00 pm PKT slot - only Shorts whose episode
    is already public - then make sure every uploaded Short whose time has come is public (same safety net)."""
    import shorts_plan as SP

    problems, now = [], datetime.now(timezone.utc)
    ep_vid = {e["ep"]: vid_of(on_channel, e) for e in PLAN.EPISODES}
    ep_info = statuses(yt, [v for v in ep_vid.values() if v])
    public_eps = {ep for ep, v in ep_vid.items() if v and ep_info.get(v, {}).get("status", {}).get(
        "privacyStatus") == "public"}
    done = {s["id"]: on_channel[s["title"]] for s in SP.SHORTS if s["title"] in on_channel}

    # One Short a day, whatever the number of runs (GitHub's timer can be hours late or skip a run, so several
    # runs a day give it more chances): no new upload while the last Short is still waiting to go public or went
    # public less than 20 hours ago.
    seen = statuses(yt, list(done.values()))
    waiting_ids = [sid for sid, vid in done.items() if sid not in SP.HOLD
                   and seen.get(vid, {}).get("status", {}).get("privacyStatus") != "public"]
    recent = [sid for sid, vid in done.items()
              if seen.get(vid, {}).get("status", {}).get("privacyStatus") == "public"
              and now - datetime.fromisoformat(seen[vid]["snippet"]["publishedAt"].replace("Z", "+00:00"))
              < timedelta(hours=20)]
    if SP.SHORTS_ENABLED and max_shorts > 0 and (waiting_ids or recent):
        print(f"  Shorts: today's Short is already {'waiting' if waiting_ids else 'public'} "
              f"({(waiting_ids or recent)[0]}) - the next one goes up tomorrow")
        max_shorts = 0
    if SP.SHORTS_ENABLED and max_shorts > 0:
        waiting = [s for s in SP.SHORTS if s["id"] not in done and s["id"] not in SP.HOLD and s["ep"] in public_eps]
        for s in waiting[:max_shorts]:
            path = Path(shorts_dir or "shorts") / f"{s['id']}.mp4"
            found = sorted(Path(shorts_dir or "shorts").rglob(f"{s['id']}.mp4"),          # (one folder per batch:
                           key=lambda p: [int(x) if x.isdigit() else 0 for x in p.parts]) if shorts_dir else []
            if not found:                                                                  # the newest is last)
                problems.append(f"Short {s['id']}: {path.name} not downloaded (run the 'Make Shorts' workflow)")
                continue
            today = now.replace(hour=SP.SLOT_HOUR_UTC, minute=0, second=0, microsecond=0)
            at = today if today - now >= LEAD else None
            when_txt = f"YouTube publishes it {pkt(at)}" if at else "published by this safety net once processed"
            if dry:
                print(f"  Short {s['id']}: would upload - {when_txt}")
                continue
            url = f"https://youtu.be/{ep_vid[s['ep']]}"
            vid = upload_video(yt, found[-1], s["title"], SP.description(s, url), SP.TAGS, at)
            done[s["id"]] = vid
            print(f"  Short {s['id']}: uploaded https://youtu.be/{vid} - {when_txt}")
    elif not SP.SHORTS_ENABLED:
        print("  Shorts: uploading is switched off (waiting for Chuckle Street's own Google project)")

    info = statuses(yt, list(done.values()))
    public = 0
    for sid, vid in done.items():
        item = info.get(vid)
        if item is None or sid in SP.HOLD:
            continue
        st = item["status"]
        if st["privacyStatus"] == "public":
            public += 1
            continue
        at = st.get("publishAt")
        due_at = datetime.fromisoformat(at.replace("Z", "+00:00")) if at else None
        if due_at and now < due_at:
            print(f"  Short {sid}: scheduled {pkt(due_at)}")
            continue
        if item.get("processingDetails", {}).get("processingStatus", "succeeded") != "succeeded":
            if due_at and now - due_at > GRACE:
                problems.append(f"Short {sid}: still processing {GRACE} after its slot")
            else:
                print(f"  Short {sid}: YouTube is still processing it - the next run tries again")
            continue
        if dry:
            print(f"  Short {sid}: would make it PUBLIC now")
        elif make_public(yt, vid, item):
            public += 1
            print(f"  Short {sid}: made PUBLIC by the safety net https://youtu.be/{vid}")
        else:
            problems.append(f"Short {sid}: still {st['privacyStatus']} after trying to make it public")
    print(f"  Shorts public: {public} of {len(SP.SHORTS)} planned")
    return problems


def self_test(yt, uploaded):
    """Prove the safety net's update call works: re-send a public episode's own status unchanged."""
    info = statuses(yt, list(uploaded.values()))
    for ep, vid in uploaded.items():
        item = info.get(vid)
        if item and item["status"]["privacyStatus"] == "public":
            ok = make_public(yt, vid, item)
            print(f"self-test on Ep {ep}: status update {'works' if ok else 'FAILED'}")
            return ok
    print("self-test: no public episode to test on")
    return True


def main():
    ap = argparse.ArgumentParser(description="Publish Mr. Bowly Season 1 (GitHub only)")
    ap.add_argument("--videos", required=True, help="folder with the downloaded render artifacts")
    ap.add_argument("--max-uploads", type=int, default=1, help="0 = only check that due episodes are public")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--self-test", action="store_true", help="also prove the safety net's update call works")
    ap.add_argument("--shorts", default="", help="folder with the 'Make Shorts' artifact")
    ap.add_argument("--max-shorts", type=int, default=0, help="Shorts to upload in this run (daily run: 1)")
    ap.add_argument("--apply-banner", action="store_true", help="put publish/channel_banner.png on the channel now")
    ap.add_argument("--set-thumbnails", default="", help="comma list of uploaded episodes whose thumbnail to replace "
                    "now from publish/thumbnails/ (e.g. after adding the EPISODE badge)")
    a = ap.parse_args()
    redo_thumbs = {int(x) for x in a.set_thumbnails.split(",") if x.strip()}
    from googleapiclient.http import MediaFileUpload

    yt = service()
    ch = call(yt.channels().list(part="id,snippet,brandingSettings,status,contentDetails,localizations",
                                 mine=True))["items"][0]
    name = ch["snippet"]["title"]
    print(f"channel: {name}")
    if "chuckle" not in name.lower():
        sys.exit("This sign-in key belongs to another channel - nothing was changed. Run auth_youtube.py again.")

    problems = []
    try:
        on_channel = listing(yt, ch["contentDetails"]["relatedPlaylists"]["uploads"])
        trailer_ep = next(e for e in PLAN.EPISODES if e["ep"] == PLAN.TRAILER_EP)
        setup_channel(yt, ch, a.dry_run, trailer=vid_of(on_channel, trailer_ep), replace_banner=a.apply_banner)
        pid = playlist(yt, a.dry_run)
        in_playlist = set(listing(yt, pid).values()) if pid else set()
        uploaded, uploads = {}, 0
        for e in PLAN.EPISODES:
            vid = vid_of(on_channel, e)
            if vid is None:
                if uploads >= a.max_uploads:
                    continue
                found = sorted(Path(a.videos).rglob(e["file"]))
                if not found:
                    problems.append(f"Ep {e['ep']}: {e['file']} could not be downloaded (render artifact expired?)")
                    continue
                at = youtube_schedule(e)
                plan_txt = (f"YouTube publishes it {pkt(at)}" if at else
                            f"due {'as soon as processed' if e['publish_at'] == 'soon' else pkt(slot(e))}, "
                            "published by this safety net")
                if a.dry_run:
                    print(f"  Ep {e['ep']}: would upload {found[0].name} - {plan_txt}")
                    continue
                known = {k: f"https://youtu.be/{v}" for k, v in uploaded.items()}
                vid = upload(yt, e, found[0], at, known,
                             f"https://www.youtube.com/playlist?list={pid}" if pid else None)
                uploads += 1
                print(f"  Ep {e['ep']}: uploaded https://youtu.be/{vid} - {plan_txt}")
                call(yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(HERE / e["thumbnail"]),
                                                                                 mimetype="image/jpeg")))
                print(f"  Ep {e['ep']}: thumbnail set")
            elif e["ep"] in redo_thumbs:                 # an uploaded episode gets its (new) thumbnail again
                if a.dry_run:
                    print(f"  Ep {e['ep']}: would replace the thumbnail with {e['thumbnail']}")
                else:
                    call(yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(HERE / e["thumbnail"]),
                                                                                     mimetype="image/jpeg")))
                    print(f"  Ep {e['ep']}: thumbnail replaced ({e['thumbnail']})")
            uploaded[e["ep"]] = vid
            if pid and vid not in in_playlist and not a.dry_run:
                call(yt.playlistItems().insert(part="snippet", body={"snippet": {
                    "playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}}))
                in_playlist.add(vid)
                print(f"  Ep {e['ep']}: added to the playlist")
        problems += localize(yt, ch, uploaded, a.dry_run)
        sync_descriptions(yt, uploaded, f"https://www.youtube.com/playlist?list={pid}" if pid else None, a.dry_run)
        reschedule(yt, uploaded, a.dry_run)
        problems += safety_net(yt, uploaded, a.dry_run)
        problems += shorts_stage(yt, on_channel, a.shorts, a.max_shorts, a.dry_run)
        if a.self_test and not a.dry_run and not self_test(yt, uploaded):
            problems.append("self-test: the status update did not work")
    except QuotaUsedUp as q:
        print("Today's YouTube API allowance is used up (it is shared with the other two channels). "
              "The next run carries on from here.", q)
    if problems:
        print("PROBLEMS (this run is marked failed so GitHub emails the owner):\n  " + "\n  ".join(problems))
        sys.exit(1)


if __name__ == "__main__":
    main()
