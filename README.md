# Wishovid

*Wish over video:* from an idea to a film. Storyboard first, video next.

An open-source storyboard pipeline that runs on one consumer AMD GPU: idea → shot plan → consistent stills.
It is benchmarked side by side against a paid commercial pipeline: what do you get for free?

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
