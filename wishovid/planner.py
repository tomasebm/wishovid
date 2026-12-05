"""Brief -> Storyboard, using an open model on OpenRouter (or Claude, as a baseline).

Try it:  python -m wishovid.planner briefs/lighthouse.md [--model claude-opus-5-5]
"""
import argparse
import json
import os
import subprocess
from pathlib import Path

import requests
from dotenv import load_dotenv
from pydantic import ValidationError

from wishovid.brief import Brief, load_brief
from wishovid.schema import Storyboard

URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "qwen/qwen4-35b-a3b"
# Open models that fit the target PC (DECISIONS #4).
ALLOWED = {DEFAULT_MODEL, "google/gemma-4-26b-a4b-it", "openai/gpt-oss-20b", "mistralai/mistral-small-2603"}
# Closed model, only to measure how much a stronger planner adds (DECISIONS #4).
# Runs through Claude Code's headless mode, so it uses your Claude plan, not an API key (DECISIONS #17).
BASELINE = {"claude-opus-5-5"}

SYSTEM = """You plan storyboards for short films. Return only the JSON the schema asks for.
Rules:
- Exactly the number of shots asked for, numbered from 1.
- Describe each character once, in enough detail to draw them the same way in every shot.
- One location per distinct place in the story. Each location description is the empty place: no people in it.
- Each shot's action says who does what. How someone looks is not an action.
- If only part of a character is in frame (buried, hidden, cut off by the framing), the action says which part shows, what that part looks like (material, colour), and that the rest is not visible. The character goes in partly_visible: the image model gets only the action for them.
- Only use the character names you declared.
- No readable text anywhere: no signs with lettering, no captions, no logos.
- Lens by framing: wide 24-35 mm, medium 40-50 mm, close-up 65-85 mm, extreme close-up 100 mm or more.
- One camera move per shot, and only with a reason (push in for a realisation, pull out for a reveal); otherwise static."""


def messages(brief: Brief) -> list[dict]:
    user = (f"Title: {brief.title}\nShots: {brief.shots}\nAspect ratio: {brief.aspect}\n"
            f"Look: {brief.look or 'your choice'}\n\nIdea: {brief.idea}")
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]


def ask(model: str, msgs: list[dict]) -> str:
    if model in BASELINE:
        return ask_claude_code(model, msgs)
    load_dotenv()
    response = requests.post(URL, timeout=300, headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"}, json={
        "model": model,
        "messages": msgs,
        "response_format": {"type": "json_schema", "json_schema": {
            "name": "storyboard", "strict": True, "schema": Storyboard.model_json_schema()}},
        "provider": {"require_parameters": True},  # only providers that support structured output
    })
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def ask_claude_code(model: str, msgs: list[dict]) -> str:
    # The CLI takes one prompt, so earlier turns (a failed answer + the error) are written into it.
    prompt = "\n\n".join(f"[{m['role']}]\n{m['content']}" for m in msgs[1:])
    result = subprocess.run(
        ["claude", "-p", "--model", model, "--output-format", "json",
         "--system-prompt", msgs[0]["content"], "--json-schema", json.dumps(Storyboard.model_json_schema()),
         # No tools, MCP servers or skills: a plain model call with ~3k tokens of overhead.
         "--tools", "", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence"],
        input=prompt, capture_output=True, text=True, encoding="utf-8", timeout=600, check=True)
    reply = json.loads(result.stdout)
    if reply["is_error"]:
        raise RuntimeError(f"claude -p failed: {reply.get('result')}")
    return json.dumps(reply["structured_output"])


def plan(brief: Brief, model: str = DEFAULT_MODEL, tries: int = 2) -> Storyboard:
    if model not in ALLOWED | BASELINE:
        raise ValueError(f"{model} is not an allowed model: {sorted(ALLOWED | BASELINE)}")
    msgs = messages(brief)
    for _ in range(tries):
        answer = ask(model, msgs)
        try:
            board = Storyboard.model_validate_json(answer)
            if len(board.shots) != brief.shots:
                raise ValueError(f"asked for {brief.shots} shots, got {len(board.shots)}")
            return board
        except (ValidationError, ValueError) as e:
            error = e  # Python clears `e` after the except block
            # Show the model its mistake and let it try again.
            msgs += [{"role": "assistant", "content": answer},
                     {"role": "user", "content": f"That JSON is wrong: {error}. Return the corrected JSON."}]
    raise RuntimeError(f"no valid storyboard after {tries} tries: {error}")


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("brief")
    args.add_argument("--model", default=DEFAULT_MODEL)
    args = args.parse_args()
    path, model = Path(args.brief), args.model
    board = plan(load_brief(path), model)
    out = Path("outputs") / path.stem / f"plan-{model.replace('/', '_')}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(board.model_dump_json(indent=2), encoding="utf-8")
    print(json.dumps(board.model_dump(), indent=2))
    print("saved", out)
