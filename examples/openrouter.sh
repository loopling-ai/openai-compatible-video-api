#!/bin/bash
# OpenRouter's video request, on loopling. Needs LOOPLING_API_KEY, curl and jq.
# The address and the key are ours; the rest is as OpenRouter takes it.
R=$(curl -sS https://loopling.ai/v1/videos \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "bytedance/seedance-2.5",
    "prompt": "A paper lantern drifting over a night harbour, slow dolly in",
    "duration": 5,
    "resolution": "720p",
    "aspect_ratio": "16:9",
    "generate_audio": true
  }')
URL=$(printf '%s' "$R" | jq -r '.polling_url // empty')
echo "${URL:-$R}"

s=${URL:+in_progress}
while [ "$s" = in_progress ]; do
  sleep 5
  A=$(curl -sS -w '%{http_code}' "$URL" -H "Authorization: Bearer $LOOPLING_API_KEY")
  case "$A" in *429|*5??) continue ;; esac
  R=${A%???}
  s=$(printf '%s' "$R" | jq -r '.status // "failed"')
  s=${s:-in_progress}
done

if [ "$s" = completed ]; then
  curl -fL "$(printf '%s' "$R" | jq -r '.unsigned_urls[0]')" -o lantern.mp4
elif [ -n "$URL" ]; then
  printf '%s' "$R" | jq -r '.error // .'
fi
