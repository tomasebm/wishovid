import pytest

from wishove import planner
from wishove.brief import load_brief
from wishove.schema import Storyboard
from tests.test_schema import board

BRIEF = load_brief("briefs/lighthouse.md")


def test_refuses_models_that_dont_fit():
    with pytest.raises(ValueError, match="not an allowed model"):
        planner.plan(BRIEF, model="openai/gpt-oss-120b")


def test_messages_carry_the_brief():
    user = planner.messages(BRIEF)[1]["content"]
    assert "Shots: 6" in user and "lighthouse keeper" in user


def test_schema_is_strict():
    assert Storyboard.model_json_schema()["additionalProperties"] is False


def test_retries_with_the_error(monkeypatch):
    good = Storyboard.model_validate(board()).model_dump_json()
    answers = iter(["not json", good])
    seen = []
    monkeypatch.setattr(planner, "ask", lambda model, msgs: seen.append(len(msgs)) or next(answers))
    one_shot = BRIEF.model_copy(update={"shots": 1})
    assert planner.plan(one_shot).title == "Test"
    assert seen == [2, 4]  # second call includes the bad answer and the error


def test_gives_up_after_tries(monkeypatch):
    monkeypatch.setattr(planner, "ask", lambda model, msgs: "not json")
    with pytest.raises(RuntimeError, match="after 2 tries"):
        planner.plan(BRIEF)


def test_baseline_model_is_allowed(monkeypatch):
    monkeypatch.setattr(planner, "ask", lambda model, msgs: "not json")
    with pytest.raises(RuntimeError):  # passes the model check, fails on the fake answer
        planner.plan(BRIEF, model="anthropic/claude-opus-5.5")
