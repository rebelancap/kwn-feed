# STATUS

## Current state

Live. `rebelancap/kwn-feed` (public) runs the `Update feed` workflow
hourly at :17. The feed is at
`https://rebelancap.github.io/kwn-feed/feed.xml` and carries the 10 most
recent broadcasts (2026-10-09 through 2026-11-21). Audio is stored in the
`audio-2026` release as 96k AAC `.m4a`.

## Last round

2026-12-03: published. First run fetched all 10 episodes from GitHub's
runners with no blocking from kingworldnews.com or SoundCloud. Its Pages
deploy step failed once ("No artifacts named github-pages") right after
Pages was enabled; an immediate re-run deployed cleanly, so it is treated
as a first-run hiccup. Verified from outside: feed returns 200
`application/xml` and validates, the newest enclosure downloads in full
(size matches the feed), plays for 21:32, and supports range requests.
Not yet verified: subscribing in Overcast, and a scheduled (cron) run
picking up a brand-new broadcast.

## Next steps

1. Austin adds the feed URL in Overcast and confirms episodes play.
2. After the next broadcast posts (usually Fri/Sat), confirm it appears:
   `gh run list --repo rebelancap/kwn-feed -L 5` and check the feed.
3. If the deploy step fails again with the missing-artifact error, split
   the deploy into its own job (`needs: update`).
4. Optional backfill of older episodes:
   `gh workflow run update.yml --repo rebelancap/kwn-feed -f pages=5`.

## Open questions

- Backfill older episodes? Default if unanswered: no, keep the latest 10
  and accumulate from here.

## Live claims

None. No simulators, no background agents, tree clean.
