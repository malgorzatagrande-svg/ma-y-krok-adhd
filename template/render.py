"""Calm Scandinavian carousel renderer for @maly.krok.adhd.

Usage: python3 template/render.py posts/NNN/post.json posts/NNN

Every post gets its own look, while staying inside one brand:
  * palette  - one of PALETTES (colour family of the whole post)
  * cover    - one of COVERS (composition of slide 1)
  * lists    - one of LISTS (how numbered lists are drawn)
  * inner slides rotate between a few calm layouts (plain / panel / bar / tint)

By default the style is picked from the post number (folder name NNN), so
consecutive posts never look the same. Override in post.json:
  "style": {"palette": "fjord", "cover": "arch", "lists": "cards"}
and per slide: "layout": "plain" | "panel" | "bar" | "tint".

Text: wrap words in *asterisks* in a title to colour them with the accent.
Old post.json files (with "circle" / "dark") still render.
"""
import json, sys, os, re
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
M = 110
FOOT_Y = H - 110          # baseline area of handle / progress
CONTENT_BOTTOM = H - 175  # nothing (except footer) goes below this

PALETTES = {
    #          bg         tint       accent     accent2    ink        soft       deep       on_deep
    "sage":   ("#F3EFE8", "#E6DCCD", "#A7B49E", "#D08B62", "#2E3833", "#7C857F", "#3F5147", "#F3EFE8"),
    "terracotta": ("#F5EFE6", "#EEDFCF", "#D08B62", "#A7B49E", "#3A2E28", "#8A7A6E", "#6B4636", "#F5EFE6"),
    "fjord":  ("#EEF0EE", "#DDE4E5", "#8FA7B3", "#D08B62", "#26343D", "#6F7D85", "#2F4553", "#EEF0EE"),
    "birch":  ("#EFE9DD", "#E2D7C2", "#9C9B6B", "#C98A6B", "#34322A", "#7F7A6B", "#4A4A36", "#EFE9DD"),
    "clay":   ("#F4ECE7", "#EBDAD1", "#C99A8B", "#8FA7B3", "#3B2F2D", "#86746F", "#5A403B", "#F4ECE7"),
}
PAL_KEYS = ("bg", "tint", "accent", "accent2", "ink", "soft", "deep", "on_deep")
PAL_ORDER = ["sage", "terracotta", "fjord", "birch", "clay"]
COVERS = ["circle", "arch", "block", "steps", "split", "frame"]
LISTS = ["num", "dots", "cards"]
SERIF_COVERS = {"arch", "block", "frame"}
INNER = ["plain", "panel", "bar", "tint"]

HERE = os.path.dirname(os.path.abspath(__file__))
INTER = "/usr/share/fonts/opentype/inter/"
_FONTS = {"xl": INTER + "Inter-ExtraLight.otf", "l": INTER + "Inter-Light.otf", "r": INTER + "Inter-Regular.otf",
          "m": INTER + "Inter-Medium.otf", "s": INTER + "Inter-SemiBold.otf",
          "serif": os.path.join(HERE, "fonts", "InstrumentSerif-Regular.ttf"),
          "serif-i": os.path.join(HERE, "fonts", "InstrumentSerif-Italic.ttf")}
_cache = {}
def font(w, s):
    k = (w, int(s))
    if k not in _cache: _cache[k] = ImageFont.truetype(_FONTS[w], int(s))
    return _cache[k]

# ---------- rich text (supports *highlight*) ----------
def tokens(text):
    """-> list of paragraphs, each a list of (word, highlighted)."""
    paras, hl = [], False
    for para in text.split("\n"):
        out = []
        for w in para.split(" "):
            if not w: continue
            start = w.startswith("*"); w = w[1:] if start else w
            end = w.endswith("*"); w = w[:-1] if end else w
            if start: hl = True
            out.append((w, hl))
            if end: hl = False
        paras.append(out)
    return paras

def wrap(d, text, f, maxw):
    lines = []
    for para in tokens(text):
        cur = []
        for tok in para:
            t = " ".join(x for x, _ in cur + [tok])
            if cur and d.textlength(t, font=f) > maxw:
                lines.append(cur); cur = [tok]
            else:
                cur.append(tok)
        lines.append(cur)
    return lines

