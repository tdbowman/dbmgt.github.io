"""Spanish versions of the storyboards in video_storyboards.py.

Captions, step titles (pills), video titles, and blurbs are NOT duplicated here:
they are taken from the Spanish translations of the module overview pages
(es/translations/), where each video's text version already lives. That keeps
the Spanish video and the Spanish text version under it word-for-word identical,
and `python3 scripts/i18n.py status` reports them if the English ever changes.

What is here: the "key idea" slides and the short labels drawn inside panels.
SQL code, column names, and data values stay in English, as in the book.
"""
import copy
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import i18n  # noqa: E402
from video_storyboards import VIDEOS  # noqa: E402

KEYS = {
    "module02-keys": ("Guarda cada dato una vez y conecta las tablas con claves.",
                      "Las claves primarias identifican las filas; las claves foráneas apuntan a ellas. Eso es lo que mantiene coherente una base de datos relacional cuando las cosas cambian."),
    "module04-normalization": ("Normaliza para que cada dato viva exactamente en un lugar.",
                               "Un valor por celda (1FN). Cada columna depende de toda la clave (2FN) y de nada más que la clave (3FN)."),
    "module07-joins": ("INNER JOIN muestra quién coincidió. LEFT JOIN muestra quién no.",
                       "Cuando las filas sin coincidencia son parte de la historia, usa un LEFT JOIN y mira con atención los NULL."),
    "module07-window-functions": ("GROUP BY resume. Las funciones de ventana agregan contexto a cada fila.",
                                  "Usa OVER () para totales y proporciones, ORDER BY para clasificaciones y totales acumulados, y PARTITION BY para empezar de nuevo en cada grupo."),
    "module08-transactions": ("Una transacción es todo o nada.",
                              "BEGIN, haz los cambios y luego COMMIT para conservarlos todos o ROLLBACK para deshacerlos todos. La atomicidad protege los datos, y a la persona que está en el mostrador."),
    "module08-indexes": ("Los índices sacrifican un poco de velocidad de escritura a cambio de lecturas mucho más rápidas.",
                         "Agrega uno cuando una consulta lea muchas filas para quedarse con pocas, y demuestra que ayudó con EXPLAIN ANALYZE, antes y después."),
    "module13-averages": ("Desagrega. Los promedios ocultan a quién se deja fuera.",
                          "GROUP BY es una herramienta de equidad: desglosa cada medida importante por los grupos a los que atiendes y mira quién queda al fondo."),
}

# Short strings drawn inside panels (exact matches). Anything not listed is left as is:
# table and column names, SQL, people's and places' names, numbers.
PANEL = {
    "one row per checkout": "una fila por préstamo",
    "what a loan needs": "lo que necesita un préstamo",
    "Who borrowed it?": "¿Quién lo tomó?",
    "Which copy?": "¿Qué ejemplar?",
    "When?": "¿Cuándo?",
    "a poor design": "un mal diseño",
    "An update anomaly: the same fact, stored three times, now disagrees.":
        "Una anomalía de actualización: el mismo dato, guardado tres veces, ya no coincide.",
    "one row per new patron": "una fila por usuario nuevo",
    "6 rows": "6 filas", "8 rows": "8 filas", "2 rows": "2 filas",
    "newest": "lo más reciente",
    "  -- power failure!": "  -- ¡se va la luz!",
    "44,491 rows": "44,491 filas",
    "reading…": "leyendo…",
    "every row read": "se leyeron todas las filas",
    "sorted": "ordenado",
    "only 15 rows read": "solo se leyeron 15 filas",
    "15 matches": "15 coincidencias",
    "15 matches, nothing else touched": "15 coincidencias, nada más se tocó",
    "where the rows are": "dónde están las filas",
    "what an index costs": "lo que cuesta un índice",
    "Every INSERT, UPDATE, and DELETE must update the index too, so writes get slower.":
        "Cada INSERT, UPDATE y DELETE también tiene que actualizar el índice, así que las escrituras se vuelven más lentas.",
    "Each index takes disk space.": "Cada índice ocupa espacio en disco.",
    "Small tables and columns with only a few distinct values rarely benefit.":
        "Las tablas pequeñas y las columnas con pocos valores distintos rara vez se benefician.",
    "!Foreign keys are not indexed automatically in PostgreSQL. Add those yourself.":
        "!PostgreSQL no indexa automáticamente las claves foráneas. Agrégalas tú.",
    "average hold wait, all branches": "espera promedio de una reserva, todas las sucursales",
    "average hold wait by pickup branch": "espera promedio de una reserva por sucursal de recogida",
}
PATTERNS = [
    (r"^(\d+(?:\.\d+)?) days$", r"\1 días"),
    (r"^system average: (\d+(?:\.\d+)?) days$", r"promedio del sistema: \1 días"),
    (r"^income (\$[\d,]+)$", r"ingreso \1"),
    (r"^15 rows: (.*)$", r"15 filas: \1"),
    (r"^rows (.*)$", r"filas \1"),
]


