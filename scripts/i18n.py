"""Build and maintain the Spanish edition (es/) from the English book.

The English pages are the source. Each page is split into translatable
segments: prose blocks (paragraphs, headings, lists, tables, admonition titles,
Mermaid diagrams) and the comments inside SQL/Python/shell code. Code itself is
copied byte for byte, so every SQL example stays identical in both editions.

Translations live in es/translations/<page>.txt, one segment per entry:

    ### 7 a1b2c3d4
    Texto traducido del segmento 7.

The 8-character fingerprint is a hash of the English text the translation was
made from. When the English changes, the fingerprint no longer matches and the
segment is reported as stale.

Commands (run from the repository root):
    python3 scripts/i18n.py sheet <page>     print the English segments of a page, numbered, with fingerprints
    python3 scripts/i18n.py build            write es/ (pages, notebooks, myst.yml) from the English + translations
    python3 scripts/i18n.py status           list missing and stale translations, page by page
    python3 scripts/i18n.py common           print segments that appear on 3+ pages (translated once, in _common.txt)

Missing or stale segments fall back to the English text in the build, so the
Spanish site always builds; `status` tells you what still needs work.
"""
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ES = ROOT / "es"
TR = ES / "translations"
SITE_EN = "https://tdbowman.github.io/dbmgt.github.io/"
SITE_ES = "https://tdbowman.github.io/dbmgt.github.io/es/"

# Text replacements applied to the built Spanish pages (outside translated text)
REWRITES = [
    (":alt: Database Management by Timothy D. Bowman. INF 251 / IM 751 / LIS 751, Spring 2027",
     ":alt: Gestión de Bases de Datos, de Timothy D. Bowman. INF 251 / IM 751 / LIS 751, primavera de 2027. Edición en español"),
    ("https://tdbowman.github.io/dbmgt.github.io/videos/module", "https://tdbowman.github.io/dbmgt.github.io/videos/es-module"),
    ("colab.research.google.com/github/tdbowman/dbmgt.github.io/blob/main/", "colab.research.google.com/github/tdbowman/dbmgt.github.io/blob/main/es/"),
]
DIRECTIVES = {"note", "tip", "warning", "danger", "important", "seealso", "admonition", "dropdown",
              "iframe", "attention", "caution", "hint", "error", "grid", "grid-item-card", "card"}


def h(text):
    return hashlib.sha1(text.strip().encode()).hexdigest()[:8]


def pages():
    return [f for f in re.findall(r"- file: (.+)", (ROOT / "myst.yml").read_text())]


# ------------------------------------------------------------------ segmentation
def triple_quote_mask(lines):
    """True for lines that start inside, or open/close, a Python triple-quoted string."""
    mask, inside = [], False
    for line in lines:
        n = line.count('"""') + line.count("'''")
        mask.append(inside or n > 0)
        if n % 2 == 1:
            inside = not inside
    return mask


def comment_split(line, lang):
    """Return (code_part, comment_text) for a line with a translatable comment, else None."""
    if lang in ("sql", ""):
        m = re.match(r"^((?:.*?\s)?--(?!-)\s?)(.*\S.*)$", line)
        if m and line.count("'", 0, m.end(1)) % 2 == 0:
            return m.group(1), m.group(2)
    if lang in ("python", "bash", "ipython"):
        quote = None
        for i, ch in enumerate(line):
            if ch in "\"'" and (quote is None or quote == ch):
                quote = None if quote else ch
            elif ch == "#" and quote is None and (i == 0 or line[i - 1] in " \t") and not line.startswith("#!"):
                text = line[i + 1:].lstrip()
                if text:
                    return line[:len(line) - len(text)], text
                return None
    return None


