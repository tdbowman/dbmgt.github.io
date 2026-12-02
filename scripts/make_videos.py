"""Render the chapter animations in videos/.

Each video is a list of steps. A step is one still frame (panels of SQL, tables,
bars, or a dot grid, plus a caption); the video holds each step long enough to
read its caption and crossfades between steps. The look matches the
animations in the Programming in Python textbook.

For every video this writes:
  videos/<name>.mp4   1920x1080, 30 fps, H.264 + a silent AAC track
  videos/<name>.jpg   poster frame
  videos/<name>.html  a small player page (the book shows it in an iframe)
  scripts/video_embeds/<name>.md   the embed block (player + text version) for the chapter page

Spanish edition:  python3 scripts/make_videos.py --es   writes videos/es-<name>.* from
scripts/video_storyboards_es.py and records durations in videos/es-durations.json.

Run from the repository root:  python3 scripts/make_videos.py [name ...]
Needs Pillow, numpy, ffmpeg, and the Inter and DejaVu Sans Mono fonts.
"""
import math
import re
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from video_storyboards import VIDEOS

OUT = Path("videos")
W, H, S = 1920, 1080, 2            # output size; drawn at S× then downsampled
FPS = 30
FADE = 0.45                        # crossfade between steps (seconds)

# ---------------------------------------------------------------- style
BG = (11, 16, 32)
GLOW = (22, 34, 72)
PANEL = (15, 21, 40)
BORDER = (39, 49, 82)
TEXT = (232, 236, 246)
MUTED = (125, 136, 166)
LABEL = (200, 208, 228)
GOLD = (242, 184, 75)
GREEN = (108, 214, 140)
RED = (240, 113, 103)
BLUE = (125, 196, 250)
TEAL = (94, 210, 200)
HL_ROW = (58, 50, 34)       # warm highlight
NEW_ROW = (26, 58, 44)      # green tint
BAD_ROW = (70, 32, 34)      # red tint
DIM_ROW = None

INTER = "/usr/share/fonts/opentype/inter/"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
_fonts = {}


def font(kind, size):
    key = (kind, size)
    if key not in _fonts:
        path = {"regular": INTER + "Inter-Regular.otf", "medium": INTER + "Inter-Medium.otf",
                "semibold": INTER + "Inter-SemiBold.otf", "bold": INTER + "Inter-Bold.otf",
                "italic": INTER + "Inter-Italic.otf", "mono": MONO}[kind]
        _fonts[key] = ImageFont.truetype(path, size * S)
    return _fonts[key]


def background():
    y, x = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
    d = np.sqrt(((x - 0.18 * W * S) / (W * S)) ** 2 + ((y + 0.1 * H * S) / (H * S * 0.9)) ** 2)
    t = np.clip(1 - d / 0.75, 0, 1) ** 1.6
    img = np.zeros((H * S, W * S, 3), np.float32)
    for c in range(3):
        img[..., c] = BG[c] + (GLOW[c] - BG[c]) * t
    return Image.fromarray(img.astype(np.uint8))


_BG = None


def P(v):
    return int(round(v * S))


def spaced(d, xy, text, f, fill, tracking):
    x, y = xy
    for ch in text:
        d.text((P(x), P(y)), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) / S + tracking
    return x


def wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) / S <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def rrect(d, box, r, fill=None, outline=None, width=2):
    x0, y0, x1, y1 = box
    d.rounded_rectangle((P(x0), P(y0), P(x1), P(y1)), radius=P(r), fill=fill, outline=outline, width=P(width) if outline else 0)


# ---------------------------------------------------------------- SQL colouring
KW = set("""SELECT FROM WHERE AND OR NOT IN IS NULL JOIN LEFT RIGHT INNER FULL ON AS GROUP BY ORDER
HAVING LIMIT INSERT INTO VALUES UPDATE SET DELETE CREATE INDEX TABLE BEGIN COMMIT ROLLBACK OVER
PARTITION DESC ASC EXPLAIN ANALYZE RETURNING WITH DISTINCT CASE WHEN THEN ELSE END""".split())
FN = {"count", "sum", "avg", "rank", "round", "now", "min", "max", "row_number"}


def sql_tokens(line):
    if line.strip().startswith("--"):
        return [(line, MUTED)]
    out = []
    for tok in re.findall(r"'[^']*'|--.*$|\w+|\s+|[^\w\s]", line):
        if tok.startswith("--"):
            out.append((tok, MUTED))
        elif tok.startswith("'"):
            out.append((tok, BLUE))
        elif tok.upper() in KW and tok.isupper():
            out.append((tok, (255, 138, 128)))
        elif tok.lower() in FN:
            out.append((tok, TEAL))
        elif tok.isdigit():
            out.append((tok, GOLD))
        else:
            out.append((tok, TEXT))
    return out