def _panel_text(s):
    if s in PANEL:
        return PANEL[s]
    for pat, rep in PATTERNS:
        if re.match(pat, s):
            return re.sub(pat, rep, s)
    return s


def _walk(x):
    """Translate the strings inside a panel (labels, notes, bullet items); code and data stay as they are."""
    if isinstance(x, dict):
        return {k: _walk(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_walk(v) for v in x]
    if isinstance(x, tuple):
        return tuple(_walk(v) for v in x)
    if isinstance(x, str):
        return _panel_text(x)
    return x


def _text_from_pages(name, video):
    """Spanish title, blurb, pills, and captions, read from the translated overview page."""
    page = next(p for p in i18n.pages() if f"videos/{name}.html" in (i18n.ROOT / p).read_text())
    table = i18n.load_tr(page)

    def es(en):
        t = table.get(i18n.h(en))
        if t is None:
            raise SystemExit(f"{name}: no Spanish translation yet for: {en[:70]}  ({page})")
        return t

    title = es(f"## Watch: {video['title']}")
    title = re.sub(r"^## Video:\s*", "", title)
    en_text = (i18n.ROOT / page).read_text()
    blurb_en = re.search(rf"\*\*Module {video['module']} animation \(\d+:\d\d\)\.\*\* {re.escape(video['blurb'])} Pause anytime\.", en_text).group(0)
    blurb = re.search(r"\*\*\s(.*?)\s*Puedes pausarla", es(blurb_en)).group(1)
    pills, captions = {}, []
    steps = [s for s in video["steps"] if not s.get("key")]
    k = 0
    while k < len(steps):
        pill = steps[k]["pill"]
        group = []
        while k < len(steps) and steps[k]["pill"] == pill:
            group.append(steps[k]["caption"])
            k += 1
        pills[pill] = es(f"**{pill}**").strip("*")
        lines = es("\n".join(f"- {c}" for c in group)).split("\n")
        if len(lines) != len(group):
            raise SystemExit(f"{name}: Spanish text version of '{pill}' has {len(lines)} lines, expected {len(group)}")
        captions += [ln[2:] if ln.startswith("- ") else ln for ln in lines]
    return title, blurb, pills, captions


def spanish_videos():
    out = {}
    for name, video in VIDEOS.items():
        v = copy.deepcopy(video)
        title, blurb, pills, captions = _text_from_pages(name, video)
        v["title"], v["blurb"] = title, blurb
        caps = iter(captions)
        for st in v["steps"]:
            if st.get("key"):
                st["key"], st["sub"] = KEYS[name]
                continue
            st["pill"] = pills[st["pill"]]
            st["caption"] = next(caps)
            st["panels"] = [_walk(p) for p in st["panels"]]
        out["es-" + name] = v
    return out


if __name__ == "__main__":
    for name, v in spanish_videos().items():
        print(name, "|", v["title"], "|", v["blurb"])
        for st in v["steps"]:
            print("   ", st.get("pill", "KEY"), "::", st.get("caption", st.get("key")))