def segment_markdown(text):
    """Split markdown into a list of parts: ("seg", text) to translate, ("raw", text) to keep,
    ("comment", (prefix, text)) for code comments. Joining the texts back reproduces the source."""
    lines = text.split("\n")
    parts, i, n = [], 0, len(lines)
    para = []

    def flush():
        if para:
            parts.append(("seg", "\n".join(para)))
            para.clear()

    while i < n:
        line = lines[i]
        fence = re.match(r"^(\s*)(`{3,}|:{3,})(.*)$", line)
        if fence:
            flush()
            ticks, info = fence.group(2), fence.group(3).strip()
            dm = re.match(r"\{(\w[\w-]*)\}\s*(.*)$", info)
            # find the closing fence
            j = i + 1
            while j < n and not re.match(rf"^\s*{re.escape(ticks)}\s*$", lines[j]):
                j += 1
            body = lines[i + 1:j]
            close = lines[j] if j < n else ""
            if dm and dm.group(1) in DIRECTIVES:
                title = dm.group(2)
                head = line[: line.index("}") + 1]
                if title:
                    parts.append(("raw", head + " "))
                    parts.append(("seg_inline", title))
                    parts.append(("raw", "\n"))
                else:
                    parts.append(("raw", line + "\n"))
                k = 0
                while k < len(body) and re.match(r"^\s*:[\w-]+:", body[k]):
                    parts.append(("raw", body[k] + "\n"))
                    k += 1
                inner = "\n".join(body[k:])
                for p in segment_markdown(inner):
                    parts.append(p)
                parts.append(("raw", ("\n" if body[k:] else "") + close + ("\n" if j < n - 1 else "")))
            elif info.startswith("mermaid") or info.startswith("{mermaid}"):
                parts.append(("raw", line + "\n"))
                parts.append(("seg", "\n".join(body)))
                parts.append(("raw", "\n" + close + ("\n" if j < n - 1 else "")))
            elif (info.split()[0].lower() if info else "") in ("", "text") and is_prose_diagram(body):
                parts.append(("raw", line + "\n"))
                parts.append(("seg", "\n".join(body)))
                parts.append(("raw", "\n" + close + ("\n" if j < n - 1 else "")))
            else:
                lang = info.split()[0].lower() if info else ""
                parts.append(("raw", line + "\n"))
                mask = triple_quote_mask(body) if lang in ("python", "ipython") else [False] * len(body)
                for bl, in_str in zip(body, mask):
                    cs = None if in_str else (comment_split(bl, lang) if lang in ("sql", "python", "bash", "ipython", "") else None)
                    if cs:
                        parts.append(("raw", cs[0]))
                        parts.append(("seg_inline", cs[1]))
                        parts.append(("raw", "\n"))
                    else:
                        parts.append(("raw", bl + "\n"))
                parts.append(("raw", close + ("\n" if j < n - 1 else "")))
            i = j + 1
            continue
        if line.strip() == "":
            flush()
            parts.append(("raw", line + "\n" if i < n - 1 else line))
            i += 1
            continue
        if para == [] and parts and parts[-1][0] == "seg":
            pass
        para.append(line)
        if i == n - 1 or lines[i + 1].strip() == "" or re.match(r"^\s*(`{3,}|:{3,})", lines[i + 1]):
            text_block = "\n".join(para)
            para.clear()
            parts.append(("seg", text_block))
            parts.append(("raw", "\n" if i < n - 1 else ""))
        i += 1
    flush()
    return parts


def is_prose_diagram(body):
    """A plain code block that is a text diagram or plain output with English words, not code."""
    text = "\n".join(body)
    if re.search(r"\b(SELECT|CREATE|INSERT|UPDATE|DELETE|ALTER|DROP|BEGIN|COMMIT|FROM|WHERE|import|def|pip|psql|cd|sudo)\b|;|--|\$ ", text):
        return False
    return len(re.findall(r"\b[A-Za-z]{3,}\s[a-z]{2,}\b", text)) >= 1


def segments_of(parts):
    return [p[1] for p in parts if p[0] in ("seg", "seg_inline") and p[1].strip() and not is_untranslatable(p[1])]


def is_untranslatable(text):
    t = text.strip()
    return (re.fullmatch(r"[-|:\s]+", t) is not None or t.isdigit() or re.fullmatch(r"https?://\S+", t) is not None or re.fullmatch(r"<\?claude.*\?>", t) is not None
            or t.startswith("<!--"))


