"""Stage 1: footage plate -> work/plate.mp4 (1080x1920 or 1920x1080 per reel_format.py, 30 fps)
+ work/camaudio.wav + work/shots.json.

Edit SOURCES, BPM and SHOTS, then run: python build_plate.py

Each shot: name, section, source, in-point (s), frames, base crop R0 (x, y, w, h in source pixels),
push anchor (x, y), zoom z0 -> z1, stabilize?, grade. Crops must match the output aspect (9:16 or 16:9).
Crops are scaled about the anchor: rect(z) = A + (R0 - A) / z, applied per frame with ffmpeg
`perspective` (sub-pixel, no zoompan jitter). Keep crops >= 75% of the source width (MIN_CROP_W).
Cuts sit on the beat grid: beat k starts at frame round(k * FPS * 60 / BPM).
stab=True cuts the shot (+-0.5 s handles) through 2-pass vidstab first; results are cached in work/seg/.
"""
import json
import os
import subprocess
import sys

from reel_format import FORMAT, MIN_CROP_W, SRC_H, SRC_W, H as OUT_H, W as OUT_W

D = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(D, "work")
SEG = os.path.join(W, "seg")
FPS = 30
BPM = 103                      # measure your track's tempo
FULL = (0, 0, SRC_W, SRC_H)


def src(name):
    return os.path.join(D, "src", name)


def b(k):
    """Frame index where beat k starts."""
    return round(k * FPS * 60 / BPM)


# Optional per-shot grades (ffmpeg filter prefixes) to match clips shot in different light.
GRADE = {
    None: "",
    "lift": "eq=brightness=0.025:contrast=1.03:saturation=1.04:gamma=1.04,",
}

SHOTS = [  # name, section, source, in, frames, R0, anchor, z0, z1, stab, grade
    ("hook",    1, src("clip_01.MOV"),  4.00, b(4) - b(0),  FULL,                   (1080, 1650), 1.00, 1.08, False, None),
    ("hero",    2, src("clip_02.MOV"), 10.50, b(7) - b(4),  (270, 480, 1620, 2880), (1080, 1900), 1.02, 1.08, True,  None),
    ("detail",  3, src("clip_03.MOV"),  2.00, b(9) - b(7),  (360, 600, 1800, 3200), (1300, 1600), 1.00, 1.06, False, "lift"),
    ("payoff",  4, src("clip_04.MOV"),  5.00, b(23) - b(9), FULL,                   (1080, 1920), 1.04, 1.10, True,  None),
]
if FORMAT == "landscape":  # same edit on 3840x2160 sources: crops are 16:9 and >= 2880 px wide
    SHOTS = [
        ("hook",    1, src("clip_01.MOV"),  4.00, b(4) - b(0),  FULL,                   (1920, 1100), 1.00, 1.08, False, None),
        ("hero",    2, src("clip_02.MOV"), 10.50, b(7) - b(4),  (480, 270, 2880, 1620), (1900, 1080), 1.02, 1.08, True,  None),
        ("detail",  3, src("clip_03.MOV"),  2.00, b(9) - b(7),  (600, 360, 3200, 1800), (1600, 1300), 1.00, 1.06, False, "lift"),
        ("payoff",  4, src("clip_04.MOV"),  5.00, b(23) - b(9), FULL,                   (1920, 1080), 1.04, 1.10, True,  None),
    ]

TOTAL = sum(s[4] for s in SHOTS)
for s in SHOTS:
    x, y, w, h = s[5]
    assert x >= 0 and y >= 0 and x + w <= SRC_W and y + h <= SRC_H, "%s: crop outside source" % s[0]
    assert w >= MIN_CROP_W, "%s: crop narrower than %d px loses too much resolution" % (s[0], MIN_CROP_W)
    assert abs(w * OUT_H - h * OUT_W) < 20 * OUT_W, "%s: crop doesn't match the %dx%d output aspect" % (s[0], OUT_W, OUT_H)
HANDLE = 0.5
HAS_VIDSTAB = "vidstabdetect" in subprocess.run(["ffmpeg", "-hide_banner", "-filters"],
                                                capture_output=True, text=True).stdout


def persp(R0, anchor, z0, z1, n):
    x, y, w, h = R0
    ax, ay = anchor
    z = "(%.5f+%.6f*in)" % (z0, (z1 - z0) / max(1, n - 1))
    X0 = "(%.3f+(%.3f)/%s)" % (ax, x - ax, z)
    X1 = "(%.3f+(%.3f)/%s)" % (ax, x + w - ax, z)
    Y0 = "(%.3f+(%.3f)/%s)" % (ay, y - ay, z)
    Y1 = "(%.3f+(%.3f)/%s)" % (ay, y + h - ay, z)
    return ("perspective=x0='{X0}':y0='{Y0}':x1='{X1}':y1='{Y0}':x2='{X0}':y2='{Y1}':x3='{X1}':y3='{Y1}'"
            ":interpolation=cubic:sense=source:eval=frame").format(X0=X0, X1=X1, Y0=Y0, Y1=Y1)


