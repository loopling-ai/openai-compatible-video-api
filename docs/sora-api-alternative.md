# Sora API alternative: keep your code

OpenAI shut the Sora API down on September 24, 2026. Code written for it runs on loopling, with the same `openai` package, once three things change: the address, the key and the model.

```diff
+import os
 from openai import OpenAI

-client = OpenAI()
+client = OpenAI(base_url="https://loopling.ai/v1", api_key=os.environ["LOOPLING_API_KEY"])
 video = client.videos.create_and_poll(
-    model="sora-2",
+    model="seedance-2.5",
     prompt="A paper lantern drifting over a night harbour, slow dolly in",
     seconds="8",
     size="1280x720",
 )
```

## The whole script

You need a loopling account with one completed top-up, [a key](https://loopling.ai/developers/keys) in `LOOPLING_API_KEY`, and `pip install openai`.

```python
import os
import uuid

from openai import OpenAI

client = OpenAI(
    base_url="https://loopling.ai/v1",  # the address
    api_key=os.environ["LOOPLING_API_KEY"],  # the key
)

# 1. Submit, and poll every 5 seconds until it ends.
video = client.videos.create_and_poll(
    model="seedance-2.5",  # the model, where sora-2 was
    prompt="A paper lantern drifting over a night harbour, slow dolly in",
    seconds="8",
    size="1280x720",
    poll_interval_ms=5000,
    # One key per clip: a request the SDK sends again never makes a second one.
    extra_headers={"Idempotency-Key": str(uuid.uuid4())},
)
if video.status == "failed":
    raise SystemExit(video.error)

# 2. Download the MP4.
client.videos.download_content(video.id).write_to_file("lantern.mp4")
print("Saved lantern.mp4")
```

This is [examples/openai_sdk.py](../examples/openai_sdk.py), run with `openai` 3.76.1. In Node it is [examples/openai_sdk.mjs](../examples/openai_sdk.mjs), run with 7.82.1.

## Which model to send

`sora-2` and `sora-2-pro` answer `400` with the ids there are, and nothing is charged. Five of them, with the rest in [the price table](../README.md#video-api-pricing-per-second):

<!-- prices:start table models=seedance-2.6,seedance-2.5,kling-4.0,pixverse-v7,omni-1.2-flash -->
| Model | `model` | 480p | 720p | 1080p | 2K | 4K | Length |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Seedance 2.6 | `seedance-2.6` | – | $0.1945 | $0.4790 | – | $0.7783 | 4–30 s |
| Seedance 2.5 | `seedance-2.5` | $0.0791 | $0.1779 | $0.4378 | – | $0.7035 | 4–30 s |
| Kling 4.0 | `kling-4.0` | – | $0.1208 | $0.1809 | – | – | 4–30 s |
| PixVerse V7 | `pixverse-v7` | $0.0273 | $0.0547 | $0.1095 | $0.2053 | – | 4–60 s |
| Gemini Omni 1.2 Flash | `omni-1.2-flash` | – | $0.0535 | $0.0802 | – | $0.1605 | 3–15 s |

US dollars per second of video, pay as you go, audio included. From [`/v1/models`](https://loopling.ai/v1/models), read on December 26, 2026.
<!-- prices:end -->

## A picture as the first frame

`input_reference` takes an image file, as it did for Sora. In Node it takes a link too: `{ image_url: 'https://…' }`.

```python
video = client.videos.create_and_poll(
    model="seedance-2.5",
    prompt="The paper boat drifts across the puddle as rain begins to fall",
    seconds="8",
    size="1280x720",
    input_reference=open("first-frame.png", "rb"),
)
```

## What is different here

| In your code | Here |
| --- | --- |
| `seconds` | Any whole number in the model's own range. Sora took 4, 8, 12, 16 and 20. |
| `size` | Made as the model's nearest: `1792x1024` comes as `1920x1080`. One with none near it answers `400` with those the model has. |
| `status` | The same four words: `queued`, `in_progress`, `completed` and `failed`. |
| The link | A finished video also has `url`, which opens without a key for 7 days. |
| `variant` of a download | `thumbnail` is a JPEG still. There is no `spritesheet`. |
| Webhooks | Send `webhook_url` with each call, in `extra_body` from Python. The event is `video.generation.succeeded`, with the clip at `data.video.url`. |
| Remix, edit, extend, list | `404`, with what to use instead. |
| Characters | Not here. Send pictures of the person as `reference_image_urls`, in `extra_body` from Python. |

## What a clip costs

At the lengths Sora had, on Seedance 2.5:

<!-- prices:start ladder model=seedance-2.5 seconds=4,8,12,16,20 -->
| Clip | 480p | 720p | 1080p | 4K |
| --- | ---: | ---: | ---: | ---: |
| 4 s | $0.32 | $0.72 | $1.76 | $2.82 |
| 8 s | $0.64 | $1.43 | $3.51 | $5.63 |
| 12 s | $0.95 | $2.14 | $5.26 | $8.45 |
| 16 s | $1.27 | $2.85 | $7.01 | $11.26 |
| 20 s | $1.59 | $3.56 | $8.76 | $14.07 |

Seedance 2.5, pay as you go, audio included. From [`/v1/models`](https://loopling.ai/v1/models), read on December 26, 2026.
<!-- prices:end -->

## Questions

### Does the `openai` package still have the video calls?

Yes. The Python package prints a `DeprecationWarning` about Sora on each call, and the calls work.

### Can I keep OpenAI for the rest of my program?

Yes. Keep that client as it is, and make this one a second.

### Is a failed clip charged?

No. The price is held when you submit and given back when the clip fails. `video.error` says why.

---

Every field, and a skill that has a coding assistant move your code: [A Sora API alternative](https://loopling.ai/developers/docs/sora-alternative). The other formats: [OpenRouter](openrouter-video-generation-alternative.md) · [Replicate](replicate-alternative-for-video-generation.md) · [fal](fal-ai-alternative-for-video-generation.md).