# ---------------------------------------------------------------- panels
def panel_frame(d, box, label, sub=None, dot=GOLD):
    x0, y0, x1, y1 = box
    rrect(d, box, 22, fill=PANEL, outline=BORDER, width=2)
    d.ellipse((P(x0 + 30), P(y0 + 27), P(x0 + 42), P(y0 + 39)), fill=dot)
    spaced(d, (x0 + 56, y0 + 18), label.upper(), font("bold", 24), LABEL, 3)
    if sub:
        f = font("regular", 23)
        tw = d.textlength(sub, font=f) / S
        d.text((P(x1 - 30 - tw), P(y0 + 19)), sub, font=f, fill=MUTED)
    d.line((P(x0), P(y0 + 60), P(x1), P(y0 + 60)), fill=BORDER, width=P(2))
    return (x0, y0 + 60, x1, y1)


def draw_code(d, inner, p):
    x0, y0, x1, y1 = inner
    size = p.get("size", 30)
    f = font("mono", size)
    lh = size * 1.55
    hl = set(p.get("hl", []))
    bad = set(p.get("bad", []))
    dim = set(p.get("dim", []))
    y = y0 + 22
    for i, line in enumerate(p["lines"], 1):
        if i in hl or i in bad:
            col = HL_ROW if i in hl else BAD_ROW
            d.rectangle((P(x0 + 2), P(y - 6), P(x1 - 2), P(y + lh - 10)), fill=col)
            d.rectangle((P(x0 + 2), P(y - 6), P(x0 + 8), P(y + lh - 10)), fill=GOLD if i in hl else RED)
        if p.get("numbers", True):
            d.text((P(x0 + 26), P(y)), f"{i:>2}", font=f, fill=(84, 94, 124))
            x = x0 + 26 + size * 1.9
        else:
            x = x0 + 30
        for tok, colr in sql_tokens(line):
            if i in dim:
                colr = (80, 90, 118)
            d.text((P(x), P(y)), tok, font=f, fill=colr)
            x += d.textlength(tok, font=f) / S
        y += lh


def draw_table(d, inner, p):
    x0, y0, x1, y1 = inner
    cols = p["cols"]
    rows = p["rows"]
    size = p.get("size", 27)
    fb, fr, fi = font("semibold", size - 3), font("regular", size), font("italic", size)
    pad = 26
    widths = []
    for ci, c in enumerate(cols):
        w = d.textlength(c, font=fb) / S
        for r in rows:
            w = max(w, d.textlength(str(r["cells"][ci]) if r["cells"][ci] is not None else "NULL", font=fr) / S)
        widths.append(w)
    avail = (x1 - x0) - 2 * pad
    gap = max(24, (avail - sum(widths)) / max(1, len(cols) - 1)) if len(cols) > 1 else 0
    if sum(widths) + gap * (len(cols) - 1) > avail:
        gap = 24
    rh = size * 1.75
    y = y0 + 18
    x = x0 + pad
    for ci, c in enumerate(cols):
        d.text((P(x), P(y)), c, font=fb, fill=MUTED)
        x += widths[ci] + gap
    y += rh
    d.line((P(x0 + pad), P(y - 10), P(x1 - pad), P(y - 10)), fill=BORDER, width=P(1.5))
    for r in rows:
        style = r.get("style")
        bg = {"hl": HL_ROW, "new": NEW_ROW, "bad": BAD_ROW}.get(style)
        if bg:
            d.rounded_rectangle((P(x0 + 10), P(y - 8), P(x1 - 10), P(y + rh - 14)), radius=P(8), fill=bg)
        x = x0 + pad
        for ci, v in enumerate(r["cells"]):
            colr = TEXT
            cell_style = r.get("cell", {}).get(ci)
            if style == "dim":
                colr = (88, 98, 126)
            if v is None:
                d.text((P(x), P(y)), "NULL", font=fi, fill=MUTED)
            else:
                if cell_style == "hl":
                    colr = GOLD
                elif cell_style == "bad":
                    colr = RED
                elif cell_style == "new":
                    colr = GREEN
                d.text((P(x), P(y)), str(v), font=fr, fill=colr)
            x += widths[ci] + gap
        y += rh
    if p.get("note"):
        f = font("medium", 24)
        d.text((P(x0 + pad), P(y1 - 46)), p["note"], font=f, fill=p.get("note_color", MUTED))


