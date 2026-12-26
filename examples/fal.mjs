// Code written for fal's API, on loopling. Needs LOOPLING_API_KEY and `npm install @fal-ai/client`.
// Run with @fal-ai/client 1.11.0. It needs 1.10.0 or later: an older one sends the key to fal.
import { randomUUID } from 'node:crypto'
import { writeFile } from 'node:fs/promises'
import { fal } from '@fal-ai/client'

if (!process.env.LOOPLING_API_KEY) throw new Error('Set LOOPLING_API_KEY first.')
fal.config({
  proxyUrl: { url: 'https://loopling.ai/fal', when: 'always' }, // the address
  credentials: process.env.LOOPLING_API_KEY, // the key
})

// 1. Submit, and wait until the clip is ready.
const { data } = await fal.subscribe('bytedance/seedance-2.5/text-to-video', {
  input: {
    prompt: 'A paper lantern drifting over a night harbour, slow dolly in',
    duration: '8',
    resolution: '720p',
    aspect_ratio: '16:9',
  },
  // One key per clip: a create the kit sends again never makes a second one.
  headers: { 'Idempotency-Key': randomUUID() },
})

// 2. Download the MP4.
const clip = await fetch(data.video.url)
if (!clip.ok) throw new Error(`The download answered ${clip.status}`)
await writeFile('lantern.mp4', Buffer.from(await clip.arrayBuffer()))
console.log('Saved lantern.mp4')
