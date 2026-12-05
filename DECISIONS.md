# Decisions

One entry per technical choice: what we chose, why, and what we rejected.

## 1. Python 3.11, plain functions, no framework
- **Why:** anyone can read it without learning a framework first.
- **Rejected:** LangChain and other agent frameworks. They add layers this pipeline doesn't need.

## 2. For now: hosted copies of open models that fit the target PC
- **Target PC:** RX 9070 XT (16 GB VRAM), 64 GB RAM, Ryzen 9 9950X.
- **Rule:** we only use open-weight models that could run on that PC. Hosted APIs serve them until the PC is ready; then we switch to local inference with the same models, so results stay comparable.
- **Why:** work starts now instead of waiting for the hardware.
- **Rejected:** closed models (Gemini, GPT image). The free side has to be something you can run yourself.

## 3. Images: Flux2 Klein 9B on fal.ai
- **Endpoints:** `fal-ai/flux-2/klein/9b` (text → image) and `fal-ai/flux-2/klein/9b/edit` (with reference images, for consistency). About $0.01 per image.
- **Why:** open weights, ~9 GB at fp8, so it fits in 16 GB VRAM. It accepts reference images, which we need for character consistency. OpenRouter has no open image models.
- **Later:** the same model through local ComfyUI (already tested on this GPU, ~67 s per still).
- **Rejected:** SDXL. Lower prompt adherence, and consistency needs extra adapters.

## 4. Planner LLM: OpenRouter, model chosen with one flag
- **Default:** `qwen/qwen4-35b-a3b`. MoE with 3B active, ~20 GB at Q4: runs fast on 16 GB VRAM + RAM offload. It accepts images too, and supports structured output.
- **Allowed (fit the PC):** `google/gemma-4-26b-a4b-it` (fits fully in VRAM at Q4), `openai/gpt-oss-20b`, `mistralai/mistral-small-2603`.
- **Baseline:** a Claude model through the same API, to measure how much a stronger planner adds.
- **Why OpenRouter:** one OpenAI-compatible API for every model, so switching is just changing the name.
- **Rejected:** 100B+ models (e.g. gpt-oss-120b). They'd fill 80 GB of VRAM + RAM with no headroom.

## 5. One pydantic model for the storyboard
- **Why:** it checks the LLM's JSON in one place, and its JSON schema is passed to the LLM as the structured-output format.
- **Rejected:** hand-written JSON checks. More code, more bugs.

## 6. The paid side is run by hand, results copied into `benchmark/`
- **Why:** the paid service is reached through an MCP tool, not a Python API, and every paid call needs a person to approve the spend.
- **Rejected:** automating paid calls. It would spend money without a check.

## 7. Metrics: CLIP score + CLIP image similarity + blind human rating
- **Why:** one model covers both prompt fit and character consistency. A blind human rating covers what metrics miss.
- **Rejected:** a separate face-recognition model. Extra dependency for a small gain.

## 8. Tests only for pure logic
- **Why:** schema, prompt building and workflow filling are where bugs hide. GPU output is checked by eye.
- **Rejected:** GPU tests in CI. No GPU there.

## 9. No copies of the paid service's workflows or prompts
- **Why:** everything here is written from scratch. We compare against the service; we don't reproduce its material.

## 10. Brief: a markdown file with three optional `key: value` lines
- **Why:** easy to write by hand, and the same file goes to both pipelines. Parsing it takes ~10 lines.
- **Rejected:** YAML front matter (extra dependency) and JSON (unpleasant to write by hand).

## 11. Storyboard schema: few fields, fixed framing list, cross-checks
- **Why:** each field is something an image prompt needs. `framing` is a fixed list so the LLM can't make up a value. The validator checks that shots are numbered 1..n and only use declared characters, which catches common LLM mistakes before any image is paid for.
- **Rejected:** free-text shot descriptions. They can't be checked or reused in prompts.

## 12. `requirements.txt` + `.venv`
- **Why:** the simplest setup that anyone knows.
- **Rejected:** poetry/uv/pyproject packaging. Nothing here gets published as a package.

## 13. Same steps as a real paid run: batch → human pick → fix edit
- **Why:** a full paid run (Nov 2026) did casting x4 → pick → wardrobe → sheet → fix edit, and location x8 → pick → fix edit. Copying those steps (not the prompts) makes the comparison fair.
- **Rejected:** one blind command with no picks. The paid side has a human choosing at each step, so the free side gets one too.

## 14. Planner calls OpenRouter with plain `requests`
- **Why:** one POST you can read top to bottom: model, messages, JSON schema. `provider.require_parameters` sends the call only to providers that support structured output.
- **Rejected:** the OpenAI SDK pointed at OpenRouter. It works, but hides the request behind a client.

## 15. One retry, showing the model its own error
- **Why:** if the JSON fails validation, the error message goes back to the model and it tries once more. That fixes most mistakes and costs one extra call at most.
- **Rejected:** silent retries with the same prompt. They repeat the same mistake.

