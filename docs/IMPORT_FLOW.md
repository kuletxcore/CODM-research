# In-game share-code import flow

Owner- and site-provided context from 2026-11-23, not a game-file finding. The owner's recordings and screenshots are **not** stored in this repository. Evidence: [E-0037](../Evidence.md) (first recording, L1) and [E-0038](../Evidence.md)–[E-0041](../Evidence.md) (follow-up). This lines up with the Custom 1–5 import UI already named in [E-0018](../Evidence.md), [E-0028](../Evidence.md) and [E-0036](../Evidence.md).

## How to apply a code (Filter Lab site's 7 steps)

The canonical list is the [Filter Lab](https://codm.kuletxcore.workers.dev) site's import instructions, shown under Make your own → Generator after "Code copied / Now in CODM". The owner confirmed these steps are accurate and consistent with the recordings (owner statement, not game evidence; E-0038):

1. **SETTINGS** (From the CODM lobby)
2. **AUDIO AND GRAPHICS**
3. **PICK YOUR MODE TAB** (MP, BR, DMZ...)
4. **GRAPHIC STYLE → IMPORT → GO**
5. **CHOOSE A CUSTOM SLOT**
6. **PASTE THE CODE** (Into "Enter the Share code")
7. **APPLY**
   - After APPLY, a dialog appears: "Attention: This action will overwrite your current custom style settings. Confirm?" with CANCEL / OK. OK then shows "Successfully applied." This is a sub-step of step 7; it does not change the site's seven steps.

E-0037 and E-0038 describe the same import flow, not two different ones. E-0037's first-pass wording ("APPLY after confirmation") and its observation ("after a confirmation (OK) and APPLY") were order-ambiguous; the second recording (E-0038) resolves the order as APPLY → overwrite dialog → OK.

An earlier frame-based read that Customize Color opens the import dialog is wrong: the dialog is opened by **IMPORT → GO**. CUSTOMIZE COLOR has its own GO and was not used for this import.

The Filter Lab README section "Using a code in game" describes the same flow in shorter form.

## What the recordings show

The first recording (E-0037) starts in the MULTIPLAYER menu. The owner confirmed it shows only pasting a code, with no slider values in frame:

- SETTINGS (gear, QUICK MENU) → AUDIO AND GRAPHICS tab → **MP MODE** sub-tab → scroll to **MP MODE GRAPHIC STYLE**.
- Tap UNFOLD (down arrow) to reveal SHARE and IMPORT rows, each with a GO button.
- A dropdown next to MP MODE GRAPHIC STYLE lists DEFAULT and CUSTOM 1–5.
- IMPORT → GO opens a GRAPHIC STYLE popup: five slots CUSTOM 1–5, a field labelled "Enter the Share code", and an APPLY button.
- After the apply confirmation, the scene looked warmer, more saturated and reddish-orange.

The second recording (E-0038, E-0039):

- **CUSTOM 1** is highlighted by default in the Import popup.
- In BR mode, the owner first picked Custom 1 from the graphic-style dropdown, then Import → GO.
- The owner repeated the import for both **MP** and **BR**, which supports E-0018's per-mode stored values (MP, BR, DMZ, PvE).

Importing **overwrites** the selected custom slot's existing plan. In the first recording, Custom 1 is highlighted around 0:25; the owner said that is the slot being overridden.

## The code that was imported: Apex (Cranked)

The owner stated that the code pasted in the recording is the Filter Lab look **Apex (Cranked)**, based on the MW4 MP preset with tweaked settings (owner statement, not game evidence).

An owner screenshot of the Filter Lab **Apex (Cranked)** page shows this share code exactly (confirmed as shown on the site, owner-provided, still not game-file evidence; E-0040). The page is titled APEX (CRANKED), tagged ADVANCED and MW4, with the CRANKED toggle on:

```
0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000
```

That is 22 integers joined by `_`, which matches the count and separator already documented in E-0002 and [FILTERLAB_MODEL.md](FILTERLAB_MODEL.md) §1. No field mapping is claimed here. A Generator "Code copied" screenshot showed the same string's prefix `0_1_30_300_1000_1500_176_130_240_1...`.

The first recording's on-screen fragments in E-0037 remain partially visible and unverified (they may be misread). They should not be treated as a second code.

## Filter Lab's claimed Customize Color values for Apex (not Cranked)

The owner also pointed at the Filter Lab page for the (non-Cranked) **Apex** look: [codm.kuletxcore.workers.dev/look/apex](https://codm.kuletxcore.workers.dev/look/apex) (title Apex, subtitle "MW4 Multiplayer: hazy daylight, golden mids"). The page's table "In the game's Customize Color — the values the code sets, as the game rounds them on screen" claims the following (E-0041, L0 site-provided context, unverified against game files):

| Group | Colour / swatch | Tint | Sat | Bright |
| --- | --- | --- | --- | --- |
| Simple · Preset #1 | Lime 0 | 3 | 50 | 62 |
| Shadows | Red 7 | 7 | 49 | 47 |
| Midtones | Orange 26 | 23 | 50 | 52 |
| Highlights | Red 0 | 0 | 50 | 50 |

Range bar: shadows end at 30, highlights start at 1000, on a 0–1000 bar (the game shows handles without numbers).

The share-code string was not in the fetched text of that page (likely rendered client-side) and is not invented here. This table is a useful later cross-check target for E-0036 and the slot/UI model, alongside the confirmed Apex (Cranked) code above. It is **not** a mapping of that Cranked code: the site treats Apex and Apex (Cranked) as different looks. No field mapping is claimed.

The Graphic Style popup and its codec are now verified at L3 (`SettingPopupGraphicStyleTemplate` and `BRColorFilterManager`; [E-0063](../Evidence.md), [E-0064](../Evidence.md), [E-0073](../Evidence.md), [E-0149](../Evidence.md)–[E-0156](../Evidence.md)):

- **Slot check & overwrite dialog (`E-0155`):** `OnApplyBtnClick` checks that `m_SelectedIndex` is in `1..5` (`Custom 1–5`), tests `IsGraphicPlanExist(mode, slot)` via `HasCurrentPlayerKey("{prefix}{slot}_ProfileIdx")` (`MP_PlanProfiles`, `PlanProfiles` for BR, `DMZ_PlanProfiles`), opens the `COVER_TIPS` confirmation dialog when that key already exists (matching step 7 above), and passes `UIInput.mValue` directly to `ApplyPlanProfileCode` without trimming or stripping a `"1-"` prefix.
- **Share export (`E-0155`):** `OnShareBtnClick` checks `IsGraphicPlanExist(mode, slot)` (toasting `SHARE_TIP3` if empty), calls `GetPlanProfileCode(slot, mode)` (`Int32.ToString` joined by `'_'`), and copies the bare 22-integer string directly to the clipboard (`SHARE_TIP2`).
- **Field 0 and Field 1 (`E-0156`, `E-0192`):** Field 0 (`_ProfileIdx`) selects the base preset `0..4` (Preset #1–#5: Dynamic, Realistic, Standard, WarZone, Soft) into `m_OverrideBCGS` only; if field 0 is `< 0` or `>= 5`, import still succeeds (`APPLY_TIP2`), yet `CheckSinglePlanProfile` and `ApplyCustomColor` fail `IsValidProfileIndex(..., 5)` and leave unmodified scene defaults active. Field 1 (`_Profile{field0}`) is tested only with `HasCurrentPlayerKey`, so its integer value is ignored on load (`SaveToLocal_New` writes `1`).
