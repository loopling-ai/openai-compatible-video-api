"""Code written for fal's API, on loopling. Needs LOOPLING_API_KEY and `pip install fal-client`.
Run with fal-client 1.1.1. It needs 0.11.0 or later: an older one does not read the address.
"""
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
