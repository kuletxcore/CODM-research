# Parity end-state: Filter Lab `research` vs the in-game colour filter

Written 2026-12-03 on `claude/compassionate-lamport-voqpq1`. A plan, not evidence: every claim below cites the Evidence.md entry it rests on, and nothing here raises a level. Scope is the colour filter only (AGENTS.md rule 1).

## Part 1: depth pass on the request

The request was "close the gap between PR #47 (about 97 % by MAE) and the game". Here is what that request leaves out.

### 1. What a top professional would do that wasn't asked

The professional here is a colour scientist or graphics reverse-engineer who builds emulators for a living.

- **Split the problem in two and score each half separately.** "97 % by MAE" mixes two different errors.
  - (a) The emulator: given scene-linear input and exposure, does Filter Lab compute the same bytes as the shader? This can be made exact.
  - (b) The inverse problem: given an 8-bit screenshot, recover scene-linear and exposure. This is ill-posed, because of exposure, bloom, the white clip at the top of ACES, and compression.
  - Today both errors land in one number. E-0499 already shows the residual is not arithmetic, so (b) dominates.
- **Replace MAE with a metric that can fail.**
  - Exact-byte rate on lossless captures.
  - Per-band signed error with bootstrap confidence intervals.
  - ΔE2000 for perceptual reporting.
  - An explicit noise floor from A-A controls. MAE 3.6 for video (E-0506) and 0.32–0.44 for JPEG (E-0487) already swallow most of the remaining gap.
- **Hold data out, pre-register, score blind.** Freeze the model, then score pairs it has never seen. Every recent fit chose E or the live Range on the same pair it was scored on (E-0501).
- **Make the shader the oracle.** Run the decoded Uber grade block itself (E-0500), not a hand port, and require Filter Lab to match it bit for bit over a dense synthetic input grid.
- **Budget the uncertainty.** Each remaining term (exposure, bloom, clip, precision, codec, registration) gets a measured error bar, so "1:1" has a stated meaning.

### 2. The rawest material, instead of the digested reports

- **The decoded shader stages:**
  - The 448 GLES3 and 448 Vulkan grade programs (E-0494, E-0500).
  - The two CPU functions that build the keys and exposure: `ApplyMasterOnRuntimeData`, `ConstrainKeys`, and the `SceneSetting`/CSAE exposure paths (E-0480, E-0495).
  - These are read straight from A-1 in `workspace/`, not through Evidence summaries.
- **Lossless on-device stills with the exported code beside each frame.** That means screenshots saved as PNG on the device, not screen recordings or JPEGs from chat. The #239 capture set already asked for (E-0498) is the template:
  - neutral, neutral, a graded frame, then neutral again;
  - one fixed view with an unclipped bright patch, a coloured surface and a dark control.
- **Synthetic charts.** Grids of scene-linear values fed through the shader oracle, so the emulator half is tested on every input, not just on what a map happens to show.
- **Not allowed** (rule 1: injection or a modified client):
  - GPU frame capture of the running game (RenderDoc or AGI layers);
  - reading `_CameraExposure` from memory.
  - Exposure must be inferred from pixels, never read from the client.

### 3. Methods and tools

- **Shader as oracle:**
  1. `scripts/setup_smolv.sh` decodes the SMOL-V blobs to SPIR-V.
  2. A SPIR-V reader and interpreter written in this repo (`scripts/spirv_grade_oracle.py`) evaluates the grade block. It runs in float32, and again with every `RelaxedPrecision` result rounded to binary16 (E-0496: two binary16 implementations already disagree on up to 2.4 %).
  3. `spirv-cross`, glslang, lavapipe and SwiftShader are not on the AGENTS.md tool list (rule 7), so they need the owner's approval before use on game shaders.
  4. `scripts/uber_precision_model.py --emit-golden` becomes the golden-vector source for the generator's tests. It joins `keyParity.json`, which covers only the keys today.
- **Inverse problem:**
  1. Exposure gets a maximum-likelihood fit per still, over the R11G11B10F lattice (E-0498: identifiable modulo ×2), with a scene prior from the measured range (E 1.05–1.52, E-0501).
  2. Pixels near the ACES shoulder are clip-masked out of the fit.
  3. Results are reported per band, with confidence intervals.
