"""
Central configuration for the Match Tactical Analysis Agent.

The API key is NEVER hard-coded. It is read from the environment variable
GEMINI_API_KEY (see .env.example). This keeps the secret out of the source
code and out of version control.
"""

import os

# Load variables from a local .env file if python-dotenv is installed.
# This is optional: if the package is missing we silently fall back to the
# real environment, so the unit tests still run.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# --- Model -----------------------------------------------------------------
# The Gemini model used for both pipeline stages.
# If Google retires this name, change it here only (single source of truth).
MODEL_NAME = "gemini-3.8-flash"

# --- API key ---------------------------------------------------------------
# Read the key from the environment. We do NOT crash on import so that the
# unit tests (which mock the model) can run without a real key.
API_KEY = os.environ.get("GEMINI_API_KEY", "")


def require_api_key() -> str:
    """Return the API key, or raise a clear error if it is missing."""
    if not API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Create a .env file from .env.example "
            "and put your key there, or export GEMINI_API_KEY in your shell."
        )
    return API_KEY


# --- Retry behaviour -------------------------------------------------------
# The Gemini free tier occasionally answers 503 ("high demand"). Instead of
# crashing, the agent retries a few times with a short wait.
MAX_RETRIES = 4
RETRY_WAIT_SECONDS = 5
