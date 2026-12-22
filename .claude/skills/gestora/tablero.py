"""El tablero de Gabriel: arma revision/tablero.html (fuera de git) desde tasks/estado.md y
tasks/gabriel.md. La gestora lo publica después como artifact (ver SKILL.md)."""
import html
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
REPO = "https://github.com/Gaboelc/nudos-431/blob/main/"


def en_linea(t: str) -> str:
    def codigo(m):
        c = m[1]
        if (RAIZ / c).is_file() and c.startswith(("tasks/", "docs/", "specs/", "CLAUDE")):
            return f'<a class="ruta" href="{REPO}{html.escape(c)}">{html.escape(c)}</a>'
        return f"<code>{html.escape(c)}</code>"
    trozos = re.split(r"(`[^`]+`)", t)
    o = []
    for x in trozos:
        if x.startswith("`") and x.endswith("`") and len(x) > 2:
            o.append(codigo(re.match(r"`([^`]+)`", x)))
        else:
            x = html.escape(x, quote=False)
            x = re.sub(r"(https?://[^\s)<]+)", r'<a href="\1">\1</a>', x)
            o.append(x)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", "".join(o))


def secciones(p: Path) -> dict[str, list[str]]:
    d: dict[str, list[str]] = {"": []}
    k = ""
    for l in p.read_text(encoding="utf8").split("\n"):
        if l.startswith("## "):
            k = l[3:].strip()
            d[k] = []
        elif not l.startswith("# "):
            d[k].append(l)
    return d


def bloques(L: list[str]) -> str:
    """Párrafos, listas (con un nivel de anidado) y tablas."""
    o, i = [], 0
    item = re.compile(r"^(\s*)(?:[-*]|(\d+)\.)\s+(.*)$")
    while i < len(L):
        l = L[i]
        if not l.strip():
            i += 1
        elif l.startswith("|"):
            filas = []
            while i < len(L) and L[i].startswith("|"):
                filas.append([c.strip() for c in L[i].strip().strip("|").split("|")])
                i += 1
            o.append(tabla(filas[0], filas[2:]))
        elif item.match(l):
            num = bool(item.match(l)[2])
            o.append("<ol>" if num else "<ul>")
            abierto = dentro = False
            while i < len(L) and (m := item.match(L[i])):
                if m[1]:
                    if not dentro:
                        o.append("<ul>")
                        dentro = True
                    o.append(f"<li>{en_linea(m[3])}</li>")
                else:
                    if dentro:
                        o.append("</ul>")
                        dentro = False
                    if abierto:
                        o.append("</li>")
                    o.append(f"<li>{en_linea(m[3])}")
                    abierto = True
                i += 1
            o.append(("</ul>" if dentro else "") + "</li>" + ("</ol>" if num else "</ul>"))
        else:
            o.append(f"<p>{en_linea(l)}</p>")
            i += 1
    return "\n".join(o)


def tabla(cab: list[str], filas: list[list[str]]) -> str:
    h = "".join(f'<th scope="col">{en_linea(c)}</th>' for c in cab)
    f = "".join("<tr>" + "".join(f'<td data-t="{html.escape(t)}">{en_linea(c)}</td>'
                                 for t, c in zip(cab, r)) + "</tr>" for r in filas)
    return f'<div class="tabla"><table><thead><tr>{h}</tr></thead><tbody>{f}</tbody></table></div>'


def avance(L: list[str]) -> tuple[float, dict[int, float], list[list[str]]]:
    """El avance de la tabla de estado.md: el total, el de cada fase y las filas. Los pesos suman 100; una
    fila de «1 a 3» reparte lo suyo por igual entre esas fases."""
    filas = [[c.strip() for c in l.strip().strip("|").split("|")] for l in L if l.startswith("|")][2:]
    pesos, hecho = {}, {}
    for f in filas:
        n = [int(x) for x in re.findall(r"\d+", f[1])]
        cuales = range(n[0], n[-1] + 1)
        for k in cuales:
            pesos[k] = pesos.get(k, 0) + float(f[2]) / len(cuales)
            hecho[k] = hecho.get(k, 0) + float(f[2]) / len(cuales) * float(f[3]) / 100
    total = sum(pesos.values())
    if abs(total - 100) > 1e-6:
        raise SystemExit(f"Los pesos del avance suman {total:g} y tienen que sumar 100 (tasks/estado.md).")
    return sum(hecho.values()), {k: 100 * hecho[k] / pesos[k] for k in pesos}, filas


