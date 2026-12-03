# kwn-feed

Unofficial personal podcast feed for the King World News broadcasts.

Feed URL: https://rebelancap.github.io/kwn-feed/feed.xml

## How it works

Every two hours the `Update feed` workflow runs `build_feed.py`, which:

1. Reads `https://kingworldnews.com/category/broadcast/feed/` (the site's
   own list of broadcast posts; it has no audio attached).
2. For each post not yet in `episodes.json`, opens the post and finds the
   embedded SoundCloud track and its private-link token.
3. Downloads the audio with `yt-dlp` and uploads it to the `audio-<year>`
   release in this repo.
4. Rewrites `public/feed.xml`, commits `episodes.json`, and deploys
   `public/` to GitHub Pages.

## Running it

- On demand: `gh workflow run update.yml --repo rebelancap/kwn-feed`
- Backfill older episodes: add `-f pages=5` (10 posts per page).
- Local test, no uploads: `python3 build_feed.py --no-upload --limit 2`
  (needs `yt-dlp` and `ffmpeg`).

A run fails (and GitHub emails the owner) if any episode could not be
fetched; it is retried on the next run.