def line_w(d, ln, f): return d.textlength(" ".join(w for w, _ in ln), font=f)

def text_block(d, x, y, text, f, color, hl_color=None, maxw=W - 2 * M, lh=1.28, align="left", dry=False):
    """Draw (or measure if dry) a wrapped block. Returns new y."""
    sp = d.textlength(" ", font=f)
    for ln in wrap(d, text, f, maxw):
        if not dry:
            xx = x if align == "left" else x + (maxw - line_w(d, ln, f)) / 2
            for w, hl in ln:
                d.text((xx, y), w, font=f, fill=(hl_color or color) if hl else color)
                xx += d.textlength(w, font=f) + sp
        y += int(f.size * lh)
    return y

# ---------- small brand elements ----------
def footer(d, i, n, handle, col, active, cover=False):
    d.text((M, FOOT_Y), handle, font=font("m", 26), fill=col)
    if cover and n > 1:   # swipe cue on the cover
        t = "przesuń  →"
        f = font("m", 26)
        d.text((W - M - d.textlength(t, font=f), FOOT_Y), t, font=f, fill=col)
        return
    r, gap = 6, 22        # progress dots
    x0 = W - M - (n - 1) * gap - 2 * r
    for k in range(n):
        cx = x0 + k * gap + r; cy = FOOT_Y + 17
        if k == i - 1: d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=active)
        else: d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=2)

def kicker(d, x, y, text, P, color=None, line=None):
    d.text((x, y), text.upper(), font=font("m", 26), fill=color or P["soft"])
    d.line((x, y + 45, x + 60, y + 45), fill=line or P["accent"], width=3)
    return y + 90

def title_font(serif, size):
    return font("serif", size * 1.22) if serif else font("l", size)

