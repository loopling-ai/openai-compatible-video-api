# Replicate alternative for video generation: keep your code

Code written for Replicate's API makes its clips on loopling once two lines change: the address and the key. The kit, the model's name and the input stay as they are.

```diff
 const replicate = new Replicate({
-  auth: process.env.REPLICATE_API_TOKEN,
+  baseUrl: 'https://loopling.ai/v1',
+  auth: process.env.LOOPLING_API_KEY,
 })
```

In Python no line of code has to change. The kit reads both from the environment:

```bash
export REPLICATE_BASE_URL="https://loopling.ai/v1"
export REPLICATE_API_TOKEN="$LOOPLING_API_KEY"
```

## The whole script

You need a loopling account with one completed top-up, [a key](https://loopling.ai/developers/keys) in `LOOPLING_API_KEY`, and `pip install replicate`. This script names the address and the key itself:

```python
import os

import replicate

client = replicate.Client(
    base_url="https://loopling.ai/v1",  # the address
    api_token=os.environ["LOOPLING_API_KEY"],  # the key
)

# 1. Submit, and wait until the clip is ready.
output = client.run(
    "bytedance/seedance-2.5",
    input={
        "prompt": "A paper lantern drifting over a night harbour, slow dolly in",
        "duration": 8,
        "resolution": "720p",
        "aspect_ratio": "16:9",
    },
)

# 2. Download the MP4.
with open("lantern.mp4", "wb") as f:
    f.write(output.read())
print("Saved lantern.mp4")
```

This is [examples/replicate_sdk.py](../examples/replicate_sdk.py), run with `replicate` 1.0.7; any 1.x from 1.0.1 on works. In Node it is [examples/replicate.mjs](../examples/replicate.mjs), run with 1.4.0; any 1.x works.

## The model names it keeps

| In your code | Here |
| --- | --- |
| `bytedance/seedance-2.6` | `seedance-2.6` |
| `bytedance/seedance-2.6-flash` | `seedance-2.6-flash` |
| `bytedance/seedance-2.5` | `seedance-2.5` |
| `bytedance/seedance-2.0` | `seedance-2.0` |
| `bytedance/seedance-2.0-fast` | `seedance-2.0-fast` |
| `bytedance/seedance-2.0-mini` | `seedance-2.0-mini` |
| `kwaivgi/kling-v4.5-preview` | `kling-4.5` |
| `kwaivgi/kling-v4.0` | `kling-4.0` |
| `pixverse/pixverse-v7` | `pixverse-v7` |
| `google/gemini-omni-1.2-flash` | `omni-1.2-flash` |
| `alibaba/happywan` | `happywan` |
| `alibaba/wan-3` | `wan-3.0` |

Our other models go by their ids with any word in front, as `loopling/magi-2` does. A name we don't have answers `404` with the nearest ones, and nothing is charged.

## A picture as the first frame

It goes in `image` on Seedance and in `start_image` on Kling. A file works too, as `open("first-frame.png", "rb")`: the kit uploads it to us, and we keep it for 7 days from its last use.

```python
output = client.run(
    "bytedance/seedance-2.5",
    input={
        "prompt": "The paper boat drifts across the puddle as rain begins to fall",
        "image": "https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp",
        "duration": 5,
    },
)
```

## What is different here

| In your code | Here |
| --- | --- |
| `Prefer: wait` | Every create answers `starting` at once. `run()` polls until the clip is ready. |
| `status` | The same words: `starting`, `processing`, `succeeded`, `failed` and `canceled`. |
| `output` | One link. It opens without a key for 7 days. |
| `webhook` | Gets the whole prediction once, when it has ended, with our signature. A `webhook_events_filter` without `completed` sends nothing. |
| `stream()` | Use `run()`. Python's `stream()` is refused. JavaScript's makes the clip, charges it, and then throws. |
| Refused with `422` | A version id without a name, `num_outputs` above one, `duration: -1`, a frame beside references. |
| Not at this address | Images, trainings and deployments. |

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

### Can one call make two clips?

In Node it can: when the connection breaks, the kit sends a create again, up to five times. [examples/replicate.mjs](../examples/replicate.mjs) gives each create an `Idempotency-Key`, and a repeat returns the same clip. Python's 1.x sends a create once.

### Can I keep Replicate for my other models?

Yes. Keep that client for them, and make this one a second.

### Is a failed clip charged?

No. `run()` raises an error that says why.

---

Price beside price: [A Replicate alternative](https://loopling.ai/developers/docs/replicate-alternative). Every field: [Replicate format](https://loopling.ai/developers/docs/replicate-format). The other formats: [Sora](sora-api-alternative.md) · [OpenRouter](openrouter-video-generation-alternative.md) · [fal](fal-ai-alternative-for-video-generation.md).
