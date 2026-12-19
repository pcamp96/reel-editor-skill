"""Stage 2: HyperFrames composition (captions + spec cards). Edit STYLE / CAPTIONS / CHIPS and run.

Writes two HyperFrames projects:
  hf/          index.html with the footage plate under the graphics (preview: npx hyperframes preview hf)
  hf-overlay/  the same page, graphics only on a transparent stage (render as a PNG sequence)

Needs fonts/Montserrat-VF.ttf, fonts/Inter-VF.ttf (Google Fonts, SIL OFL) and gsap.min.js
(set GSAP_PATH, or the script downloads it from jsDelivr).
"""
import json
import os
import shutil
import urllib.request

from reel_format import H, P, W

D = os.path.dirname(os.path.abspath(__file__))
FPS = 30
def plate_duration(default_frames=402):
    """Reel length in seconds from work/shots.json (written by build_plate.py)."""
    p = os.path.join(D, "work", "shots.json")
    if os.path.exists(p):
        rows = json.load(open(p))
        return sum(r["frames"] for r in rows) / FPS
    return default_frames / FPS


DUR = plate_duration()

STYLE = dict(accent="#E4002B", offwhite="#F4F1EA", ink="#111111", cap_font="Montserrat", cap_weight=900,
             cap_size=P["cap_size"], cap_center_y=P["cap_center_y"], cap_max_w=P["cap_max_w"], cap_min_size=P["cap_min_size"],
             chip_size=P["chip_size"], chip_top=P["chip_top"], chip_left=P["chip_left"], chip_align=P["chip_align"])

# Placeholder VO timed at ~2.7 words/s: (text, start). Each group holds until the next one starts.
# *word* = accent colour. None = clear the screen. Re-time to the recorded VO.
CAPTIONS = [
    ("This tiny PC", 0.10), ("looks like", 0.90), ("a *console*...", 1.45),
    ("but inside", 2.40), ("there's a", 2.95), ("*Ryzen* AI 9,", 3.50), ("*32* gigs", 4.10), ("of RAM,", 4.60),
    ("and a", 5.05), ("*terabyte* SSD.", 5.40),
    ("Next, I'm", 7.00), ("loading it up", 7.50), ("with games.", 8.20),
    ("Follow along!", 9.30), (None, 12.40),
]
# Spec cards: (key, label, enter time). Land each one on its VO word.
CHIPS = [("CPU", "Ryzen AI 9 365", 3.50), ("RAM", "32 GB", 4.10), ("SSD", "1 TB", 5.40)]
CHIPS_OUT = 6.60
COMP_ID = "reel"


def cap_html(text):
    out = []
    for w in text.split(" "):
        if w.startswith("*"):
            core = w[1:w.index("*", 1)]
            tail = w[w.index("*", 1) + 1:]
            out.append('<span class="k">%s</span>%s' % (core, tail))
        else:
            out.append(w)
    return " ".join(out)


