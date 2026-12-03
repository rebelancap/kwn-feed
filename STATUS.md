# STATUS

## Current state

Live. `rebelancap/kwn-feed` (public) runs the `Update feed` workflow
hourly at :17. The feed is at
`https://rebelancap.github.io/kwn-feed/feed.xml` and carries 50
broadcasts (Austin backfilled with `pages=5` and confirmed it works in
Overcast). Audio is stored in the `audio-2026` release as 96k AAC `.m4a`.
Each episode description is the guest intro from the post (first bio
paragraphs, promo sentences removed) plus the post link.

## Last round

2026-12-03: added descriptions. KWN posts contain no per-episode topic
summary, only guest bio and subscription promos, so the description is
the bio. All 50 existing episodes were filled in and the live feed
checked (50 items, 50 with an intro). The Pages deploy failed a second
time with "No artifacts named github-pages" when it ran in the same job
as the upload; it now runs as a separate `deploy` job and passed twice
in a row. Not yet seen: a scheduled run picking up a brand-new broadcast.

## Next steps

1. After the next broadcast posts (usually Fri/Sat), confirm it appears
   with a sensible description: `gh run list --repo rebelancap/kwn-feed -L 5`.
2. A new guest whose page is laid out differently may get a poor intro;
   adjust `PROMO_RE` / `find_desc` in `build_feed.py`. To regenerate one
   episode's text, delete its `desc` key in `episodes.json` and re-run.

## Open questions

- Real per-episode topic summaries would need transcribing the audio and
  summarising it; not built. Default if unanswered: leave as guest intro.

## Live claims

None. No simulators, no background agents, tree clean.