def barra(total: float, L: list[str], filas: list[list[str]]) -> str:
    """El porcentaje grande, con una cuerda que se llena, y plegado, de qué está hecho."""
    que = " ".join(l for l in L if l.strip() and not l.startswith("|"))
    f = [[c[0], c[1], f"{c[2]} %", f"{c[3]} %", c[4]] for c in filas]
    return (f'<div class="avance"><p class="cifra"><b>{total:.0f} %</b> <span>del proyecto, estimado</span></p>'
            f'<div class="llena" role="progressbar" aria-label="Avance del proyecto" aria-valuemin="0" aria-valuemax="100" '
            f'aria-valuenow="{total:.0f}"><span style="width:{total:.1f}%"></span></div>'
            f'<details><summary>De qué está hecho este número</summary><p>{en_linea(que)}</p>'
            f'{tabla(["Parte", "Fase", "Peso", "Hecho", "De dónde sale"], f)}</details></div>')


def fases(L: list[str], pct: dict[int, float]) -> str:
    """La cuerda con seis nudos: atado el de una fase cerrada, a medias el de la que está en curso."""
    o = []
    for l in L:
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) == 3 and c[0].isdigit():
            e = c[2].lower()
            k = "espera" if e.startswith("espera") else "hecha" if pct.get(int(c[0]), 100) >= 100 else "curso"
            o.append(f'<li class="{k}"><span class="nudo" aria-hidden="true"></span><div>'
                     f'<b>Fase {c[0]}</b><span class="que">{en_linea(c[1])}</span>'
                     f'<span class="pct">{pct.get(int(c[0]), 0):.0f} %</span>'
                     f'<span class="como">{en_linea(c[2])}</span></div></li>')
    return f'<ol class="cuerda">{"".join(o)}</ol>'


ETAPAS = {"hecho": "Hecho", "ahora": "Ahora", "sigue": "Sigue", "después": "Después"}


def flujo(E: dict) -> str:
    """El diagrama animado: los pasos en una cuerda que corre de lo hecho a lo que sigue, y debajo, cada sesión
    con su luz (encendida si trabaja). Sale de «El flujo» y de «Las sesiones vivas» de estado.md."""
    filas = [[c.strip() for c in l.strip().strip("|").split("|")] for l in E.get("El flujo", []) if l.startswith("|")][2:]
    if not filas:
        return ""
    def horas(f):
        try:
            return float(f[3].replace(",", ".")) if len(f) > 3 else 0.0
        except ValueError:
            return 0.0

    def cuanto(h):
        if h <= 0:
            return ""
        if h < 1:
            return f"{round(h * 60):d} min"
        if h < 48:
            return f"{h:.1f} h".replace(".0 h", " h").replace(".", ",")
        return f"{h / 24:.0f} días"
    hechos = sum(1 for f in filas if f[1].lower() == "hecho")
    pct = 100 * hechos / len(filas)
    al_4k = sum(horas(f) for f in filas if f[1].lower() in ("ahora", "sigue"))
    todo = sum(horas(f) for f in filas if f[1].lower() != "hecho")
    resumen = (f'<div class="cuenta"><p class="cifra"><b>{pct:.0f} %</b> <span>{hechos} de {len(filas)} pasos hechos</span></p>'
               f'<div class="llena" role="progressbar" aria-label="Pasos hechos" aria-valuemin="0" aria-valuemax="100" '
               f'aria-valuenow="{pct:.0f}"><span style="width:{pct:.1f}%"></span></div>'
               f'<dl>{f"<div><dt>Hasta las previas de los 33</dt><dd>unas {cuanto(al_4k)}</dd></div>" if al_4k else ""}'
               f'<div><dt>Hasta terminar los 36 videos</dt><dd>unos {cuanto(todo)}</dd></div></dl>'
               f'<p class="nota">Horas de máquina y de trabajo, estimadas con lo medido; no cuentan lo que tardes en mirar ni las noches '
               f'en que la máquina no corre.</p></div>')
    cols = []
    for etapa, nombre in ETAPAS.items():
        pasos = [f for f in filas if f[1].lower() == etapa]
        if not pasos:
            continue
        li = "".join(f'<li class="paso {etapa}"><span class="nudo" aria-hidden="true"></span><div>'
                     f'<b>{en_linea(f[0])}</b><span class="quien">{en_linea(f[2])}'
                     f'{" · " + cuanto(horas(f)) if horas(f) > 0 else ""}</span></div></li>' for f in pasos)
        cols.append(f'<div class="etapa {etapa}"><h3><span class="marca" aria-hidden="true"></span>{nombre} '
                    f'<small>{len(pasos)}</small></h3><ol>{li}</ol></div>')
    ses = [[c.strip() for c in l.strip().strip("|").split("|")] for l in E.get("Las sesiones vivas", []) if l.startswith("|")][2:]
    luces = "".join(f'<li class="{"viva" if s[2].lower().startswith("en marcha") else "quieta"}">'
                    f'<span class="luz" aria-hidden="true"></span><b>{en_linea(s[0])}</b>'
                    f'<span>{en_linea(s[1])}</span><em>{en_linea(s[2])}</em></li>' for s in ses)
    return (f'<section class="flujo"><h2>El flujo de trabajo</h2>'
            f'<p class="nota">La cuerda corre de lo hecho a lo que sigue; los nudos amarillos son lo que se hace ahora.</p>'
            f'{resumen}'
            f'<div class="rio">{"".join(cols)}</div>'
            f'<h3 class="ses">Las sesiones</h3><ul class="luces">{luces}</ul></section>')


