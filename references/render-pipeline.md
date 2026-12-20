# Render pipeline (ffmpeg plate + HyperFrames overlay)

Copy `templates/` into a project folder. Three stages; a ~25 s reel builds in a couple of minutes.

1. **Plate** - `python build_plate.py`: the shot list (source, in-point, frames, crop, push anchor, zoom,
   stabilize, grade) -> `work/plate.mp4` + `work/camaudio.wav` + `work/shots.json`.
2. **Graphics** - `python build_comp.py`: STYLE / CAPTIONS / CHIPS -> `hf/index.html` (preview over the
   footage: `npx hyperframes preview hf`) and `hf-overlay/index.html` (graphics only, transparent).
3. **Overlay render** - `npx -y hyperframes render hf-overlay --format png-sequence -o work/ovl`
   (delete `work/ovl` first). On Windows-on-ARM, HyperFrames' managed Chrome is x64: point
   `HYPERFRAMES_BROWSER_PATH` at a native Edge/Chrome and set `HYPERFRAMES_RENDER_LOCK=off`.
   On Debian/Ubuntu where `~/.cache` defaults to mode `775`, HyperFrames refuses the shared-writable
   cache directory: point `HYPERFRAMES_CACHE_DIR` at a private (`chmod 700`) directory, or run
   `chmod go-w ~/.cache`.
   Then `python finish.py`: music offset, SFX timing, loudness, composite, contact sheet.

## Techniques
- **Source handling:** copy clips locally first. iPhone 4K MOVs are 3840x2160 with rotation -90
  (display 2160x3840).
- **Camera moves without jitter:** ffmpeg `perspective` with `eval=frame` (corner expressions of the frame
  index `in`, `sense=source`, cubic), then lanczos to 1080x1920. This is sub-pixel, unlike `zoompan`.
  Scale a crop about an anchor point: `rect(z) = A + (R0 - A) / z`. Put the anchor near the subject so
  handheld drift doesn't push it out of frame.
- **Colour:** composite in `gbrp` with explicit bt709 in/out matrices, or saturated accents shift.
- **Fonts:** vendor the Google variable TTFs (Montserrat, Inter; SIL OFL) into `fonts/`.
- **Pick steady in-points by numbers:** decode 270x480 gray at 10 fps; per-frame Laplacian variance (focus)
  + mean absolute frame difference (motion). Windows with diff < ~4 are steady.
- **Locate the product for crops:** a `drawgrid` overlay on a downscaled frame (every 72 px on a 432x768
  frame = 360 source px).
- **Stabilize:** two-pass `vidstabdetect` / `vidstabtransform` (or `deshake`), then crop from the 4K
  source. Stabilizing can't fix motion blur.
- **Music:** find a section with no breakdown that covers the whole reel (short-term LUFS stays flat) and
  start it on a downbeat so the cuts land on the grid.
- `hyperframes check` warns `line_unread` on word-by-word captions; that's expected for this style.
- **Style mockups as stills:** a standalone HTML page over a plate frame, screenshotted headless
  (`chrome --headless=new --screenshot=out.png --window-size=1080,1920 file:///...#variant`), then
  `hstack` the options side by side.
- **Reference reels:** `yt-dlp -f "bv*[height<=1280]+ba/b" --merge-output-format mp4 URL`; count cuts with
  `select='gt(scene,0.30)',showinfo`; compare caption styles with strips (`fps=8/DUR,tile=8x1`).
- **Shell loops:** pass `-nostdin` to ffmpeg inside `while read` loops (it eats stdin and mangles the list).
- **Long jobs:** hand big renders and full-folder footage catalogues to a background worker with the
  project paths, the locked style and the verification checklist.
