"""Calm 9:16 Instagram reel from JSON.

Usage: python3 template/reel.py reels/RNN/reel.json reels/RNN   ->  reel.mp4 + cover.jpg

reel.json: {"palette": "sage", "scenes": [{"small": "...", "big": "...", "sec": 3}, ...]}
`small` appears first, `big` 0.7 s later. *word* = accent colour. Last scene is dark (CTA).
Text stays inside Instagram's safe area (buttons on the right, caption at the bottom).
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw
from render import PALETTES, PAL_KEYS, font, text_block

W, H, FPS = 1080, 1920, 30
X, MAXW = 110, 800          # right-hand buttons need ~150 px
STEP_BASE, STEP_W, STEP_H = 1480, 130, 80

def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
def mix(a, b, t): return tuple(round(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))
def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3

def frame(scenes, k, t, P):
    s, n = scenes[k], len(scenes)
    dark = k == n - 1
    bg, ink, soft = (P["deep"], P["on_deep"], P["tint"]) if dark else (P["bg"], P["ink"], P["soft"])
    hl = P["accent"] if dark else P["accent2"]
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    # staircase: one more small step in every scene
    for j in range(k + 1):
        g = ease(t / 0.5) if j == k else 1
        top = STEP_BASE - (j + 1) * STEP_H * g
        col = P["accent2"] if j == k else P["accent"]
        d.rectangle((X + j * STEP_W, top, X + (j + 1) * STEP_W - 10, STEP_BASE), fill=col)
    # the very first frame must already show the hook (it is what people see while scrolling)
    a = 1 if k == 0 else ease(t / 0.35)
    b = 1 if k == 0 else ease((t - 0.7) / 0.4)
    y = 330
    if s.get("small"):
        y = text_block(d, X, y + (1 - a) * 24, s["small"], font("r", 50), mix(bg, soft, a), mix(bg, hl, a), maxw=MAXW, lh=1.35) + 40
    if s.get("big") and b > 0:
        text_block(d, X, y + (1 - b) * 24, s["big"], font("l", s.get("size", 86)), mix(bg, ink, b), mix(bg, hl, b), maxw=MAXW, lh=1.16)
    d.text((X, STEP_BASE + 24), "@maly.krok.adhd", font=font("m", 30), fill=soft)
    return im

if __name__ == "__main__":
    spec, out = json.load(open(sys.argv[1])), sys.argv[2]
    P = dict(zip(PAL_KEYS, PALETTES[spec.get("palette", "sage")]))
    sc = spec["scenes"]
    frame(sc, 0, 99, P).save(os.path.join(out, "cover.jpg"), quality=92)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest", "-c:v", "libx264",
        "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-movflags", "+faststart", os.path.join(out, "reel.mp4")],
        stdin=subprocess.PIPE)
    for k, s in enumerate(sc):
        still = None
        for i in range(int(s["sec"] * FPS)):
            t = i / FPS
            if t > 1.2:
                still = still or frame(sc, k, t, P).tobytes(); ff.stdin.write(still)
            else:
                ff.stdin.write(frame(sc, k, t, P).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
