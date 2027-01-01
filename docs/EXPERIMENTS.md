# Experiments

15 labelled tune photos. Measured on a cloud Linux machine (Python 3.12), not the target laptop.
Times come from one run and include first-call start-up costs.

| Exp | ROI | Naming | Correct | Median s | Worst s |
|---|---|---|---|---|---|
| 01 | centre | hsv | 5/15 | 0.297 | 0.555 |
| 02 | centre | anchors | 5/15 | 0.135 | 0.174 |
| 03 | grabcut | hsv | 6/15 | 0.331 | 0.654 |
| 04 | grabcut | anchors | 7/15 | 0.333 | 0.623 |
| 05 | u2netp | hsv | 6/15 | 0.582 | 1.831 |
| 06 | u2netp | anchors | 6/15 | 0.571 | 0.645 |

## Rescored on 30 labelled photos (cloud Linux, Python 3.12)

| Exp | ROI | Naming | Correct |
|---|---|---|---|
| 07 | centre | hsv | 14/30 |
| 08 | centre | anchors | 12/30 |
| 09 | grabcut | hsv | 15/30 |
| 10 | grabcut | anchors | 12/30 |
| 11 | u2netp | hsv | 16/30 |
| 12 | u2netp | anchors | 12/30 |

Chosen: grabcut + hsv. The 15-photo result favouring anchors did not hold.

## M4: one change at a time (28 tune photos, grabcut + hsv, cloud Linux)

| Exp | Change | Correct | Kept |
|---|---|---|---|
| 13 | baseline | 20/28 | |
| 14 | gray world | 18/28 | no |
| 15 | damped Shades-of-Gray | 19/28 | no |
| 16 | glare filter | 20/28 | no, no gain |
| 17 | k=5 with shade merging | 19/28 | no |
| 18 | pattern wording | 20/28 | no, false "patterned" on a plain tee |
| 19 | maroon cutoff 100 | 20/28 | no, no gain |
| 20 | grey and white saturation cutoff 20 | 21/28 | yes, 1 photo gain |

Labels accept several names per object, so scores are not comparable with exp01-12.

## M5 (40 tune photos, cloud Linux)

"Wrong" means a confident wrong answer. New scoring counts hedged and justified retake answers.

| Exp | Change | Correct | Hedged correct | Justified retake | Wrong |
|---|---|---|---|---|---|
| 21 | none | 29 | 0 | 0 | 11 |
| 22 | quality gate | 29 | 0 | 2 | 9 |
| 23 | gate + hedge 10/5 (chosen) | 26 | 5 | 2 | 7 |
| 24 | gate + hedge 15/10 | 25 | 6 | 2 | 7 |
| 25 | gate + hedge 25/15 | 23 | 9 | 2 | 6 |

The dark and blur thresholds rest on one example each.
