# fal.ai alternative for video generation: keep your code

Code written for fal's API makes its clips on loopling once two things change: the address and the key. The kit, the endpoint and the input stay as they are.

```diff
 fal.config({
-  credentials: process.env.FAL_KEY,
+  proxyUrl: { url: 'https://loopling.ai/fal', when: 'always' },
+  credentials: process.env.LOOPLING_API_KEY,
 })
```

In Python it is three variables, which the script below sets. Set them in your environment instead, and no line of code changes.

Update the kit first: `@fal-ai/client` 1.10.0 or later, `fal-client` 0.11.0 or later. An older JavaScript kit sends your loopling key to fal.

## The whole script

You need a loopling account with one completed top-up, [a key](https://loopling.ai/developers/keys) in `LOOPLING_API_KEY`, and `pip install fal-client`.

```python
import os
import uuid

# Set before the import, which reads them.
os.environ["FAL_QUEUE_RUN_HOST"] = "loopling.ai/fal"  # the address
os.environ["FAL_RUN_HOST"] = "loopling.ai/fal/run"  # the address, for the kit's other calls
os.environ["FAL_KEY"] = os.environ["LOOPLING_API_KEY"]  # the key

import fal_client
import httpx

# 1. Submit, and wait until the clip is ready.
result = fal_client.subscribe(
    "bytedance/seedance-2.5/text-to-video",
    arguments={
        "prompt": "A paper lantern drifting over a night harbour, slow dolly in",
        "duration": "8",
        "resolution": "720p",
        "aspect_ratio": "16:9",
    },
    # One key per clip: a create the kit sends again never makes a second one.
    headers={"Idempotency-Key": str(uuid.uuid4())},
)

# 2. Download the MP4.
clip = httpx.get(result["video"]["url"], follow_redirects=True)
clip.raise_for_status()
with open("lantern.mp4", "wb") as f:
    f.write(clip.content)
print("Saved lantern.mp4")
```

This is [examples/fal.py](../examples/fal.py), run with `fal-client` 1.1.1. In Node it is [examples/fal.mjs](../examples/fal.mjs), run with `@fal-ai/client` 1.11.0.

## The endpoints it keeps

| In the endpoint | Here |
| --- | --- |
| `bytedance/seedance-2.6` | `seedance-2.6` |
| `bytedance/seedance-2.6/flash` | `seedance-2.6-flash` |
| `bytedance/seedance-2.5` | `seedance-2.5` |
| `bytedance/seedance-2.5/flash` | `seedance-2.5-flash` |
| `bytedance/seedance-2.0` | `seedance-2.0` |
| `bytedance/seedance-2.0/fast` | `seedance-2.0-fast` |
| `bytedance/seedance-2.0/mini` | `seedance-2.0-mini` |
| `kling/v4.5-preview` | `kling-4.5` |
| `kling/v4` | `kling-4.0` |
| `google/gemini-omni-flash/v1.2` | `omni-1.2-flash` |
| `alibaba/happy-wan` | `happywan` |
| `alibaba/wan-3.0` | `wan-3.0` |
| `meta/muse-video-2` | `muse-video-2` |

Each ends in `text-to-video`, `image-to-video` or `reference-to-video`, with `fal-ai/` in front or without it. Our own ids work there too, as in `pixverse-v7/text-to-video` and `magi-2/text-to-video`. An endpoint we don't have answers `404` with the nearest ones, and nothing is charged.

## A picture as the first frame

It goes to `image-to-video`, in `image_url` on Seedance and in `start_image_url` on Kling. For a file on your computer, put `fal_client.encode_file("first-frame.png")` where the link is.

```python
result = fal_client.subscribe(
    "bytedance/seedance-2.5/image-to-video",
    arguments={
        "prompt": "The paper boat drifts across the puddle as rain begins to fall",
        "image_url": "https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp",
        "duration": "5",
    },
)
```

## What is different here

| In your code | Here |
| --- | --- |
| `fal.run`, `fal.stream`, `fal_client.run` | `400`. Use `subscribe`, which waits on the queue. |
| Status | The same words. A clip that failed is `COMPLETED` with an `error`, and its result answers `422`. |
| `video.url` | Opens without a key for 7 days. |
| Webhook | Gets `request_id`, `status` and `payload` once, when the clip has ended, with our signature. |
| Files | A `File` or a `Blob` in JavaScript's input is uploaded to us and kept for 7 days. Never call Python's `upload_file`: it sends the file and your loopling key to fal. |
| Refused with `422` | `image-to-video` without a picture, `num_videos` above one, `num_frames`, a frame beside references. |

## What a clip costs

Kling 4.0 costs <!-- prices:start line model=kling-4.0 -->$0.0905 a second at 720p and $0.1355 at 1080p<!-- prices:end -->, and [every other model has its own price](../README.md#video-api-pricing-per-second). A clip on Seedance 2.5:

<!-- prices:start ladder model=seedance-2.5 seconds=5,10,15 -->
| Clip | 480p | 720p | 1080p | 4K |
| --- | ---: | ---: | ---: | ---: |
| 5 s | $0.39 | $0.88 | $2.08 | $3.52 |
| 10 s | $0.78 | $1.75 | $4.15 | $7.04 |
| 15 s | $1.17 | $2.62 | $6.23 | $10.56 |

Seedance 2.5, audio included. From [`/v1/models`](https://loopling.ai/v1/models), read on January 1, 2027.
<!-- prices:end -->

## Questions

### Can I keep fal for images?

Yes. In JavaScript, make a second client with `createFalClient`. Python's kit has one address a process, so run the two apart.

### Is a failed clip charged?

No. The error says why.

---

Price beside price: [A fal alternative for Seedance](https://loopling.ai/developers/docs/fal-alternative). Every field: [fal format](https://loopling.ai/developers/docs/fal-format). The other formats: [Sora](sora-api-alternative.md) · [OpenRouter](openrouter-video-generation-alternative.md) · [Replicate](replicate-alternative-for-video-generation.md).
