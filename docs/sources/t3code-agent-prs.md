# Source notes: "I Maintain T3 Code. Please Stop Shipping AI Slop."

Matt Feroz, 2026-11-09, 20 min. <https://youtu.be/QgnZksrabIs>

Notes from the English captions, fetched with `yt-dlp` on 2026-11-25. The full transcript is not stored here; this is a summary with short quotes. The video is about working with coding agents on an open-source repo ([pingdotgg/t3code](https://github.com/pingdotgg/t3code)). It is not evidence about CODM.

## Points

1. **Use a frontier model** for code others will rely on. Work from a weaker model should get a second review, ideally by a different model.
2. **Know what you want before the PR.** Keep each PR focused so it can be reverted or built on cleanly. "One request is one PR."
3. **Talk to stakeholders, not agents.** Agents are sycophantic and have no product taste; product decisions stay with humans. "Stop giving your agents agency over your own thoughts."
4. **Give agents structure.** T3 Code's `AGENTS.md` has a pull-request block the speaker calls its most valuable text:
   - Conventional-commit titles in plain language (e.g. "fix(web): new threads no longer spike CPU").
   - Body: the problem in a sentence or two, how it was fixed, and **which model and harness did the work**, so you can see which agents perform best over time.
   - UI changes need before/after images; motion or timing changes need a short video. Upload evidence to GitHub.
   - A "babysit" loop: the agent opens the PR, reads review-bot feedback, fixes and re-checks, stays quiet when nothing is new, and stops when the bots are green on the latest commit.
   - Spend tokens on verification when the outcome is worth it.
5. **Verify outcomes, not mocks.** The speaker argues mock-heavy unit tests add little; prefer live measurements and integration-style tests that catch regressions. Example: a PR reporting 59% less CPU and 67% fewer processes from a real dev-server benchmark.

## What carries over to this repo

- Already in place: focused PRs, the evidence-first rule (AGENTS.md rule 3) and the L0–L4 levels, which play the role of "verify the outcome".
- Worth adopting: name the model and harness in each PR body, and attach before/after screenshots for any claim about on-screen colour.
