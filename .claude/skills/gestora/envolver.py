"""Envuelve revision/tablero.html en su esqueleto y lo deja en revision/tablero-index.html,
listo para publish_files (as index.html) en el artifact del tablero."""
import io
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
ENT = RAIZ / "revision" / "tablero.html"
SAL = RAIZ / "revision" / "tablero-index.html"
CAB = ('<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover">'
       '<style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}'
       'html{scroll-padding-top:env(safe-area-inset-top,0px)}body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;color:#000}'
       'img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style></head><body>\n')
t = io.open(ENT, encoding="utf8").read()
io.open(SAL, "w", encoding="utf8", newline="").write(CAB + t + "\n</body></html>\n")
print("ok", len(t), SAL)
