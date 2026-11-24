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

## Resumed native pass (2026-11-24; supersedes the stopping point above)

The owner explicitly approved continuing with the available Python/git/gh
versions when upgrades were blocked. This section describes the **subsequent**
work on the same branch; the #99 stopping note above remains a historical record.
Latest main `b8b8fe8` was merged into this branch before continuing. T-24 was
reclaimed in #82; no competing open PR covered it.

### Native result: E-0152

```sh
scripts/assemble_apk.sh
workspace/tools/venv/bin/python scripts/bcgs_native_trace.py
python3 -m unittest discover -s scripts -p 'test_*trace*.py' -v
python3 scripts/check_evidence.py
```

The native report checks **all 16 stored components**, not just the earlier
script's representative lane. On the built-in path, all four lanes obey:

- output 1 / `key0` = `W(rawDark)`;
- output 2 / `key1Delta` = `W(rawMiddle) − W(rawDark)`;
- output 3 / `key2Delta` = `W(rawBright) − W(rawMiddle)`;
- output 4 = the range helper's returned four-vector.

The property-name association is existing E-0047 evidence, not newly decoded
metadata. `W` is deliberately an opaque whole-vector call with the setting object,
not an assumed componentwise transform. All output offsets are retained; volatile
scalar registers are invalidated on calls. Unknown calls/instructions/branches
fail. Three exact non-null guard sites are explicit preconditions. Stack spills
retain pair order and invalidate overlapping values of other widths.

The native script reads only bounded BCGS composition and subtraction windows;
no whole-section decoder or call census is used. The separate subtraction callee
checks the arithmetic-summary operand order. This cross-check plus the full
caller-lane trace supports **L3**, not L4. The new question answered is whether
the fourth component has the same band-difference chain: yes, in this path.

The script is a bounded checker, **not a general symbolic executor**. Summaries
for runtime-key, master and range helpers model their ABI return values without
reimplementing their internals. The top-level guard must fall through, the
constrain call must return, and band keys and distinct output references must
be valid. No claim is made about alternate implementations, guard internals,
null-key paths, ConstrainKeys internals, Kelvin maths or the range formula.
T-25 and T-28 remain separate tasks. No app binaries are executed or modified.

There are now **22 passing synthetic tests** (five of the historical audit harness
and seventeen of the new bounded interpreter). The historical #91 audit still
intentionally exits 1; it is not a failing test of the replacement interpreter.

### Versions used in the resumed pass

Disassembler: **Capstone 5.0.9**, ELF reader **pyelftools 0.33**, Python **3.11.2**.
Python packages updated in the private workspace: pip **26.3**, uv **0.13.9**,
LIEF **1.0.0**, androguard **4.1.4**, UnityPy **1.25.4** (last three installed as
requested fallback dependencies, but not used by the bounded checker).
Node **26.13.1**, npm **12.2.3**, git **2.39.5**, gh **2.23.0**; the owner-approved
update exceptions and original download failures are documented above. Pinned
REA **6.10.1** doctor ran in the previous pass; no active MCP-native analysis is
claimed. Ghidra and Java were not needed, installed or used.

Integrate the branch's cumulative changes, including the three tooling entries
from #99, and renumber E-0149–E-0152 if another handoff lands first. The new draft
PR is to be closed **unmerged** with a handoff note at the owner's request. The
static T-24 composition check is complete on this branch, but issue #82 stays
open until integration; do not infer that the range-maths task is complete.
