"""Central configuration. Everything env-overridable so the same code runs
on a trainee VM, a laptop, and CI without edits."""

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


def _env_bool(key: str, default: bool) -> bool:
    return os.getenv(key, str(default)).strip().lower() in {"1", "true", "yes", "on"}


def _env_int(key: str, default: int) -> int:
    try:
        return int(os.getenv(key, default))
    except (TypeError, ValueError):
        return default


@dataclass(frozen=True)
class Settings:
    headless: bool = field(default_factory=lambda: _env_bool("HEADLESS", True))
    slow_mo: int = field(default_factory=lambda: _env_int("SLOW_MO", 0))

    # 15s suits marketing sites with heavy hero images and third-party tags.
    # Do NOT raise this to paper over a bad locator — that trades a fast failure
    # for a slow one and teaches nothing.
    default_timeout: int = field(default_factory=lambda: _env_int("DEFAULT_TIMEOUT", 15_000))
    navigation_timeout: int = field(default_factory=lambda: _env_int("NAV_TIMEOUT", 30_000))

    swisscom_base_url: str = field(
        default_factory=lambda: os.getenv("SWISSCOM_BASE_URL", "https://www.swisscom.ch").rstrip("/")
    )

    # Identifies our traffic honestly. Leave it on — see Rules of Engagement.
    user_agent_suffix: str = "PlaywrightTrainingLab/1.0 (+internal-qa-training)"

    viewport_width: int = field(default_factory=lambda: _env_int("VIEWPORT_WIDTH", 1440))
    viewport_height: int = field(default_factory=lambda: _env_int("VIEWPORT_HEIGHT", 900))


SETTINGS = Settings()

# Swisscom locale routing: /{lang}/{segment}.html
SWISSCOM_LANGUAGES = ("de", "fr", "it", "en")


def swisscom_url(path: str = "residential.html", lang: str = "en") -> str:
    """Build a Swisscom URL for a given language.

    >>> swisscom_url("residential.html", "fr")
    'https://www.swisscom.ch/fr/residential.html'
    """
    if lang not in SWISSCOM_LANGUAGES:
        raise ValueError(f"Unsupported language {lang!r}; expected one of {SWISSCOM_LANGUAGES}")
    return f"{SETTINGS.swisscom_base_url}/{lang}/{path.lstrip('/')}"
