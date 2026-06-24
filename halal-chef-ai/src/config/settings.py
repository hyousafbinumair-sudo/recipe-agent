"""
src/config/settings.py

Loads environment variables from the .env file and validates API keys.
"""
import os
from pathlib import Path
from dotenv import load_dotenv
import warnings

# Define the project root directory (halal-chef-ai)
BASE_DIR = Path(__file__).resolve().parent.parent.parent
env_path = BASE_DIR / ".env"

# Use override=True so that variables in .env take precedence over existing shell variables
load_dotenv(dotenv_path=env_path, override=True)


# ── Hugging Face API Token ─────────────────────────────────────────────────────
HF_TOKEN: str = os.getenv("HF_TOKEN", "")

_HF_PLACEHOLDER = "your_hf_token_here"

if not HF_TOKEN or HF_TOKEN == _HF_PLACEHOLDER:
    raise EnvironmentError(
        "\n\n"
        "❌  HF_TOKEN is missing or has not been set.\n"
        "    Please follow these steps:\n"
        "    1. Go to https://huggingface.co and sign up FREE (Gmail works!).\n"
        "    2. Click your profile → Settings → Access Tokens.\n"
        "    3. Click 'New Token', name it anything, Role = Read, click Create.\n"
        "    4. Copy the token (starts with hf_...).\n"
        "    5. Open the .env file and set: HF_TOKEN=hf_your_token_here\n"
        "    6. Restart the app with: streamlit run app.py\n"
    )

# ── Unsplash API Key ───────────────────────────────────────────────────────────
UNSPLASH_ACCESS_KEY: str = os.getenv("UNSPLASH_ACCESS_KEY", "")

_UNSPLASH_PLACEHOLDER = "your_unsplash_access_key_here"

if not UNSPLASH_ACCESS_KEY or UNSPLASH_ACCESS_KEY == _UNSPLASH_PLACEHOLDER:
    warnings.warn(
        "\n\n"
        "⚠️  UNSPLASH_ACCESS_KEY is missing or has not been set.\n"
        "    Recipe images will be skipped gracefully.\n"
        "    To enable images, visit https://unsplash.com/developers,\n"
        "    create an application, and add your Access Key to the .env file.\n",
        UserWarning,
        stacklevel=2,
    )
    UNSPLASH_ACCESS_KEY = ""  # Normalise to empty string for downstream checks
