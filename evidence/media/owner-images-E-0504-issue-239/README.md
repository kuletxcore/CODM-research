# owner-images-E-0504-issue-239

Two owner JPEG stills from the "Actual Corrected Values" comment on issue #239 (https://github.com/kuletxcore/CODM-research/issues/239#issuecomment-7258699663). These are the original 2644×1208 files described in Evidence.md E-0504 (T-102). Ingested 2026-12-03.

Source: owner-provided GitHub user-attachments on that comment, original filenames `game_Screenshot_20261130-000816` (normal) and `game_Screenshot_20261130-000835` (red). The owner asked that they be uploaded to `claude/compassionate-lamport-voqpq1`.

Both files are JPEG, 2644×1208. EXIF was stripped before commit (a 344-byte APP1 Exif segment on each file). No XMP, MPF, GPS, or trailer after the JPEG end marker was present. The ICC profile was left in place. The stripped EXIF Software tag was an Android build string (`X6891-16.3.0.155SP08(OPPJ005PF001PJ)`) and did not name a marketing device model. JPEG image data was not recompressed.

A SHA-256 of each committed (stripped) JPEG is in `SHA256SUMS`. Verify with `sha256sum -c SHA256SUMS`. Because EXIF was removed, those committed hashes differ from the E-0504 / pair-v2 hashes of the as-attached originals, which are recorded below and were confirmed on the downloads before stripping.

E-0504 already scored this pair; this folder only makes the original JPEGs available in the repo. Observation is kept separate from interpretation. This README does not re-score the pair or change E-0504.

## Codes (from the owner's pair-v2 report on #239)

The 22-field layout is the one in Evidence.md H-1.

- **Normal / base:** `0_1_50_300_1000_1500_0_23_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000`
  - Simple tint 23; Shadows, Midtones and Highlights neutral (`0_0_0_1000`); Range 50/300/1000/1500.
- **Red:** `0_1_50_300_1000_1500_0_24_0_1000_0_0_0_1000_0_1000_0_1000_0_0_0_1000`
  - Same as base, except Simple tint 24 and Midtones `0_1000_0_1000` (red swatch, tint 100, brightness 50, saturation 50).

E-0504 labels the stills 00:08:16 (normal) and 00:08:35 (red). Those are the device screenshot timestamps in the original filenames (2026-11-30 00:08:16 and 00:08:35, Asia/Manila), not the in-game countdown timers.

## Files

### `normal-000816-0_1_50_300_1000_1500_0_23_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000.jpg`

- **Role:** E-0504 normal / base.
- **As-attached SHA-256 (matches E-0504):** `a62866ea3d0db96811d1d03e27f85a597706a117aa229130c3cffaf2710eeec3` (1,729,228 bytes).
- **Committed SHA-256 (EXIF stripped):** `e2179fda55f09586d3e46144f651ebc133876781f4633d70dd0555a8e1a72a81` (1,728,882 bytes).
- **Panel (observation):** Advanced colour panel, VIEW DETAILS, only SHADOWS checked. Red swatch selected, HUE 0, TINT 1, SATURATION 50, BRIGHTNESS 50. Range bar at the default-looking ends.
- **Picture (observation):** indoor warehouse / factory hall, looking ungraded (no red blotch). Bright window light, sandbags and crates in the foreground, other operators mid-hall. In-game countdown 14:11, score 0–0, ammo 50/∞.
- **Match to E-0504:** hashes, byte size, dimensions and the base code all match. Shadows-view sliders at tint 1 / saturation 50 / brightness 50 are the documented display for a stored Shadows group of `0_0_0_1000`.

### `red-000835-0_1_50_300_1000_1500_0_24_0_1000_0_0_0_1000_0_1000_0_1000_0_0_0_1000.jpg`

- **Role:** E-0504 red (Midtones tint 100).
- **As-attached SHA-256 (matches E-0504):** `3d3c5be38ab95d1399101b02f8f293783009e89135adf47c42b917995a86cc99` (1,758,250 bytes).
- **Committed SHA-256 (EXIF stripped):** `f662ed106fcd7c2b7f839b2a7da611dafbec7621aafaf51c806dde8937739382` (1,757,904 bytes).
- **Panel (observation):** Advanced colour panel, VIEW DETAILS, only MIDTONES checked. Red swatch selected, HUE 0, TINT 100, SATURATION 50, BRIGHTNESS 50. Range bar at the default-looking ends.
- **Picture (observation):** the same hall, slightly later. Bright areas (windows, sky, some walls and floor highlights) appear strongly red. In-game countdown 13:52, score 0–0, ammo 50/∞.
- **Match to E-0504:** hashes, byte size, dimensions and the red code all match. The Midtones sliders (tint 100) match Midtones `0_1000_0_1000`. Simple tint 24 is not on screen in Midtones view.

## Notes

- Format is JPEG, as E-0504 already recorded. These are not a lossless / L4 capture.
- The two stills are 19 seconds of countdown apart (14:11 vs 13:52) and are not a repeated-neutral control pair. E-0504 already notes "No repeat controls."
- No mismatch was found with E-0504's artifact line (hashes, sizes, 2644×1208, codes, or roles).
