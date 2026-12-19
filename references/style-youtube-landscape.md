# Landscape (16:9) YouTube videos

Set `REEL_FORMAT=landscape` (or `FORMAT` in `templates/reel_format.py`). The same three-stage pipeline
then renders 1920x1080 from 3840x2160 sources: crops are 16:9 and at least 2880 px wide, captions sit
in the lower third, spec cards stack top-left.

## How it differs from a Short
- **Pacing:** slower. Hold shots 3-6 s while someone explains; B-roll inserts every 4-8 s over talking
  head or VO; montages still cut on the beat. Cut out every pause, "um" and false start.
- **Hook:** first 15-30 s state what the video delivers and show the payoff early (the finished build,
  the result, the verdict). No long logo intros.
- **Structure:** chapters. Plan sections in the script table and give each a title card or lower-third,
  then list the timestamps in the description (`0:00 Intro`, at least three chapters, each >= 10 s).
- **Captions:** optional for long-form (YouTube's own subtitles do the job). Burned-in text is for
  emphasis: key numbers, product names, a punchline. Keep it 2-6 words, lower third, short on screen.
- **Spec cards / lower thirds:** top-left or lower-left stack; never cover the product or a face.
- **Camera:** the same slow pushes (1.00 -> 1.05) and punch-ins between same-take shots; 4K source
  lets you cut a 1080p wide and a tight shot from one camera angle.
- **End:** reserve the last 5-20 s for YouTube's end screen (subscribe + next video); keep the
  bottom/right clear of important graphics there.

## Sound and delivery
- Same mix target: -14 LUFS integrated, music ducked well under dialogue (-20 to -25 dB under speech),
  room tone kept so cuts don't drop to silence.
- 1920x1080 (or 3840x2160), 30 fps (or the source frame rate), H.264 High, AAC 48 kHz stereo.
- Thumbnail: a separate 1280x720 still; grab candidates from the 4K source, not the compressed export.

## Publishing the same video somewhere else (articles, client sites)
Music licences are usually tied to *your* channels. Embedding the video from your own YouTube channel
generally keeps it covered; uploading the file to someone else's site or channel usually does not.
For those, render `REEL_NO_MUSIC=1 python3 finish.py` (music and SFX muted, camera audio/VO only) or
use music that publisher has licensed. Check your library's terms before you rely on this.
