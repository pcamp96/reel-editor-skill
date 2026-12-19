"""Shared output format for build_plate.py, build_comp.py and finish.py.

Set FORMAT here (or the REEL_FORMAT environment variable):
  "vertical"  - 1080x1920 Reels / Shorts / TikTok, from 2160x3840 (rotated phone 4K) sources
  "landscape" - 1920x1080 regular YouTube, from 3840x2160 (4K) sources
"""
import os

FORMAT = os.environ.get("REEL_FORMAT", "vertical")

PRESETS = {
    "vertical": dict(
        W=1080, H=1920, SRC_W=2160, SRC_H=3840,
        # word-by-word captions ~64% down, big; spec cards stacked centre-top
        cap_center_y=1230, cap_size=92, cap_max_w=800, cap_min_size=56,
        chip_top=245, chip_left=0, chip_align="center", chip_size=66,
        # platform UI: no text in the top 12%, bottom 20%, right 12%
        safe=dict(top=0.12, bottom=0.20, left=0.0, right=0.12),
    ),
    "landscape": dict(
        W=1920, H=1080, SRC_W=3840, SRC_H=2160,
        # subtitle-style captions in the lower third; spec cards stacked top-left
        cap_center_y=900, cap_size=64, cap_max_w=1500, cap_min_size=44,
        chip_top=110, chip_left=110, chip_align="flex-start", chip_size=52,
        # title-safe 90%; keep the bottom-right clear for YouTube's end-screen/watermark area
        safe=dict(top=0.05, bottom=0.05, left=0.05, right=0.05),
    ),
}

if FORMAT not in PRESETS:
    raise SystemExit("REEL_FORMAT must be one of: %s" % ", ".join(PRESETS))
P = PRESETS[FORMAT]
W, H, SRC_W, SRC_H = P["W"], P["H"], P["SRC_W"], P["SRC_H"]
# Quality floor: crops at least 75% of the source width (never upscale; 1620 px on a 2160 source,
# 2880 px on a 3840 source).
MIN_CROP_W = int(SRC_W * 0.75)
ASPECT = (W, H)
