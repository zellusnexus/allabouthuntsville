"""The deployed base URL shared by the static sitemap, calendar and 404."""
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


def checked_base(value):
    if not isinstance(value, str):
        raise ValueError("Use an HTTPS hostname with an optional project path")
    parts = urlsplit(value)
    if (parts.scheme != "https" or not parts.hostname
            or parts.username or parts.password or parts.query or parts.fragment
            or not re.fullmatch(r"[A-Za-z0-9.-]+", parts.netloc)
            or not re.fullmatch(r"(/[-A-Za-z0-9_]+)*/?", parts.path)):
        raise ValueError("Use an HTTPS hostname with an optional project path")
    return value.rstrip("/") + "/"


BASE_URL = checked_base(json.loads((ROOT / "site.json").read_text(encoding="utf-8"))["base_url"])
