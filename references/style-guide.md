# Style A: product B-roll reel (house style)

A crisp, high-contrast look for hands-only product footage with a voiceover. Treat it as locked once
the creator approves a cut; change a rule only when they ask, and record every new decision here.

## Pacing
- A new shot every 1.5-2.5 s; montages at ~1 beat (~0.5-0.6 s); never a static hold over 3 s
  (split long VO sections across 2+ shots).
- Cut on the music's beat grid. Measure the BPM (103 BPM = 0.583 s/beat; beat k starts at frame
  `round(k * fps * 60 / bpm)`).
- Hook: a claim or question with the product on screen in the first 2 s. End on a clean frame with a
  forward hook ("Next, I'm...") or a question.
- Script density ~2.7 spoken words/s. If the script reads longer than the cut, stretch the cut.

## Captions (word-by-word)
- Montserrat 900, UPPERCASE, white, 14 px #111 stroke (`paint-order: stroke fill`) plus a hard 7 px drop
  shadow. No blur, no glow.
- ~92 px at 1080 wide, centred at y~1230 (~64% down). One word or a 2-3 word group (<= ~11 characters;
  longer groups auto-shrink and look smaller than their neighbours). Merge any group shown < ~0.35 s.
- Pop on entry: scale 0.94 -> 1.08 -> 1.0. Keywords (product names, numbers, brands) in the accent colour.
- Placeholder captions are timed at ~2.7 words/s; always re-time to the recorded VO.

## Colour
- One accent per series (example: red #E4002B), off-white #F4F1EA, near-black #111111.
- Flat fills only: no glass, gradients or glow. Soft frosted cards read as dated.

## Spec cards
- Off-white labels with stepped 12 px "pixel" corners (CSS `clip-path` polygon), a 14 px accent inset
  underline, Montserrat 900 uppercase ~66 px ink text with the key in the accent colour
  ("CPU Ryzen AI 9 365").
- Centred stack above the product (top ~245 px, ending ~641 px; keep the product below ~680 px in card
  shots). Stagger 120 ms, `back.out` pop with a UI click per card plus one whoosh; lift-and-fade exit.
- For 4+ specs, a single spec-sheet panel reads better than a tall stack.

## Camera (all in post, from a 4K source)
- Slow push 1.00 -> 1.08 on every shot; punch-ins between shots from the same take.
- Crops at least 1620 px wide from a 2160x3840 source; never upscale past the source.
- Stabilize shaky handheld moves (vidstab) and crop; trim whips, jerks and anything with motion blur.

## Sound
- Licensed music and SFX only. Instrumental under VO; vocal tracks fight the VO and the captions, so
  save vocals for music-only reels (many libraries provide stems).
- Mix to -14 LUFS integrated, camera audio ~-30 dB as texture, music fade over the last 0.5 s.
- Export a music+SFX-only stem at the same gain so VO can be dropped in later.

## Delivery
1080x1920, 30 fps, H.264 High, yuv420p, AAC 48 kHz stereo.
Safe zones: no text in the top 12%, bottom 20% or right 12% (platform UI).

## Reference-reel analysis
Average shot length from scene-detect (threshold 0.30): 0.7-2.0 s for product/VO reels, 3-5.6 s only
for screen-heavy ones. Two families worth studying: (A) VO + word-by-word captions + flat label cards +
product graphics; (B) hands-only bright macro product reels, music-led. Shooting B-style and finishing
A-style is a strong combination.
