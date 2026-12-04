"""Sella las piezas guardadas de los tres pilotos (atado, errores y «En la práctica») con la huella del código del primer grupo
(T8 con la 16, la 24 y la 25), sin atar nada. Es `sellar.py` para un cambio que sí toca el motor: por eso, además de lo suyo,
corre el motor con los dos códigos y compara bit a bit. No se sella si algo falla:

1. El cierre. Función por función (sin comentarios ni docstrings), lo que cambia entre <vieja> y <nueva> en el cierre de
   nudos.animar y en los archivos de las otras huellas es exactamente lo de PERMITIDO. Los datos y los paquetes, los mismos.
2. Las poses. Cada código construye los tres nudos SIN CACHÉ: las poses, el apretado y el error son los mismos bit a bit, y con el
   código viejo dan las huellas que están escritas en cada pieza.
3. El motor. Con cada código se corren los primeros SUBPASOS de cada pieza (cada paso del atado, el apretado, el error, el
   terminado con el error, su uso, «En la práctica» y el toldo, desde lo guardado): las posiciones y las velocidades de cada
   subpaso son las mismas, bit a bit. Y con el nuevo, pasos enteros (ENTEROS) dan los cuadros y las vueltas de Newton guardados.
4. Se cambia solo la huella escrita en atado.json, errores.json y practica/huella.txt (con copia «-antes-de-t8»); los .npz no se
   tocan: su SHA-256 es el mismo antes y después.
5. El video toma las nueve piezas de lo guardado, con todo lo que ata cambiado por un error, y sus cuadros son los del .npz.

  sellar_t8.py <raíz vieja> <raíz nueva> <carpeta de cuadros> [--aplicar] [--subpasos 60] [--lista] [--copia <carpeta>]
               [--viejo-json <lo que ya dio el código viejo>]
Sin --aplicar solo comprueba (1 a 3) y dice qué escribiría. Con --lista, solo la 1, y dice qué cambia. Con --copia, primero copia
las piezas ahí y todo, también lo que escribe, va sobre la copia: para ensayarlo entero sin tocar D:/nudos/cuadros."""
import ast
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SLUGS = ("as-de-guia", "eslinga-de-andamio", "amarre-cuadrado")
PIEZAS = ("atado.json", "errores.json", "practica/huella.txt")
ENTEROS = {"as-de-guia": (3,)}          # 15 s en un núcleo rápido
COPIA = "-antes-de-t8"
M = "nudos."
# Lo que cambian T8, la 16, la 24 y la 25, por módulo: los nombres de las funciones (Clase.función), de las clases o «=NOMBRE» de
# lo que se asigna en el módulo. «*» es el módulo entero, que aparece o desaparece.
PERMITIDO: dict[str, set] = {}
try:
    PERMITIDO = {k: set(v) for k, v in json.loads((Path(__file__).with_name("sellar_t8_permitido.json")).read_text(encoding="utf-8")).items()}
except FileNotFoundError:
    pass

ahora = lambda: time.strftime("%H:%M:%S")                                # noqa: E731
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()         # noqa: E731


def di(*a):
    print(ahora(), *a, flush=True)


def falla(*a):
    di("NO SE SELLA:", *a)
    sys.exit(1)


def opcion(nombre, tipo=None, si_no=None):
    if nombre not in sys.argv:
        return si_no
    return True if tipo is None else tipo(sys.argv[sys.argv.index(nombre) + 1])


