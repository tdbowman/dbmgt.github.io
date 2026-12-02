"""Draw the textbook cover, logo, favicon, and SVG mark.

Classic three-band Penguin layout, matching the Programming in Python
textbook (tdbowman.github.io/426python.github.io) but in Pelican blue.

Run from the repository root:  python3 scripts/make_cover.py
Needs Pillow and the Gillius ADF (Gill Sans-style) and DejaVu Sans Mono fonts.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path("images")
OUT.mkdir(exist_ok=True)

BLUE = (31, 92, 122)        # Pelican blue band
DEEP = (20, 63, 86)         # emblem strokes
CREAM = (239, 228, 208)
INK = (35, 31, 28)
GOLD = (232, 179, 60)
DOT = (118, 158, 178)

S = 2                        # draw at 2x, then downsample for smooth edges
W, H = 1000 * S, 1500 * S

ADF = "/usr/share/fonts/truetype/adf/"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
def gill(size, bold=True):
    return ImageFont.truetype(ADF + ("GilliusADFNo2-Bold.otf" if bold else "GilliusADFNo2-Regular.otf"), size * S)
def mono(size):
    return ImageFont.truetype(MONO, size * S)


def spaced(draw, cx, y, text, font, fill, tracking):
    """Draw text centered on cx with extra letter spacing (tracking in px)."""
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * S * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + tracking * S


def emblem(draw, cx, cy, scale):
    """A database cylinder drawn in the dot-grid / path style of the Python mark."""
    u = scale * S
    rx, ry = 70 * u, 20 * u            # ellipse radii of each disk
    top, gap = cy - 62 * u, 52 * u
    lw = int(9 * u)
    # faint dot grid behind the cylinder
    for gx in range(-3, 4):
        for gy in range(-2, 3):
            if (abs(gx) == 3 and gy > -2) or gy == 2:
                x, y = cx + gx * 40 * u, cy + gy * 40 * u
                r = 5 * u
                draw.ellipse((x - r, y - r, x + r, y + r), fill=DOT)
    # cylinder: three stacked disks joined by side walls
    for i in range(3):
        y = top + i * gap
        draw.arc((cx - rx, y - ry, cx + rx, y + ry), 0, 180, fill=DEEP, width=lw)
    draw.ellipse((cx - rx, top - ry, cx + rx, top + ry), outline=DEEP, width=lw)
    for side in (-1, 1):
        x = cx + side * rx - (lw / 2 if side > 0 else -lw / 2)
        draw.line((x, top, x, top + 2 * gap), fill=DEEP, width=lw)
    # query path leaving the cylinder, ending in the gold diamond
    p0 = (cx, top + 2 * gap + ry)
    path = [p0, (cx, p0[1] + 18 * u), (cx + 105 * u, p0[1] + 18 * u), (cx + 105 * u, top - 10 * u)]
    draw.line(path, fill=DEEP, width=lw, joint="curve")
    r0 = 13 * u
    draw.ellipse((p0[0] - r0, p0[1] - r0, p0[0] + r0, p0[1] + r0), fill=DEEP)
    dx, dy, d = path[-1][0], path[-1][1] - 18 * u, 24 * u
    draw.polygon([(dx, dy - d), (dx + d, dy), (dx, dy + d), (dx - d, dy)], fill=GOLD)


TEXT = {
    "en": dict(top2="DOMINICAN · SCHOOL OF INFORMATION STUDIES", tagline="DATA, DESIGN, AND SOCIETY",
               title=["DATABASE", "MANAGEMENT"], edition=None, term="SPRING 2027",
               bottom="MODELING  ·  SQL  ·  APPLICATIONS  ·  SOCIETY", out="cover.jpg"),
    "es": dict(top2="DOMINICAN · ESCUELA DE ESTUDIOS DE LA INFORMACIÓN", tagline="DATOS, DISEÑO Y SOCIEDAD",
               title=["GESTIÓN DE", "BASES DE DATOS"], edition="EDICIÓN EN ESPAÑOL", term="PRIMAVERA 2027",
               bottom="MODELADO  ·  SQL  ·  APLICACIONES  ·  SOCIEDAD", out="cover_es.jpg"),
}


def cover(lang="en"):
    t = TEXT[lang]
    img = Image.new("RGB", (W, H), BLUE)
    d = ImageDraw.Draw(img)
    band_top, band_bot = 443 * S, 1057 * S
    d.rectangle((0, band_top, W, band_bot), fill=CREAM)
    d.rectangle((42 * S, 32 * S, W - 42 * S, 410 * S), outline=CREAM, width=3 * S)
    d.rectangle((42 * S, 1090 * S, W - 42 * S, 1468 * S), outline=CREAM, width=3 * S)
    cx = W / 2

    spaced(d, cx, 188 * S, "INF 251 · IM 751 · LIS 751", mono(27), CREAM, 9)
    spaced(d, cx, 246 * S, t["top2"], mono(13), CREAM, 5 if lang == "en" else 3)

    spaced(d, cx, 562 * S, t["tagline"], mono(15), BLUE, 6)
    size = 100
    while max(d.textlength(line, font=gill(size)) for line in t["title"]) > 840 * S:
        size -= 2                                   # shrink longer titles to fit the band
    for i, line in enumerate(t["title"]):
        f = gill(size)
        w = d.textlength(line, font=f)
        d.text((cx - w / 2, (628 + (100 - size) / 2 + i * 100) * S), line, font=f, fill=INK)
    d.rectangle((cx - 130 * S, 864 * S, cx + 130 * S, 868 * S), fill=BLUE)
    spaced(d, cx, 908 * S, "TIMOTHY D. BOWMAN", gill(30), INK, 6)
    if t["edition"]:
        spaced(d, cx, 975 * S, t["edition"], mono(15), BLUE, 6)

    spaced(d, cx, 1110 * S, t["term"], mono(20), CREAM, 8)
    d.ellipse((cx - 95 * S, 1165 * S, cx + 95 * S, 1407 * S), fill=CREAM)
    emblem(d, cx, 1286 * S, 0.62)
    spaced(d, cx, 1436 * S, t["bottom"], mono(12), CREAM, 4)

    img = img.resize((1000, 1500), Image.LANCZOS)
    img.save(OUT / t["out"], quality=92, progressive=True)


def logo():
    n = 512 * S
    img = Image.new("RGB", (n, n), BLUE)
    d = ImageDraw.Draw(img)
    d.rectangle((26 * S, 26 * S, n - 26 * S, n - 26 * S), outline=CREAM, width=3 * S)
    d.ellipse((108 * S, 62 * S, n - 108 * S, n - 62 * S), fill=CREAM)
    emblem(d, n / 2, n / 2 + 4 * S, 1.0)
    img = img.resize((512, 512), Image.LANCZOS)
    img.save(OUT / "logo.png")
    img.resize((64, 64), Image.LANCZOS).save(OUT / "favicon.ico", sizes=[(16, 16), (32, 32), (64, 64)])


if __name__ == "__main__":
    cover("en")
    cover("es")
    logo()
    print("wrote images/cover.jpg, images/cover_es.jpg, images/logo.png, images/favicon.ico")
