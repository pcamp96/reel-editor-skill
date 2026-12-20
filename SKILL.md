---
name: reel-editor
description: Use when reviewing footage or editing Reels/Shorts or 16:9 YouTube videos with ffmpeg + HyperFrames.
version: 1.0.0
license: MIT
metadata:
  tags: [video, editing, reels, shorts, tiktok, ffmpeg, hyperframes]
---

# Reel editor: vertical Shorts and 16:9 YouTube videos with ffmpeg + HyperFrames

An agent skill for turning raw footage into a finished 1080x1920 Reel / Short / TikTok or a
1920x1080 YouTube video (set `REEL_FORMAT=landscape`):
footage review, shot lists, a VO script timed to picture, a beat-synced cut with sub-pixel camera
moves, animated captions and spec cards, a loudness-correct mix, and a self-check before delivery.

It works with any agent that can run shell commands (Hermes Agent, Claude Code, Codex, etc.).

## When to use
- Reviewing raw footage for a short-form video (what's usable, what's missing).
- Planning a shot list or a multi-part Shorts series.
- Writing a voiceover script timed to picture.
- Cutting and rendering a vertical video with captions, cards, music and SFX.

## Requirements
- `ffmpeg` / `ffprobe` with libx264 and libvidstab (most builds include vidstab).
- Python 3.10+ (numpy optional, for the steady-shot metrics).
- Node 22.19+ and [HyperFrames](https://hyperframes.heygen.com) (`npx hyperframes ...`) for the overlay render.
- A licensed music/SFX library you're allowed to publish with (e.g. Epidemic Sound, Artlist). Never use
  commercial songs you don't have rights to.
- Optional: `yt-dlp` for analysing reference reels.

## Formats
- `REEL_FORMAT=vertical` (default): 1080x1920 from 2160x3840 phone 4K.
- `REEL_FORMAT=landscape`: 1920x1080 from 3840x2160 4K; pacing, chapters and end-screen rules in
  `references/style-youtube-landscape.md`.
- `REEL_NO_MUSIC=1` on `finish.py`: a music-free export for places your music licence doesn't cover.

## Looks (pick per video)
- **Style A, product B-roll** (default): hands-only product footage, voiceover, bold word-by-word
  captions, flat spec cards. `references/style-guide.md`.
- **Style B, on-camera personality**: the creator talks to the lens, jump cuts, small lowercase
  native-style captions. `references/style-b-talking-head.md`.

Treat the style guide as a locked house style once the creator approves a cut. New looks get proposed
as 3-4 stills over a real frame (with a recommendation) and rendered as video only after one is picked.

## Working agreements (ask the creator to confirm these up front)
- Many creators film silent and record VO after the edit: build the cut to picture plus a timed VO
  script, then re-time the cut and captions to the recording.
- "Don't edit yet" means review and talk only: no renders, no project files.
- Every reaction the creator gives becomes a rule in `references/style-guide.md` (edit in place), so
  the style converges instead of drifting.
- Reusing footage across reels is fine: keep a footage log per project (`references/shooting.md`).

## Procedure
1. **Find footage.** Copy clips from slow network storage to a local `src/` first. New drops: compare
   mtimes against the newest clip already in the footage log.
2. **Review.** `ffprobe` each clip; contact sheets with timestamps
   (`fps=1`, `drawtext` pts, `tile`; pass `-nostdin` to ffmpeg inside shell loops); full-resolution
   spot frames of the best moments; `silencedetect` + `ebur128` for audio. Log from the full clip, not a
   1 fps skim: one take often covers several actions.
3. **Report.** What each clip covers (timecodes), best shots, weak spots (shake, focus, clutter, dim
   light, product too small in frame), and what's still missing versus the plan. Lead with the gaps the
   creator must film. Missing shots are nice-to-haves, not blockers: cut with what exists.
4. **Script.** A table (section, time, picture, line) at ~2.7 spoken words/s. Before rendering, count
   words per section against its seconds and size each section to fit; a script that runs long means
   stretch the cut, never squeeze captions into 0.3 s flashes. Fact-check every spec/claim line.
5. **Cut.** Copy `templates/` into a project folder and follow `references/render-pipeline.md`:
   `build_plate.py` (footage) -> `build_comp.py` (graphics) -> HyperFrames render -> `finish.py`
   (mix + composite + contact sheet).
6. **Verify before showing anyone.** ffprobe 1080x1920 + duration; `ebur128` ~-14 LUFS integrated;
   a contact sheet checked for spelling, safe zones, and cards covering the product. Deliver the MP4
   plus the contact sheet, your own critique, and the specific questions you need answered.

## Pitfalls
- You can't hear audio. For "does this sound like a real song?" questions, give tempo/genre-based guesses
  labelled as guesses and suggest Shazam or hum-to-search.
- Handheld subjects drift out of planned crops: check a contact sheet of the rendered plate, not just
  the source.
- Don't ask for footage that's dull on screen (BIOS logos, OS setup wizards). Cut from the power-button
  press straight to the payoff screen.
- Reference-reel analysis: pull the post caption first (`yt-dlp --skip-download --print "%(description)s" URL`)
  since it names tagged products and the creator's point. Same-angle jump cuts need a low scene threshold
  (0.12); 0.30 misses them.
- Upscaled-vs-native emulator comparisons: save state, record ~10 s at native internal resolution,
  switch to 3x, load the state, record again on a 1440p+ display; cut as a wipe split-screen labelled
  ORIGINAL / 3X.

## Files
- `references/style-guide.md`: Style A (captions, colour, spec cards, camera, sound, delivery).
- `references/style-b-talking-head.md`: Style B and "process" formats (pack an order, how it's made).
- `references/style-youtube-landscape.md`: 16:9 YouTube pacing, chapters, end screens, licensing.
- `references/render-pipeline.md`: the three-stage build and the ffmpeg techniques behind it.
- `references/shooting.md`: shot lists, no-softbox lighting, footage log format, series release.
- `templates/`: `reel_format.py` (format presets), `build_plate.py`, `build_comp.py`, `finish.py`, `script_template.md`.