# ------------------------------------------------------------------ notebooks
def notebook_parts(path):
    nb = json.loads(path.read_text())
    out = []
    for c in nb["cells"]:
        src = "".join(c["source"])
        if c["cell_type"] == "markdown":
            out.append(segment_markdown(src))
        else:
            parts = []
            lang = "sql" if src.lstrip().startswith("%%sql") or src.lstrip().startswith("%sql") else "python"
            src_lines = src.split("\n")
            mask = triple_quote_mask(src_lines) if lang == "python" else [False] * len(src_lines)
            for k, bl in enumerate(src_lines):
                cs = None if mask[k] else comment_split(bl, "sql" if (lang == "sql" and k > 0) else "python")
                if cs:
                    parts += [("raw", cs[0]), ("seg_inline", cs[1]), ("raw", "\n")]
                else:
                    parts.append(("raw", bl + "\n"))
            if parts and parts[-1] == ("raw", "\n"):
                parts.pop()
            elif parts and parts[-1][0] == "raw" and parts[-1][1].endswith("\n") and not src.endswith("\n"):
                parts[-1] = ("raw", parts[-1][1][:-1])
            out.append(parts)
    return nb, out


# ------------------------------------------------------------------ translation files
def tr_path(page):
    return TR / (page.replace("/", "__") + ".txt")


def parse_tr(p):
    table = {}
    if not p.exists():
        return table
    chunks = re.split(r"^### (\d+) ([0-9a-f]{8})\s*$", p.read_text(), flags=re.M)
    for k in range(1, len(chunks), 3):
        table[chunks[k + 1]] = chunks[k + 2].strip("\n")
    return table


def load_tr(page):
    """Page translations, on top of _common.txt (segments repeated across many pages)."""
    table = parse_tr(TR / "_common.txt")
    table.update(parse_tr(tr_path(page)))
    return table


def _unused(page):
    p = tr_path(page)
    table = {}
    if not p.exists():
        return table
    chunks = re.split(r"^### (\d+) ([0-9a-f]{8})\s*$", p.read_text(), flags=re.M)
    for k in range(1, len(chunks), 3):
        table[chunks[k + 1]] = chunks[k + 2].strip("\n")
    return table


def page_segments(page):
    path = ROOT / page
    if path.suffix == ".ipynb":
        _, cells = notebook_parts(path)
        return [s for parts in cells for s in segments_of(parts)]
    return segments_of(segment_markdown(path.read_text()))


def keep_hard_breaks(en, es):
    """Markdown hard line breaks (two trailing spaces) are invisible and easy to lose in translation."""
    el, sl = en.split("\n"), es.split("\n")
    if len(el) == len(sl):
        sl = [s.rstrip() + "  " if e.endswith("  ") and not s.endswith("  ") else s for e, s in zip(el, sl)]
    return "\n".join(sl)


def set_video_durations(text):
    """The Spanish videos run a little longer than the English ones; use their real lengths."""
    f = ROOT / "videos" / "es-durations.json"
    if not f.exists():
        return text
    secs = json.loads(f.read_text())

    def fix(m):
        name = m.group(1)
        if name not in secs:
            return m.group(0)
        mm, ss = divmod(secs[name], 60)
        return re.sub(r"\(\d+:\d\d\)", f"({mm}:{ss:02d})", m.group(0), count=1)
    return re.sub(r"videos/(es-[\w-]+)\.html.*?\(\d+:\d\d\)", fix, text, flags=re.S)


def render(parts, table, stats):
    out = []
    for kind, val in parts:
        if kind in ("seg", "seg_inline") and val.strip() and not is_untranslatable(val):
            es = table.get(h(val))
            if es is None:
                stats["missing"] += 1
                out.append(val)
            else:
                stats["done"] += 1
                out.append(keep_hard_breaks(val, es))
        else:
            out.append(val)
    text = "".join(out)
    for a, b in REWRITES:
        text = text.replace(a, b)
    return text


# ------------------------------------------------------------------ commands
def cmd_sheet(page):
    """Print the segments of a page that still need translation (missing or stale)."""
    table = load_tr(page)
    for k, s in enumerate(page_segments(page), 1):
        if h(s) not in table:
            print(f"### {k} {h(s)}\n{s}\n")


def cmd_status():
    total_missing = 0
    for page in pages():
        segs = page_segments(page)
        table = load_tr(page)
        missing = [k for k, s in enumerate(segs, 1) if h(s) not in table]
        total_missing += len(missing)
        flag = "ok" if not missing else f"{len(missing)} of {len(segs)} need translation: {missing[:12]}{'…' if len(missing) > 12 else ''}"
        print(f"{page:55s} {flag}")
    print(f"\n{total_missing} segment(s) need translation")