def draw_bars(d, inner, p):
    x0, y0, x1, y1 = inner
    items = p["items"]
    vmax = p.get("max") or max(it["value"] for it in items)
    fl, fv = font("medium", 27), font("semibold", 27)
    label_w = max(d.textlength(it["label"], font=fl) / S for it in items) + 30
    has_notes = any(it.get("note") for it in items)
    note_x = x1 - 330
    bx0, bx1 = x0 + 30 + label_w, (note_x - 170 if has_notes else x1 - 170)
    n = len(items)
    top = y0 + 70
    rowh = min(80, (y1 - top - 30) / n)
    if p.get("line") is not None:          # draw the reference line first, under the bars and labels
        lx = bx0 + (bx1 - bx0) * p["line"] / vmax
        for yy in range(int(top - 10), int(top + n * rowh), 16):
            d.line((P(lx), P(yy), P(lx), P(yy + 8)), fill=GOLD, width=P(2.5))
        lf = font("medium", 23)
        lw = d.textlength(p.get("line_label", ""), font=lf) / S
        d.text((P(lx - lw / 2), P(top - 46)), p.get("line_label", ""), font=lf, fill=GOLD)
    for k, it in enumerate(items):
        y = top + k * rowh
        colr = it.get("color", BLUE)
        d.text((P(x0 + 30), P(y + rowh * 0.22)), it["label"], font=fl, fill=TEXT if colr != MUTED else MUTED)
        wbar = (bx1 - bx0) * it["value"] / vmax
        rrect(d, (bx0, y + rowh * 0.18, bx0 + max(wbar, 4), y + rowh * 0.78), 8, fill=colr)
        vt = it.get("text", str(it["value"]))
        vw = d.textlength(vt, font=fv) / S
        d.rectangle((P(bx0 + wbar + 8), P(y + rowh * 0.16), P(bx0 + wbar + 22 + vw), P(y + rowh * 0.8)), fill=PANEL)
        d.text((P(bx0 + wbar + 14), P(y + rowh * 0.22)), vt, font=fv, fill=TEXT)
        if it.get("note"):
            d.text((P(note_x), P(y + rowh * 0.26)), it["note"], font=font("regular", 24), fill=MUTED)


