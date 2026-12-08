"""Calm Scandinavian carousel renderer. Usage: python3 render.py post.json outdir"""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
M = 110
C = {"bg": "#F3EFE8", "sand": "#E6DCCD", "sage": "#A7B49E", "ink": "#2E3833", "soft": "#7C857F", "deep": "#3F5147"}
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + {"l": "Inter-Light.otf", "r": "Inter-Regular.otf", "m": "Inter-Medium.otf", "s": "Inter-SemiBold.otf", "xl": "Inter-ExtraLight.otf"}[w], s)

def wrap(d, text, f, maxw):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split(" "):
            t = (cur + " " + word).strip()
            if d.textlength(t, font=f) <= maxw: cur = t
            else: lines.append(cur); cur = word
        lines.append(cur)
    return lines

def block(d, y, text, f, color, maxw=W - 2 * M, lh=1.28):
    for ln in wrap(d, text, f, maxw):
        d.text((M, y), ln, font=f, fill=color)
        y += int(f.size * lh)
    return y

def slide(s, i, n, handle):
    dark = s.get("dark", False)
    bg, ink, soft = (C["deep"], C["bg"], C["sand"]) if dark else (C["bg"], C["ink"], C["soft"])
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    if s.get("circle"):
        d.ellipse((W - 470, 150, W - 110, 510), fill=C["sage"] if not dark else "#566B5F")
    y = 300 if s.get("circle") else 230
    if s.get("kicker"):
        d.text((M, y - 90), s["kicker"].upper(), font=font("m", 26), fill=soft)
        d.line((M, y - 45, M + 60, y - 45), fill=C["sage"], width=3)
    if s.get("title"):
        y = block(d, y + (260 if s.get("circle") else 0), s["title"], font("l", s.get("size", 76)), ink, lh=1.18) + 50
    if s.get("body"):
        y = block(d, y, s["body"], font("r", 38), ink if dark else C["ink"], lh=1.45) + 30
    for k, item in enumerate(s.get("list", [])):
        num, txt = item
        d.text((M, y), num, font=font("l", 52), fill=C["sage"])
        yy = block(d, y + 6, txt, font("r", 38), ink, maxw=W - 2 * M - 110) if False else None
        lines = wrap(d, txt, font("r", 38), W - 2 * M - 110)
        for j, ln in enumerate(lines):
            d.text((M + 110, y + 10 + j * 50), ln, font=font("r", 38), fill=ink)
        y += max(90, 50 * len(lines) + 40)
    if s.get("note"):
        block(d, H - 300, s["note"], font("l", 32), soft, lh=1.4)
    d.text((M, H - 110), handle, font=font("m", 26), fill=soft)
    ctr = f"{i}/{n}"
    d.text((W - M - d.textlength(ctr, font=font("m", 26)), H - 110), ctr, font=font("m", 26), fill=soft)
    return im

if __name__ == "__main__":
    post = json.load(open(sys.argv[1])); out = sys.argv[2]
    n = len(post["slides"])
    for i, s in enumerate(post["slides"], 1):
        slide(s, i, n, post.get("handle", "@maly.krok.adhd")).save(os.path.join(out, f"slide{i}.jpg"), quality=92)
