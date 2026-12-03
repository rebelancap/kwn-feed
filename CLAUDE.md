# kwn — charter

This charter sits under `~/dev/CLAUDE.md` — the program-wide rules
(agent orchestration/model roles, git safety, disk hygiene, STATUS.md)
apply exactly as written there, except where this file overrides them
**explicitly**.

## What this is

A personal podcast feed for the King World News audio broadcasts, so
Austin can subscribe in Overcast. KWN uploads episodes to SoundCloud as
private tracks, so no real feed exists. A scheduled GitHub Actions job
reads the site's broadcast RSS, downloads each episode's SoundCloud
audio, stores it as a GitHub release asset, and publishes `feed.xml` on
GitHub Pages. "Working" means a new broadcast shows up in Overcast
within a few hours with no manual step.

## Required reading

1. `~/dev/CLAUDE.md` — program rules.
2. `STATUS.md` — current state.
3. `README.md` — how the pipeline works and how to run it.

## Build & run

No build. Local test (downloads to `build/`, uploads nothing):
`python3 build_feed.py --no-upload --limit 2`. Production runs are the
`Update feed` workflow in `rebelancap/kwn-feed`
(`gh workflow run update.yml --repo rebelancap/kwn-feed`).

## Versioning

**Explicit override:** this is not an app. No OTA, no version numbers,
no GitHub releases in the program sense. The `audio-<year>` releases in
the repo are storage for episode files only; the workflow creates and
fills them itself.

## Project-specific rules

- No simulators, OTA, or SideStore sources apply here.
- The feed redistributes KWN's audio for personal listening. Don't
  submit it to podcast directories or advertise the URL; the feed
  carries `itunes:block`.
- If KWN makes its SoundCloud tracks public, retire this and subscribe
  to `https://feeds.soundcloud.com/users/soundcloud:users:76979083/sounds.rss`.

## Traps

- Overcast fetches feeds from its own servers, so the feed must be on
  the public internet; a tailnet-only URL will not work.
- SoundCloud stream URLs expire, so episodes must be re-hosted, not
  linked.
- `episodes.json` is committed by the workflow. Pull before editing
  locally or the push will be rejected.
