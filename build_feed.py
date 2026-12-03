#!/usr/bin/env python3
"""Build a podcast feed for King World News broadcasts.

Reads the site's own broadcast RSS (text only), finds the private SoundCloud
track embedded in each post, downloads it with yt-dlp, uploads it as a GitHub
release asset, and writes public/feed.xml.

State lives in episodes.json so each episode is fetched once.
"""
import argparse
import html
import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import format_datetime, parsedate_to_datetime
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
STATE = ROOT / "episodes.json"
OUT = ROOT / "public" / "feed.xml"
WORK = ROOT / "build"

SITE_FEED = "https://kingworldnews.com/category/broadcast/feed/"
SHOW_TITLE = "King World News Broadcasts (unofficial)"
SHOW_LINK = "https://kingworldnews.com/category/broadcast/"
SHOW_IMAGE = "https://i1.sndcdn.com/avatars-000097296963-higoff-original.png"
SHOW_DESC = (
    "Unofficial personal feed of the King World News audio broadcasts, "
    "generated from kingworldnews.com."
)
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.0 Safari/605.1.15"
)
MAX_ITEMS = 100
# A post with no SoundCloud embed is retried for this long, then ignored.
RETRY_DAYS = 3
MIME = {"m4a": "audio/mp4", "mp3": "audio/mpeg", "opus": "audio/ogg", "ogg": "audio/ogg"}

TRACK_RE = re.compile(
    r"api\.soundcloud\.com/tracks/(?:soundcloud:tracks:)?(\d+)"
    r"(?:\?secret_token=(s-[A-Za-z0-9]+))?"
)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def site_items(pages):
    items = []
    for page in range(1, pages + 1):
        url = SITE_FEED if page == 1 else f"{SITE_FEED}?paged={page}"
        try:
            root = ET.fromstring(fetch(url))
        except Exception as e:
            if page == 1:
                raise
            print(f"page {page}: {e}; stopping backfill")
            break
        for it in root.iter("item"):
            items.append(
                {
                    "guid": it.findtext("guid") or it.findtext("link"),
                    "title": (it.findtext("title") or "").strip(),
                    "link": it.findtext("link"),
                    "pubDate": it.findtext("pubDate"),
                }
            )
    return items


PROMO_RE = re.compile(
    r"DIRECTIONS ON HOW|CLICK HERE|SPECIAL DISCOUNT|KWN SPECIAL|SUBSCRI|"
    r"DUE TO POPULAR DEMAND|per year|Like what you heard|money-back",
    re.I,
)


def find_desc(page):
    """Guest intro from the post body: the first bio paragraphs, minus promos."""
    m = re.search(r'(?s)<div class="post-content">(.*?)<!-- ', page)
    if not m:
        return []
    out, total = [], 0
    for p in re.findall(r"(?s)<p[^>]*>(.*?)</p>", m.group(1)):
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", p))).strip()
        # Drop promo sentences, not the whole paragraph: bios often end in one.
        text = " ".join(
            x for x in re.split(r"(?<=[.!?])\s+", text) if not PROMO_RE.search(x)
        )
        if len(text) < 40 or text in out:
            continue
        out.append(text)
        total += len(text)
        if total >= 400 or len(out) == 3:
            break
    return out


def find_track(page):
    # The embed URL is percent-encoded (sometimes twice) and &amp;-escaped.
    text = page.replace("&amp;", "&").replace("&#038;", "&")
    for _ in range(2):
        text = urllib.parse.unquote(text)
    m = TRACK_RE.search(text)
    return (m.group(1), m.group(2)) if m else None


def run(cmd, **kw):
    print("+", " ".join(cmd), flush=True)
    return subprocess.run(cmd, check=True, **kw)


def download(track_id, token):
    WORK.mkdir(exist_ok=True)
    url = f"https://api.soundcloud.com/tracks/{track_id}"
    if token:
        url += f"?secret_token={token}"
    run(
        [
            "yt-dlp", "--no-progress", "--no-playlist", "-f", "bestaudio",
            "--write-info-json", "-o", str(WORK / f"{track_id}.%(ext)s"), url,
        ]
    )
    info = json.loads((WORK / f"{track_id}.info.json").read_text())
    return WORK / f"{track_id}.{info['ext']}", info


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60] or "episode"


def upload(path, tag, repo):
    exists = subprocess.run(
        ["gh", "release", "view", tag, "--repo", repo],
        capture_output=True,
    ).returncode == 0
    if not exists:
        run(["gh", "release", "create", tag, "--repo", repo, "--title", tag,
             "--notes", "Episode audio for the feed."])
    run(["gh", "release", "upload", tag, str(path), "--repo", repo, "--clobber"])
    return f"https://github.com/{repo}/releases/download/{tag}/{path.name}"


def hms(seconds):
    s = int(round(seconds or 0))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}"