# ------------------------------------------------------------------ El hijo: con un solo código
def mirar(raiz: Path, cuadros: Path, subpasos: int, entero: bool) -> dict:
    """Lo que da el código de <raíz>: las poses, las huellas y lo que hace el motor en los primeros subpasos de cada pieza."""
    os.environ.update(NUDOS_MOTOR="1", NUDOS_PROCESOS="1", NUDOS_SIN_CACHE="1", NUDOS_CUADROS=str(cuadros), OMP_NUM_THREADS="1",
                      OPENBLAS_NUM_THREADS="1")
    os.environ.setdefault("NUDOS_ENTRADAS", "A:/Scouts/06 Identidad/Diseños Propios/Libro Nudos/entradas")
    os.environ.setdefault("NUDOS_RECURSOS", "A:/Scouts/06 Identidad/Diseños Propios/Libro Nudos/recursos")
    os.environ.pop("NUDOS_TALLAR", None)
    sys.path.insert(0, str(raiz))
    import warnings

    import numpy as np
    warnings.simplefilter("ignore")
    import nudos
    assert Path(nudos.__file__).resolve().parents[1] == raiz.resolve(), nudos.__file__
    from nudos import animar as AN, construir as K, fallas as F, practica as PR, repisa as RP, toldo as TO, video as V
    from nudos.fisica import acoplado, conjunto, integrador
    from nudos.spec import cargar

    class Basta(BaseException):
        pass
    estado = {"n": 0, "h": None, "tope": None}

    def anotar(x, v):
        for a in (x, v):
            estado["h"].update(np.ascontiguousarray(a, float).tobytes())
        estado["n"] += 1

    def envolver(clase, despues):
        hoy = clase.paso

        def paso(self, *a, **k):
            if estado["tope"] is not None and estado["n"] >= estado["tope"]:
                raise Basta
            r = hoy(self, *a, **k)
            if estado["h"] is not None:
                anotar(*despues(self, r))
            return r
        clase.paso = paso
    envolver(integrador.Sistema, lambda s, r: (r.x, r.v))
    envolver(acoplado.SistemaAcoplado, lambda s, r: (r.x, r.v))
    envolver(conjunto.Conjunto, lambda s, r: (s.x, s.v))

    def hasta(hace, tope):
        estado.update(n=0, h=hashlib.sha256(), tope=tope)
        try:
            hace()
            termino = True
        except Basta:
            termino = False
        out = [estado["n"], estado["h"].hexdigest(), termino]
        estado.update(h=None, tope=None)
        return out

    di_ = lambda *a: print(ahora(), f"[{raiz.name}]", *a, file=sys.stderr, flush=True)     # noqa: E731
    res = {"codigo_atar": V.codigo_atar()}
    for slug in SLUGS:
        t = time.time()
        s = cargar(slug)
        m = K.construir(s)
        P, E = AN.poses_atado(m), AN.pose_error(m)[1]
        ap, dest = s.video.aplicacion, cuadros / slug
        e = V._huella(*[p.puntos for p in P], E.puntos, str(s.error), V.codigo_atar())
        r = res[slug] = {
            "fallas": list(m.fallas),
            "poses": [hashlib.sha256(np.ascontiguousarray(x, float).tobytes()).hexdigest()
                      for x in [*[p.puntos for p in P], m.apretado.puntos, E.puntos]],
            "huellas": {"atado.json": V._huella(*[p.puntos for p in P], m.apretado.puntos, V.codigo_atar()),
                        "errores.json": V._huella(e, V._codigo(*V.CODIGO_FALLAS)) if s.error.uso in F.USOS else e,
                        "practica/huella.txt": V._huella(*[p.puntos for p in P], ap.escena, V.codigo_practica(ap.escena),
                                                         *([V._codigo("nudos/repisa.py")] if ap.escena in RP.PRACTICAS else []))}}
        di_(f"{slug}: construido en {time.time() - t:.0f} s")
        pasos_err = AN.pasos_con_error(s)
        info = json.loads((dest / "errores.json").read_text(encoding="utf-8"))
        with np.load(dest / "errores.npz") as z:
            T = z[f"terminar{info['cuadros']['terminar'] - 1}"].astype(float)
        vis = info.get("visible", {}).get("terminar")
        uso = ((lambda: F.falla(s, m, T, vis[-1] if vis else None)) if s.error.uso in F.USOS
               else (lambda: AN.falla(s, m, pasos_err, terminado=T)))
        piezas = [(f"atado, paso {p.n}", lambda n=p.n: AN.animar(s, m, pasos=[n])) for p in P[1:]]
        piezas += [("apretado", lambda: AN.animar_apretado(s, m)), ("error", lambda: AN.animar_error(s, m)),
                   ("terminado con el error", lambda: AN.terminar_con_error(s, m, pasos_err)), ("uso", uso),
                   ("práctica", lambda: RP.PRACTICAS[ap.escena](s, m, lambda *a: None) if ap.escena in RP.PRACTICAS
                    else PR.aplicacion(s, m))]
        if ap.escena == "toldo":
            f = json.loads((dest / "practica" / "cuadros.json").read_text(encoding="utf-8"))["aplicacion"]["fases"]["peinar"][0]
            with np.load(dest / "practica" / "cuadros.npz") as z:
                # Cruda, como la tenía el motor: los dos códigos parten de la misma (para mirar la pieza, video.practica).
                x = z[f"aplicacion-{f:05d}"].astype(float)
            fichas, poses = PR.fichas_arbol(s, m)
            esc = PR.Escena()
            esc.ancla = esc.ancla_de(poses[-1])
            piezas.append(("toldo", lambda: TO.hacer(esc, x, aviso=lambda *a: None)))
        r["motor"] = {}
        for nombre, hace in piezas:
            t = time.time()
            r["motor"][nombre] = hasta(hace, subpasos)
            di_(f"{slug}, {nombre}: {r['motor'][nombre][0]} subpasos en {time.time() - t:.0f} s")
        if entero:
            r["enteros"] = {}
            atado = json.loads((dest / "atado.json").read_text(encoding="utf-8"))["tramos"]
            with np.load(dest / "atado.npz") as z:
                for n in ENTEROS.get(slug, ()):
                    t = time.time()
                    k = [x["n"] for x in atado].index(n)
                    a = AN.animar(s, m, pasos=[n])[0]
                    iguales = len(a.X) == atado[k]["cuadros"] and all(
                        np.array_equal(np.asarray(x, np.float32), z[f"t{k}c{i}"]) for i, x in enumerate(a.X))
                    r["enteros"][str(n)] = [iguales, a.medidas["newton"], atado[k]["medidas"]["newton"]]
                    di_(f"{slug}, paso {n} entero: {r['enteros'][str(n)]} en {time.time() - t:.0f} s")
    return res


