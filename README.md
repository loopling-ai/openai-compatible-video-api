# OpenAI-compatible video API

loopling takes video calls written for OpenAI (Sora), OpenRouter, Replicate, fal and the Seedance API. Keep the code you have: change the address and the key, and from Sora the model too. It then makes video, with sound, on Seedance 2.6, 2.5 and 2.0, Kling 4.5 and 4.0, Wan 3.0, HappyWan, PixVerse V7, Gemini Omni 1.2 Flash, Muse Video 2 or MAGI.

| Code written for | Address | Key | Model's name | Page |
| --- | --- | --- | --- | --- |
| OpenAI (Sora) | `https://loopling.ai/v1` as the SDK's base URL | `LOOPLING_API_KEY` where `OPENAI_API_KEY` was | `seedance-2.5` where `sora-2` was | [From Sora](docs/sora-api-alternative.md) |
| OpenRouter | `https://loopling.ai/v1/videos` where `https://openrouter.ai/api/v1/videos` was | `LOOPLING_API_KEY` where `OPENROUTER_API_KEY` was | Keep it: `bytedance/seedance-2.5` works | [From OpenRouter](docs/openrouter-video-generation-alternative.md) |
| Replicate | `https://loopling.ai/v1` as the kit's base URL | `LOOPLING_API_KEY` where `REPLICATE_API_TOKEN` was | Keep it: `bytedance/seedance-2.5` works | [From Replicate](docs/replicate-alternative-for-video-generation.md) |
| fal | `https://loopling.ai/fal` as the kit's proxy URL | `LOOPLING_API_KEY` where `FAL_KEY` was | Keep it: `bytedance/seedance-2.5/text-to-video` works | [From fal](docs/fal-ai-alternative-for-video-generation.md) |
| The Seedance API | `https://loopling.ai/api/v3` as the base URL | `LOOPLING_API_KEY` where yours was | Keep it: `seedance-2-5-260628` works | [Below](#from-the-seedance-api-two-lines) |

A clip on Seedance 2.5, 8 seconds at 720p with sound, costs <!-- prices:start cost model=seedance-2.5 resolution=720p seconds=8 -->$1.40<!-- prices:end -->.

[Get a key](https://loopling.ai/developers/keys) · [Every price](https://loopling.ai/developers/pricing) · [Every model id, as JSON](https://loopling.ai/v1/videos/models) · [API docs](https://loopling.ai/developers/docs/create-video-generation)

## From the Sora API: keep the OpenAI SDK

OpenAI [shut the Sora API down](https://developers.openai.com/api/docs/deprecations) on September 24, 2026. The `openai` package still has its video calls, and they work here:

```diff
+import os
 from openai import OpenAI

-client = OpenAI()
+client = OpenAI(
+    base_url="https://loopling.ai/v1",
+    api_key=os.environ["LOOPLING_API_KEY"],
+)

 video = client.videos.create_and_poll(
-    model="sora-2",
+    model="seedance-2.5",
     prompt="A paper lantern drifting over a night harbour, slow dolly in",
     seconds="8",
     size="1280x720",
 )
 client.videos.download_content(video.id).write_to_file("lantern.mp4")
```

The whole script: [examples/openai_sdk.py](examples/openai_sdk.py) in Python, [examples/openai_sdk.mjs](examples/openai_sdk.mjs) in Node. A first frame, sizes, webhooks and the other models: [Sora API alternative](docs/sora-api-alternative.md).

## From OpenRouter: two lines

```diff
-curl https://openrouter.ai/api/v1/videos \
-  -H "Authorization: Bearer $OPENROUTER_API_KEY" \
+curl https://loopling.ai/v1/videos \
+  -H "Authorization: Bearer $LOOPLING_API_KEY" \
   -H "Content-Type: application/json" \
   -d '{
     "model": "bytedance/seedance-2.5",
     "prompt": "A paper lantern drifting over a night harbour, slow dolly in",
     "duration": 5,
     "resolution": "720p",
     "aspect_ratio": "16:9",
     "generate_audio": true
   }'
```

`model`, `duration`, `resolution`, `size`, `aspect_ratio`, `frame_images`, `input_references` and `generate_audio` stay as they are. Submit, poll and download: [examples/openrouter.py](examples/openrouter.py) in Python, [examples/openrouter.sh](examples/openrouter.sh) with curl. Every id it keeps, and what is different: [OpenRouter alternative for video generation](docs/openrouter-video-generation-alternative.md).

## From Replicate: two lines

```diff
 const replicate = new Replicate({
-  auth: process.env.REPLICATE_API_TOKEN,
+  baseUrl: 'https://loopling.ai/v1',
+  auth: process.env.LOOPLING_API_KEY,
 })
 const output = await replicate.run('bytedance/seedance-2.5', { input })
```

The whole script: [examples/replicate.mjs](examples/replicate.mjs) in Node, [examples/replicate_sdk.py](examples/replicate_sdk.py) in Python. The names it keeps, webhooks and what is refused: [Replicate alternative for video generation](docs/replicate-alternative-for-video-generation.md).

## From fal: two lines

```diff
 fal.config({
-  credentials: process.env.FAL_KEY,
+  proxyUrl: { url: 'https://loopling.ai/fal', when: 'always' },
+  credentials: process.env.LOOPLING_API_KEY,
 })
 const { data } = await fal.subscribe('bytedance/seedance-2.5/text-to-video', { input })
```

Update the kit first: `@fal-ai/client` before 1.10.0 sends your loopling key to fal. The whole script: [examples/fal.mjs](examples/fal.mjs) in Node, [examples/fal.py](examples/fal.py) in Python. The endpoints it keeps, files and what is refused: [fal.ai alternative for video generation](docs/fal-ai-alternative-for-video-generation.md).

## From the Seedance API: two lines

Code written for the official Seedance API keeps the model's name too. Change the address and the key:

```bash
curl https://loopling.ai/api/v3/contents/generations/tasks \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2-5-260628",
    "content": [
      {"type": "text", "text": "A paper lantern drifting over a night harbour, slow dolly in"}
    ],
    "resolution": "720p",
    "ratio": "16:9",
    "duration": 8
  }'
```

Read the task at the same path with its `id` at the end, until `status` is `succeeded`. The clip is at `content.video_url`. As pasted: 8 seconds at 720p, <!-- prices:start cost model=seedance-2.5 resolution=720p seconds=8 -->$1.40<!-- prices:end -->. The names it reads, with the date at the end or without:

| In your code | Here |
| --- | --- |
| `seedance-2-6-261215` | `seedance-2.6` |
| `seedance-2-6-flash-261215` | `seedance-2.6-flash` |
| `seedance-2-5-260628` | `seedance-2.5` |
| `seedance-2-5-flash-261115` | `seedance-2.5-flash` |
| `seedance-2-0-260128` | `seedance-2.0` |
| `seedance-2-0-fast-260128` | `seedance-2.0-fast` |
| `seedance-2-0-mini-260615` | `seedance-2.0-mini` |

What it reads and what it refuses: [Seedance format](https://loopling.ai/developers/docs/seedance-format).

## Video API pricing, per second

<!-- prices:start table models=all -->
| Model | `model` | 480p | 720p | 1080p | 2K | 4K | Length |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Wan 3.0 | `wan-3.0` | – | $0.0770 | $0.1540 | – | – | 4–15 s |
| MAGI-2.5 | `magi-2.5` | – | – | $0.0770 | – | – | 4–30 s |
| PixVerse V7 | `pixverse-v7` | $0.0270 | $0.0540 | $0.1080 | $0.2025 | – | 4–60 s |
| Gemini Omni 1.2 Flash | `omni-1.2-flash` | – | $0.0535 | $0.0802 | – | $0.1605 | 3–15 s |
| Seedance 2.6 | `seedance-2.6` | – | $0.1690 | $0.4790 | – | $0.7783 | 4–30 s |
| Seedance 2.6 Flash | `seedance-2.6-flash` | $0.0384 | $0.0781 | $0.1571 | – | – | 4–30 s |
| Muse Video 2 | `muse-video-2` | – | $0.0616 | – | – | – | 4–30 s |
| Kling 4.5 | `kling-4.5` | $0.0295 | – | $0.1398 | – | – | 3–45 s |
| Kling 4.0 | `kling-4.0` | – | $0.0905 | $0.1355 | – | – | 4–30 s |
| Seedance 2.0 Mini | `seedance-2.0-mini` | $0.0270 | $0.0582 | – | – | – | 4–15 s |
| HappyWan | `happywan` | $0.0385 | $0.0770 | $0.1540 | – | – | 2–45 s |
| MAGI-2 | `magi-2` | – | – | $0.0616 | – | – | 4–30 s |
| Seedance 2.5 Flash | `seedance-2.5-flash` | $0.0517 | $0.1164 | – | – | – | 4–30 s |
| Seedance 2.5 | `seedance-2.5` | $0.0775 | $0.1745 | $0.4150 | – | $0.7035 | 4–30 s |
| Seedance 2.0 | `seedance-2.0` | $0.0541 | $0.1164 | $0.2881 | – | $0.5980 | 4–15 s |
| Seedance 2.0 Fast | `seedance-2.0-fast` | $0.0375 | $0.0810 | – | – | – | 4–15 s |

US dollars per second of video, audio included. From [`/v1/models`](https://loopling.ai/v1/models), read on January 1, 2027.
<!-- prices:end -->

Seedance, Wan 3.0, HappyWan, PixVerse V7 and Gemini Omni 1.2 Flash cost at least 23% less than the official price, Kling 4.0 <!-- prices:start below model=kling-4.0 -->42%<!-- prices:end --> less and Kling 4.5 <!-- prices:start below model=kling-4.5 -->43% to 55%<!-- prices:end --> less. A clip that fails costs nothing. Credit never expires.

## What your code sends, and what it gets back

At `/v1/videos`, for code written for OpenAI or OpenRouter:

| Field | Here |
| --- | --- |
| `seconds`, `duration` | Whole seconds, inside the model's own range: the last column of the table above. |
| `size` | `1280x720`, `720x1280`, `1920x1080`, `1080x1920` and the model's others. One near these is made as the nearest. Any other answers `400` with the model's sizes, and nothing is charged. |
| `input_reference`, `frame_images` | The first frame, and with `frame_images` the last one too, on a model that has it. |
| `status` | `queued`, `in_progress`, `completed` or `failed`. Code for OpenRouter reads `in_progress` while a job waits, never `pending`. |
| `unsigned_urls` | The MP4, on a link that opens without a key for 7 days. The OpenAI SDK gets the file by `download_content`. |
| `usage.cost` | What the clip cost, in US dollars. |
| `callback_url` | Not used here. Send `webhook_url`. |
| `Idempotency-Key` | A header: one per clip, and a request sent again returns the clip it already made. |

A model's id may have its maker's name in front, such as `bytedance/seedance-2.5`. `sora-2` is no model here, and answers `400`.

## Questions

### Is there a video API that works with the OpenAI SDK?

Yes. Set the SDK's base URL to `https://loopling.ai/v1`, and `client.videos.create`, `create_and_poll`, `retrieve` and `download_content` work with the `openai` package for Python and for Node. The key is a loopling key and the model is one of ours.

### What can I use instead of the Sora API?

Sora's API closed on September 24, 2026, and OpenAI names no one-to-one replacement. On loopling the code you wrote for it still runs. Where you used `sora-2`, start with `happywan`, <!-- prices:start rate model=happywan resolution=720p -->$0.0770<!-- prices:end --> a second at 720p with sound, 2 to 45 seconds a clip. Where you used `sora-2-pro`, start with `seedance-2.6`, up to 4K.

### Is there an OpenRouter alternative for video that has Kling?

Yes. loopling reads the same request and has Kling 4.5 and Kling 4.0, 3 to 45 and 4 to 30 seconds a clip. [OpenRouter's list of video models](https://openrouter.ai/api/v1/videos/models) holds no Kling.

### How much is Seedance 2.5 on OpenRouter, and here?

OpenRouter lists Seedance 2.5 at $10.70 per million tokens at 720p, which is $0.2311 a second (read on January 1, 2027). Here a second at 720p costs <!-- prices:start rate model=seedance-2.5 resolution=720p -->$0.1745<!-- prices:end -->, sound included. The other models, price beside price: [OpenRouter alternative for video](https://loopling.ai/developers/docs/openrouter-alternative).

### Do I have to rewrite my prompts?

No. Send them as they are. Each model reads a prompt in its own way, so try one clip before you move the rest.

### Do apps that take OpenAI's or OpenRouter's video API work?

Yes, with your key and our address. In [Open WebUI](https://loopling.ai/developers/docs/open-webui) and [LiteLLM](https://loopling.ai/developers/docs/litellm) it is `https://loopling.ai/v1`; in [New API](https://loopling.ai/developers/docs/new-api), `https://loopling.ai`, without `/v1`. [Every other app](https://loopling.ai/developers/docs/apps).

### How do I get a key?

Sign in at [loopling.ai](https://loopling.ai/developers/keys) with Google or an emailed link, make one top-up, from $10, and create a key. No waitlist and no contract.

### Can a coding assistant move my code?

Yes. Our public skill finds every Sora call in a project, says what each one was for, and moves it after your yes:

```bash
npx skills add loopling-ai/loopling-plugins --skill sora-api-migration
```

## One model at a time

<!-- prices:start siblings self=none -->
| Model | `model` | From, per second | Length | Code |
| --- | --- | ---: | --- | --- |
| Wan 3.0 | `wan-3.0` | $0.0770 at 720p | 4–15 s | [wan-3.0-api](https://github.com/loopling-ai/wan-3.0-api) |
| MAGI-2.5 | `magi-2.5` | $0.0770 at 1080p | 4–30 s | [Model page](https://loopling.ai/developers/models/magi-2.5) |
| PixVerse V7 | `pixverse-v7` | $0.0270 at 480p | 4–60 s | [pixverse-v7-api](https://github.com/loopling-ai/pixverse-v7-api) |
| Gemini Omni 1.2 Flash | `omni-1.2-flash` | $0.0535 at 720p | 3–15 s | [Model page](https://loopling.ai/developers/models/omni-1.2-flash) |
| Seedance 2.6 | `seedance-2.6` | $0.1690 at 720p | 4–30 s | [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api) |
| Seedance 2.6 Flash | `seedance-2.6-flash` | $0.0384 at 480p | 4–30 s | [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api) |
| Muse Video 2 | `muse-video-2` | $0.0616 at 720p | 4–30 s | [muse-video-2-api](https://github.com/loopling-ai/muse-video-2-api) |
| Kling 4.5 | `kling-4.5` | $0.0295 at 480p | 3–45 s | [kling-4.5-api](https://github.com/loopling-ai/kling-4.5-api) |
| Kling 4.0 | `kling-4.0` | $0.0905 at 720p | 4–30 s | [kling-4.0-api](https://github.com/loopling-ai/kling-4.0-api) |
| Seedance 2.0 Mini | `seedance-2.0-mini` | $0.0270 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |
| HappyWan | `happywan` | $0.0385 at 480p | 2–45 s | [happywan-api](https://github.com/loopling-ai/happywan-api) |
| MAGI-2 | `magi-2` | $0.0616 at 1080p | 4–30 s | [magi-2-api](https://github.com/loopling-ai/magi-2-api) |
| Seedance 2.5 Flash | `seedance-2.5-flash` | $0.0517 at 480p | 4–30 s | [seedance-2.5-api](https://github.com/loopling-ai/seedance-2.5-api) |
| Seedance 2.5 | `seedance-2.5` | $0.0775 at 480p | 4–30 s | [seedance-2.5-api](https://github.com/loopling-ai/seedance-2.5-api) |
| Seedance 2.0 | `seedance-2.0` | $0.0541 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |
| Seedance 2.0 Fast | `seedance-2.0-fast` | $0.0375 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |

All of them as ComfyUI nodes: [comfyui-loopling-video](https://github.com/loopling-ai/comfyui-loopling-video). The finished film from your script or a brief, on the same key: [loopling 1.1](https://github.com/loopling-ai/ai-film-generator-api). From [`/v1/models`](https://loopling.ai/v1/models), read on January 1, 2027.
<!-- prices:end -->

---

loopling is an independent API provider, not affiliated with OpenAI, OpenRouter, Replicate, fal or the models' makers.