def draw_dots(d, inner, p):
    x0, y0, x1, y1 = inner
    cols, rows = p.get("cols", 30), p.get("rows", 14)
    found = set(p.get("found", []))
    scanned = p.get("scanned", 0)            # how many cells (in reading order) have been read
    touched = set(p.get("touched", []))
    gx = (x1 - x0 - 80) / (cols - 1)
    gy = (y1 - y0 - 110) / (rows - 1)
    r = min(gx, gy) * 0.28
    for k in range(cols * rows):
        cx = x0 + 40 + (k % cols) * gx
        cy = y0 + 40 + (k // cols) * gy
        if k in found and (k < scanned or k in touched):
            colr, rr = GREEN, r * 1.5
        elif k < scanned or k in touched:
            colr, rr = (150, 128, 86), r
        else:
            colr, rr = (52, 62, 92), r
        d.ellipse((P(cx - rr), P(cy - rr), P(cx + rr), P(cy + rr)), fill=colr)
    if p.get("note"):
        d.text((P(x0 + 40), P(y1 - 52)), p["note"], font=font("medium", 25), fill=p.get("note_color", MUTED))


def draw_big(d, inner, p):
    x0, y0, x1, y1 = inner
    f = font("bold", p.get("size", 120))
    tw = d.textlength(p["text"], font=f) / S
    cy = y0 + (y1 - y0) * 0.38
    d.text((P((x0 + x1) / 2 - tw / 2), P(cy - p.get("size", 120) * 0.6)), p["text"], font=f, fill=p.get("color", TEXT))
    for k, line in enumerate(p.get("lines", [])):
        fs = font("regular", 32)
        sw = d.textlength(line, font=fs) / S
        d.text((P((x0 + x1) / 2 - sw / 2), P(cy + p.get("size", 120) * 0.55 + k * 46)), line, font=fs, fill=MUTED)


def draw_bullets(d, inner, p):
    x0, y0, x1, y1 = inner
    f = font("regular", p.get("size", 31))
    y = y0 + 34
    for b in p["items"]:
        colr = GOLD if b.startswith("!") else TEXT
        b = b.lstrip("!")
        d.ellipse((P(x0 + 34), P(y + 14), P(x0 + 44), P(y + 24)), fill=colr)
        for k, line in enumerate(wrap(d, b, f, x1 - x0 - 100)):
            d.text((P(x0 + 64), P(y)), line, font=f, fill=colr if colr == GOLD else TEXT)
            y += p.get("size", 31) * 1.35
        y += 18


DRAW = {"code": draw_code, "table": draw_table, "bars": draw_bars, "dots": draw_dots,
        "big": draw_big, "bullets": draw_bullets}

LAYOUTS = {
    "full": [(80, 150, 1840, 850)],
    "lr": [(80, 150, 1060, 850), (1100, 150, 1840, 850)],
    "rl": [(80, 150, 900, 850), (940, 150, 1840, 850)],
    "half": [(80, 150, 950, 850), (990, 150, 1840, 850)],
    "l2r": [(80, 150, 1000, 850), (1040, 150, 1840, 490), (1040, 510, 1840, 850)],
    "l3r": [(80, 150, 900, 850), (940, 150, 1840, 370), (940, 385, 1840, 610), (940, 625, 1840, 850)],
    "top2": [(80, 150, 1840, 400), (80, 420, 1840, 850)],
    "three": [(80, 150, 640, 850), (680, 150, 1240, 850), (1280, 150, 1840, 850)],
}


def render_step(video, step, progress):
    global _BG
    if _BG is None:
        _BG = background()
    img = _BG.copy()
    d = ImageDraw.Draw(img)
    # progress bar
    d.rectangle((0, 0, P(W * progress), P(6)), fill=GOLD)
    if step.get("key"):
        x = 160
        spaced(d, (x, 335), f"{UI['key']} · {UI['module']} {video['module']}", font("bold", 30), GOLD, 5)
        y = 400
        for line in wrap(d, step["key"], font("bold", 78), 1560):
            d.text((P(x), P(y)), line, font=font("bold", 78), fill=TEXT)
            y += 96
        y += 34
        for line in wrap(d, step["sub"], font("regular", 38), 1500):
            d.text((P(x), P(y)), line, font=font("regular", 38), fill=MUTED)
            y += 56
        return img.resize((W, H), Image.LANCZOS)
    # header
    x = spaced(d, (80, 58), f"{UI['module']} {video['module']}", font("bold", 28), GOLD, 5)
    d.text((P(x + 22), P(50)), video["title"], font=font("semibold", 40), fill=TEXT)
    pill = step.get("pill", "")
    if pill:
        f = font("bold", 29)
        tw = d.textlength(pill, font=f) / S
        bx1, bx0 = 1840, 1840 - tw - 92
        rrect(d, (bx0, 46, bx1, 108), 31, outline=GOLD, width=2.5)
        d.ellipse((P(bx0 + 30), P(70), P(bx0 + 44), P(84)), fill=GOLD)
        d.text((P(bx0 + 58), P(58)), pill, font=f, fill=GOLD)
    # panels
    boxes = LAYOUTS[step.get("layout", "full")]
    for box, p in zip(boxes, step["panels"]):
        inner = panel_frame(d, box, p.get("label", ""), p.get("sub"), p.get("dot", GOLD))
        DRAW[p["kind"]](d, inner, p)
    # caption
    f = font("medium", 40)
    lines = wrap(d, step["caption"], f, 1690)
    d.rectangle((P(80), P(892), P(87), P(892 + 56 * len(lines) + 4)), fill=GOLD)
    for k, line in enumerate(lines):
        d.text((P(114), P(890 + 56 * k)), line, font=f, fill=TEXT)
    return img.resize((W, H), Image.LANCZOS)


def hold_seconds(step):
    if step.get("key"):
        return 7.5
    words = len(step["caption"].split())
    return max(4.0, 2.4 + words * 0.36) + step.get("extra", 0)


def ff(args):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y"] + args)
    if r.returncode:
        raise SystemExit("ffmpeg failed: " + " ".join(args))


ENC = ["-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS)]


def build(name, video, tmp):
    stills = []
    steps = video["steps"]
    for i, st in enumerate(steps):
        p = tmp / f"{name}_{i:02d}.png"
        render_step(video, st, (i + 1) / len(steps)).save(p)
        stills.append(p)
    parts, total = [], 0.0
    for i, (st, png) in enumerate(zip(steps, stills)):
        dur = hold_seconds(st)
        out = tmp / f"{name}_part{i:02d}.tmp.mp4"
        final = tmp / f"{name}_part{i:02d}.mp4"
        last = i == len(steps) - 1
        fade_out = f",fade=t=out:st={dur - 0.7:.2f}:d=0.7" if last else ""
        if i == 0:
            ff(["-framerate", str(FPS), "-i", str(png), "-vf",
                f"format=yuv420p,loop=-1:1,trim=duration={dur:.2f},fade=t=in:st=0:d=0.5{fade_out}"] + ENC + [str(out)])
        else:
            ff(["-framerate", str(FPS), "-i", str(stills[i - 1]), "-framerate", str(FPS), "-i", str(png),
                "-filter_complex",
                f"[0]format=yuv420p,loop=-1:1,trim=duration={FADE},settb=1/{FPS},setpts=N/{FPS}/TB[a];"
                f"[1]format=yuv420p,loop=-1:1,trim=duration={dur + FADE:.2f},settb=1/{FPS},setpts=N/{FPS}/TB[b];"
                f"[a][b]xfade=transition=fade:duration={FADE}:offset=0{fade_out}[v]",
                "-map", "[v]"] + ENC + [str(out)])
        out.rename(final)
        parts.append(final)
        total += dur
    listing = tmp / f"{name}_list.txt"
    listing.write_text("".join(f"file '{p}'\n" for p in parts))
    silent = tmp / f"{name}_video.mp4"
    ff(["-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(silent)])
    tmp_out = tmp / f"{name}.final.mp4"
    ff(["-i", str(silent), "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "64k", "-shortest",
        "-movflags", "+faststart", str(tmp_out)])
    shutil.move(tmp_out, OUT / f"{name}.mp4")
    Image.open(stills[video.get("poster", 1)]).convert("RGB").save(OUT / f"{name}.jpg", quality=82)
    return total


def player_html(name, video, seconds):
    t = f"{UI['animation']} {video['module']}: {video['title']}"
    return f"""<!doctype html>
<html lang="{UI['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<style>
  html, body {{ margin: 0; height: 100%; background: #0b1020; }}
  video {{ display: block; width: 100%; height: 100%; object-fit: contain; background: #0b1020; }}
</style>
</head>
<body>
<video controls preload="metadata" playsinline poster="{name}.jpg"
       aria-label="{t}. {UI['aria']}">
  <source src="{name}.mp4" type="video/mp4">
  {UI['fallback'].format(name=name)}
</video>
</body>
</html>
"""


def text_version(video):
    out, last = [], None
    for st in video["steps"]:
        if st.get("key"):
            out.append(f"\n**Key idea:** {st['key']} {st['sub']}")
            continue
        if st.get("pill") != last:
            out.append(f"\n**{st['pill']}**\n")
            last = st.get("pill")
        out.append(f"- {st['caption']}")
    return "\n".join(out).strip() + "\n"


def embed_block(name, video, seconds):
    m, s = divmod(int(round(seconds)), 60)
    return f""":::{{iframe}} https://tdbowman.github.io/dbmgt.github.io/videos/{name}.html
:width: 100%
:label: {name}-animation

**Module {video['module']} animation ({m}:{s:02d}).** {video['blurb']} Pause anytime.
:::

:::{{dropdown}} Text version of the animation
{text_version(video)}:::
"""


UI_TEXT = {
    "en": {"lang": "en", "module": "MODULE", "key": "KEY IDEA", "animation": "Module",
           "aria": "A text version is on the textbook page below the video.",
           "fallback": 'Your browser can\'t play this video. <a href="{name}.mp4">Download it</a> instead.'},
    "es": {"lang": "es", "module": "MÓDULO", "key": "IDEA CLAVE", "animation": "Animación del módulo",
           "aria": "Hay una versión en texto en la página del libro, debajo del video.",
           "fallback": 'Tu navegador no puede reproducir este video. <a href="{name}.mp4">Descárgalo</a>.'},
}
UI = UI_TEXT["en"]


def main():
    global VIDEOS, UI
    OUT.mkdir(exist_ok=True)
    args = sys.argv[1:]
    lang = "es" if "--es" in args else "en"
    args = [a for a in args if a != "--es"]
    if lang == "es":
        from video_storyboards_es import spanish_videos
        VIDEOS, UI = spanish_videos(), UI_TEXT["es"]
        args = [a if a.startswith("es-") else "es-" + a for a in args]
    names = args or list(VIDEOS)
    durations_file = OUT / "es-durations.json"
    durations = json.loads(durations_file.read_text()) if durations_file.exists() else {}
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for name in names:
            video = VIDEOS[name]
            build(name, video, tmp)
            secs = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                         str(OUT / f"{name}.mp4")], capture_output=True, text=True).stdout)
            (OUT / f"{name}.html").write_text(player_html(name, video, secs))
            if lang == "en":
                (Path("scripts/video_embeds") / f"{name}.md").write_text(embed_block(name, video, secs))
            else:   # the Spanish embeds live in the translated overview pages; i18n.py fills in these durations
                durations[name] = round(secs)
                durations_file.write_text(json.dumps(durations, indent=1, sort_keys=True) + "\n")
            print(f"{name}: {secs:.1f} s")


if __name__ == "__main__":
    main()
