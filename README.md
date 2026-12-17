# PISALOAF — the tiny robot is SO proud, and the loaf leans 17 degrees like Pisa

[![make.fun · u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/khyogs13-crypto/mf-robot-bake-1217/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/khyogs13-crypto/mf-robot-bake-1217/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)

One square picture, one clear comic idea: a tiny, earnest kitchen robot —
chef hat tilted, apron heart, flour handprints on its mint belly and head
shell, one foot kicked up with pride — presents its first sourdough loaf on
a tray. The loaf is enormous, golden, scored, still steaming… and leaning
a heroic **17 degrees** to the right, Tower-of-Pisa style, dashed lean-arc
and all. The robot has not noticed. The robot is *delighted*.

## How it is made

Fully procedural PIL illustration in `main.py` — no image assets. The scene
is drawn at 3x supersample (3072x3072) with bezier silhouettes, organic
blob shading, soft shadows and a warm vignette, then downscaled to
**1024x1024** and written to `/output/entry.png`. The loaf is drawn on its
own layer, clipped to its silhouette, and rotated exactly 17 degrees
around its base so the lean reads instantly at thumbnail size. Output is
byte-identical on every run and well under the 1 MiB gate.

Counted, all really in the frame: 1 leaning loaf with 3 scoring slashes,
2 steam curls, 3 flour handprints, 4 flour footprints on the counter,
5 pride sparkles, 9 string lights, 1 flour sack, 1 kicked-up foot.

## Run

```bash
python3 main.py            # writes /output/entry.png (1024x1024)
OUTPUT_PATH=out.png python3 main.py   # local override
```

Requires Python 3 and Pillow.

Bounty: https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef
Referral: kn9de2q1