def stab_seg(name, path, t, n):
    """2-pass vidstab on a 4K segment with HANDLE seconds either side; cached."""
    out = os.path.join(SEG, name + ".mp4")
    if os.path.exists(out):
        return out
    os.makedirs(SEG, exist_ok=True)
    ss, dur = max(0, t - HANDLE), n / FPS + 2 * HANDLE
    base = ["ffmpeg", "-y", "-v", "error", "-ss", "%.3f" % ss, "-t", "%.3f" % dur, "-i", path]
    enc = ["-c:v", "libx264", "-crf", "10", "-preset", "veryfast", "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "pcm_s16le"]
    if not HAS_VIDSTAB:  # e.g. Homebrew's default ffmpeg: fall back to the built-in (weaker) deshake
        subprocess.run(base + ["-vf", "deshake=rx=64:ry=64"] + enc + [name + ".mp4"], check=True, cwd=SEG)
        return out
    subprocess.run(base + ["-vf", "vidstabdetect=shakiness=6:accuracy=15:stepsize=6:result=%s.trf" % name,
                           "-an", "-f", "null", "-"], check=True, cwd=SEG)
    subprocess.run(base + ["-vf", "vidstabtransform=input=%s.trf:smoothing=15:optzoom=1:interpol=bicubic:crop=black" % name,
                           "-c:v", "libx264", "-crf", "10", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                           "-c:a", "pcm_s16le", name + ".mp4"], check=True, cwd=SEG)
    return out


if __name__ == "__main__":
    os.makedirs(W, exist_ok=True)
    rows, f = [], 0
    for (name, sec, path, t, n, R0, anc, z0, z1, st, gr) in SHOTS:
        rows.append(dict(name=name, section=sec, src=os.path.basename(path), t_in=t, t_out=round(t + n / FPS, 3),
                         out_start=round(f / FPS, 3), out_end=round((f + n) / FPS, 3), frames=n, crop=R0,
                         anchor=anc, z=[z0, z1], stab=st, grade=gr))
        f += n
    json.dump(rows, open(os.path.join(W, "shots.json"), "w"), indent=1)
    print("total %d frames = %.3f s" % (TOTAL, TOTAL / FPS))

    args, fc = ["ffmpeg", "-y", "-v", "error", "-stats"], []
    for i, (name, sec, path, t, n, R0, anc, z0, z1, st, gr) in enumerate(SHOTS):
        if st:
            seg = stab_seg(name, path, t, n)
            args += ["-ss", "%.3f" % (t - max(0, t - HANDLE)), "-t", "%.3f" % (n / FPS + 0.5), "-i", seg]
        else:
            args += ["-ss", "%.3f" % t, "-t", "%.3f" % (n / FPS + 0.5), "-i", path]
        fc.append("[%d:v]fps=%d,trim=end_frame=%d,setpts=N/%d/TB,format=yuv420p,%s%s,"
                  "scale=%d:%d:flags=lanczos,setsar=1[v%d]" % (i, FPS, n, FPS, GRADE[gr], persp(R0, anc, z0, z1, n), OUT_W, OUT_H, i))
        fc.append("[%d:a]atrim=0:%.6f,asetpts=N/SR/TB,aresample=48000,aformat=channel_layouts=mono,"
                  "afade=t=in:d=0.01,afade=t=out:st=%.6f:d=0.01[a%d]" % (i, n / FPS, n / FPS - 0.01, i))
    fc.append("".join("[v%d]" % i for i in range(len(SHOTS))) + "concat=n=%d:v=1:a=0[v]" % len(SHOTS))
    fc.append("".join("[a%d]" % i for i in range(len(SHOTS))) + "concat=n=%d:v=0:a=1[a]" % len(SHOTS))
    args += ["-filter_complex", ";".join(fc),
             "-map", "[v]", "-c:v", "libx264", "-crf", "10", "-preset", "slow", "-g", "15", "-pix_fmt", "yuv420p",
             "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
             "-movflags", "+faststart", os.path.join(W, "plate.mp4"),
             "-map", "[a]", "-c:a", "pcm_s16le", os.path.join(W, "camaudio.wav")]
    sys.exit(subprocess.run(args).returncode)