def page(overlay):
    s = STYLE
    caps, js = [], []
    for i, (text, t) in enumerate(CAPTIONS):
        if text is None:
            continue
        t_end = CAPTIONS[i + 1][1] if i + 1 < len(CAPTIONS) else DUR
        cid = "c%02d" % i
        caps.append('<div class="cap" id="%s"><span class="w">%s</span></div>' % (cid, cap_html(text)))
        js.append("tl.set('#%s', {autoAlpha: 1}, %.3f);" % (cid, t))
        js.append("tl.fromTo('#%s .w', {scale: 0.94}, {scale: 1.08, duration: 0.07, ease: 'power2.out', immediateRender: false}, %.3f);" % (cid, t))
        js.append("tl.to('#%s .w', {scale: 1.0, duration: 0.11, ease: 'power2.inOut'}, %.3f);" % (cid, t + 0.07))
        js.append("tl.set('#%s', {autoAlpha: 0}, %.3f);" % (cid, t_end))
    chips = []
    for i, (key, label, t) in enumerate(CHIPS):
        chips.append('<div class="chip" id="chip%d"><span class="lbl"><span class="key">%s</span> %s</span></div>' % (i, key, label))
        js.append("tl.fromTo('#chip%d', {autoAlpha: 0, y: 30, scale: 0.7}, {autoAlpha: 1, y: 0, scale: 1, duration: 0.25, ease: 'back.out(2)', immediateRender: false}, %.3f);" % (i, t))
        js.append("tl.to('#chip%d', {autoAlpha: 0, y: -30, scale: 0.9, duration: 0.2, ease: 'power2.in'}, %.3f);" % (i, CHIPS_OUT + 0.05 * i))
    video = "" if overlay else (
        '    <video id="bg-video" src="plate.mp4" playsinline muted data-start="0" data-duration="%.3f" data-track-index="1"></video>\n' % DUR)
    bg = "transparent" if overlay else s["ink"]
    css = """
@font-face { font-family: 'Montserrat'; src: url('fonts/Montserrat-VF.ttf') format('truetype'); font-weight: 100 900; }
@font-face { font-family: 'Inter'; src: url('fonts/Inter-VF.ttf') format('truetype'); font-weight: 100 900; }
html, body { margin: 0; padding: 0; background: BG; }
#stage { position: relative; width: SWpx; height: SHpx; overflow: hidden; background: BG; }
#bg-video { position: absolute; left: 0; top: 0; width: SWpx; height: SHpx; object-fit: cover; }
/* captions: one group at a time, centred, white with a solid ink stroke + hard drop (no blur, no glow) */
.cap { position: absolute; left: 0; width: SWpx; top: CAPYpx; height: 0; visibility: hidden; opacity: 0;
       display: flex; justify-content: center; align-items: center; }
.cap .w { display: inline-block; white-space: nowrap; transform-origin: 50% 50%;
          font-family: 'CAPFONT', sans-serif; font-weight: CAPW; font-size: CAPSIZEpx; line-height: 1;
          letter-spacing: -0.01em; text-transform: uppercase; color: #FFFFFF;
          -webkit-text-stroke: 14px INK; paint-order: stroke fill; text-shadow: 0 7px 0 INK; }
.cap .k { color: ACCENT; }
/* spec cards: off-white labels, stepped pixel corners, accent underline, accent key */
#chips { position: absolute; left: CHIPLpx; width: calc(SWpx - CHIPLpx); top: CHIPTpx; display: flex; flex-direction: column; align-items: CHIPALIGN; gap: 24px; }
.chip { position: relative; display: inline-flex; align-items: center; padding: 20px 44px 30px; background: OFFWHITE;
        box-shadow: inset 0 -14px 0 ACCENT; visibility: hidden; opacity: 0; transform-origin: 50% 50%;
        clip-path: polygon(0 12px,12px 12px,12px 0,calc(100% - 12px) 0,calc(100% - 12px) 12px,100% 12px,100% calc(100% - 12px),calc(100% - 12px) calc(100% - 12px),calc(100% - 12px) 100%,12px 100%,12px calc(100% - 12px),0 calc(100% - 12px)); }
.chip .lbl { font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: CHIPSIZEpx; line-height: 1;
             color: INK; text-transform: uppercase; letter-spacing: -0.005em; white-space: nowrap; }
.chip .key { color: ACCENT; }
"""
    for k, v in dict(SW=W, SH=H, CHIPL=s["chip_left"], CHIPALIGN=s["chip_align"], BG=bg, CAPY=s["cap_center_y"], CAPFONT=s["cap_font"], CAPW=s["cap_weight"], CAPSIZE=s["cap_size"],
                     INK=s["ink"], ACCENT=s["accent"], OFFWHITE=s["offwhite"], CHIPT=s["chip_top"],
                     CHIPSIZE=s["chip_size"]).items():
        css = css.replace(k, str(v))
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>%s</style>
</head>
<body>
  <div id="stage" data-composition-id="%s" data-start="0" data-duration="%.3f" data-fps="%d" data-width="%d" data-height="%d">
%s    <div id="chips">%s</div>
    %s
    <script src="gsap.min.js"></script>
    <script>
      (function () {
        // keep captions inside the safe width: shrink a group that runs wide
        document.querySelectorAll('.cap .w').forEach(function (w) {
          let fs = parseFloat(getComputedStyle(w).fontSize);
          while (w.getBoundingClientRect().width > CAPMAXW && fs > CAPMINSIZE) { fs -= 2; w.style.fontSize = fs + 'px'; }
        });
        const tl = window.gsap.timeline({ paused: true });
        %s
        tl.to({}, { duration: %.3f }, 0);
        window.__timelines = window.__timelines || {};
        window.__timelines["%s"] = tl;
      })();
    </script>
  </div>
</body>
</html>
""".replace("CAPMAXW", str(s["cap_max_w"])).replace("CAPMINSIZE", str(s["cap_min_size"])) % (css, COMP_ID, DUR, FPS, W, H, video, "".join(chips), "\n    ".join(caps), "\n        ".join(js), DUR, COMP_ID)


def gsap_path():
    p = os.environ.get("GSAP_PATH") or os.path.join(D, "gsap.min.js")
    if not os.path.exists(p):
        urllib.request.urlretrieve("https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js", p)
    return p


if __name__ == "__main__":
    gsap = gsap_path()
    for name, overlay in (("hf", False), ("hf-overlay", True)):
        out = os.path.join(D, name)
        os.makedirs(os.path.join(out, "fonts"), exist_ok=True)
        for f in ("Montserrat-VF.ttf", "Inter-VF.ttf"):
            shutil.copy(os.path.join(D, "fonts", f), os.path.join(out, "fonts", f))
        shutil.copy(gsap, os.path.join(out, "gsap.min.js"))
        plate = os.path.join(D, "work", "plate.mp4")
        if not overlay and os.path.exists(plate):
            shutil.copy(plate, os.path.join(out, "plate.mp4"))
        open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(page(overlay))
        open(os.path.join(out, "hyperframes.json"), "w", encoding="utf-8").write(json.dumps({
            "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
            "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}}, indent=2))
        print("wrote", out)
