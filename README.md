# HUMANGY factory

Every night (20:00 Bogota) GitHub Actions makes the next day's 3 Shorts:
1. Voice: ElevenLabs API (voice "Rai/Cavendish", deadpan), with word timestamps.
2. Edit: pre-rendered 3D plates of Gy + humans (assets/plates_*.zip), cuts on line starts, one-word captions (Poppins Bold), labels, data cards, pop emojis, night grade.
3. Sound: original music 15 dB under the voice + whooshes/pops (synthesized, no copyrighted audio).
4. Output: a GitHub Release with the MP4s + a .txt (title, description, sources, publish time).

Scripts live in `episodes/*.json` (facts verified, sources listed). Upload/scheduling on YouTube/TikTok stays manual (APIs keep unaudited uploads private).

Setup (once): Settings → Secrets and variables → Actions → New repository secret → `ELEVENLABS_API_KEY`.
Run now: Actions → "HUMANGY nightly shorts" → Run workflow (optionally a day, e.g. 2026-12-31).
