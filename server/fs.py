import os
from pathlib import Path


def get_cache_directory() -> Path:
    app_name = "simple_song_display"
    # Get cache dir from environment variable
    xdg = os.environ.get("XDG_CACHE_HOME", "")
    # fallback if the env var is not there
    base = Path(xdg) if os.path.isabs(xdg) else Path.home() / ".cache"
    cache_dir = base / app_name
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir