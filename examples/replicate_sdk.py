"""Code written for Replicate's API, on loopling. Needs LOOPLING_API_KEY and `pip install replicate`.
Run with replicate 1.0.7. Any 1.x from 1.0.1 on works.
"""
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
