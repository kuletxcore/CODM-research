# owner-screenshots-code-tests-2026-12-03

Six owner Customize Color screenshots from one match, ingested 2026-12-03. Source: owner screenshots via chat. The owner supplied the six 22-int share codes below and asked that each file be renamed to the code in use. The codes are not readable on the images themselves.

All six files are JPEG, 2644×1208. EXIF, XMP and MPF segments were stripped before commit, and a 237,115-byte trailer after the JPEG end marker was removed from the Config #1 still. No GPS was present. The stripped EXIF Software tag was an Android build string and did not name a marketing device model. Device is given as Infinix GT50 Pro (unverified).

A SHA-256 of each committed JPEG is in `SHA256SUMS`. Verify with `sha256sum -c SHA256SUMS`.

## Codec used for the mapping

The 22-field layout is the one in Evidence.md H-1 and in the Filter Lab codec (`src/lib/codm.ts` in kuletxcore/CODM-share-code-generator):

- fields 0–1: Simple preset slot, enabled
- fields 2–5: Range (shadows handle, shadows falloff, highlights handle, highlights falloff)
- then four groups of `hue_tint_brightness_saturation`, in order Simple, Shadows, Midtones, Highlights (fields 6–9, 10–13, 14–17, 18–21)

Stored units to panel units, as in that codec: hue 0..1000 is swatch (0–7) × 125 plus slider (0–100) × 1.25; tint 0..1000 maps to 0..100; brightness −1000..1000 maps to 0..100 with 50 neutral; saturation 0..2000 maps to 0..100 with 50 neutral. A prior in-game reading (Evidence.md) is that a neutral group `0_0_0_1000` displays as hue 0, tint 1, saturation 50, brightness 50.

All six codes share the same prefix `0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000` (preset 0, enabled, default Range, and neutral Simple and Shadows groups). They differ only in Midtones (14–17) and Highlights (18–21).

The match below is by decoding those differing fields against the visible sliders, the selected swatch, and the picture. The owner has previously noted that some codes only take effect later, so a panel can disagree with what is rendering; the picture is treated as evidence too. The six files are listed in in-game countdown-timer order.

This README records the mapping and what is on screen. It does not settle whether Highlights saturation or tint change the picture, which pixels the game treats as Midtones, or when a code takes effect.

## Files

### `0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000.jpg`