- **Decompilation help:** DietCode and the ScaleDown tools are used only to summarise the exposure call path (CSAE gate versus the CPU path, E-0440), within the 2026-12-01 exceptions. No raw bytes leave the repo.
- **Statistics:**
  - Registration by phase correlation, with the shift reported.
  - Video only as a secondary check, because the codec floor sits above the residual.

### 4. What, other than us, shows the result is right

- **The shader itself.** Bit-exact agreement with the decoded program on a synthetic grid. This is the emulator half.
- **Held-out in-game pairs.** The owner exports the code with each frame, and the model is scored before anyone looks. Success means within the A-A noise floor in every band.
- **A second build and device.** A-2 (Garena) frames and, if available, a second GPU (T-50, #170).
- **Filter Lab calibration data.** This is the only route to L4 (Evidence.md levels).

### Rewritten prompt

> Make Filter Lab's `research` branch a verified emulator of CODM's Uber grade block, then measure how closely it reproduces in-game screenshots.
>
> 1. Use the decoded Uber shader (float32 and binary16 runs) as the oracle, and make the generator bit-exact to it on a dense synthetic scene-linear grid and on golden vectors.
> 2. Move exposure to where the game applies it. Band weights read pre-exposure luma and E multiplies after the key (E-0466, E-0481). Add a per-image exposure estimate that fits on the R11G11B10F lattice and masks clipped pixels.
> 3. Score blind on held-out lossless owner stills, with exported codes. Report exact-byte rate, per-band signed error with confidence intervals, and ΔE2000 against the A-A noise floor.
> 4. Confirm on A-2 and on Filter Lab calibration data.
>
> "Parity" means: the emulator is exact, and the screenshot path is inside the capture noise floor in every band. Anything that can't get there (bloom separation, the clipped white) goes in a written error budget with a measured size.

## Part 2: the full end-state and what it takes

No phases and no v1. This is the target system and the work to build it directly.

### The end-state

**1. A bit-exact grade core in the public generator (maths only).**
- One function, `uberGrade(sceneLinear, E, keys, ramp, precision)`, that reproduces the shader's operations in order (Evidence E-0494, E-0495, E-0500):
  1. Rec.709 luma: 0.2125, 0.7154, 0.0721.
  2. Pre-exposure ramps.
  3. The key lerp.
  4. Saturation as `rgb·s − (L·s − L)`.
  5. `·key.rgb·max(E,0)`.
  6. The upper clamp at 50.002.
  7. Narkowicz ACES with the 0.14-packed constants, then `max(·,1e-4)`.
  8. The `exp2(log2(y)·0.4545)` encode.
- A `precision: "f32" | "f16"` switch rounds every value that the shader decorates `RelaxedPrecision`.
- The CPU path and the WebGL path both pass the same golden vectors (E-0497 has already done this for the CPU path).

**2. Exposure placed correctly.**
- Today `paintGameGrade` reads ramps from `LIGHT_LUT[byte]`, which is the inverted display value. That value already includes the screenshot's exposure, so it equals `E·c_raw`. The generator then grades with `EXPOSURE = 1`.
- The game reads ramps from `c_raw` and multiplies by E after the key (E-0466, E-0481).
- The fix is to grade `c_raw = inverse(display)/E` and multiply by E after the key. A neutral key still gives identity at any E.
- With E fitted, the exact model reaches MAE 2.86–4.26 on the Garena stills, against 7.33 for #47 at E = 1 (E-0501, E-0504). This is the single largest lever on the "bright pixels lose G/B" gap: E-0481's E≈1.30 reproduces E-0423's bias in all three bands.

**3. Per-image exposure estimation, not a constant.**
- Maximum-likelihood E per screenshot, using the lattice snap (E-0498), robust to the ×2 ambiguity through a prior on the 1.0–1.6 range seen so far (E-0501).
- The user gets a manual override, plus a "scene preset" fallback for screenshots where the estimate is weak.
- The tunnel-exit adaptation (E-0440: 27–32 %, τ about 0.6–0.7 s) is documented as the reason one screenshot can't stand for a whole match.

**4. Honest handling of what a screenshot can't give back.**
- **The ACES shoulder:** display values above about 0.91 come from scene luma ≥ 1 (generator notes). Bright pixels near 255 get a clip mask and a bounded inverse, not a blow-up.
- **Bloom:** bloom is added before the grade (E-0071), so it is already baked into the screenshot and doesn't need to be modelled for stills. It does need modelling for synthetic sources only: Highlights act almost entirely on sun and bloom pixels (E-0449).
- **The E-0447 ≥ 170 residual** that no scalar E explains (E-0482) stays a named, open item, with its own error bar, until a controlled stationary capture settles it.

**5. A parity harness that can fail.**
- Lives in the private repo, under `scripts/` and `workspace/`:
  - shader oracle versus generator on a synthetic grid (target: 100 % byte-exact in f32, and in f16 under each of the two rounding modes);
  - blind held-out lossless pairs (target: per-band |signed error| inside the A-A control interval);
  - A-2 replication.
- Results go into Evidence.md entries. The generator gets only the golden vectors and the maths: no game file content, no offsets, no links to this repo.

### What it takes

| # | Work | Inputs | Done when | Who and tools |
| --- | --- | --- | --- | --- |
| 1 | Rebuild the shader dumps (gone from `workspace/`) | A-1 packs: `assemble_apk.sh --packs`, `uber_shader_census.py --dump --vulkan`, `setup_smolv.sh` | 448 + 448 programs, census matches E-0494/E-0500 | Claude branch; SMOL-V exception |
| 2 | Shader oracle: own SPIR-V interpreter (`scripts/spirv_grade_oracle.py`), f32 and binary16 modes, checked against the hand port on a dense grid. A third-party SPIR-V tool (spirv-cross, glslang, lavapipe, SwiftShader in `/opt`) would need owner approval under rule 7 | Step 1 | Interpreter and hand port agree byte for byte in f32; f16 mode reproduces E-0496's 0.18–4.86 % deltas | `workspace/`; output never committed |
| 3 | Golden vectors: grid of scene-linear × E × codes (the 134 codes in `keyParity.json`, extended) | Step 2 | Numbers-only JSON, no shader text | Goes to the generator as maths data |
| 4 | Generator: `uberGrade` with E after the key, `precision` switch, ramps on `c_raw` | Step 3 | `npm test` passes the golden vectors on CPU and WebGL | Generator `research` branch; never `npm run deploy` |
| 5 | Exposure estimator plus clip mask | E-0498 method, `uber_precision_model.py --exposure-scan` | On the existing #239 stills it recovers E-0501's E within ±0.03 | Private harness first, then the maths port |
| 6 | Restore the missing scripts: `t34_bcgs_midtones_audit.py`, `exposure_pipeline_and_band_luma.py`, `plain_page_verify_a1_a2.py` | Arena branches (`arena-port` skill) | E-0462/E-0463/E-0466/E-0480–E-0482 can be re-run | Claude branch |
| 7 | Lossless capture set (the #239 spec, plus Highlights chromatic/bloom-off per E-0449 and a stationary bright patch per E-0482), on A-2 (Garena): the owner cannot capture A-1 (E-0530), and the grade code is identical across builds (E-0205, E-0206, E-0214) | **Owner, on device** | PNG plus exported code per frame, two A-A neutrals | The only step no agent can do |
| 8 | Blind scoring and error budget | Steps 4, 5 and 7 | Every band inside the A-A interval, or a measured term that explains why not | New Evidence entries (L2), PROGRESS row |
| 9 | Exposure path on the owner's device (CSAE vs CPU, E-0440) | `libunity.so` call path, DietCode summaries | L3 entry naming the active path for each quality tier | Claude branch; DietCode/ScaleDown exceptions |
| 10 | L4 | Filter Lab calibration data | Calibration matches within its own noise | Owner and Filter Lab |

**Critical path:** step 7, the owner's capture. Everything else an agent can do now, in parallel: steps 1–3 feed step 4, steps 5, 6 and 9 run alongside, and step 8 waits for step 7.

**Known housekeeping:** docs/GRADE_REFERENCE.md still says to encode with 1/2.2. E-0494 and E-0500 show the shader uses 0.4545f. The doc needs a correcting note (rule 4: add a note; don't rewrite the history).
