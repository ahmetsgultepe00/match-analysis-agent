"""
Offline tests for the pipeline logic.

These tests mock the LLM call (agent.ask_gemini) so they run instantly with no
API key and no network. They verify the parts WE engineered: the step-gate,
the error handling, and the empty-input guard. (The quality of the model's
prose is evaluated separately, by hand, with real matches.)

Run from the project root:
    python -m pytest -q          # if pytest is installed
    python tests/test_pipeline.py   # plain-Python fallback (no pytest needed)
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import agent  # noqa: E402


def test_successful_pipeline():
    """Both stages succeed -> ok=True and analysis is returned."""
    calls = {"n": 0}

    def fake(prompt):
        calls["n"] += 1
        if calls["n"] == 1:
            return '{"ev_sahibi": "A", "deplasman": "B", "skor": "1-0"}'  # parse
        return "## Oyuna Hükmeden Takım\nA takımı üstündü."                # analyze

    agent.ask_gemini = fake
    result = agent.run_pipeline("A 1-0 B")
    assert result["ok"] is True
    assert "Hükmeden" in result["analysis"]
    assert calls["n"] == 2  # both stages ran


def test_step_gate_blocks_stage_two():
    """If Stage 1 fails, Stage 2 must NOT run (step-gate)."""
    calls = {"n": 0}

    def fake(prompt):
        calls["n"] += 1
        return f"{agent.ERROR_PREFIX} model down"  # parse fails

    agent.ask_gemini = fake
    result = agent.run_pipeline("whatever")
    assert result["ok"] is False
    assert result["analysis"] is None
    assert calls["n"] == 1  # Stage 2 was skipped


def test_empty_input_guard():
    """Empty input is rejected before any model call."""
    calls = {"n": 0}

    def fake(prompt):
        calls["n"] += 1
        return "should not be called"

    agent.ask_gemini = fake
    result = agent.run_pipeline("   ")
    assert result["ok"] is False
    assert calls["n"] == 0  # no model call at all


def _run_all():
    passed = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS  {name}")
            passed += 1
    print(f"\n{passed} test(s) passed.")


if __name__ == "__main__":
    _run_all()
