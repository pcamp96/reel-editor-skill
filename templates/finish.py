"""Stage 3 (after the overlay render): mix + composite -> reel.mp4, a music+SFX stem, and a contact sheet.

Sound: music from MUSIC_IN (pick a section whose short-term loudness stays flat for the whole reel and
starts on a downbeat), a whoosh peaking as the first spec card lands, one UI click per card, camera audio
at -30 dB as texture. Linear gain to -14 LUFS integrated with a limiter. The music+SFX stem gets the SAME
gain so a voiceover can be dropped under it later.

Put licensed audio in audio/: music.wav, whoosh.wav, click.wav.
"""
import json
import os
import re
import subprocess

D = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(D, "work")
AU = os.path.join(D, "audio")
FPS = 30
def plate_duration(default_frames=402):
    """Reel length in seconds from work/shots.json (written by build_plate.py)."""
    p = os.path.join(D, "work", "shots.json")
    if os.path.exists(p):
        rows = json.load(open(p))
        return sum(r["frames"] for r in rows) / FPS
    return default_frames / FPS


DUR = plate_duration()
MUSIC_IN = 0.0                  # seconds into the track where the reel starts (a downbeat)
CHIP_T = [3.50, 4.10, 5.40]     # spec cards enter (build_comp.py CHIPS)
WHOOSH_PEAK = 0.50              # where the whoosh file peaks, in seconds
WHOOSH_AT = CHIP_T[0] - WHOOSH_PEAK
CLICKS = [(t - 0.02, -4) for t in CHIP_T]   # (time, gain dB); add e.g. a soft click on a button press
# REEL_NO_MUSIC=1 renders reel_nomusic.mp4 with music and SFX muted (camera audio / VO only): for publishing
# somewhere your music licence doesn't cover (e.g. a file uploaded to a third-party site rather than embedded
# from your own channel).
NO_MUSIC = os.environ.get("REEL_NO_MUSIC") == "1"
OUT = os.path.join(D, "reel_nomusic.mp4" if NO_MUSIC else "reel.mp4")
SHEET = os.path.join(D, "reel_nomusic_sheet.jpg" if NO_MUSIC else "reel_sheet.jpg")


def run(a, **k):
    print(" ".join(a)[:160])
    return subprocess.run(a, check=True, **k)


def lufs(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    s = e[e.rfind("Summary:"):]
    return (float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1)),
            float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", s).group(1)))


def mix(with_cam, out):
    ins = ["-ss", "%.3f" % MUSIC_IN, "-t", "%.1f" % (DUR + 0.5), "-i", os.path.join(AU, "music.wav"),
           "-i", os.path.join(W, "camaudio.wav"), "-i", os.path.join(AU, "whoosh.wav")]
    mus_gain, wh_gain = ("0", "0") if NO_MUSIC else ("-3dB", "-6dB")
    cam_gain = "0dB" if NO_MUSIC else "-30dB"
    fc = ["[0:a]atrim=0:%.3f,asetpts=N/SR/TB,volume=%s[mus]" % (DUR, mus_gain),
          "[1:a]volume=%s[cam]" % (cam_gain if with_cam else "0"),
          "[2:a]adelay=%d:all=1,volume=%s[wh]" % (int(max(0, WHOOSH_AT) * 1000), wh_gain)]
    for i, (t, g) in enumerate(CLICKS):
        ins += ["-i", os.path.join(AU, "click.wav")]
        fc.append("[%d:a]adelay=%d:all=1,volume=%s%s[c%d]" % (3 + i, int(t * 1000), "0" if NO_MUSIC else "%ddB" % g,
                                                               ",lowpass=f=5000" if g < -5 else "", i))
    fc.append("".join(["[mus]", "[cam]", "[wh]"] + ["[c%d]" % i for i in range(len(CLICKS))]) +
              "amix=inputs=%d:normalize=0:duration=first,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[mix]"
              % (3 + len(CLICKS)))
    run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(fc), "-map", "[mix]",
                                                  "-t", "%.3f" % DUR, "-c:a", "pcm_f32le", out])


def master(src, gain, out):
    run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af",
         "volume=%.2fdB,alimiter=limit=0.85:attack=1:release=50:level=false,afade=t=out:st=%.3f:d=0.5" % (gain, DUR - 0.5),
         "-c:a", "pcm_f32le", out])


if __name__ == "__main__":
    # 1. mixes: full (with camera texture) and a music+SFX stem at the same gain
    full, stem = os.path.join(W, "mix.wav"), os.path.join(W, "mix_nocam.wav")
    mix(True, full)
    if not NO_MUSIC:
        mix(False, stem)
    I, P = lufs(full)
    print("pre-gain: I=%.1f LUFS, peak %.1f dBFS" % (I, P))
    gain = -14.0 - I
    fin = os.path.join(W, "mix_final.wav")
    master(full, gain, fin)
    outs = [fin]
    if not NO_MUSIC:  # the music+SFX stem only exists with music
        stem_out = os.path.join(W, "music_sfx.wav")
        master(stem, gain, stem_out)
        outs.append(stem_out)
    for p in outs:
        print("%s: I=%.1f LUFS, true peak %.1f dBFS" % ((os.path.basename(p),) + lufs(p)))

    # 2. composite: plate (bt709 yuv) + RGBA overlay in RGB, back to bt709 yuv420p
    run(["ffmpeg", "-y", "-v", "error", "-stats", "-i", os.path.join(W, "plate.mp4"),
         "-framerate", str(FPS), "-i", os.path.join(W, "ovl", "frame_%06d.png"), "-i", fin,
         "-filter_complex",
         "[0:v]scale=in_color_matrix=bt709:in_range=tv,format=gbrp[bg];[1:v]format=gbrap[ov];"
         "[bg][ov]overlay=format=gbrp:shortest=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]",
         "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-profile:v", "high",
         "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
         "-color_range", "tv", "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
         "-t", "%.3f" % DUR, "-movflags", "+faststart", OUT])

    # 3. contact sheet: one frame per second with timestamps, for the self-check (spelling, safe zones, crops)
    # (timestamps need ffmpeg built with freetype/drawtext; Homebrew's default build lacks it, so skip them there)
    has_drawtext = " drawtext " in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    stamp = ("drawtext=text='%{pts\\:hms\\:0.5}':x=8:y=8:fontsize=26:fontcolor=yellow:box=1:boxcolor=black@0.7,"
             if has_drawtext else "")
    run(["ffmpeg", "-y", "-v", "error", "-ss", "0.5", "-i", OUT, "-vf",
         "fps=1,scale=360:-2," + stamp + "tile=7x4:padding=4:color=black", "-frames:v", "1", "-q:v", "3", SHEET])
