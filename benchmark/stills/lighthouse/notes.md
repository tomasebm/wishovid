# Shot stills, text only (no reference images yet)

Flux2 Klein 9B on fal, 1344×768, one take per shot, ~$0.01 each. Left to right, top to bottom = shots 1–6.

**From the Claude plan:** ![](sheet-claude-opus-5-5.jpg)

**From the Qwen plan:** ![](sheet-qwen_qwen4-35b-a3b.jpg)

| | Claude plan | Qwen plan |
|---|---|---|
| Maren the same in every shot | Yes (coat, hair, sweater) | Yes |
| Robot the same in every shot | Mostly; shots 2 and 4 show **two** robots | No: the design changes from shot to shot |
| Workshop the same across shots | Yes (shots 4–5) | Yes (shots 3–4) |
| Framing followed | Yes | No when the action is long (shot 4 asks for an extreme close-up and gets a medium) |
| Other | | Shot 2: the robot wears Maren's coat (traits bleeding from one character to another) |

**Takeaway:** a detailed text description keeps a human consistent, but not an invented object like the robot, which drifts and gets duplicated. That's what the reference images in #8–#10 are for. Shorter actions (Claude's plan) also give better framing.

## With reference images (#10)

Same Claude plan, now with the character sheets and location picks as Klein references (up to 4 per shot). Top: text only. Bottom: with references.

![](text-vs-refs.jpg)

| | Text only | With references |
|---|---|---|
| Same beach in shots 1–3 | No: three different beaches | Yes: same horizon and island lighthouse |
| Robot keeps one design | Mostly | Yes: same head, eyes and antenna in every shot |
| Maren | Consistent | Consistent, and matches her sheet |
| Duplicated robot | Shots 2 and 4 | 1 of 6 per run: shot 4 in the first run; with the "appears exactly once" rule, shot 4 is fixed and shot 2 shows two |

**Decision:** Klein's built-in references are enough; no IP-Adapter or LoRA. Duplicates still happen in about 1 of 6 shots, so a second take of a bad shot (or a human pick between takes) is the fix, as in the paid pipeline.