- **Code (decoded):** the in-game default / reset code. Midtones `0_0_0_1000` and Highlights `0_0_0_1000` (both neutral).
- **Panel:** Simple view, Config #1. Red swatch selected, HUE 0, TINT 1, SATURATION 50, BRIGHTNESS 50. Preset #1–#5 and ADVANCED are visible; the Advanced zone checkboxes are not.
- **Picture:** a normal-looking daytime street (blue sky, white clouds, yellow bus). Score 28–2, timer 06:10, “WINNING”.
- **Match confidence:** high. This is the only all-neutral code in the set, and both the Simple panel and the picture are consistent with a neutral grade. (The Simple view shows the Simple group, which is neutral in every code here; the picture is what distinguishes this still from the Config #2 still below.)

### `0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_1000_0_1000_0_0_0_1000.jpg`

- **Code (decoded):** Midtones `0_1000_0_1000` (red swatch 0, tint 100, brightness 50, saturation 50). Highlights `0_0_0_1000` (neutral).
- **Panel:** Simple view, Config #2. The sliders and swatch are the same as the Config #1 still (red, HUE 0, TINT 1, SATURATION 50, BRIGHTNESS 50). The Midtones group is not on screen in Simple view.
- **Picture:** the same street, with the sky and other bright areas blotched strong red. Score 28–2, timer 06:06, “WINNING”.
- **Match confidence:** high. This is the only code in the set whose Midtones group is red at tint 100, and the picture shows a strong red cast on bright areas. The Simple panel still reading as a neutral group is expected, because Simple view shows fields 6–9, which are `0_0_0_1000` in every code here.

### `0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_1000_0_1000.jpg`

- **Code (decoded):** Midtones `0_0_0_1000` (neutral). Highlights `0_1000_0_1000` (red swatch 0, tint 100, brightness 50, saturation 50).
- **Panel:** Advanced view, only HIGHLIGHTS checked (SHADOWS and MIDTONES unchecked). Red swatch, HUE 0, TINT 100, SATURATION 50, BRIGHTNESS 50. The Range bar is at the default ends.
- **Picture:** the same street, looking normal (no strong red or cyan blotch). Score 28–2, timer 05:55, “50 POINTS TO WIN”.
- **Match confidence:** high. The Highlights tint-100 fields match the panel exactly. This still is relevant to #51 (whether Highlights tint changes the picture); that question is left to analysis.

### `0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_0.jpg`

- **Code (decoded):** Midtones `0_0_0_1000` (neutral). Highlights `0_0_0_0` (red swatch 0, tint 0, brightness 50, saturation 0).
- **Panel:** Advanced view, only HIGHLIGHTS checked. Red swatch, HUE 0, TINT 1, SATURATION 0, BRIGHTNESS 50.
- **Picture:** the same street, looking normal. Score 28–3, timer 05:44, “50 POINTS TO WIN”.
- **Match confidence:** high. Highlights saturation 0 is unique in this set and matches the panel. Tint 1 is the documented display for a stored tint of 0.

### `0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_2000.jpg`

- **Code (decoded):** Midtones `0_0_0_1000` (neutral). Highlights `0_0_0_2000` (red swatch 0, tint 0, brightness 50, saturation 100).
- **Panel:** Advanced view, only HIGHLIGHTS checked. Red swatch, HUE 0, TINT 1, SATURATION 100, BRIGHTNESS 50.
- **Picture:** the same street, looking normal. Score 28–3, timer 05:35, “50 POINTS TO WIN”.
- **Match confidence:** high. Highlights saturation 100 is unique in this set and matches the panel. Also relevant to #51; that question is left to analysis.

### `0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_500_1000_0_1000_0_0_0_1000.jpg`

- **Code (decoded):** Midtones `500_1000_0_1000` (cyan swatch 4 plus slider 0 = stored hue 500, tint 100, brightness 50, saturation 50). Highlights `0_0_0_1000` (neutral).
- **Panel:** Advanced view, only MIDTONES checked. Cyan swatch selected, HUE 0, TINT 100, SATURATION 50, BRIGHTNESS 50. The Range bar is at the default ends.
- **Picture:** the same street later in the match, with the sky and other bright areas blotched cyan. Score 48–6, timer 02:55, “50 POINTS TO WIN”.
- **Match confidence:** high. Stored hue 500 with slider 0 is the cyan swatch, and both the panel (Midtones, cyan, tint 100) and the cyan blotch on bright areas match this Midtones group. This still is relevant to the Midtones-red question (E-0423 vs E-0406) as a Midtones-zone colour on sky and bright areas; that question is left to analysis.

## Owner context

Observation (owner, 2026-12-03): these six stills are code tests. The owner supplied the six codes in the same message as the images and asked that the files be named for the codes used. A prior owner note still applies: some codes only take effect later.

No match in this folder is marked ambiguous.

| File (code.jpg) | Size (bytes) |
| --- | ---: |
| `…_0_0_0_1000_0_0_0_1000.jpg` (default / Config #1) | 1,431,616 |
| `…_0_1000_0_1000_0_0_0_1000.jpg` (Midtones red tint 100 / Config #2) | 1,369,108 |
| `…_0_0_0_1000_0_1000_0_1000.jpg` (Highlights tint 100) | 1,431,542 |
| `…_0_0_0_1000_0_0_0_0.jpg` (Highlights saturation 0) | 1,420,579 |
| `…_0_0_0_1000_0_0_0_2000.jpg` (Highlights saturation 100) | 1,418,979 |
| `…_500_1000_0_1000_0_0_0_1000.jpg` (Midtones cyan tint 100) | 1,439,161 |
