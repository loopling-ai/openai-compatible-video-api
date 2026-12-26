// Code written for Replicate's API, on loopling. Needs LOOPLING_API_KEY and `npm install replicate`.
// Run with replicate 1.4.0. Any 1.x works.
import { randomUUID } from 'node:crypto'
import { writeFile } from 'node:fs/promises'
import Replicate from 'replicate'

if (!process.env.LOOPLING_API_KEY) throw new Error('Set LOOPLING_API_KEY first.')
const replicate = new Replicate({
  baseUrl: 'https://loopling.ai/v1', // the address
  auth: process.env.LOOPLING_API_KEY, // the key
  // One key per clip: a create the kit sends again never makes a second one.
  fetch: (url, init) => {
    if (init?.method === 'POST') init.headers['Idempotency-Key'] ??= randomUUID()
    return fetch(url, init)
  },
})

// 1. Submit, and wait until the clip is ready.
const output = await replicate.run('bytedance/seedance-2.5', {
  input: {
    prompt: 'A paper lantern drifting over a night harbour, slow dolly in',
    duration: 8,
    resolution: '720p',
    aspect_ratio: '16:9',
  },
})

// 2. Download the MP4.
await writeFile('lantern.mp4', output)
console.log('Saved lantern.mp4')
