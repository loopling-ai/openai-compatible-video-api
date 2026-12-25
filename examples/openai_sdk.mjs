// Code written for OpenAI's video API, on loopling. Needs LOOPLING_API_KEY and `npm install openai`.
import { randomUUID } from 'node:crypto'
import { writeFile } from 'node:fs/promises'
import OpenAI from 'openai'

if (!process.env.LOOPLING_API_KEY) throw new Error('Set LOOPLING_API_KEY first.')
const client = new OpenAI({
  baseURL: 'https://loopling.ai/v1', // the address
  apiKey: process.env.LOOPLING_API_KEY, // the key
})

// 1. Submit
let video = await client.videos.create(
  {
    model: 'seedance-2.5', // the model, where sora-2 was
    prompt: 'A paper lantern drifting over a night harbour, slow dolly in',
    seconds: '8',
    size: '1280x720',
  },
  // One key per clip: a request the SDK sends again never makes a second one.
  { headers: { 'Idempotency-Key': randomUUID() } },
)

// 2. Poll every 5 seconds
while (video.status === 'queued' || video.status === 'in_progress') {
  await new Promise((r) => setTimeout(r, 5000))
  video = await client.videos.retrieve(video.id)
}
if (video.status === 'failed') throw new Error(video.error?.message)

// 3. Download the MP4.
const clip = await client.videos.downloadContent(video.id)
await writeFile('lantern.mp4', Buffer.from(await clip.arrayBuffer()))
console.log('Saved lantern.mp4')
