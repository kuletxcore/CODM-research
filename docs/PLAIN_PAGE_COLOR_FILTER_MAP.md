# Plain-Page Colour-Filter Binary Map (A-1 `1.0.60` & A-2 `1.6.59`)

This reference consolidates the plain-page static map of the Call of Duty: Mobile colour-filter subsystem across global **A-1 (`1.0.60`)** and Garena **A-2 (`1.6.59`)**, produced strictly from plain on-disk pages (`AGENTS.md` / PR #228: non-plain pages are never XOR-decoded or page-shifted) and verified with two independent AArch64 views (`scripts/brcolorlab_lifecycle_trace.py`, `scripts/exposure_pipeline_and_band_luma.py`, `scripts/fullscreen_red_and_gamma_audit.py`).

---

## 1. v23 `global-metadata.dat` `Il2CppFieldDefinition` Layout (`10` Bytes)

In Unity `5.6.4p4` metadata v23, `Il2CppFieldDefinition` is **10 bytes** (`<iiH`: `int32 nameIndex`, `int32 typeIndex`, `uint16 customAttributeIndex`), not 12 bytes:
- **A-1 (`A-1.1`)**: `fields` size `3,646,152 = 364,615 * 10 + 2` (2-byte alignment pad).
- **A-2 (`A-2.1`)**: `fields` size `3,641,292 = 364,129 * 10 + 2` (2-byte alignment pad).
- Per `Il2CppTypeDefinition` (`80` bytes): `first_field = int32_vals[8]`, `field_count = uint16_vals[33]`.

### `GameUI.BRColorLabController` (`TD[14111]` A-1 / `TD[14011]` A-2 — 17 fields)

| Offset (arm64) | Name | Role |
| --- | --- | --- |
| `+0x90` | `m_View` | `GameUI.BRColorLabView` UI reference |
| `+0x98` | `InitColorProfiles` | Initial `List<CODPostEffectProfile>` (5 built-in styles) |
| `+0xa0..+0xc0` | `Plan1Profiles` .. `Plan5Profiles` | Per-plan cached `List<CODPostEffectProfile>` (`CUSTOM 1..5`) |
| `+0xc8` | `CurProfiles` | Working `List<CODPostEffectProfile>` bound to open panel |
| `+0xd0` | `bShowPlan` | Plan dropdown open flag (`bool`) |
| `+0xd1` | `bShowAdvance` | Advanced sub-panel open flag (`bool`) |
| `+0xd4` | `CurProfileIndex` | Active base Graphic Style index (`0..4`; `>= 5` on out-of-range import) |
| `+0xd8` | `CurPlanIndex` | Panel's currently selected custom plan (`1..5`) |
| `+0xdc` | `LastPlanIndex` | Previous plan index |
| `+0xe0` | `curLightType` | Active Advanced band (`0` Dark, `1` Middle, `2` Highlight) |
| `+0xe4` | `bHasSaveProfile` | Dirty/save tracking flag |
| `+0xe8` | `m_CurrentModePrefix` | `"MP_"` / `""` (BR) / `"DMZ_"` `PlayerPrefs` prefix |
| static | `CodePieceCount` | `22` |

---

## 2. Mid-Match Customize Color Lifecycle & Cache Coherence (`T-98`)

| Method | A-1 Plain VA | A-2 Plain VA | Role |
| --- | --- | --- | --- |
| `MatchGameUIScene.DelayCheckColorLab` | `0x07e16bd0` | `0x06a15a58` | Checks `SettingsDataManager_Base.bShowColorLab` (`+0x180`); calls `OnChangeColorStyle` |
| `MatchGameUIScene.OnChangeColorStyle` | `0x07e16ed4` | — (non-plain) | Listener for event `0x10ba84`; calls `ApplyCustomColor(plan)` when `plan > 0` |
| `MatchGameUIScene.OnBrColorSetting` | `0x07e2c200` | `0x06a28c00` | Settings `"Customize Color"` button handler; clamps `plan = max(activePlan, 1)` -> `OpenPanelForce` |
| `SettingsDataManager_Base.get/set_bShowColorLab` | — (non-plain) | `0x0c0016c8` / `0x0c0016d0` | Reads/writes `[this+0x180]`, set by `OpenBrTrainingGame` (`0x0e5592b0` A-1) |
| `BRColorLabController.Init` | `0x0bbab124` | `0x0980b864` | Resolves mode prefix (`GetCurrentModePrefix`) |
| `BRColorLabController.CheckPlanProfile` | `0x0bbab808` | `0x0980bf48` | Loops `plan = 1..5` calling `CheckSinglePlanProfile(plan)` |
| `BRColorLabController.CheckSinglePlanProfile` | `0x0bbab8fc` | `0x0980bfe8` | **Returns immediately when `Plan{plan}Profiles._size > 0`**; otherwise loads from `PlayerPrefs` |
| `BRColorLabController.GetOnePlanProfileFromLocal_New` | `0x0bbaba30` | `0x0980c170` | Reads 22 `PlayerPrefs` ints into a `CODPostEffectProfile` |
| `BRColorLabController.CheckUpdatePlanProfile` | `0x0bbac128` | `0x0980c884` | Reloads `Plan{plan}Profiles[idx]` from `PlayerPrefs` |
| `BRColorLabController.DelayShow` | `0x0bbac3bc` | `0x0980cc80` | Calls `CheckGetInitProfile`, `OnSelectDynamicItem`, and `SwitchToPanel(CurPlanIndex)` |
| `BRColorLabController.SwitchToPanel` | `0x0bbac630` | `0x0980cef4` | Calls `GetTargetProfiles(plan)` -> `CopyProfiles(..., CurProfiles)` -> `ApplyColorParam(CurProfileIndex)` |
| `BRColorLabController.OpenPanelForce` | `0x0bbae32c` | — (non-plain) | Sets `CurPlanIndex = plan` and opens view (`OnOpen` -> `0.1f` coroutine -> `DelayShow`) |
| `BRColorLabController.ApplyCustomColor` | `0x0bbae4f0` | — (non-plain) | Calls `GetOnePlanProfileFromLocal_New` + `ApplyPlanProfile` (overwriting `Plan{plan}Profiles[idx]`) |
| `BRColorLabController.ApplyColorParam` | `0x0bbae834` | — (non-plain) | Guards `idx < CurProfiles._size` (`5`), then pushes `CurProfiles[idx]` via `0x0c4b93f4` (`SetOverrideBCGS`) |
| `BRColorLabController.OnCloseBtnClick` | `0x0bbaeae0` | — (non-plain) | Closes panel and calls `CheckCurColorType` |
| `BRColorLabController.CheckCurColorType` | `0x0bbaedb0` | — (non-plain) | If `activePlan != CurPlanIndex`, calls `SetGraphicStylePlanIndex(CurPlanIndex)` (`0 -> 1` auto-switch) |
| `BRColorLabController.OnDynamicItemClick` | — (non-plain) | `0x09813834` | Updates `Plan{CurPlanIndex}Profiles[idx]` via `CheckUpdatePlanProfile`, then pushes `CurProfiles[idx]` |
| `BRColorLabView.OnSelectDynamicItem` | `0x08ce6c6c` | — (non-plain) | Loops `i = 0..4` setting button highlight `(i == idx)` (none highlighted when `idx >= 5`) |

---

## 3. `SceneSetting` & `CODPostEffectChain` Exposure / CSAE Pipeline (`T-99`)

| Method / Constant | A-1 Plain VA | A-2 Plain VA | Behaviour |
| --- | --- | --- | --- |
| `SceneSetting.SetBCGSParam` | `0x09965324` | — | Reads `chain.GetBCGS()` when `[chain+0x930] != 0`; calls `CalculateShaderUniformData` (`0x09983504`); uploads `key0`, `key1Delta`, `key2Delta`, `keyLerpData` (`0x1059d668..0x1059d680`) |
| `SceneSetting.SetExposureParam` | `0x099657c8` | — | Calls `CalcExposureParam`, smooths `[static+0x28]` via `lit2darkSpeed`/`dark2litSpeed`, uploads `_CameraExposure` |
| `SceneSetting.GetExposureScale` | `0x099660c0` | — | Dispatches per-frame `[+0x2c]` -> auto `[+0x1c]` (`CalculateExposureParam`) -> fixed `Exp2([+0x14])` |
| `SceneSetting.CalculateExposureParam` | `0x099664d4` | — | `1.0f / (((aperture^2 * shutter * 100.0f) / ISO) * 1.2f)` (`.rodata 0x3bdc64 = 1.2f`) |
| `SceneSetting.CalcExposureParam` | `0x09966674` | — | Applies `max(scale, 0.1f)` (`.rodata 0x3be6dc`) and `ClampMatchOBAndFreeViewExposure` |
| `SceneSetting.SetACESParam` | `0x09966c68` | — | Uploads `_aces_pack = (a,b,c,d) * 0.14f` (`0x3bdd84`) and `_aces_whitePoint_scalar = wp + 0.001f` (`0x3beb78`) |
| `ComputeShaderAutoExposureConfig.get_rangeMin/Max` | `0x09984554` / `5c` | — | Returns `-10` (`movn w0, #9`) and `+20` (`movz w0, #0x14`) EV |
| `CODPostEffectChain.ShouldUseAutoExposureInCurrentQuality` | `0x09a3add0` | — | Returns `[chain+0xec] > 4` (`5` = Very High / Max) |
| `CODPostEffectChain.BeAbleToUseComputeShaderForAutoExposure` | `0x09a3ae30` | — | Checks `[profile+0x78]+0x10 != 0` && `SystemInfo.supportsComputeShaders` (`0x09a1dabc`) |
| `CODPostEffectChain.GetHistogramScaleOffsetRes` | `0x09a3af84` | — | Returns `(1/30f, 10/30f, width, height)` (`.rodata 0x3be2ac`, `0x3bdb38`) |
| `CODPostEffectChain.DoAutoExposureComputeShaderPass` | `0x09a25b3c` | `0x059c3e68` | Dispatches `KEyeHistogramClear`, `KEyeHistogram`/`KEyeHistogramGamma` (`[csae+0x3c]`), `KAutoExposureAvgLuminance` on pre-`Uber` HDR (`0x10574cb0..0x10574cd0`) |
| `CODPostEffectChain.UpdateAutoExposure` | `0x09a33a24` | — | Writes `[chain+0x2c0] = SceneSetting.SetExposureParam(exp, true)` |

### Pre-Exposure Band-Luma Scale Theorem (`Q-2` / `Q-3` / `T-34`)

Let $c_{\text{raw}}$ be pre-exposure linear RGB in `Uber` (`E-0050`, `E-0208`) and $E = \max(\text{\_CameraExposure} + \text{\_ExposueOffsetValue}, 0) > 0$. Because both CSAE and CPU auto-exposure meter upstream of `Uber`, $E_{\text{ON}} = E_{\text{OFF}} = E$ (`E-0446`). On an OFF/ON pair, `calibrate_footage.py` recovers $c_{\text{est}} = E \cdot c_{\text{raw}}$ ($L_{\text{est}} = E \cdot L_{\text{raw}}$):
1. **Simple-only & constant-weight plateaus**: Whenever $w_1(L_{\text{est}}) = w_1(L_{\text{raw}})$ and $w_2(L_{\text{est}}) = w_2(L_{\text{raw}})$, homogeneity of $\text{sat}(E c, w) = E \cdot \text{sat}(c, w)$ gives $\text{grade}(E c_{\text{raw}}; E=1) \equiv E \cdot \text{grade}(c_{\text{raw}}; E=1)$ identically (`E-0422`, `E-0449`, `E-0452`).
2. **Midtones ramps**: In $L_{\text{est}}$ space, the game's effective ramp thresholds scale to $E \cdot [\text{darkMax}, \text{midMin}, \text{midMax}, \text{brightMin}]$. At $E = 1.30$ (`+0.38 EV`), `E-0423` (`30/300/1000/1500`) shifts $E \cdot \text{midMin} = 0.39$ (`Y' ≈ 182`), matching all three bands (`G` bias `-1.5 / -16.5 / -32.5` vs `-1.9 / -20.1 / -30.1`), whereas on `E-0447` (`50/150/1000/1100`), $\text{midMin} = 0.15$ saturates $w_1 = 1$ below `Y' = 170` for $E \approx 1.27$, proving `E-0447`'s `Y' >= 170` residual requires a non-scalar factor beyond uniform scene exposure.

---

## 4. `T-46` Screen Hologram FullScreenRed & `T-20c` `.rodata 0x3bdd38` (`T-100`)

- **T-46 (`CODPostEffectChain.GetFullScreenRedBCGS`, `0x059e9ab0` A-2)**: Driven exclusively on plain A-2 pages by `ScreenHologramEffect.SetPostChainRedEffect` (`0x0863bbe8`) and `GameBase.ScreenHologramPannelHud.SetPostChain_RedEffect` (`0x0b2e6988`), instantiated via `ScreenHologramBtnController.ApplyPannel` (`0x0996da9c` A-1 -> `AvatarComposerUtility.GetScreenHologramAssetID`). Composes `ApplyFullScreenRedKey` (`0x059e9f68` A-2) over `m_OverrideBCGS ?? profile.bcgs` toward `Color(1, 0.2, 0.16, 1)` (`.rodata 0x6aa61c`, `0x6aad84`), target `FullScreenRedBrightnessOffset`, and `FullScreenRedSaturation` (`.ctor` default `0.75f` = `0x3f400000`; `(Intensity, BrightnessOffset)` `.ctor` defaults sit on non-plain `.rodata 0x69c108`, unread per PR #228), preserving `contrast` and `masterTemperature`; `OnDisable` (`0x0b2e6ad0`) restores un-tinted `m_OverrideBCGS`.
- **T-20c (`.rodata 0x3bdd38 = 1/2.2`, `0x3ee8ba2f` A-1)**: All **24/24** `.text` readers (`0x03244aa4..0x03245188`, `0x03266068`, `0x03277ec8`, `0x032b2340..0x032b23b8`, `0x03356b30..0x03356cec`, `0x034e0ce8..0x034e4bfc`, and `LinearToGammaSpaceExact` `0x03bbe8fc`) plus sole plain `il2cpp` reader `ColorUtilities.LinearToGammaSpaceFloat` (`0x0da35de0`) pair `0x3bdd38` with IEC 61966-2-1 sRGB constants (`0x3be264`, `0x3be848`, `0x3bddf8`, `0x3be6e0`, `0x3bda68`) exclusively on the `x > 1.0f` super-white HDR `powf(x, 1/2.2)` branch.
