# Report outline and facts (write the report in your own words)

## 1. Problem and assumptions
- A blind user says "Color"; the camera takes one photo; we return a short sentence.
- Backend only. Voice, camera and speech are out of scope. So are traffic signals, medicine and food safety.
- The targets (under 1 s, 300 MB, 10 MB of models) are our own assumptions.

## 2. Scenarios
Clothes, socks, patterns, held items, identical containers, fruit, indicator lights, bad photos, clutter.
Untested here: socks, fruit, indicator lights, a covered lens.

## 3. Approaches tested (advantage / limitation)
- Centre crop: fast / picks up background.
- GrabCut (chosen): no model file / assumes the object is near the middle.
- u2netp: learned object mask / 724 MB peak memory.
- HSV rules (chosen): simple / fixed cutoffs, weak on pale and brown shades.
- CIEDE2000 anchors: looked better on 15 photos (7 vs 6), worse on 30 (12 vs 15).
- Gray world, Shades-of-Gray, glare filter, shade merging: no gain, left off.
- Not tested: histogram clustering, learned colour-name table.

## 4. Design decisions
- Change one stage at a time and keep it only if it helps on tune photos (see EXPERIMENTS.md).
- Quality check before colour analysis; hedge when a small HSV change alters the name.

## 5. Results
Holdout was run on the Dell laptop. The tune split below was measured on cloud Linux; the laptop total (33 of 40) matches.
| Set | Photos | Correct or hedged | Justified retake | Confidently wrong |
|---|---|---|---|---|
| Tune | 40 | 31 | 2 | 7 |
| Holdout | 17 (10 objects) | 12 | 1 | 4 |

- Holdout time per image: median 0.266 s, worst 0.425 s.
- Peak memory: 215 MB, measured on a cloud Linux machine, not the laptop.
- Model files used by default: none.
- Holdout was run once, after the code was frozen.

## 6. Holdout failures
- Dark brown door -> "Maroon."
- Coral tube -> "Red."
- Book cover (two photos) -> "Brown and grey." and "Mostly grey with some black."

## 7. Limitations
- Brown, beige, coral and maroon are easily confused.
- Warm or cool light shifts colours; correction did not help.
- Multi-coloured prints are poorly described; patterned wording is off because of false positives.
- Dark and blur thresholds rest on one tune photo each. A black object filling the frame may be called too dark.
- Small test set, one phone camera, and several accepted colour names per object.
- Some early labels were drafted by the AI assistant from the photos and then reviewed.

## 8. Improvements
- A learned colour-name model.
- A lighter saliency model or runtime.
- A white reference or calibration for white balance.
- Testing with blind users.
