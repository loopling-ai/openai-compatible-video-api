#!/bin/bash
# OpenRouter's video request, on loopling. Needs LOOPLING_API_KEY, curl and jq.
# 1. Submit. The address, the key and the model are ours; the rest is as OpenRouter takes it.
R=$(curl -s https://loopling.ai/v1/videos \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.5",
    "prompt": "A paper lantern drifting over a night harbour, slow dolly in",
    "duration": 5,
    "resolution": "720p",
    "aspect_ratio": "16:9",
    "generate_audio": true
  }')
URL=$(echo "$R" | jq -r '.polling_url // empty')
[ -n "$URL" ] || echo "$R"

# 2. Poll every 5 seconds while it is being made.
s=${URL:+in_progress}
while [ "$s" = in_progress ]; do
  sleep 5
  R=$(curl -s "$URL" -H "Authorization: Bearer $LOOPLING_API_KEY")
  s=$(echo "$R" | jq -r '.status // "failed"')
done

# 3. Download the MP4 from its link, which needs no key, or say how it ended.
if [ "$s" = completed ]; then
  curl -fL "$(echo "$R" | jq -r '.unsigned_urls[0]')" -o lantern.mp4
elif [ -n "$URL" ]; then
  echo "$R" | jq -r '.error // .'
fi
