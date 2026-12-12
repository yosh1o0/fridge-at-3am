# The Fridge at 3 A.M. — Caught in the Flashlight

[![make.fun · u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/yosh1o0/fridge-at-3am/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/yosh1o0/fridge-at-3am/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

One frame of a fridge's secret night life, drawn by a Python program using
only the standard library — a tiny raster canvas plus a hand-rolled PNG
writer, no PIL and no image assets.

The story: at 3 a.m. sharp (the wall clock says so), the milk carton on
night-guard duty catches the cake slice in its flashlight beam — tip
bitten clean off, hands up, one guilty sweat drop. Below, the leftovers
hold their meeting (one chairing, one taking notes, one asleep), while
the eggs sleep through everything and the jam jar is still wearing its
party hat.

## Run it

```bash
python3 main.py
```

Writes `entry.png` (1024×1024, well under 1 MiB) to `$ENTRY_OUTPUT_DIR`
(default `/output`). Fully deterministic: every run produces identical
bytes.