## 16. Schema change after the first real run: several locations, field descriptions
- **Why:** the first plan squeezed a beach, a workbench and a lamp room into one "location", and mixed clothing into `look`. Now there's a list of locations and each shot names one. The field descriptions go into the JSON schema, so the model reads them. The second run separated both correctly.

## 17. Claude baseline: `claude-opus-5-5` through Claude Code's headless mode
- **How:** `claude -p --json-schema ...` with no tools, MCP servers or skills (~3k tokens of overhead per call). The JSON comes back already checked against the schema.
- **Why:** it runs on a Claude subscription (Pro/Max), so no API key is needed. Same model, same schema, same retry, so only the model changes.
- **Rejected:** the Anthropic SDK (needs an API key) and Claude through OpenRouter (pay per token on top of the subscription).

## 18. fal.ai client: one POST to `fal.run`, references sent inline
- **How:** a POST to fal's synchronous endpoint returns the image URLs, and we download them. Reference images are sent inline as data URIs, so there's no upload step. Sizes are fixed at ~1 megapixel per aspect ratio (1344×768, 768×1344, 1024×1024), so every image costs about the same. A `.json` file next to each image records prompt, seed, references and timings, so it can be reproduced and compared.
- **Why:** same style as the planner (plain `requests`, ~40 lines). Klein 9B answers in ~1 s, so the synchronous endpoint is enough. First test: text-only and with a reference image both worked; the robot stayed the same across two scenes.
- **Rejected:** the `fal-client` package. Its queue and upload helpers aren't needed for second-long jobs.