# ---------- covers (slide 1) ----------
def cover(s, P, kind, i, n, handle):
    im = Image.new("RGB", (W, H), P["bg"]); d = ImageDraw.Draw(im)
    size = s.get("size", 76)
    title = s.get("title", "")
    serif = kind in SERIF_COVERS
    ink, soft, hl = P["ink"], P["soft"], P["accent2"]
    maxw = W - 2 * M

    def fit(maxh, sz, mw=maxw, lh=1.12):
        while sz > 40:
            f = title_font(serif, sz)
            if text_block(d, 0, 0, title, f, ink, maxw=mw, lh=lh, dry=True) <= maxh: return f
            sz -= 3
        return title_font(serif, sz)

    if kind == "circle":       # original look, kept as one option
        d.ellipse((W - 470, 150, W - 110, 510), fill=P["accent"])
        kicker(d, M, 210, s.get("kicker", ""), P)
        f = fit(CONTENT_BOTTOM - 560, size)
        text_block(d, M, 560, title, f, ink, hl, lh=1.16)

    elif kind == "arch":       # tall Scandinavian arch on the right, title on the left
        ax0, ax1, atop = W - 430, W - M + 20, 470
        r = (ax1 - ax0) // 2
        d.rectangle((ax0, atop + r, ax1, H - 170), fill=P["accent"])
        d.line((M, H - 170, ax1, H - 170), fill=P["accent"], width=3)
        d.ellipse((ax0, atop, ax1, atop + 2 * r), fill=P["accent"])
        d.ellipse((ax0 + 70, atop + 300, ax0 + 150, atop + 380), fill=P["tint"])  # small sun
        kicker(d, M, 200, s.get("kicker", ""), P)
        f = fit(CONTENT_BOTTOM - 320, size + 6, mw=ax0 - M - 40, lh=1.04)
        text_block(d, M, 320, title, f, ink, hl, maxw=ax0 - M - 40, lh=1.04)

    elif kind == "block":      # full deep colour, big serif title
        im = Image.new("RGB", (W, H), P["deep"]); d = ImageDraw.Draw(im)
        ink, soft = P["on_deep"], P["tint"]
        d.ellipse((W - 330, -170, W + 170, 330), fill=P["accent"])
        kicker(d, M, 210, s.get("kicker", ""), P, color=P["tint"], line=P["accent"])
        f = fit(CONTENT_BOTTOM - 420, size + 10, lh=1.04)
        h = text_block(d, 0, 0, title, f, ink, lh=1.04, dry=True)
        text_block(d, M, max(420, CONTENT_BOTTOM - 40 - h), title, f, ink, P["accent"], lh=1.04)

    elif kind == "steps":      # "mały krok" staircase motif
        sw, sh, k = 150, 95, 4
        x0 = W - M - k * sw + 30
        for j in range(k):
            x = x0 + j * sw
            col = P["accent"] if j < k - 1 else P["accent2"]
            d.rectangle((x, CONTENT_BOTTOM - (j + 1) * sh, x + sw - 10, CONTENT_BOTTOM), fill=col)
        kicker(d, M, 210, s.get("kicker", ""), P)
        f = fit(CONTENT_BOTTOM - k * sh - 60 - 320, size)
        text_block(d, M, 320, title, f, ink, hl, lh=1.16)

    elif kind == "split":      # tinted top half with a rising sun, title below
        top = 560
        d.rectangle((0, 0, W, top), fill=P["tint"])
        d.pieslice((W // 2 - 230, top - 230, W // 2 + 230, top + 230), 180, 360, fill=P["accent"])
        d.line((M, top, W - M, top), fill=P["accent"], width=3)
        kicker(d, M, 120, s.get("kicker", ""), P)
        f = fit(CONTENT_BOTTOM - top - 90, size)
        text_block(d, M, top + 90, title, f, ink, hl, lh=1.16)

    elif kind == "frame":      # thin frame, centred editorial serif
        d.rounded_rectangle((60, 60, W - 60, H - 170), radius=40, outline=P["accent"], width=3)
        kt = s.get("kicker", "").upper(); kf = font("m", 26)
        d.text(((W - d.textlength(kt, font=kf)) / 2, 190), kt, font=kf, fill=soft)
        d.ellipse((W // 2 - 9, 260, W // 2 + 9, 278), fill=P["accent2"])
        f = fit(CONTENT_BOTTOM - 520, size + 10, lh=1.04)
        h = text_block(d, 0, 0, title, f, ink, lh=1.04, dry=True)
        y = 330 + (H - 170 - 330 - h) // 2 - 20
        text_block(d, M, y, title, f, ink, hl, lh=1.04, align="center")
    footer(d, i, n, handle, soft, P["accent"], cover=True)
    return im

# ---------- inner slides ----------
def draw_list(d, y, items, style, P, ink, dry=False):
    fr = font("r", 38)
    for k, (num, txt) in enumerate(items):
        if style == "cards":
            lines = wrap(d, txt, fr, W - 2 * M - 150)
            h = 50 * len(lines) + 50
            if not dry:
                d.rounded_rectangle((M, y, W - M, y + h), radius=22, fill=P["tint"])
                nf = font("serif", 60) if num.isdigit() else font("l", 44)
                d.text((M + 40, y + (18 if num.isdigit() else 24)), num, font=nf, fill=P["accent2"])
                for j, ln in enumerate(lines):
                    d.text((M + 120, y + 25 + j * 50), " ".join(w for w, _ in ln), font=fr, fill=ink)
            y += h + 18
        else:
            lines = wrap(d, txt, fr, W - 2 * M - 110)
            if not dry:
                if style == "dots" and num.isdigit():
                    d.ellipse((M, y + 4, M + 62, y + 66), fill=P["accent"])
                    nf = font("m", 30)
                    d.text((M + 31 - d.textlength(num, font=nf) / 2, y + 16), num, font=nf, fill=P["bg"])
                else:
                    d.text((M, y), num, font=font("l", 52), fill=P["accent"])
                for j, ln in enumerate(lines):
                    d.text((M + 110, y + 10 + j * 50), " ".join(w for w, _ in ln), font=fr, fill=ink)
            y += max(90, 50 * len(lines) + 40)
    return y

def inner(s, P, layout, lists, serif, i, n, handle, dark=False):
    if dark:
        bg, ink, soft, hl = P["deep"], P["on_deep"], P["tint"], P["accent"]
    elif layout == "tint":
        bg, ink, soft, hl = P["tint"], P["ink"], P["soft"], P["accent2"]
    else:
        bg, ink, soft, hl = P["bg"], P["ink"], P["soft"], P["accent2"]
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)

    if dark:   # CTA slide: quiet corner shape + bookmark
        d.pieslice((W - 260, H - 170 - 260, W + 260, H - 170 + 260), 180, 270, fill=P["accent"])
        bx, by = W - M - 46, 150
        d.polygon([(bx, by), (bx + 46, by), (bx + 46, by + 64), (bx + 23, by + 46), (bx, by + 64)], fill=P["accent2"])
    elif layout == "bar":
        d.rectangle((0, 0, 18, H), fill=P["accent"])
    elif layout == "tint":
        d.ellipse((W - 180, -120, W + 120, 180), fill=P["accent"])

    note_f = font("l", 32)
    note_w = W - 2 * M - (240 if dark else 0)
    note_h = text_block(d, 0, 0, s["note"], note_f, soft, maxw=note_w, dry=True) if s.get("note") else 0
    limit = CONTENT_BOTTOM - (note_h + 50 if note_h else 0)

    def content(dry, size):
        y = 230
        if s.get("kicker") and not dry:
            kicker(d, M, y - 90, s["kicker"], P, color=soft, line=P["accent"])
        if s.get("title"):
            y = text_block(d, M, y, s["title"], title_font(serif, size), ink, hl, lh=1.08 if serif else 1.18, dry=dry) + 50
        if s.get("body"):
            y = text_block(d, M, y, s["body"], font("r", 38), ink, hl, lh=1.45, dry=dry) + 30
        if s.get("list"):
            y = draw_list(d, y, s["list"], lists, P, ink, dry=dry)
        return y

    size = s.get("size", 70)
    while size > 40 and content(True, size) > limit: size -= 3
    if layout == "panel" and not dark:
        bottom = min(content(True, size) + 40, limit - 20)
        d.rounded_rectangle((60, 100, W - 60, max(bottom, 560)), radius=36, fill=P["tint"])
    content(False, size)
    if note_h:
        y = CONTENT_BOTTOM - note_h
        if not dark: d.line((M, y - 25, M + 40, y - 25), fill=P["accent2"], width=3)
        text_block(d, M, y, s["note"], note_f, soft, maxw=note_w)
    footer(d, i, n, handle, soft, P["accent"] if not dark else P["accent2"])
    return im

# ---------- post ----------
def post_number(out, post):
    if "n" in post: return int(post["n"])
    m = re.search(r"(\d+)", os.path.basename(os.path.normpath(out)))
    return int(m.group(1)) if m else 1

def choose_style(post, num):
    st = dict(post.get("style", {}))
    st.setdefault("palette", PAL_ORDER[(num - 1) % len(PAL_ORDER)])
    st.setdefault("cover", COVERS[(num - 1) % len(COVERS)])
    st.setdefault("lists", LISTS[(num - 1) % len(LISTS)])
    return st

def render(post, out):
    num = post_number(out, post)
    st = choose_style(post, num)
    P = dict(zip(PAL_KEYS, PALETTES[st["palette"]]))
    serif = st.get("serif", st["cover"] in SERIF_COVERS)
    handle = post.get("handle", "@maly.krok.adhd")
    slides = post["slides"]; n = len(slides)
    files = []
    for i, s in enumerate(slides, 1):
        if i == 1:
            im = cover(s, P, st["cover"], i, n, handle)
        else:
            layout = s.get("layout", INNER[(num + i) % len(INNER)])
            im = inner(s, P, layout, st["lists"], serif, i, n, handle, dark=s.get("dark", False))
        p = os.path.join(out, f"slide{i}.jpg"); im.save(p, quality=92); files.append(p)
    return st, files

if __name__ == "__main__":
    post = json.load(open(sys.argv[1]))
    st, _ = render(post, sys.argv[2])
    print("style:", st)
