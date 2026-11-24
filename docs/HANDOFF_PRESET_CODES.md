# Handoff: Graphic Style presets → share codes (T-23, issue #70)

**Written by:** Arena Agent Mode (Arena coding agent), 2026-11-24.
**Branch:** `arena/64e333cf-codm-research`. **Last commit:** see the branch tip; the work is E-0110 to E-0113.
**State:** research complete enough to hand over; **nothing written to `kuletxcore/CODM-share-code-generator`** — this branch carries a patch for it instead (see [§6](#6-the-generator-patch-that-was-not-pushed)).

This file exists because the previous session's `docs/PRESET_CODES.md` was written in stages and its early sections still describe a plan that in-game evidence has since changed. Read this first, then the docs it points at.

---

## 1. The one-paragraph answer

The game ships per-style colour grades as `CODPostEffectProfile` assets inside its own bundles, and every one of them can be converted to the 22-integer share code. **But a preset cannot be exported** (only `Custom 1–5` carry a share code, which is the owner's original observation, now a file fact in E-0111), and **the live game's preset names do not exist in the 1.0.60 files** (E-0111), so the name→profile link cannot be settled by name at all. What settled instead is the *numbers*: two candidate codes were pasted back into the game and read out **identically on all four sliders** (E-0113). The link itself remains behavioural and open.

## 2. What is established, and at what level

| Claim | Level | Where |
| --- | --- | --- |
| Six per-style profiles ship real, non-neutral grades at 5800–7000 K | L2 | E-0104, E-0106 |
| A profile's grade is 132 B with ACES at +308 B; `ColorKey` is six fields | L2 | E-0105 |
| The profile float → panel int conversion reproduces an owner-confirmed in-game code | L3 | E-0107 |
| **Two candidate codes read back in game identical on all four sliders** | **L3** | **E-0113** |
| Only `Custom1..5` have Share/Apply; a preset has a toggle and nothing else | L2 | E-0111 |
| `Nostalgia`, `Dynamic`, `STANDARD\VERDANSK CLASSIC` are absent from 1.0.60 | L2 | E-0111 |
| The preset list is per mode (MP / BR / DMZ differ) | L2 | E-0111, E-0112 |
| The MP and BR **defaults** differ by one brightness integer and one Range handle | L2 | E-0110 |
| A share code cannot carry `masterTemperature`, exposure, or a band edge | L3 | E-0107, E-0110 |

## 3. What is *not* established — read this before trusting anything

1. **The name→profile link.** `01BO_`/`01WZ_`/`02MW_` are matched by name prefix to Black Ops / WarZone / Modern Warfare, and that vocabulary is from a **different build** than the one on players' phones. WarZone and Realistic are the only two names that exist in both vocabularies. Treat the labels as labels.
2. **The Range quartet in every candidate code.** The eight group values are verified; the four Range values are an estimate. In both panels measured, the shadow handle sat at the far left, which the code's `Range0` does not predict (E-0113). **Range is carried, not decoded.**
3. **The Range bar.** Two measurement attempts were retracted (E-0113). The game's own BR `DEFAULT` panel puts the handles at ~11 % and ~86 % of the travel, where the neutral code's `30 / 1500` would put them at the ends (E-0114). Whether the code's Range or the bar's scale is the thing that is wrong is **open**.
4. **`03RH_`'s saturation.** A midtones panel matching this code read saturation 60 where the code predicts 45. Either that panel was not `03RH_`, or brightness `0` behaves differently from the model. Unresolved (E-0113).
5. **Exposure.** Every style profile stores `exposure = 0.0`; the one profile with a live exposure (2.8) is the event-minigame profile, and no code field exists for it either way.

## 4. Where the files are

| File | What it holds |
| --- | --- |
| `Evidence.md` E-0110 | The two live mode-default codes decoded; what the BR default matches in the files |
| `Evidence.md` E-0111 | Four-member enum, copy-only preset row, absent names |
| `Evidence.md` E-0112 | The seven grades' discriminators; MP-vs-BR default gap is one panel point |
| `Evidence.md` E-0113 | **The in-game readback**; its Range section is **retracted** |
| `Evidence.md` E-0114 | The five uploaded stills are two camera positions of one grade; the BR `DEFAULT` bar |
| `Evidence.md` E-0115 | MP and BR panels are structurally different; `Preset #1..#5` = the five `PlanIndex` fields |
| `docs/PRESET_CODES.md` | §2 raw fields, §3 conversion, §4 candidate codes, §5 what a code cannot carry, §6 the behavioural test |
| `workspace/final_codes.py` | Regenerates every candidate code from `Main.bin` |
| `workspace/shots/` | Panel crops used for the readback (git-ignored) |

## 5. The one remaining task, and how to finish it

`docs/PRESET_CODES.md` §6.1. Short version: screenshot each preset on a fixed scene, paste each candidate into a **Custom** slot on the same scene, and compare. Four outcomes are tabulated in §6.4. The cheapest decisive run is **BR mode**, because BR is the only mode that lists named presets.

If you only do one thing: **shoot the RANGE bar at maximum zoom on a pasted code whose Range values are extreme** — e.g. `0_1_0_100_1000_1100_…` (both handles at the ends) next to one with middling values. Nothing else will settle §3.3, and it is currently the largest unknown in the whole mapping. Re-shoot its midtones panel at a moment when the hue is not red — if saturation reads 45 there, the model holds and the earlier panel was something else; if it reads 60 again, brightness `0` needs explaining.

## 6. The generator patch that was not pushed

The owner asked for a `research` branch on `kuletxcore/CODM-share-code-generator` carrying the estimated presets under the CODM tag. **That push was refused** (`403`, "Resource not accessible by integration"): this sandbox's GitHub token can write to `CODM-research` only, while the API reports `"push": true` on both repos. The work is therefore in this repo, not in the generator:

- `workspace/scg-research.patch` — two commits on `main`: five `Preset:` looks under `game: "CODM"`, plus readback comments and a README paragraph. `npm run check` (33/33) and `npm run build` pass.
- `workspace/scg-research.bundle` — the same branch, if a bundle is easier.

To land it: apply the patch on a branch named `research` based on the generator's `main`, push, and it builds as `research-codm.kuletxcore.workers.dev`. Five looks: **Preset: Black Ops, WarZone, Modern Warfare, Realistic, Black & White**. Deliberate omissions and why:

- **`01AW_` dropped** — not a preset, and its Range carries a disabled band.
- **`01AlchemyStars_` dropped** — its code is byte-identical to `DEFAULT_CODE`, so a card would be a duplicate; it is reachable by the Default card already.
- **Black & White uses master saturation 0 (panel 2), not the true 0.10 → 0.4 panel**, because the codec takes integers only.

## 7. Standing rules that bit this task

- Presets are **not** exportable; only Custom 1–5 are. Any plan that starts "tap Share on a preset" is dead (E-0109's original §6 did exactly that).
- Reproduction scripts live in `workspace/` and stay uncommitted; evidence goes in `Evidence.md`, narrative in `docs/`.
- `python3 scripts/check_evidence.py` must pass before every commit.

---

## 7. The route that does *not* exist (settled, E-0116)

Do not spend any more capture effort trying to read a named preset's values out of the game. The Customize Color panel is a **Custom-slot editor, not a preset inspector**:

- It opens at `HUE 0 / TINT 0 / SAT 50 / BRI 50` every time, regardless of which preset the `BR MODE GRAPHIC STYLE` dropdown selects.
- `DEFAULT` restores that same neutral state — it is not "the preset's defaults".
- The `Preset #1`…`#5` row does not load preset numbers into the panel.
- It can be edited **during a live match** and re-grades the world in real time, so nothing needs to be restarted; a match restart cannot change what the panel shows.

The only readout that works is the one in E-0113: paste a share code, open the panel, and read the values the code put there. Those are the *code's* values. What the named presets (Dynamic, Realistic, Nostalgia, …) contain internally is **not reachable from the UI at all** as far as we have found.

---

## 8. Correction: `COPY` is a cross-mode settings transfer, not a preset capture

I previously suggested using `COPY` to move a named preset's grade into a Custom slot so it could be exported. **That is wrong.** The owner confirms `COPY` is a wholesale *settings* transfer between modes: it opens a `Select a mode to apply the settings from current mode` dialog listing `BR MODE`, `ZOMBIES CLASSIC`, `UNDEAD SIEGE`, `DMZ: RECON`, and ports the whole audio/graphics set across. It has nothing to do with presets or with the colour panel. Do not propose it again.

The route that *does* give a motion-free comparison is the `[?]` button beside `BR MODE GRAPHIC STYLE` (E-0117): it opens a modal that pages through **still sample images, one per preset**, on a fixed ferris-wheel scene. Five presets, five clearly different grades, and because they are stills rather than video there is no camera motion or clip scroll to confound the reading. It still names no numbers, so it cannot by itself map a preset to a profile.

Revised state of the routes:

| route | gives | verdict |
| --- | --- | --- |
| paste a share code, read the panel | exact values the **code** carries | works (E-0113) |
| `[?]` sample stills per preset | **relative** grade ordering, no numbers | works (E-0117) |
| open the Custom editor and hope | nothing — always neutral | settled, dead (E-0116) |
| `COPY` a preset into a Custom slot | nothing — cross-mode transfer only | dead (owner correction) |

**The one lead left.** E-0117's five crops are renders of a *known scene*, and A-1's profiles are *known source values*. If the candidate profiles were pushed through the same transform and compared against those five crops, the preset→profile mapping would resolve without another capture. That is a workspace job, not a game job — and it needs the ACES block and the six `ColorKey` fields per band, which are already decoded (E-0105, E-0109).
