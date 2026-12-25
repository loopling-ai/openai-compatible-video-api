"""Code written for OpenAI's video API, on loopling. Needs LOOPLING_API_KEY and `pip install openai`."""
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
