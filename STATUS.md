# STATUS

## Current state

`build_feed.py` and the `Update feed` workflow are written and committed
locally on `main`. The script is verified locally: it found, downloaded
and built a valid feed for two real episodes (private SoundCloud tracks,
96k AAC `.m4a`, about 15 MB per 20 minutes). Nothing is on GitHub yet, so
there is no feed URL to subscribe to.

## Last round

2026-12-03: built the pipeline. Local `--no-upload --limit 2` run passed
(feed validates with `xmllint`). Creating the public repo
`rebelancap/kwn-feed` was blocked by the permission classifier, so the
upload, Pages deploy and Actions run are all untested.

## Next steps

1. Austin approves publishing; then from this directory:
   `gh repo create rebelancap/kwn-feed --public --source . --push`
2. `gh api -X POST repos/rebelancap/kwn-feed/pages -f build_type=workflow`
3. `gh workflow run update.yml --repo rebelancap/kwn-feed`, watch it with
   `gh run watch`. First run fetches the 10 newest broadcasts.
4. Check `https://rebelancap.github.io/kwn-feed/feed.xml` loads and an
   enclosure URL downloads, then add the feed URL in Overcast.
5. If the run fails because kingworldnews.com or SoundCloud refuses
   GitHub's runner IPs, fall back to running the script on the Mac on a
   schedule (it only needs `gh`, `yt-dlp`, `ffmpeg`).

## Open questions

- Publish as a public repo under `rebelancap`? Required for Overcast to
  reach the feed and audio. Default if unanswered: do nothing; stays local.
- Repo name `kwn-feed` is fixed in README/CLAUDE.md; a different name
  needs those updated (the script derives the feed URL from the repo).

## Live claims

None. No simulators, no background agents, tree clean.
