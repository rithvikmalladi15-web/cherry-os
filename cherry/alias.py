"""Email aliases: you+site-xxxx@example.com, remembered so you can tell who leaked it."""
import json
import os
import re
import secrets
from pathlib import Path

STORE = Path.home() / ".config/cherry/aliases.json"


def make(email, site):
    user, _, domain = email.strip().partition("@")
    if not user or "." not in domain or " " in email.strip():
        raise ValueError("Enter your full email address.")
    tag = re.sub(r"[^a-z0-9]+", "", site.lower())[:20]
    if not tag:
        raise ValueError("Enter the site's name.")
    return "%s+%s-%s@%s" % (user.split("+")[0], tag, secrets.token_hex(2), domain)


def load(path=STORE):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return []


def save(items, path=STORE):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as out:
        json.dump(items, out, indent=1)
