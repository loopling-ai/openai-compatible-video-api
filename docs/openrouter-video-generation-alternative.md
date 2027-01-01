# OpenRouter alternative for video generation: change two lines

Code written for OpenRouter's video API runs on loopling once two lines change: the address and the key. The model's id, the fields and the polling stay as they are.

```diff
-curl https://openrouter.ai/api/v1/videos \
-  -H "Authorization: Bearer $OPENROUTER_API_KEY" \
+curl https://loopling.ai/v1/videos \
+  -H "Authorization: Bearer $LOOPLING_API_KEY" \
   -H "Content-Type: application/json" \
   -d '{"model": "bytedance/seedance-2.5", "prompt": "A paper lantern drifting over a night harbour", "duration": 5}'
```

## The whole script

You need a loopling account with one completed top-up, [a key](https://loopling.ai/developers/keys) in `LOOPLING_API_KEY`, and `pip install requests`.

```python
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
```

This is [examples/openrouter.py](../examples/openrouter.py). With curl and jq it is [examples/openrouter.sh](../examples/openrouter.sh).

## The model ids it keeps

| In your code | In our answer |
| --- | --- |
| `bytedance/seedance-2.6` | `seedance-2.6` |
| `bytedance/seedance-2.6-flash` | `seedance-2.6-flash` |
| `bytedance/seedance-2.5` | `seedance-2.5` |
| `bytedance/seedance-2.5-flash` | `seedance-2.5-flash` |
| `bytedance/seedance-2.0` | `seedance-2.0` |
| `bytedance/seedance-2.0-fast` | `seedance-2.0-fast` |
| `bytedance/seedance-2.0-mini` | `seedance-2.0-mini` |
| `alibaba/happywan` | `happywan` |
| `alibaba/wan-3.0` | `wan-3.0` |
| `google/gemini-omni-1.2-flash` | `omni-1.2-flash` |
| `meta/muse-video-2` | `muse-video-2` |

`kling-4.5`, `kling-4.0`, `pixverse-v7` and `magi-2` take the same request. None of the four was in [OpenRouter's list of video models](https://openrouter.ai/api/v1/videos/models) on December 25, 2026. An id we don't have answers `400` with those there are, and nothing is charged.

## A picture as the first frame

It goes in `frame_images`, as on OpenRouter. A second picture, with `last_frame`, is the one the clip ends on. `input_references` beside them is refused: send one or the other.

```json
{
  "model": "bytedance/seedance-2.5",
  "prompt": "The paper boat drifts across the puddle as rain begins to fall",
  "frame_images": [
    {"type": "image_url", "frame_type": "first_frame", "image_url": {"url": "https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp"}}
  ]
}
```

## What is different here

| What | On OpenRouter | Here |
| --- | --- | --- |
| A waiting job | `pending` | `in_progress` |
| A job cancelled, or out of time | `cancelled`, `expired` | `failed` |
| The link in `unsigned_urls` | Needs your key | Needs no key |
| Where the result is sent | `callback_url` | `webhook_url` |
| The event for a finished clip | `video.generation.completed`, the link in `data.unsigned_urls` | `video.generation.succeeded`, the link in `data.video.url` |

## What a clip costs

`usage.cost` in a finished job says what it cost, in US dollars. A clip on Seedance 2.5, and [every other model](../README.md#video-api-pricing-per-second):

<!-- prices:start ladder model=seedance-2.5 seconds=5,10,15 -->
| Clip | 480p | 720p | 1080p | 4K |
| --- | ---: | ---: | ---: | ---: |
| 5 s | $0.39 | $0.88 | $2.08 | $3.52 |
| 10 s | $0.78 | $1.75 | $4.15 | $7.04 |
| 15 s | $1.17 | $2.62 | $6.23 | $10.56 |

Seedance 2.5, audio included. From [`/v1/models`](https://loopling.ai/v1/models), read on January 1, 2027.
<!-- prices:end -->

## Questions

### Can I keep OpenRouter for my chat models?

Yes. Change the address and the key of the video request alone.

### Is there a fee on top of the price?

No. A top-up has no fee, and a clip that fails costs nothing.

---

Price beside price: [An OpenRouter alternative for video generation](https://loopling.ai/developers/docs/openrouter-alternative). The other formats: [Sora](sora-api-alternative.md) · [Replicate](replicate-alternative-for-video-generation.md) · [fal](fal-ai-alternative-for-video-generation.md).
