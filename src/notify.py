"""Discord webhook delivery.

Uses urllib rather than requests so the workflow needs no pip install on the
run path — only the tests have dependencies.
"""
import json
import urllib.error
import urllib.request

TIMEOUT_SECONDS = 15

# Discord's Cloudflare edge blocks the default "Python-urllib/3.x" agent with a
# 403 (error 1010) before the request ever reaches the API. Identifying properly
# is required, not optional.
USER_AGENT = "DiscordBot (https://github.com/Sumanthreddy-DE/plant-bot, 1.0)"


def send_discord(webhook_url: str, content: str) -> None:
    """POST a message to a Discord webhook. Raises on any non-2xx response."""
    payload = json.dumps({"content": content}).encode("utf-8")
    request = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            if not 200 <= response.status < 300:
                raise RuntimeError(f"Discord returned HTTP {response.status}")
    except urllib.error.HTTPError as e:
        # Discord puts the useful part in the body, not the status line.
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Discord webhook failed: HTTP {e.code} — {body}") from e
