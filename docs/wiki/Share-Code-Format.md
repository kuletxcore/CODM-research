# Share code format

22 integers joined by a single `_` (no prefix/suffix).

| Index | Meaning |
|-------|---------|
| 0 | ProfileIdx (0–4 = Custom 1–5) |
| 1 | Per-profile value (usually 0 or 1) |
| 2–5 | Range0–3 (shadows end/falloff, highlights start/falloff) |
| 6–9 | Simple (hue, tint, bri, sat) |
| 10–13 | Shadows |
| 14–17 | Midtones |
| 18–21 | Highlights |

Defaults: `0_1_30_300_1000_1500` followed by four neutral groups `0_0_0_1000`.

Import rejects anything other than exactly 22 parts. Failed fields still write 0 from that point onward. No range checks on import.

See Evidence entries E-0063, E-0064, E-0149–E-0165 for the full codec.