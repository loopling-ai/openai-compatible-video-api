"""Code written for OpenRouter's video API, on loopling. Needs LOOPLING_API_KEY and `pip install requests`."""
import os
import time
import uuid

import requests

API = "https://loopling.ai/v1/videos"  # was https://openrouter.ai/api/v1/videos
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}  # was OPENROUTER_API_KEY

# 1. Submit. One Idempotency-Key per clip: the same request sent again returns the same clip.
res = requests.post(
    API,
    headers={**HEADERS, "Idempotency-Key": str(uuid.uuid4())},
    json={
        "model": "bytedance/seedance-2.5",
        "prompt": "A paper lantern drifting over a night harbour, slow dolly in",
        "duration": 5,
        "resolution": "720p",
        "aspect_ratio": "16:9",
        "generate_audio": True,
    },
)
if not res.ok:
    raise SystemExit(res.text)  # the error says which field to fix
job = res.json()
print("Submitted", job["id"])

# 2. Poll every 5 seconds
while job["status"] not in ("completed", "failed"):
    time.sleep(5)
    poll = requests.get(job["polling_url"], headers=HEADERS)
    if poll.status_code >= 429:  # on a 429 or a 5xx, read again
        continue
    poll.raise_for_status()
    job = poll.json()
if job["status"] == "failed":
    raise SystemExit(job.get("error", "The clip failed."))

# 3. Download. The link opens without a key, for 7 days.
with open("lantern.mp4", "wb") as f:
    f.write(requests.get(job["unsigned_urls"][0]).content)
print("Saved lantern.mp4")