def write_feed(episodes, feed_url):
    eps = sorted(
        (e for e in episodes.values() if e.get("audio_url")),
        key=lambda e: parsedate_to_datetime(e["pubDate"]),
        reverse=True,
    )[:MAX_ITEMS]
    x = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" '
        'xmlns:atom="http://www.w3.org/2005/Atom">',
        "<channel>",
        f"<title>{escape(SHOW_TITLE)}</title>",
        f"<link>{escape(SHOW_LINK)}</link>",
        f"<description>{escape(SHOW_DESC)}</description>",
        "<language>en-us</language>",
        "<itunes:author>King World News</itunes:author>",
        "<itunes:block>yes</itunes:block>",
        "<itunes:explicit>false</itunes:explicit>",
        f'<itunes:image href="{escape(SHOW_IMAGE)}"/>',
        f"<image><url>{escape(SHOW_IMAGE)}</url><title>{escape(SHOW_TITLE)}</title>"
        f"<link>{escape(SHOW_LINK)}</link></image>",
        f"<lastBuildDate>{format_datetime(dt.datetime.now(dt.timezone.utc))}</lastBuildDate>",
    ]
    if feed_url:
        x.append(f'<atom:link href="{escape(feed_url)}" rel="self" type="application/rss+xml"/>')
    for e in eps:
        x += [
            "<item>",
            f"<title>{escape(e['title'])}</title>",
            f"<link>{escape(e['link'])}</link>",
            f'<guid isPermaLink="false">{escape(e["guid"])}</guid>',
            f"<pubDate>{escape(e['pubDate'])}</pubDate>",
            "<description><![CDATA["
            + "".join(f"<p>{escape(p)}</p>" for p in e.get("desc") or [])
            + f'<p><a href="{escape(e["link"])}">{escape(e["link"])}</a></p>'
            + "]]></description>",
            f'<enclosure url="{escape(e["audio_url"])}" length="{e["bytes"]}" '
            f'type="{e["mime"]}"/>',
            f"<itunes:duration>{hms(e.get('duration'))}</itunes:duration>",
        ]
        if e.get("image"):
            x.append(f'<itunes:image href="{escape(e["image"])}"/>')
        x.append("</item>")
    x += ["</channel>", "</rss>", ""]
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("\n".join(x))
    print(f"wrote {OUT} with {len(eps)} episodes")


def save(episodes, args):
    if not args.no_upload:
        STATE.write_text(json.dumps(episodes, indent=1, sort_keys=True) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY"))
    ap.add_argument("--pages", type=int, default=1, help="site feed pages to scan (10 posts each)")
    ap.add_argument("--no-upload", action="store_true", help="download only; for local testing")
    ap.add_argument("--limit", type=int, default=0, help="process at most N new episodes")
    args = ap.parse_args()
    if not args.repo and not args.no_upload:
        sys.exit("need --repo owner/name (or GITHUB_REPOSITORY)")

    feed_url = None
    if args.repo:
        owner, name = args.repo.split("/")
        feed_url = f"https://{owner.lower()}.github.io/{name}/feed.xml"

    episodes = json.loads(STATE.read_text()) if STATE.exists() else {}
    now = dt.datetime.now(dt.timezone.utc)
    failures = done = 0

    for it in site_items(args.pages):
        known = episodes.get(it["guid"])
        if known and known.get("audio_url") and "desc" not in known:
            # Episodes added before descriptions existed: fill them in once.
            try:
                known["desc"] = find_desc(fetch(it["link"]))
            except Exception as e:
                print(f"no description for {it['link']}: {e}")
        if known and (known.get("audio_url") or known.get("skip")):
            continue
        if args.limit and done >= args.limit:
            break
        pub = parsedate_to_datetime(it["pubDate"])
        try:
            page = fetch(it["link"])
            track = find_track(page)
            if not track:
                old = (now - pub).days >= RETRY_DAYS
                print(f"no SoundCloud embed: {it['link']}" + (" (giving up)" if old else ""))
                if old:
                    episodes[it["guid"]] = {**it, "skip": True}
                continue
            path, info = download(*track)
            final = path.with_name(f"kwn-{pub:%Y-%m-%d}-{slugify(it['title'])}-{track[0]}{path.suffix}")
            path.rename(final)
            ep = {
                **it,
                "track_id": track[0],
                "bytes": final.stat().st_size,
                "duration": info.get("duration"),
                "mime": MIME.get(info["ext"], "audio/mpeg"),
                "image": info.get("thumbnail"),
                "desc": find_desc(page),
            }
            if args.no_upload:
                ep["audio_url"] = final.as_uri()
            else:
                ep["audio_url"] = upload(final, f"audio-{pub:%Y}", args.repo)
                final.unlink()
            episodes[it["guid"]] = ep
            done += 1
            print(f"added: {it['title']} ({pub:%Y-%m-%d})")
        except Exception as e:
            failures += 1
            print(f"FAILED {it['link']}: {e}", file=sys.stderr)
        finally:
            save(episodes, args)

    save(episodes, args)
    write_feed(episodes, feed_url)
    print(f"{done} new, {failures} failed")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
