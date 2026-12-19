# reel-editor-skill

An AI-agent skill for editing vertical short-form video (Instagram Reels, YouTube Shorts, TikTok)
from raw phone footage, using **ffmpeg** for the footage and **[HyperFrames](https://hyperframes.heygen.com)**
for animated captions and graphics.

Drop it into your agent's skills folder ([Hermes Agent](https://hermes-agent.nousresearch.com),
Claude Code, Codex, or anything that reads `SKILL.md` files) and ask it to review footage, plan a shot
list, write a timed voiceover script, or cut a reel.

## What it does
- **Footage review:** contact sheets, focus/motion metrics to find steady in-points, audio loudness checks,
  and a footage log you can reuse across a whole series.
- **Planning:** shot lists for product B-roll, low-effort lighting advice, and VO scripts sized at
  ~2.7 words per second so captions never flash by.
- **Editing:** beat-synced cuts, sub-pixel push-ins and punch-ins from a 4K source (no `zoompan` jitter),
  optional stabilization, word-by-word captions and pop-in spec cards.
- **Finishing:** music + SFX mix at -14 LUFS, a music-only stem for adding voiceover later, correct bt709
  compositing, and a contact sheet for a final self-check (spelling, safe zones, crops).

Two looks are included: **Style A** (hands-only product B-roll with bold captions and spec cards) and
**Style B** (on-camera, talking-head personality reel).

## Layout
```
SKILL.md                      the skill the agent loads
references/
  style-guide.md              Style A: captions, colour, cards, camera, sound, delivery
  style-b-talking-head.md     Style B + "pack an order / how it's made" formats
  render-pipeline.md          the three-stage build and ffmpeg techniques
  shooting.md                 shot lists, lighting, footage logs, series release
templates/
  build_plate.py              stage 1: shot list -> footage plate (crops, pushes, stabilization)
  build_comp.py               stage 2: captions + spec cards -> HyperFrames projects
  finish.py                   stage 3: mix, composite, contact sheet
  script_template.md          timed VO script table
```

## Quick start
```sh
cp -r templates my-reel && cd my-reel
mkdir -p src fonts audio
# 1. put clips in src/, Montserrat + Inter variable TTFs in fonts/ (Google Fonts, SIL OFL),
#    and licensed music.wav / whoosh.wav / click.wav in audio/
# 2. edit SHOTS in build_plate.py, CAPTIONS/CHIPS in build_comp.py, timings in finish.py
python3 build_plate.py
python3 build_comp.py
npx hyperframes preview hf                                        # check it over the footage
npx -y hyperframes render hf-overlay --format png-sequence -o work/ovl
python3 finish.py                                                 # -> reel.mp4 + reel_sheet.jpg
```

Requirements: ffmpeg (libx264; libvidstab recommended, the plate builder falls back to `deshake`
without it), Python 3.10+, Node 18+. Use music and sound effects you're licensed to publish.

## License
MIT. Fonts and GSAP are not bundled; they're downloaded under their own licenses.
