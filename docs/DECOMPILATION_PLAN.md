# First analysis pass: runbook

**Thursday gate (owner's Claude Code session only).** The owner's Claude Code session must not start this first decompilation pass before Thursday 2026-11-26, 06:00 Asia/Manila (2026-11-25 22:00 UTC), when its weekly usage quota resets. That restriction does not apply to Grok Bot, Arena, or any other agent: they may start now, as [AGENTS.md](../AGENTS.md) rule 6 already says. No scheduled task starts this automatically.

Preconditions (see [PREPWORK.md](PREPWORK.md)): the APK is in `workspace/apk/` with its hash in Evidence.md (T-3), and `rea doctor` passes for `jadx` (and `ghidra` before step 5). Every step writes its results to [Evidence.md](../Evidence.md) as it goes. Stay inside the scope in [AGENTS.md](../AGENTS.md#hard-rules): if a step leads into anti-cheat, protection, network or account code, back out and pick another lead.

## Step 1: Inventory (Q-0, L2)

- `sha256sum` every file; fill in artifact register A-1 (and A-2… for splits).
- REA `inspect_android_package` and `inspect_apk_signature`: package name, version code, min/target SDK, splits.
- List `lib/arm64-v8a/` and `assets/` (or run `scripts/inventory_bundle.py`). **Already known (E-0008):** `global-metadata.dat` is in `base.apk`, and there is **no `libil2cpp.so`**: the compiled game code is most likely inside the 275 MB `libunity.so` in `split_config.arm64_v8a.apk`. Everywhere below that says `libil2cpp.so`, use `libunity.so`.
- Note any protection or packing (encrypted metadata, a packer's stub library) **only as "present: yes/no"**, and don't analyse it. If the metadata is encrypted, the IL2CPP route is closed, so move to step 5 (shaders) and step 7 (observation). Breaking encryption is allowed only under AGENTS.md rule 1's last-resort clause (colour-filter files and values only).

## Step 2: Java/Kotlin layer (Q-0)

- JADX via REA: `search_android_classes` for `color`, `filter`, `grade`, `lut`, `style`, `share`. Expect little: Unity games keep game logic out of Java. Record that as a finding too.

## Step 3: IL2CPP metadata (Q-0, Q-1, Q-5)

- REA `inspect_il2cpp_metadata` on `global-metadata.dat` + `libunity.so` (no `libil2cpp.so` exists: E-0008). If the tool insists on a file named `libil2cpp.so`, record that as a finding rather than renaming files.
- Search type, method and field names for: `ColorGrading`, `ColorAdjust`, `ShadowsMidtonesHighlights`, `Lut`, `Tonemap`, `Filter`, `GraphicStyle`, `ShareCode`, `Customize`, `Hue`, `Tint`, `Saturation`, `Brightness`.
- Record matching type names with their namespace (L2). One entry per relevant type, not one per search hit.

## Step 4: Share-code parser (Q-1, H-1, H-2)

- Find where a string is split on `_` and parsed into 22 values. Leads: the methods on types from step 3, string literals near `Split`, and the methods behind the Import/Share buttons.
- In Ghidra (via REA), decompile only those methods. Record: the field order, types, the divisor (e.g. `/1000f`), clamps, and how a bad code is rejected. Compare with Filter Lab's `decode()` ranges, pinned field by field in [FILTERLAB_MODEL.md](FILTERLAB_MODEL.md) §1, and fill in that worksheet's H-1 and H-2 rows.

## Step 5: Colour-grading pass (Q-2, Q-3, Q-4, H-3 to H-8, H-10)

- Follow the settings object from step 4 to where it is consumed: material properties set on a post-process material, or a LUT texture being rebuilt.
- Record the shader property names it writes (L2), and the maths in the C# side (L3). Work through [FILTERLAB_MODEL.md](FILTERLAB_MODEL.md) §2 to §4: every constant there is either confirmed in game or fitted, and §4 lists, in order, where the fitted model is most likely to be wrong.
- Look for a LUT (`Texture3D`, or a 2D strip like 1024×32 or 256×16) and when it is rebuilt.

## Step 6: Shaders and assets (Q-2, Q-4)

- The asset packs are custom `.pak` archives, not Unity bundles (E-0009), so UnityPy won't open them directly. Check whether the format is readable; if it's encrypted, record "present" and work from code instead; breaking it is only for AGENTS.md rule 1's last-resort clause (colour-filter files and values only).

- Use REA `inspect_asset_catalog`, or UnityPy in `workspace/`, to find shader assets named after step 5's property names. They may be in the APK's `assets/` or in downloaded resource packs (T-4).
- If a band shape, swatch table or LUT shows up here, it supersedes the corresponding fit in [FILTERLAB_MODEL.md](FILTERLAB_MODEL.md) (the Highlights band and the swatch colours first).
- Mobile builds ship compiled shader variants (GLES/Vulkan). Record the maths in the evidence, as pseudo-maths: order of operations, constants, colour space. Don't commit the shader text.

## Step 6b: How to trust a negative (Q-0, E-0374)

A "no caller", "no reader" or "that literal occurs nowhere" result is only as good as
the scan behind it, and this build has two ways to make a scan report a clean zero
while covering almost nothing (E-0374):

1. **One undecodable word ends a linear sweep.** Capstone's default walk of the
   `il2cpp` section decodes **1,993 instructions of an 8 MiB window** and stops; a
   resynchronising walk (advance 4 bytes, continue) decodes **2,094,558** in the same
   window. Never report an absence from a single linear pass.
2. **Page classes belong to the VA, not the index.** The section starts at
   `0x450d0dc`, 55 words past a page boundary, so `i >> 10` page classes are 55 words
   out and silently XOR-corrupt instructions at every boundary — enough to lose one of
   E-0180's two `ApplyPlanProfileCode` call sites.
3. **Some code pages are stored away from their VA.** Pages relocated by `±0x10000`
   (E-0249) or `−0x60000` (E-0282) are not where a VA == file-offset scan reads them, so a
   caller scan that only reads code at VA == file (plus the XOR page class) is incomplete
   for those pages. Re-run any absence claim with the relocated placements too: under them
   `ConstrainValue` has three callers inside `ConstrainKeys` and one `SetDefaultBCGSParam`
   copy has a caller (E-0383). VA == file offset holds for `.rodata` only.

For an absence claim, use a method that cannot stop early: a byte-exact scan of
instruction *encodings* (`bl`/`b` offsets, `adrp`+load pairs, `movz`/`movk` runs), or a
byte-exact word search. `scripts/il2cpp_sweep_audit.py --selftest` asserts the four
controls (both published caller pairs, the Rec.601 readers, the four `0.14` readers)
so a broken scanner fails loudly instead of reporting a clean zero. Count `bl` and
tail-call `b` sites separately, and remember that an il2cpp method with no caller may
simply have been inlined (E-0378).

## Step 7: Close the loop (Q-2, L4)

- For each L3 finding that changes a constant or the order of operations, write the expected result for one of Filter Lab's calibration screenshots, and open an issue in the companion repo with the evidence IDs (T-9).

## Stop conditions

- Usage limits approaching: commit Evidence.md and PROGRESS.md as they are, so the next agent can resume.
- Encrypted or packed code paths: record "present" and go around them. Don't analyse protection. The only exception is AGENTS.md rule 1's last-resort clause, for encryption that blocks the required colour-filter files and values.