def pagina() -> str:
    E, G = secciones(RAIZ / "tasks/estado.md"), secciones(RAIZ / "tasks/gabriel.md")
    intro = [l for l in E[""] if l.strip()]
    fecha = re.match(r"Al ([^.]+)\.", intro[0])[1]
    linea = next(l for l in intro if l.startswith("**En una línea:**")).split("**", 2)[2].strip()
    linea = linea[0].upper() + linea[1:]
    notas = [l for l in intro if l.startswith("- ")]
    total, pct, filas = avance(E["El avance"])
    ahora = sum(1 for l in G["Ahora"] if re.match(r"(\d+\.|-) ", l) and "**espera**" not in l.lower())
    freno = "La gestora no abre sesiones nuevas hasta que bajen de 6." if ahora > 5 else \
        "Con más de 5, la gestora no abre sesiones nuevas."
    cuando = f"<h3>Cuando estén</h3>{bloques(G['Cuando estén'])}" if "Cuando estén" in G else ""
    memoria = f"<details><summary>Lo repetido en la memoria</summary>{bloques(G['Lo repetido en la memoria'])}</details>" \
        if "Lo repetido en la memoria" in G else ""
    return f"""<title>Tablero del libro de nudos</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800&family=IBM+Plex+Mono:wght@400;500&family=Literata:opsz,wght@7..72,400;7..72,600&display=swap">
<style>
/* La fila de Gabriel y el próximo punto de control, arriba; la cuerda de las fases y los frentes, abajo. */
:root {{ --fondo:#f3f6fb; --hoja:#ffffff; --tinta:#0b2a52; --suave:#4a5f7c; --raya:#cfd9e6; --azul:#025486;
  --amarillo:#f9bd24; --amarillo-tinta:#06376d; --verde:#0f6b35; --cuerda-1:#b9c8da; --cuerda-2:#93a8c1;
  --titulo:"Big Shoulders Display", "Arial Narrow", sans-serif; --texto:Literata, Georgia, serif;
  --mono:"IBM Plex Mono", Consolas, monospace; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --fondo:#081a33; --hoja:#0e2648; --tinta:#e8eff9;
  --suave:#a3b6d0; --raya:#24426c; --azul:#7dbcf0; --amarillo:#f9bd24; --amarillo-tinta:#06376d; --verde:#6fcf97;
  --cuerda-1:#34527c; --cuerda-2:#496a97; color-scheme:dark }} }}
:root[data-theme="dark"] {{ --fondo:#081a33; --hoja:#0e2648; --tinta:#e8eff9; --suave:#a3b6d0; --raya:#24426c; --azul:#7dbcf0;
  --amarillo:#f9bd24; --amarillo-tinta:#06376d; --verde:#6fcf97; --cuerda-1:#34527c; --cuerda-2:#496a97; color-scheme:dark }}
* {{ box-sizing:border-box }}
body {{ margin:0; background:var(--fondo); color:var(--tinta); font:17px/1.55 var(--texto); }}
main {{ max-width:1080px; margin:0 auto; padding-block:2rem 4rem; display:grid; gap:2.75rem;
  padding-left:max(16px, env(safe-area-inset-left, 0px)); padding-right:max(16px, env(safe-area-inset-right, 0px)); }}
main > *, .dos > * {{ min-width:0 }}
h1, h2 {{ font-family:var(--titulo); line-height:1.05; margin:0; text-wrap:balance; }}
h1 {{ font-size:clamp(2.1rem, 6vw, 3.1rem); font-weight:800 }}
h2 {{ font-size:1.75rem; font-weight:700; margin-bottom:.75rem }}
h3 {{ font-size:1rem; margin:1.5rem 0 .4rem; font-weight:600 }}
p {{ margin:0 0 .7rem; max-width:68ch }}
header {{ display:grid; gap:.6rem }}
header .fecha {{ font:500 .85rem var(--mono); color:var(--suave) }}
header .linea {{ font-size:1.15rem; margin:0 }}
ul, ol {{ margin:0; padding-left:1.3rem; display:grid; gap:.4rem }}
li > ul {{ margin-top:.3rem }}
li {{ max-width:72ch; overflow-wrap:anywhere }}
code, .ruta {{ font:400 .84em var(--mono); overflow-wrap:anywhere }}
code {{ color:var(--suave) }}
a {{ color:var(--azul) }}
a:focus-visible, summary:focus-visible {{ outline:3px solid var(--amarillo); outline-offset:2px }}
.dos {{ display:grid; gap:2rem; grid-template-columns:minmax(0, 1.35fr) minmax(0, 1fr); align-items:start }}
.toca {{ background:var(--hoja); border:2px solid var(--amarillo); padding:1.4rem 1.5rem }}
.toca h2 {{ display:flex; gap:.7rem; align-items:center; flex-wrap:wrap }}
.cuantos {{ background:var(--amarillo); color:var(--amarillo-tinta); font-family:var(--titulo); padding:.05em .45em }}
.toca .freno {{ color:var(--suave); font-size:.92rem }}
.toca > ol {{ gap:.9rem }}
.toca > ol > li > ul {{ list-style:none; padding:0; color:var(--suave); font-size:.94rem; gap:.15rem }}
.punto p:first-of-type {{ font-size:1.05rem }}
details {{ border-top:1px solid var(--raya); padding-block:.8rem }}
summary {{ cursor:pointer; font-weight:600 }}
details > :not(summary) {{ margin-top:.7rem }}
.cuerda {{ list-style:none; padding:0; display:grid; grid-template-columns:repeat(6, minmax(0, 1fr)); gap:0; position:relative }}
.cuerda::before {{ content:""; position:absolute; left:0; right:0; top:11px; height:8px;
  background:repeating-linear-gradient(60deg, var(--cuerda-1) 0 5px, var(--cuerda-2) 5px 8px) }}
.cuerda li {{ position:relative; padding-right:1rem }}
.nudo {{ display:block; width:30px; height:30px; border-radius:50%; border:4px solid var(--suave); background:var(--fondo); margin-bottom:.6rem; position:relative }}
.hecha .nudo {{ background:var(--verde); border-color:var(--verde) }}
.curso .nudo {{ border-color:var(--amarillo); background:linear-gradient(90deg, var(--amarillo) 50%, var(--fondo) 50%) }}
.cuerda b, .cuerda span.que, .cuerda span.como {{ display:block; overflow-wrap:normal }}
.cuerda b {{ font:700 1.2rem var(--titulo) }}
.que {{ font-size:.95rem; line-height:1.35 }}
.como {{ font-size:.88rem; line-height:1.35; color:var(--suave); margin-top:.3rem }}
.avance {{ margin-top:.6rem; display:grid; gap:.5rem }}
.cifra {{ margin:0; display:flex; align-items:baseline; gap:.6rem; flex-wrap:wrap }}
.cifra b {{ font:800 clamp(2.6rem, 8vw, 3.8rem)/1 var(--titulo); font-variant-numeric:tabular-nums }}
.cifra span {{ color:var(--suave) }}
.llena {{ height:18px; border:2px solid var(--tinta); border-radius:9px; overflow:hidden; background:var(--hoja) }}
.llena span {{ display:block; height:100%; background:repeating-linear-gradient(60deg, var(--amarillo) 0 9px, #e0a400 9px 14px) }}
.cuerda span.pct {{ display:block; font:700 1.2rem var(--titulo); font-variant-numeric:tabular-nums; margin-top:.2rem }}
.tabla {{ overflow-x:auto }}
table {{ border-collapse:collapse; width:100%; font-size:.95rem; line-height:1.4 }}
th {{ text-align:left; font:500 .8rem var(--mono); color:var(--suave); padding:.4rem 1rem .4rem 0; border-bottom:2px solid var(--raya) }}
td {{ padding:.6rem 1rem .6rem 0; border-bottom:1px solid var(--raya); vertical-align:top }}
td:first-child {{ font-weight:600 }}
td .ruta {{ white-space:nowrap }}
.flujo .nota {{ color:var(--suave); font-size:.92rem }}
.cuenta {{ display:grid; gap:.5rem; margin:.4rem 0 1.6rem }}
.cuenta .cifra b {{ font-size:clamp(2rem, 6vw, 2.8rem) }}
.cuenta dl {{ display:flex; flex-wrap:wrap; gap:.6rem 2.4rem; margin:.3rem 0 0 }}
.cuenta dt {{ font:500 .78rem var(--mono); color:var(--suave) }}
.cuenta dd {{ margin:0; font:700 1.5rem var(--titulo); font-variant-numeric:tabular-nums }}
.rio {{ display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); position:relative; padding-top:.3rem }}
.rio::before {{ content:""; position:absolute; left:0; right:0; top:2.15rem; height:8px; border-radius:4px;
  background:repeating-linear-gradient(60deg, var(--cuerda-1) 0 5px, var(--cuerda-2) 5px 8px); background-size:28px 8px;
  animation:corre 1.6s linear infinite }}
@keyframes corre {{ to {{ background-position:28px 0 }} }}
.etapa {{ position:relative; padding-right:1.1rem; min-width:0 }}
.etapa h3 {{ margin:0 0 1.2rem; font:700 1.15rem var(--titulo); display:flex; align-items:center; gap:.5rem }}
.etapa h3 small {{ font:500 .8rem var(--mono); color:var(--suave) }}
.marca {{ width:22px; height:22px; border-radius:50%; border:4px solid var(--suave); background:var(--fondo); position:relative; z-index:1 }}
.etapa.hecho .marca {{ background:var(--verde); border-color:var(--verde) }}
.etapa.ahora .marca {{ background:var(--amarillo); border-color:var(--amarillo); animation:late 1.4s ease-in-out infinite }}
.etapa.sigue .marca {{ border-color:var(--azul) }}
.etapa.después .marca {{ border-style:dashed }}
@keyframes late {{ 0%, 100% {{ box-shadow:0 0 0 0 color-mix(in srgb, var(--amarillo) 70%, transparent) }}
  50% {{ box-shadow:0 0 0 9px color-mix(in srgb, var(--amarillo) 0%, transparent) }} }}
.etapa ol {{ list-style:none; padding:0; gap:.8rem }}
.paso {{ display:grid; grid-template-columns:14px minmax(0, 1fr); gap:.55rem; align-items:start; max-width:none }}
.paso .nudo {{ width:14px; height:14px; border-width:3px; margin:.3rem 0 0 }}
.paso.hecho .nudo {{ background:var(--verde); border-color:var(--verde) }}
.paso.ahora .nudo {{ background:var(--amarillo); border-color:var(--amarillo); animation:late 1.4s ease-in-out infinite }}
.paso.sigue .nudo {{ border-color:var(--azul) }}
.paso.después .nudo {{ border-style:dashed }}
.paso b {{ display:block; font-weight:600; font-size:.95rem; line-height:1.3 }}
.paso.hecho b {{ color:var(--suave); font-weight:400 }}
.quien {{ display:block; font:400 .78rem/1.35 var(--mono); color:var(--suave); margin-top:.15rem }}
.ses {{ margin-top:2rem }}
.luces {{ list-style:none; padding:0; display:grid; grid-template-columns:repeat(auto-fill, minmax(min(100%, 300px), 1fr)); gap:.6rem }}
.luces li {{ display:grid; grid-template-columns:12px minmax(0, 1fr); column-gap:.6rem; row-gap:.1rem; padding:.7rem .8rem;
  background:var(--hoja); border:1px solid var(--raya); max-width:none }}
.luces .luz {{ grid-row:span 3; width:12px; height:12px; border-radius:50%; background:var(--raya); margin-top:.35rem }}
.luces .viva .luz {{ background:var(--amarillo); animation:late 1.4s ease-in-out infinite }}
.luces b {{ font-size:.95rem }}
.luces span {{ font-size:.86rem; line-height:1.35 }}
.luces em {{ font:normal 400 .76rem var(--mono); color:var(--suave) }}
@media (prefers-reduced-motion: reduce) {{ .rio::before, .marca, .nudo, .luz {{ animation:none !important }} }}
@media (max-width:820px) {{
  .rio {{ grid-template-columns:minmax(0, 1fr); gap:1.4rem; padding-left:1.6rem }}
  .rio::before {{ left:6px; right:auto; top:.6rem; bottom:.6rem; width:8px; height:auto;
    background:repeating-linear-gradient(150deg, var(--cuerda-1) 0 5px, var(--cuerda-2) 5px 8px); background-size:8px 28px; animation-name:baja }}
  @keyframes baja {{ to {{ background-position:0 28px }} }}
  .etapa .marca {{ margin-left:-1.85rem }}
  .etapa h3 {{ margin-bottom:.6rem }}
}}
@media (max-width:820px) {{
  .dos {{ grid-template-columns:minmax(0, 1fr) }}
  .cuerda {{ grid-template-columns:minmax(0, 1fr); gap:1rem }}
  .cuerda::before {{ left:11px; right:auto; top:8px; bottom:8px; width:8px; height:auto }}
  .cuerda li {{ display:grid; grid-template-columns:30px minmax(0, 1fr); gap:.9rem; padding:0 }}
  thead {{ position:absolute; width:1px; height:1px; overflow:hidden; clip-path:inset(50%) }}
  table, tbody, tr, td {{ display:block; width:100% }}
  tr {{ border-bottom:1px solid var(--raya); padding-block:.6rem }}
  td {{ border:0; padding:.1rem 0 }}
  td:not(:first-child)::before {{ content:attr(data-t) ": "; font:500 .8rem var(--mono); color:var(--suave) }}
}}
</style>
<main>
<header>
<span class="fecha">Libro de nudos, Grupo Guías y Scouts Huetares 431. Al {html.escape(fecha)}</span>
<h1>Dónde estamos</h1>
<p class="linea">{en_linea(linea)}</p>
{barra(total, E["El avance"], filas)}
</header>
<div class="dos">
<section class="toca"><h2>Te toca a ti <span class="cuantos">{ahora}</span></h2>
<p class="freno">{freno}</p>
{bloques(G["Ahora"])}</section>
<section class="punto"><h2>El próximo punto de control</h2>
{bloques(E["El próximo punto de control"])}</section>
</div>
{flujo(E)}
<section><h2>Las seis fases</h2>{fases(E["Las fases"], pct)}</section>
<section><h2>Los frentes</h2>{bloques(E["Los frentes abiertos"])}</section>
<div class="dos">
<section><h2>La cola de la máquina</h2>{bloques([l for l in E["Las sesiones vivas"] if not l.startswith("|")])}</section>
<section><h2>Lo que está en main</h2>{bloques(notas)}</section>
</div>
<section><h2>Lo demás de tu fila</h2>{cuando}
<details><summary>Puede esperar</summary>{bloques(G["Puede esperar"])}</details>{memoria}</section>
</main>
"""


if __name__ == "__main__":
    salida = RAIZ / "revision" / "tablero.html"
    salida.parent.mkdir(exist_ok=True)
    salida.write_text(pagina(), encoding="utf8", newline="\n")
    print(salida)
