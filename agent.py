"""
The core agent: a two-stage task-chaining pipeline.

    free-form text  --(Stage 1: PARSE)-->  JSON  --(Stage 2: ANALYZE)-->  analysis

Robustness features built in:
  * ask_gemini() retries on transient server errors (503) instead of crashing.
  * run_pipeline() has a "step-gate": if Stage 1 fails, Stage 2 is never run,
    so the analysis is never produced from garbage input.

The model client is created lazily so the unit tests can mock ask_gemini()
without needing a real API key or network access.
"""

import logging
import time

from google import genai

import config
import prompts

# Developer-facing log (console). This replaces the print() calls used while
# prototyping: the end user of the web app never sees these messages.
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("agent")

# Sentinel returned when a stage fails after all retries. run_pipeline() checks
# for this prefix to decide whether to continue.
ERROR_PREFIX = "ERROR:"

_client = None


def _get_client():
    """Create the Gemini client once and reuse it (lazy singleton)."""
    global _client
    if _client is None:
        _client = genai.Client(api_key=config.require_api_key())
    return _client


def ask_gemini(prompt: str) -> str:
    """
    Send one prompt to Gemini and return the text answer.

    On a transient error (e.g. 503 "high demand") the call is retried up to
    config.MAX_RETRIES times, waiting config.RETRY_WAIT_SECONDS between tries.
    If every attempt fails, a string starting with ERROR_PREFIX is returned so
    the caller can react instead of crashing.
    """
    client = _get_client()
    for attempt in range(1, config.MAX_RETRIES + 1):
        try:
            response = client.models.generate_content(
                model=config.MODEL_NAME,
                contents=prompt,
            )
            return response.text
        except Exception as error:  # noqa: BLE001 - we want to catch any API error
            log.warning("Attempt %d/%d failed: %s", attempt, config.MAX_RETRIES, error)
            if attempt < config.MAX_RETRIES:
                time.sleep(config.RETRY_WAIT_SECONDS)
    return f"{ERROR_PREFIX} The model did not respond after several attempts. Please try again later."


def parse_match_data(raw_text: str) -> str:
    """Stage 1: convert free-form match text into structured JSON (as a string)."""
    log.info("Stage 1 (parse) started.")
    prompt = prompts.PARSE_PROMPT.format(raw_text=raw_text)
    return ask_gemini(prompt)


def analyze_match(structured_data: str) -> str:
    """Stage 2: produce the tactical analysis from the structured data."""
    log.info("Stage 2 (analyze) started.")
    prompt = prompts.ANALYZE_PROMPT.format(match_data=structured_data)
    return ask_gemini(prompt)


def run_pipeline(raw_text: str) -> dict:
    """
    Run the full two-stage pipeline on free-form input.

    Returns a dict:
        {"ok": bool, "parsed": str | None, "analysis": str | None, "error": str | None}

    The step-gate: if Stage 1 fails, Stage 2 is skipped entirely.
    """
    if not raw_text or not raw_text.strip():
        return {"ok": False, "parsed": None, "analysis": None,
                "error": "No match data was provided."}

    parsed = parse_match_data(raw_text)
    if parsed.startswith(ERROR_PREFIX):
        # Step-gate: do not feed a failed parse into the analysis stage.
        log.error("Stage 1 failed; aborting before Stage 2.")
        return {"ok": False, "parsed": None, "analysis": None,
                "error": "Could not read the match data. Please try again shortly."}

    analysis = analyze_match(parsed)
    if analysis.startswith(ERROR_PREFIX):
        log.error("Stage 2 failed.")
        return {"ok": False, "parsed": parsed, "analysis": None,
                "error": "Could not produce the analysis. Please try again shortly."}

    log.info("Pipeline finished successfully.")
    return {"ok": True, "parsed": parsed, "analysis": analysis, "error": None}