# ------------------------------------------------------------------ 1. El cierre, función por función
def nombres_y_cuerpos(texto: str) -> dict[str, str]:
    out: dict[str, str] = {}

    def sin_doc(nodo):
        for x in ast.walk(nodo):
            b = getattr(x, "body", None)
            if isinstance(b, list) and b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) \
                    and isinstance(b[0].value.value, str):
                x.body = b[1:]
        return ast.dump(nodo)

    def entra(cuerpo, prefijo):
        for i, x in enumerate(cuerpo):
            if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)):
                out[prefijo + x.name] = sin_doc(x)
            elif isinstance(x, ast.ClassDef):
                out[prefijo + x.name] = ast.dump(ast.Module([*x.bases, *x.keywords, *x.decorator_list], []))
                entra(x.body, f"{prefijo}{x.name}.")
            elif isinstance(x, ast.Expr) and isinstance(x.value, ast.Constant):
                continue
            else:
                nombres = sorted({n.id for n in ast.walk(x) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
                                 | {(a.asname or a.name) for n in ast.walk(x) if isinstance(n, (ast.Import, ast.ImportFrom))
                                    for a in n.names})
                clave = f"{prefijo}=" + ",".join(nombres)
                out[clave] = out.get(clave, "") + ast.dump(x)
    entra(ast.parse(texto).body, "")
    return out


def cambios(vieja: Path, nueva: Path) -> dict[str, set]:
    """Lo que cambia entre los dos códigos: módulo → nombres. Los del cierre del atado y los archivos de las otras huellas."""
    guion = ("import json,sys; from nudos import cache, video as V; c = cache._recorrer('nudos.animar', cache.RAIZ); "
             "print(json.dumps({'mod': sorted(c.archivos), 'ext': sorted(c.externos), "
             "'datos': sorted([p.name, __import__('hashlib').sha256(p.read_bytes()).hexdigest()] for p in c.datos()), "
             "'otros': sorted({*V.CODIGO_FALLAS, *V.CODIGO_PRACTICA, *V.CODIGO_TOLDO, 'nudos/repisa.py'})}))")
    info = []
    for r in (vieja, nueva):
        s = subprocess.run([sys.executable, "-c", guion], cwd=r, capture_output=True, text=True, encoding="utf-8",
                           env={**os.environ, "PYTHONPATH": str(r), "PYTHONUTF8": "1", "NUDOS_MOTOR": "1"})
        if s.returncode:
            falla("no se pudo recorrer el cierre de", r, s.stderr[-800:])
        info.append(json.loads(s.stdout))
    a, b = info
    if a["datos"] != b["datos"] or a["ext"] != b["ext"] or a["otros"] != b["otros"]:
        falla("cambian los datos, los paquetes o los archivos de las huellas:", a["datos"], b["datos"], a["ext"], b["ext"])
    out: dict[str, set] = {}
    rutas = {m: "/".join(m.split(".")) for m in {*a["mod"], *b["mod"]}}
    rutas.update({f[:-3].replace("/", "."): f[:-3] for f in a["otros"]})
    for m, base in sorted(rutas.items()):
        textos = []
        for r in (vieja, nueva):
            p = next((q for q in (r / f"{base}.py", r / base / "__init__.py") if q.exists()), None)
            textos.append(None if p is None else p.read_text(encoding="utf-8"))
        # Un módulo que está en un solo cierre (no en uno y en el otro sí) también cuenta, aunque el archivo esté en los dos.
        en = [m in a["mod"] or f"{base}.py" in a["otros"], m in b["mod"] or f"{base}.py" in b["otros"]]
        if textos[0] is None or textos[1] is None or en[0] != en[1]:
            out[m] = {"*"}
        elif textos[0] != textos[1]:
            va, vb = nombres_y_cuerpos(textos[0]), nombres_y_cuerpos(textos[1])
            dif = {k for k in {*va, *vb} if va.get(k) != vb.get(k)}
            if dif:
                out[m] = dif
    return out


# ------------------------------------------------------------------ Todo junto
def main() -> None:
    vieja, nueva, cuadros = (Path(x) for x in sys.argv[1:4])
    aplicar, subpasos = opcion("--aplicar", si_no=False), opcion("--subpasos", int, 60)
    di("1. el cierre, de", vieja, "a", nueva)
    hay = cambios(vieja, nueva)
    if opcion("--lista"):
        print(json.dumps({k: sorted(v) for k, v in hay.items()}, indent=1, ensure_ascii=False))
        return
    if not PERMITIDO:
        falla("no está la lista de lo que puede cambiar (sellar_t8_permitido.json)")
    if hay != PERMITIDO:
        falla("cambia otra cosa:", {k: sorted(hay.get(k, set()) ^ PERMITIDO.get(k, set())) for k in {*hay, *PERMITIDO}
                                    if hay.get(k) != PERMITIDO.get(k)})
    di(f"   cambian {sum(map(len, hay.values()))} funciones de {len(hay)} módulos, que son las de la lista")
    copia = opcion("--copia", Path)
    if copia:
        for s in SLUGS:
            for r in ("atado.json", "atado.npz", "errores.json", "errores.npz", "practica/cuadros.json", "practica/cuadros.npz",
                      "practica/huella.txt"):
                (copia / s / r).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(cuadros / s / r, copia / s / r)
        di("   sobre la copia", copia)
        cuadros = copia
    npz = {p: sha(p) for s in SLUGS for p in sorted((cuadros / s).glob("*.npz")) + sorted((cuadros / s / "practica").glob("*.npz"))}

    di(f"2 y 3. los tres nudos y los primeros {subpasos} subpasos de cada pieza, con cada código")
    res, ya = [], opcion("--viejo-json", Path)
    for raiz, entero in ((vieja, "0"), (nueva, "1")):
        if ya and raiz == vieja:           # lo que ya dio el código viejo, guardado (para ensayar)
            res.append(json.loads(ya.read_text(encoding="utf-8")))
            continue
        fd, nombre = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        salida = Path(nombre)
        r = subprocess.run([sys.executable, __file__, "--mirar", str(raiz), str(cuadros), str(subpasos), entero, str(salida)], cwd=raiz,
                           env={**os.environ, "PYTHONPATH": str(raiz), "PYTHONUTF8": "1", "NUDOS_CUADROS": str(cuadros)})
        if r.returncode:
            falla("con el código de", raiz)
        res.append(json.loads(salida.read_text(encoding="utf-8")))
        guardado = Path(tempfile.gettempdir()) / f"sellar_t8-{raiz.name}.json"
        shutil.copy2(salida, guardado)
        salida.unlink()
        di(f"   lo que dio {raiz}, en {guardado}")
    a, b = res
    di(f"   codigo_atar {a['codigo_atar'][:16]} → {b['codigo_atar'][:16]}")
    escribir = []
    for s in SLUGS:
        if a[s]["poses"] != b[s]["poses"] or a[s]["fallas"] != b[s]["fallas"]:
            falla(s, "las poses, el apretado o el error no son los mismos")
        dist = {k: (v, b[s]["motor"].get(k)) for k, v in a[s]["motor"].items() if b[s]["motor"].get(k) != v}
        if dist or set(a[s]["motor"]) != set(b[s]["motor"]):
            falla(s, "el motor no da lo mismo bit a bit:", dist)
        for n, (iguales, newton, guardado) in b[s]["enteros"].items():
            if not iguales or newton != guardado:
                falla(s, f"el paso {n} entero no da lo guardado: cuadros iguales {iguales}, {newton} Newton contra {guardado}")
        for r in PIEZAS:
            ruta = cuadros / s / r
            escrita = ruta.read_text(encoding="utf-8").strip() if r.endswith(".txt") else json.loads(ruta.read_text(encoding="utf-8"))["huella"]
            if escrita != a[s]["huellas"][r]:
                falla(s, r, "la huella escrita es", escrita, "y con el código viejo es", a[s]["huellas"][r],
                      "(con el nuevo,", b[s]["huellas"][r] + ")")
            if a[s]["huellas"][r] == b[s]["huellas"][r]:
                falla(s, r, "la huella no cambia: nada que sellar")
            escribir.append((s, r, escrita, b[s]["huellas"][r]))
        di(f"   {s}: poses iguales, {sum(v[0] for v in a[s]['motor'].values())} subpasos en {len(a[s]['motor'])} piezas iguales bit a bit"
           + "".join(f", paso {n} entero como lo guardado ({v[1]} Newton)" for n, v in b[s]["enteros"].items())
           + ", y las tres huellas escritas son las del código viejo")
    print()
    for s, r, h, n in escribir:
        print(f"   {s}/{r}: {h} → {n}   (SHA-256 {sha(cuadros / s / r)[:16]})")
    for p, h in npz.items():
        print(f"   {p.relative_to(cuadros).as_posix()}: no se toca   (SHA-256 {h[:16]})")
    if not aplicar:
        di("comprobado; no se escribió nada")
        return

    # 4. Se escribe. Primero se mira que todo se pueda, y después se escribe todo.
    for s, r, h, n in escribir:
        ruta = cuadros / s / r
        if ruta.with_name(ruta.name + COPIA).exists():
            falla("ya hay una copia", ruta.with_name(ruta.name + COPIA))
        if ruta.read_bytes().count(h.encode()) != 1:
            falla(ruta, "tiene", ruta.read_bytes().count(h.encode()), "veces la huella")
    for s, r, h, n in escribir:
        ruta = cuadros / s / r
        shutil.copy2(ruta, ruta.with_name(ruta.name + COPIA))
        b0 = ruta.read_bytes()
        ruta.write_bytes(b0.replace(h.encode(), n.encode()))
        if ruta.read_bytes().replace(n.encode(), h.encode()) != b0:
            falla(ruta, "cambió algo más que la huella")
    di("4. escritas las", len(escribir), "huellas, con su copia")

    # 5. El video las toma, sin atar
    r = subprocess.run([sys.executable, __file__, "--leer", str(nueva), str(cuadros)], cwd=nueva,
                       env={**os.environ, "PYTHONPATH": str(nueva), "PYTHONUTF8": "1", "NUDOS_CUADROS": str(cuadros)})
    if r.returncode:
        falla("el video no toma las piezas selladas")
    if npz != {p: sha(p) for p in npz}:
        falla("cambió un .npz")
    di("SELLADO: los .npz son los mismos, byte a byte")


def leer(raiz: Path, cuadros: Path) -> None:
    os.environ.update(NUDOS_MOTOR="1", NUDOS_PROCESOS="1", NUDOS_SIN_CACHE="1", NUDOS_CUADROS=str(cuadros))
    os.environ.setdefault("NUDOS_ENTRADAS", "A:/Scouts/06 Identidad/Diseños Propios/Libro Nudos/entradas")
    os.environ.setdefault("NUDOS_RECURSOS", "A:/Scouts/06 Identidad/Diseños Propios/Libro Nudos/recursos")
    os.environ.pop("NUDOS_TALLAR", None)
    sys.path.insert(0, str(raiz))
    import numpy as np

    import nudos
    assert Path(nudos.__file__).resolve().parents[1] == raiz.resolve(), nudos.__file__
    from nudos import animar as AN, construir as K, fallas as F, practica as PR, repisa as RP, video as V
    from nudos.spec import cargar
    modelos = {s: K.construir(cargar(s)) for s in SLUGS}

    def no(nombre):
        def f(*a, **k):
            raise AssertionError(f"volvería a atar: {nombre}")
        return f
    for mod, nombres in ((AN, ("animar", "animar_apretado", "animar_error", "terminar_con_error", "falla", "pasos_con_error")),
                         (F, ("falla", "otros")), (PR, ("aplicacion",))):
        for n in nombres:
            setattr(mod, n, no(f"{mod.__name__}.{n}"))
    RP.PRACTICAS = {k: no(f"repisa {k}") for k in RP.PRACTICAS}
    for slug, m in modelos.items():
        tr, _ = V.atar(m)
        with np.load(cuadros / slug / "atado.npz") as z:
            assert all(np.array_equal(x, z[f"t{k}c{i}"].astype(float)) for k, t in enumerate(tr) for i, x in enumerate(t.X))
        e = V.errores(m, aviso=no("errores"))
        with np.load(cuadros / slug / "errores.npz") as z:
            assert all(np.array_equal(x, z[f"{n}{i}"].astype(float)) for n in ("error", "terminar", "mal", "bien")
                       for i, x in enumerate(getattr(e, n)))
        p = V.practica(m, aviso=no("práctica"))
        di(f"5. {slug}: atado {len(tr)} tramos, error {len(e.error)} + {len(e.terminar)} + {len(e.mal)} + {len(e.bien)} cuadros, "
           f"práctica {len(p['X'])} cuadros: todo de lo guardado")


if __name__ == "__main__":
    if sys.argv[1] == "--mirar":
        r_, c_, n_, e_, s_ = sys.argv[2:7]
        Path(s_).write_text(json.dumps(mirar(Path(r_), Path(c_), int(n_), e_ == "1")), encoding="utf-8")
    elif sys.argv[1] == "--leer":
        leer(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        main()
