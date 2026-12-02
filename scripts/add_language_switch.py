"""Add an English ⇄ Español button to every page of the built site.

Run after both editions are built (the deploy workflow does this):
    python3 scripts/add_language_switch.py _build/html

The English book is at /dbmgt.github.io/... and the Spanish book at
/dbmgt.github.io/es/..., with the same page addresses, so the button just swaps
the /es prefix. It's computed in the browser at click time because MyST pages
change without a full reload as readers move from chapter to chapter.
"""
import pathlib
import sys

BASE = "/dbmgt.github.io"
MARK = "lang-switch"

SNIPPET = """<style>
#lang-switch{position:fixed;right:18px;bottom:18px;z-index:60;display:inline-flex;align-items:center;gap:.45em;
padding:.55em 1em;border-radius:999px;background:#1f5c7a;color:#efe4d0;font:600 15px/1 system-ui,sans-serif;
text-decoration:none;box-shadow:0 2px 10px rgba(0,0,0,.25);border:2px solid #efe4d0}
#lang-switch:hover,#lang-switch:focus-visible{background:#143f56;outline:3px solid #e8b33c;outline-offset:2px}
@media print{#lang-switch{display:none}}
</style>
<script>(function(){
var BASE='__BASE__';
function isEs(){var p=location.pathname;return p===BASE+'/es'||p.indexOf(BASE+'/es/')===0;}
function target(){
  var p=location.pathname, es=isEs();
  var rest=p.slice((es?BASE+'/es':BASE).length)||'/';
  return (es?BASE:BASE+'/es')+rest;
}
function ensure(){
  var a=document.getElementById('lang-switch');
  if(!a){a=document.createElement('a');a.id='lang-switch';document.body.appendChild(a);
    a.addEventListener('click',function(){a.href=target();});}
  var es=isEs();
  a.href=target();
  a.hreflang=es?'en':'es';
  a.lang=es?'en':'es';
  a.title=es?'Read this page in English':'Leer esta página en español';
  a.setAttribute('aria-label',a.title);
  a.innerHTML='<span aria-hidden="true">🌐</span>'+(es?'English':'Español');
}
window.addEventListener('load',function(){ensure();setInterval(ensure,800);});
})();</script>""".replace("__BASE__", BASE)


def main(root):
    n = 0
    for f in pathlib.Path(root).rglob("*.html"):
        html = f.read_text(encoding="utf-8")
        if MARK in html or "</body>" not in html or "/videos/" in f.as_posix():
            continue      # already done, not a page, or a video player shown inside a page
        f.write_text(html.replace("</body>", SNIPPET + "</body>", 1), encoding="utf-8")
        n += 1
    print(f"language switch added to {n} pages")
    if n == 0:
        raise SystemExit("No pages were updated; check the build output.")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "_build/html")
