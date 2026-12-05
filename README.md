# Wishovid

*Wish over video:* from an idea to a film. Storyboard first, video next.

An open-source storyboard pipeline that runs on one consumer AMD GPU: idea → shot plan → consistent stills.
It is benchmarked side by side against a paid commercial pipeline: what do you get for free?

## Results so far (free vs paid; blind rating pending)
Three briefs, one shared shot plan, one take per shot, no cherry-picking ([DECISIONS #27](DECISIONS.md)).

**The lighthouse robot** (two characters)
Free:
![lighthouse free](benchmark/runs/lighthouse/free/storyboard.jpg)
Paid:
![lighthouse paid](benchmark/runs/lighthouse/paid/storyboard.jpg)

**The night baker** (one character)
Free:
![night baker free](benchmark/runs/night-baker/free/storyboard.jpg)
Paid:
![night baker paid](benchmark/runs/night-baker/paid/storyboard.jpg)

**The copper kettle** (product)
Free:
![copper kettle free](benchmark/runs/copper-kettle/free/storyboard.jpg)
Paid:
![copper kettle paid](benchmark/runs/copper-kettle/paid/storyboard.jpg)

| Brief | Side | CLIP score (shot vs text) | Character vs its sheet | Cost | Model time |
|---|---|---|---|---|---|
| Lighthouse | free | 26.4 | 0.61 | $0.40 (40 images) | 28 s |
| Night baker | free | 26.1 | 0.69 | $0.19 (19 images) | 15 s |
| Copper kettle | free | 27.5 | n/a (hands only) | $0.19 (19 images) | 13 s |
| Lighthouse | paid | 26.6 | 0.67 | 63.24 credits (77 images, all three briefs) | ~28 min wall, all three briefs |
| Night baker | paid | 29.4 | 0.64 | (in the total above) | (in the total above) |
| Copper kettle | paid | 28.4 | n/a (hands only) | (in the total above) | (in the total above) |

Cost counts every image of a run (casting, sheets, location options, shots) on fal.ai's Flux2 Klein 9B. Model time is inference only, without queueing or picks. The paid side ran as one job for all three briefs on a Plus subscription: its cost is credits for every image (casting, outfits, sheets, 40 location options, 18 shots), and its time is wall clock from brief to last shot, picks and reviews included, so it is not comparable to free model time. Metrics: [DECISIONS #28](DECISIONS.md); per shot in [benchmark/results.csv](benchmark/results.csv). The blind side-by-side rating ([DECISIONS #29](DECISIONS.md)) is open in `benchmark/rate.html`; its results land here when done.

**Where free loses so far:**
- **Small non-human characters drift.** The lighthouse robot changes design between shots (two antennae in shot 2), and shot 3 reads as two robot heads. It scores lowest (CLIP 21.2).
- **Faces drift a little** across the baker's shots, but he stays recognisable (0.69 vs his sheet).
- **Subtle changes get lost.** Kettle shots 1 and 2 ("the light comes up") came out almost the same.
- **Where paid stumbles too:** the half-buried robot in lighthouse shot 2 got no sheet (partly visible, [DECISIONS #26](DECISIONS.md)) and came out rust-orange, while the sheet robot in shots 3–6 is teal and copper. The paid baker matches his sheet less closely than the free one (0.64 vs 0.69).
- **What holds up:** locations and light stay the same across shots, the product keeps its shape, and partly visible characters work since [DECISIONS #26](DECISIONS.md).

**Status:** in progress. Tasks are in [Issues](../../issues), and every technical choice is explained in [DECISIONS.md](DECISIONS.md).

## Setup
```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
copy .env.example .env      # then add your keys
.venv\Scripts\python -m pytest -q
```

## Brief format
One markdown file per idea in `briefs/`. Example: [briefs/lighthouse.md](briefs/lighthouse.md).
```
# Title
aspect: 16:9        # 16:9, 9:16 or 1:1 (default 16:9)
shots: 6            # 1–12 (default 6)
look: 35mm film, overcast light

The idea in plain words: who, where, what happens.
```

## Run
```
python -m wishovid run briefs/lighthouse.md [--model claude-opus-5-5]
```
It plans, casts, makes locations and renders shots, and stops whenever you need to choose. It prints what to look at and the next command (`--pick N`). Run it again to continue; finished steps are skipped. `--redo N` makes a new take of shot N. `--out DIR` picks the run folder. Output: `outputs/<brief>-<model>/`, with `storyboard.html` (every shot with its camera and action, plus the characters and locations) and `storyboard.png` (contact sheet). Both use the newest take of each shot.
