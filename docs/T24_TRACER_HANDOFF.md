# T-24 partial handoff: lane-tracer contract audit

This is **not completion of T-24** and does not land the unmerged #91 maths.
E-0149–E-0151 are tooling-only, synthetic results. No app code was analysed
in this session and no colour-maths worksheet is changed.

## Reproduce

From this private repository, on the current branch (do not switch branches):

```sh
git fetch origin refs/heads/arena/8852992f-codm-research
git show 978e9fdbbeb9efdc50bbd3cb80254db97c85ce81:scripts/bcgs_uniforms.py > workspace/bcgs_prior.py
python3 -m unittest discover -s scripts -p 'test_audit_bcgs_lane_tracer.py' -v
python3 scripts/audit_bcgs_lane_tracer.py workspace/bcgs_prior.py
```

Five harness tests pass. The audit intentionally exits **1**, reporting three
failed contracts: unknown calls are ignored, unconditional branches are ignored,
and changing the low output pair is invisible. Exit 1 here is a detected tooling
limitation, not evidence against the game's formulas. The loader is not a Python
sandbox: supply trusted contributor source only.

New narrow question answered: does the earlier tracer actually fail closed on
unsupported instructions and account for every output lane? No, on these probes.
Whether this changes any result on A-1 remains **untested**. Before integrating
#91, reject unknown instructions/calls/control flow, model call clobbers and stack
addresses explicitly, retain all four output lanes, and independently verify the
exact native method bounds. Do not copy the old Evidence IDs from that PR.

## Environment and stopping point

- Existing plain-git Arena checkout used, not redundantly cloned; HEAD was latest
  main `b52c73d` when checked against origin. Work stayed on the supplied branch.
- A-1.1 and A-1.2 rebuilt with `scripts/assemble_apk.sh`; both hashes passed.
  Packs were not needed or assembled. No game-derived content is in this patch.
- Node **26.13.1** (highest non-prerelease returned by npm's versions list) and
  npm **12.2.3** installed under `workspace/tools/node`. The npm `latest` Node tag
  unexpectedly selected an alpha; it was replaced before REA was run.
- Venv pip upgraded to **26.3**, uv **0.13.9** installed. Optional Capstone **5.0.9**
  and pyelftools **0.33** installed but not needed by the synthetic audit.
- Python remains **3.11.2**: `uv python install 3.14` failed certificate validation
  while fetching python-build-standalone from GitHub. No TLS bypass was used.
- GitHub CLI remains **2.23.0**: attempted download of latest **2.105.0** failed
  at the blocked `release-assets.githubusercontent.com` host (EOF).
- git remains **2.39.5**; latest tag lookup returned **v2.56.1**, but no upgrade
  was built. Java/Ghidra were not used or installed. Shell/core utilities were
  not upgraded. Thus the requested all-tools-latest prerequisite is **not met**.
- Pinned REA **6.10.1** doctor ran under updated Node; skill missing, registrations
  empty, live server unknown. No MCP native analysis or REA tool claim is made.

Stopped at a bounded tooling handoff rather than start native analysis under an
incompletely updated environment or label existing handoff claims re-derived.
Issue #82 is unclaimed and remains open. The draft PR is closed unmerged at the
owner's request, leaving this branch available for integration and renumbering.
