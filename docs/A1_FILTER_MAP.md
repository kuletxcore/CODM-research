# A-1 Graphic Style: from a saved Range to a shader uniform

**Build:** Global 1.0.60 (17120), arm64-v8a. Native addresses below are A-1 `libunity.so` virtual addresses, not APK offsets or rebased database addresses (E-0043). E-numbers refer to the [research notebook](../Evidence.md#entries). E-0451 is the fresh binary check; the other entries are earlier work.

## Artifact map

| Artifact | What it contributes | Verification on 2026-11-29 |
| --- | --- | --- |
| A-1.1 `base.apk` → A-1.9 `global-metadata.dat` | IL2CPP v23 names and literals. `BCGSColorGradingSetting` is at **identifier-table-relative** offset 3,568,121 (E-0021, E-0062). | Base APK hash matched the [artifact register](../Evidence.md#artifact-register); the metadata was not reanalysed. |
| A-1.2 arm64 split → A-1.10 `lib/arm64-v8a/libunity.so` | Native implementations of the methods below. There is no separate `libil2cpp.so` in the recorded split inventory (E-0008, E-0043). | Both archive and library SHA-256 matched. The Range helper and its caller were read in memory (E-0451). |
| A-1.4 Main asset pack | `CODM/PostEffect/Uber`, shader object path ID **26** in `CAB-868ac26fe1c0428efea1a226b42fe77f` (E-0050, E-0051). | Prior shader read only; this checkout contains the code-split chunks, not the Main pack chunks. |

## Function and cross-reference map

These rows follow **data**, not one call stack: importing settings writes preferences; that does not establish a synchronous call to the renderer (E-0407, E-0414).

| Stage | Recorded location | Evidence tying the stages together |
| --- | --- | --- |
| Read/write share code | `ApplyPlanProfileCode` `0xbbb17d8`; `GetPlanProfileCode` `0xbbb088c` | Both reference `_` and the same 22 key templates. Zero-based fields 2–5 correspond to `{0}_Range0` through `{0}_Range3` (E-0062–E-0064, E-0180). |
| Load the four edges | `GetOnePlanProfileFromLocal_New` `0xbbaba30` | At `0xbbabc44` the first converted integer is divided by `1000.0f`; `0xbbabc48` stores it to `dark.max`. The remaining destinations are `middle.min`, `middle.max`, `bright.min`. The panel's `SetParams` path at `0x9983d38` writes the same fields (E-0045, E-0212). |
| Build two luma ramps | `CaculateRuntimeKeyLerpValue` `0x998320c` (metadata spelling) | The loads at `0x998323c`–`0x9983244` select two pairs of edges. The `fsub` and `fdiv` instructions through `0x9983268` yield one slope and one offset **per pair**, using the edges after constraint/repair (E-0186, E-0212, E-0451). |
| Pack and upload | `CalculateShaderUniformData` `0x9983504` | Two `SetBCGSParam` call sites, `0x9965454` and `0xb814864`, call the builder. Its outputs bind to `key0` (folded Shadows), `key1Delta` (Midtones − Shadows), `key2Delta` (Highlights − Midtones), and `keyLerpData` (the ramps). The last literal's slot is `0x1059d680` (E-0176, E-0177, E-0184, E-0378). |
| Consume in the fragment shader | A-1.4, path ID 26 | In the documented Uber variant, linear pixel luma and `keyLerpData` set the two weights. Saturation is applied before the RGB gain, then exposure and the ACES-form tone curve. The four uniforms supply the grade; it is not a LUT lookup on this path (E-0050, E-0051). |

**Calls vs imports:** from the helper's float loads (`0x998323c`) to its ordinary `ret` (`0x9983270`), all arithmetic is inline; there is no call to an external math routine. Its caller's `bl` at `0x9983664` targets A-1.10 itself (E-0451). The CPU → shader link is a named material property, not a native branch. This is not a whole-library import inventory.

## Function check: division or reciprocal multiply?

**Static result (L3, E-0451).** When the entry branch falls through and all three bands are present, each pair returns `(1.0f / width, −low / width)`. There are four scalar divides. The caller keeps its fourth output pointer in `x19` and stores the returned pairs at `0x9983668` and `0x9983670`, without recalculating them.

**Proposed database comment at `0x9983268`** (not applied): “Bright-ramp offset: divide `−middle.max` by `bright.min − middle.max`. Don't multiply by the rounded slope.”

**Numeric check.** Raw edges `125, 250, 625, 1000` give exactly representable values `1/8, 1/4, 5/8, 1`. The last pair has slope `8/3` and offset `−5/3`. Direct division gives float32 word **`0xbfd55555`**; multiplying `−5/8` by an already rounded `8/3` gives **`0xbfd55556`**. The Python regression moves that interval into each ramp in turn and checks all four output words. The JS port (`keyLerp`) agreed on both vectors. A separate C check over every ordered integer pair in `0..1000` found **130,880 of 500,500** offsets differ, each by one float32 step. These are synthetic edge pairs under round-to-nearest/even, not measured pixels or a measurement of the device's FP mode.

### Reproduce

No game files are needed for the numeric checks:

```sh
python3 scripts/test_grade_reference.py RangeTests.test_each_ramp_divides_its_own_offset
node tools/webapp/grade.test.mjs
cc -std=c11 -O2 -fno-fast-math -ffp-contract=off scripts/range_offset_census.c -o workspace/range-census
workspace/range-census
```

For the static check on the authorized private A-1 split, run `scripts/assemble_apk.sh`, then `python3 scripts/a1_range_offsets.py --listing` in a venv with `capstone==5.0.9` and `pyelftools==0.33`. The verifier maps the two fixed windows through ELF `PT_LOAD`, compares all four divide encodings with the original bytes, and checks the return stores. This is not a recompile of the whole routine. No client was run or modified.

**Open question:** why does the model suppress red more than the recorded cyan Midtones grade on brighter pixels (E-0447)? The float32 check does not establish a cause. A same-view pair with a known baseline and matched exposure would help distinguish a band-weight discrepancy from a mismatch in the input image. No change to the curve or L4 claim follows from this check.
