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