def cmd_build():
    stats = {"done": 0, "missing": 0}
    for page in pages():
        src, dst = ROOT / page, ES / page
        dst.parent.mkdir(parents=True, exist_ok=True)
        table = load_tr(page)
        if src.suffix == ".ipynb":
            nb, cells = notebook_parts(src)
            for c, parts in zip(nb["cells"], cells):
                text = render(parts, table, stats)
                lines = text.split("\n")
                c["source"] = [l + "\n" for l in lines[:-1]] + ([lines[-1]] if lines[-1] else [])
            dst.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n")
        else:
            dst.write_text(set_video_durations(render(segment_markdown(src.read_text()), table, stats)))
    # shared assets
    for d in ["images"]:
        if (ES / d).exists():
            shutil.rmtree(ES / d)
        shutil.copytree(ROOT / d, ES / d)
    if (ES / "images" / "cover_es.jpg").exists() or (ROOT / "images" / "cover_es.jpg").exists():
        shutil.copy(ROOT / "images" / "cover_es.jpg", ES / "images" / "cover.jpg")
    build_myst_yml()
    print(f"built es/: {stats['done']} translated segments, {stats['missing']} still in English")


TOC_TITLES_ES = {
    "01 - Getting Started": "01 - Primeros pasos",
    "02 - Relational Database Foundations": "02 - Fundamentos de las bases de datos relacionales",
    "03 - Entity-Relationship Modeling": "03 - Modelado entidad-relación",
    "04 - Normalization": "04 - Normalización",
    "05 - Basic SQL": "05 - SQL básico",
    "06 - Creating and Changing Tables": "06 - Crear y modificar tablas",
    "07 - Advanced SQL I": "07 - SQL avanzado I",
    "08 - Advanced SQL II": "08 - SQL avanzado II",
    "09 - Cloud Databases": "09 - Bases de datos en la nube",
    "10 - Python & PostgreSQL Integration": "10 - Integración de Python y PostgreSQL",
    "11 - Planning a Web Application": "11 - Planificar una aplicación web",
    "12 - Beyond the Relational Database": "12 - Más allá de la base de datos relacional",
    "13 - Databases, Equity, and Justice": "13 - Bases de datos, equidad y justicia",
    "14 - Security and Privacy": "14 - Seguridad y privacidad",
    "Appendices": "Apéndices",
}


def build_myst_yml():
    y = (ROOT / "myst.yml").read_text()
    y = y.replace("id: 8b524184-434a-41d4-b3e2-3f825cfac9df", "id: 3c7e1f52-9a4d-4b8e-a6f1-2d9e8c5b7a10")
    y = y.replace("title: Introduction to Database Management", "title: Introducción a la Gestión de Bases de Datos")
    y = re.sub(r"description: .*", "description: Libro de texto del curso INF 251 / IM 751 / LIS 751 de la Escuela de Estudios de la Información de Dominican University (edición en español).", y)
    y = y.replace("keywords: [databases, PostgreSQL, SQL, data modeling, information ethics]",
                  "keywords: [bases de datos, PostgreSQL, SQL, modelado de datos, ética de la información]")
    y = y.replace("School of Information Studies, Dominican University", "Escuela de Estudios de la Información, Dominican University")
    y = re.sub(r"  bibliography:\n    - references.bib\n", "", y)
    for en, es in TOC_TITLES_ES.items():
        y = y.replace(f"title: {en}\n", f"title: {es}\n")
    y = y.replace("logo_text: Database Management", "logo_text: Gestión de Bases de Datos")
    y = re.sub(r"  nav:\n    - title: Español\n      url: \S+\n", f"  nav:\n    - title: English\n      url: {SITE_EN}\n", y)
    y = y.replace("  exclude:\n    - es/**\n", "  exclude:\n    - translations/**\n    - GLOSARIO-TRADUCCION.md\n", 1)
    (ES / "myst.yml").write_text("# Generated by scripts/i18n.py build. Edit the English myst.yml and translations instead.\n" + y)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "sheet":
        cmd_sheet(sys.argv[2])
    elif cmd == "common":
        from collections import Counter
        c = Counter(seg for p in pages() for seg in set(page_segments(p)))
        for k, (seg, n) in enumerate([x for x in c.most_common() if x[1] >= 3], 1):
            print(f"### {k} {h(seg)}\n{seg}\n")
    elif cmd == "build":
        cmd_build()
    else:
        cmd_status()