## 19. Shot camera as parts: framing, lens in mm, height, one move
- **Why:** with free text the plan could say "medium" and "static wide" for the same shot. Separate fields with fixed choices can't contradict each other, and the image prompt can use them directly. The planner gets two rules: lens by framing (wide 24–35 mm, medium 40–50, close-up 65–85, extreme close-up 100+), and one move per shot, only with a reason.
- **Source:** the camera-language rules in [ai-filmmaking-camera-control-seedance-2-5](https://github.com/sirioberati/ai-filmmaking-camera-control-seedance-2-5/blob/main/docs/camera-language.md) (MIT), simplified. We took the vocabulary, not the code.
- **Result:** Qwen and Claude both followed the lens rule on the first run.

## 20. Casting prompt: only the character's look, no words about people or clothes
- **Why:** the first prompt said "head and shoulders, plain t-shirt" and gave a robot head on a man. A conditional "if it wears clothes" still put a man behind the robot in 2 of 4. With only the look, all 8 options came out right. Clothes come later, at the wardrobe step.
- **Seen:** a very detailed look (Maren) gives 4 near-identical faces. Good for consistency, but the pick matters little. If we need more variety later, the planner can write a shorter look.

## 21. Locations: 8 options in two calls of 4, the pick becomes version 1
- **How:** fal returns at most 4 images per call, so 8 options take two calls (`generate(..., first=5)` numbers the second batch 05–08). The prompt asks for an empty, eye-level, 28 mm wide view with no lettering. The picked option is copied to `location-v1`, and fix edits add v2, v3... through `edits.py`, which characters now use too.
- **Why:** a batch to pick from is how the paid run got its location (DECISIONS #13). The shared `edits.py` is only there because two steps use the same versioning.
- **Seen:** the beach options vary a lot; the workshop options are nearly identical. Most "gallery" options show the lighthouse top from outside, not the deck the characters stand on: "establishing view" pulls the camera out.

## 22. Consistency: Klein's own references are enough (no IP-Adapter, no LoRA)
- **Test:** the 6 lighthouse shots, text only vs with character sheets and location picks as references. With references, the beach, the workshop, the robot's design and Maren stayed the same across shots. Comparison: `benchmark/stills/lighthouse/notes.md`.
- **Rule added:** "Each character appears exactly once" when references are used. The sheet shows each character three times, and the model sometimes drew two robots. The rule fixed the shot it was tested on, but duplicates still show up in about 1 of 6 shots per run.
- **Rejected:** IP-Adapter or a character LoRA. Extra models and nodes for a problem the built-in references already solve. The remaining duplicates are better handled by re-rendering one shot.

## 23. One `run` command; progress lives in the files
- **How:** `python -m wishovid run <brief>` checks which files already exist in `outputs/<brief>-<model>/` (plan, casting, sheet, options, pick, shots), does the next missing step, and stops with the exact next command when a choice is needed (`--pick N`). `--redo N` adds a new take of shot N instead of overwriting.
- **Why:** no state file or database to keep in sync: the files are the state. Re-running is always safe, and nothing paid runs twice. The test replaces every paid call with a fake that writes files.
- **Rejected:** an interactive prompt that waits for input. You can't script it, and closing the terminal loses your place.
- **Seen:** `--redo 2` on the lighthouse shot 2 gave the same duplicate robot again. The action shows only the robot's buried head while its reference shows the whole robot, so the model draws both. A redo can't fix a mismatch like that; the plan's wording has to say what is visible.

## 24. Storyboard output: a Pillow contact sheet and one static HTML page
- **How:** `storyboard.png` puts the newest take of each shot in a numbered 3-column grid. `storyboard.html` is one file with relative image links: every shot with framing, lens, height, move, action and mood, then the character sheets and location picks. All text is HTML-escaped. `run` builds both at the end.
- **Why:** static files open anywhere (a browser, GitHub Pages) with no server. Pillow is a plain Python install.
- **Rejected:** ffmpeg for the contact sheet (an external program, and its text drawing crashed here without a font config), and a web framework or template engine for one page.

## 25. Prompt fixes: say what part of a character shows; shoot locations from inside
- **How:** a planner rule (and the `action` field description): if only part of a character is in frame, the action says which part shows and that the rest is not visible. The location prompt asks for a wide view from inside the place, where a person would stand, instead of an "establishing view".
- **Why:** lighthouse shot 2 drew the robot twice: the action showed only its buried head while its sheet shows the whole robot (#23). And 6 of 8 gallery options showed the lighthouse top from outside, because "establishing view" pulls the camera out (#21).
- **Rejected:** fixing it per shot with `--redo` or fix edits (the mismatch is in the wording, so it comes back), and a separate "visible" field in the schema (one more field for every model to fill, for a rare case).
- **Seen (lighthouse re-plan, `outputs/lighthouse-fixcheck/`):** the planner follows the rule (shot 2: "only its rusty head, one dark lens eye and one pincer hand show above the sand, the rest of its body is buried and not visible"), but both new takes of shot 2 still draw the whole robot standing next to a buried head. The full-body sheet and the full-body description beat the action. All 8 gallery options are now on the deck, but 5 have a person in them: "where a person would stand" draws one.

## 26. `partly_visible`: the image model gets only the action for a character that only partly shows
- **How:** each shot lists `partly_visible` characters (usually none). For them the planner writes what the visible part looks like (material, colour) into the action. The shot prompt sends no reference sheet and no description for them, only "only the part the action describes is in frame". Plans saved before this load with an empty list. The location prompt says "camera on its floor at eye level".
- **Why:** tested on lighthouse shot 2 (`outputs/lighthouse-fixcheck*/`). With the sheet: the whole robot next to its buried head. No sheet but the full description: the same. No sheet and no description: no duplicate, but the robot's eye came out human. Visible part described in the action: one buried robot, right in 2 of 2 takes. "Where a person would stand" put a person in 5 of 8 gallery options; "on its floor": 0 of 8, all on the deck.
- **Rejected:** guessing from the action text ("not visible"), which breaks with other wording, and a stronger "do not draw" line next to the sheet (the reference wins).

## 27. Benchmark runs: one shared Claude plan, one take per shot, JPG copies in `benchmark/runs/`
- **How:** 3 briefs (one character: night baker; two characters: lighthouse; product: copper kettle), planned once with the Claude baseline; both sides render that same `plan.json`. The free side runs `run --out outputs/bench/<brief>`; the agent made the picks. Only take 1 of each shot counts, flaws included. Shots are copied as JPG (quality 92) to `benchmark/runs/<brief>/free/`, with `stats.json` (images, cost at ~$0.01 each, inference seconds).
- **Why:** a shared plan means only image generation differs. Redoing bad takes on one side would hide its failure rate. PNGs were 28 MB for 18 shots; JPGs are 4 MB.
- **Rejected:** the open planner for the shared plan (it packs several actions into one shot, see `benchmark/planner/`), and best-of-N takes.

## 28. Metrics: CLIP ViT-L/14 through `transformers`, on the CPU
- **How:** `python -m wishovid.metrics benchmark/`. `clip_score` = 100 x cosine(shot, action text), 0 if negative; the action is cut at CLIP's 77 tokens. `char_sim` = cosine between the shot and the sheet (`<side>/refs/<name>.jpg`) of each character fully in it; partly visible characters are skipped. One row per shot in `benchmark/results.csv`.
- **Why:** ViT-L/14 is the usual model for CLIP score. 18-36 images take a minute on the CPU, so no GPU setup. Each side is compared against its own sheet, which measures how well it keeps the cast it made.
- **Limits:** whole-image embeddings mix character, place and style, so `char_sim` is rough with two characters in a shot. The kettle (a product, no full character) gets no consistency number.
- **Rejected:** open_clip (more dependencies for the same model) and pairwise similarity between shots (the shared location inflates it).

## 29. Rating page: one generated static HTML file, pairs embedded
- **How:** `python -m wishovid.rating benchmark/` writes `benchmark/rate.html` with every shot that has both sides, left/right and order random. Clicks store the winning side's name (free/paid/tie) in localStorage; "Download ratings" saves `ratings.json`, which goes in `benchmark/`.
- **Why:** browsers block reading local JSON from `file://`, so the data is inside the page; it opens offline with a double-click. Storing side names keeps the result independent of the order shown.
- **Rejected:** a local server or a form backend, for one rater and 18 pairs.
