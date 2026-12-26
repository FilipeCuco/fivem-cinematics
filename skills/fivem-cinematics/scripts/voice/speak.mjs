// Speaks the narration:   cd scripts/voice && npm install      then   node speak.mjs narration.json <folder> [voice]
// narration.json: { "voice": "af_heart", "lines": [ { "id": "v01", "beat": 1.9, "say": "An ordinary night." }, ... ] }
// One wav for every line, cut to its first and last sound; tells how long each one is and whether it runs into the next (with "bpm" in the file).
// Kokoro 82M (Apache 2.0) runs on this computer. The first run downloads the model from Hugging Face (about 90 MB with q8, 330 MB with fp32).
// Voices: af_heart, af_bella (female, US), am_michael (male, US), bf_emma (female, UK), bm_george (male, UK) ... Names of brands are spoken better when written
// as they sound: "North Star", "A T M".
import { KokoroTTS } from 'kokoro-js';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const [, , file, out, wish] = process.argv;
if (!file || !out) { console.error('node speak.mjs narration.json <folder> [voice]'); process.exit(2); }
const script = JSON.parse(readFileSync(file, 'utf8').replace(/^\uFEFF/, ''));
const tts = await KokoroTTS.from_pretrained('onnx-community/Kokoro-82M-v1.0-ONNX', { dtype: process.env.KOKORO_DTYPE || 'q8', device: 'cpu' });
mkdirSync(out, { recursive: true });

function wav(x, rate) {
  const b = Buffer.alloc(44 + x.length * 2);
  b.write('RIFF', 0); b.writeUInt32LE(36 + x.length * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22);
  b.writeUInt32LE(rate, 24); b.writeUInt32LE(rate * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(x.length * 2, 40);
  for (let i = 0; i < x.length; i++) b.writeInt16LE(Math.max(-32768, Math.min(32767, Math.round(x[i] * 32767))), 44 + i * 2);
  return b;
}
const beat = script.bpm ? 60 / script.bpm : 0; let ended = 0, bad = 0;
for (const l of script.lines) {
  const a = await tts.generate(l.say, { voice: wish || l.voice || script.voice || 'af_heart', speed: l.speed || script.speed || 1 });
  let x = a.audio, s = 0, e = x.length - 1; const rate = a.sampling_rate;
  while (s < e && Math.abs(x[s]) < 0.008) s++;
  while (e > s && Math.abs(x[e]) < 0.006) e--;
  x = x.slice(Math.max(0, s - rate * 0.02 | 0), Math.min(x.length, e + rate * 0.12 | 0));
  writeFileSync(join(out, `${l.id}.wav`), wav(x, rate));
  const long = x.length / rate, from = (l.beat || 0) * beat, close = beat && from < ended;
  if (close) bad++;
  console.log(`${l.id}  ${long.toFixed(2)} s${beat ? `, ${from.toFixed(2)} to ${(from + long).toFixed(2)}` : ''}${close ? '   <-- begins before the line before it has ended' : ''}  ${l.say}`);
  ended = from + long;
}
process.exit(bad ? 1 : 0);
