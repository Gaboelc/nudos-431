"""El avance de `python -m nudos video` (`video.cola`): en una terminal, un bloque de tres líneas que se reescribe en
su lugar, con los hechos escritos arriba; fuera de ella (redirigido a un archivo), una línea de avance cada CADA_LINEA s
y nunca un código de control. Lo mismo queda en NUDOS_VIDEOS/avance.json, para la gestora.

    [nudo 1 de 2] amarre-cuadrado · 4K · En la práctica
      cuadros 9 840 de 15 000 (65,60 %) · tramo 17 de 25 · 2,1 s por cuadro
      este nudo termina hacia las 8:40 · la cola, hacia las 13:30 (estimada)

El `Avance` es el `aviso` que la cola le pasa a `armado.hacer`: lo que se le dice es un hecho, y las marcas
(`marcar`) son por dónde va. Con un aviso cualquiera (`print`), las marcas no hacen nada y todo sigue como antes.

La hora de fin sale de lo medido: los segundos por cuadro de la sección en curso, y de las secciones, los formatos y
los nudos ya hechos (en esta corrida o en una anterior: van en el mismo archivo, en «medidas»). Lo que se calcula con
algo que no es la sección en curso (una sección que no arrancó, el reel antes de empezar, los nudos que siguen) se dice
estimado. Si de un formato que falta (el reel) no hay ninguna medida, se dice cuándo termina el formato en curso y que
lo demás está sin medir; sin nada con qué calcular, no se dice ninguna hora.

Lo que no pasa por aquí (lo que un ffmpeg o Edge escriben solos en la consola, que es raro: solo en un error) puede
quedar debajo del bloque y borrarse al redibujarlo; el error que corta el video sí llega, como un hecho.
"""
from __future__ import annotations

import datetime
import json
import os
import shutil
import statistics
import sys
import threading
import time
from pathlib import Path

ARCHIVO = "avance.json"
CADA_PANTALLA = 1.0   # s: en una terminal, cada cuánto se redibuja como mucho
CADA_LINEA = 60.0     # s: fuera de una terminal, cada cuánto sale una línea de avance
CADA_ARCHIVO = 15.0   # s: cada cuánto se escribe avance.json entre una marca y otra
MINIMO = 5            # cuadros de una sección antes de creerle su velocidad
GUARDA = 10           # las últimas medidas de cada cosa que se guardan
FORMATO = {"horizontal": "4K", "vertical": "reel", "previa": "previa", "previa-vertical": "previa del reel"}
CUAL = {"horizontal": "el 4K", "vertical": "el reel", "previa": "la previa", "previa-vertical": "la previa del reel"}
DIAS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")


def marcar(aviso, que: str, **datos) -> bool:
    """Le pasa la marca `que` al avance, si `aviso` es uno, y dice si la tomó. Con otro aviso (print) no hace nada."""
    f = getattr(aviso, "marcar", None)
    if f is None:
        return False
    f(que, **datos)
    return True


def es_terminal(salida) -> bool:
    """Si `salida` es una terminal que entiende los códigos para volver a escribir arriba. En Windows los enciende
    (Windows Terminal ya los trae; la consola de PowerShell, no siempre)."""
    try:
        if not salida.isatty():
            return False
    except (AttributeError, ValueError, OSError):
        return False
    if os.environ.get("TERM") == "dumb":
        return False
    if os.name == "nt" and salida is sys.__stdout__:
        try:
            import ctypes
            k = ctypes.windll.kernel32
            h = k.GetStdHandle(-11)
            modo = ctypes.c_uint32()
            if not k.GetConsoleMode(h, ctypes.byref(modo)):
                return False
            if not modo.value & 4 and not k.SetConsoleMode(h, modo.value | 4):    # ENABLE_VIRTUAL_TERMINAL_PROCESSING
                return False
        except (AttributeError, OSError):
            return False
    return True


def numero(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def decimal(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


def porcentaje(hechos: int, total: int) -> float:
    """Con dos decimales (Gabriel, 3 dic), hacia abajo: 100,00 solo cuando está todo."""
    return 10000 * min(hechos, total) // total / 100 if total else 100.0


def duracion(s: float) -> str:
    s = max(0, int(round(s)))
    if s < 60:
        return f"{s} s"
    if s < 3600:
        return f"{s // 60} min"
    return f"{s // 3600} h {s % 3600 // 60} min"


def hora(t: float, ahora: float) -> str:
    """«hacia las 8:40», «mañana hacia la 1:10» o «el sábado 5 hacia las 13:30», redondeada según lo lejos que está:
    a 5 min si faltan menos de 3 h, a 10 si faltan menos de 12, y si no, a media hora."""
    paso = 60 * (5 if t - ahora < 3 * 3600 else 10 if t - ahora < 12 * 3600 else 30)
    d = datetime.datetime.fromtimestamp(round(t / paso) * paso)
    dias = (d.date() - datetime.date.fromtimestamp(ahora)).days
    h = f"{'la' if d.hour == 1 else 'las'} {d.hour}:{d.minute:02d}"
    if dias <= 0:
        return f"hacia {h}"
    if dias == 1:
        return f"mañana hacia {h}"
    return f"el {DIAS[d.weekday()]} {d.day} hacia {h}"


def _mediana(lista) -> float | None:
    return statistics.median(lista) if lista else None


def _leer(ruta: Path) -> dict:
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


class Avance:
    """El avance de una cola de nudos: un `aviso` (lo que se le dice se escribe arriba, y en una terminal el bloque se
    vuelve a dibujar debajo) con marcas. Lo pueden llamar varios hilos a la vez (los que leen a cada Blender)."""

    def __init__(self, slugs: list[str], carpeta: Path, salida=None, terminal: bool | None = None, reloj=time.time):
        self.slugs, self.ruta, self.reloj = list(slugs), Path(carpeta) / ARCHIVO, reloj
        self.salida = sys.stdout if salida is None else salida
        self.terminal = es_terminal(self.salida) if terminal is None else terminal
        self.candado = threading.RLock()
        self.medidas = _leer(self.ruta).get("medidas") or {}      # las de antes: con ellas se estima desde el principio
        self.i, self.t_nudo, self.dibujo_nudo = -1, None, False
        self.formatos: list[str] = []
        self.formato = self.t_formato = self.dibujo = self.seccion = None
        self.mostradas, self.t_pantalla, self.t_linea, self.t_archivo = 0, -1e18, -1e18, -1e18
        self.hecho, self.terminado, self.cortada, self.no_se_guarda = "", False, False, False

    # -- lo que se le dice: un hecho ---------------------------------------------------------------------------------
    def __call__(self, texto: str) -> None:
        with self.candado:
            self.hecho = str(texto).strip()
            if self.terminal:
                self._escribir(self._borrar() + f"{texto}\n")
                self.mostradas = 0
                self._pintar(forzar=True)
            else:
                self._escribir(f"{texto}\n")
                self._pintar(forzar=True)       # fuera de una terminal no saca otra línea: solo reescribe el archivo

    # -- las marcas ----------------------------------------------------------------------------------------------------
    def marcar(self, que: str, **d) -> None:
        with self.candado:
            getattr(self, f"_{que}")(**d)
            self._pintar(forzar=que != "cuadro")

    def _nudo(self, i: int) -> None:
        self.i, self.t_nudo, self.dibujo_nudo = i, self.reloj(), False
        self.formatos, self.formato, self.dibujo, self.seccion = [], None, None, None

    def _nudo_listo(self, ok: bool = True) -> None:
        if ok and self.dibujo_nudo:
            self._medir("nudo", self._clave_nudo(), (self.reloj() - self.t_nudo) / 60)
        self.formato, self.dibujo, self.seccion = None, None, None

    def _formatos(self, lista: list[str]) -> None:
        self.formatos = list(lista)

    def _formato(self, formato: str) -> None:
        self.formato, self.t_formato, self.dibujo, self.seccion = formato, self.reloj(), None, None

    def _formato_listo(self) -> None:
        if self.dibujo and sum(self.dibujo["total"].values()):
            self._medir("formato", self.formato, (self.reloj() - self.t_formato) / 60)
        self.dibujo, self.seccion = None, None

    def _dibujo(self, cuadros: dict, tramos: int, hechos: int) -> None:
        """Lo que falta dibujar del formato, por tipo («estudio» o «practica»), y sus tramos."""
        self.dibujo = {"total": {k: v for k, v in cuadros.items() if v}, "hechos": {}, "tramos": tramos, "tramos_hechos": hechos}
        self.dibujo_nudo |= bool(sum(cuadros.values()))

    def _tramo(self, k: int) -> None:
        d = self.dibujo
        if d is not None:
            d["tramos_hechos"] += 1
            self(f"  {self._quien()}: tramo {k + 1} de {d['tramos']} listo")

    def _seccion(self, nombre: str, tipo: str, total: int) -> None:
        pre = f"{self._slug()}, {self.formato}, "
        self.seccion = {"nombre": nombre[len(pre):] if nombre.startswith(pre) else nombre, "tipo": tipo, "total": total,
                        "hechos": 0, "t0": self.reloj()}

    def _cuadro(self) -> None:
        s = self.seccion
        if s is None:
            return
        s["hechos"] += 1
        if self.dibujo is not None:
            h = self.dibujo["hechos"]
            h[s["tipo"]] = h.get(s["tipo"], 0) + 1

    def _seccion_lista(self) -> None:
        s, self.seccion = self.seccion, None
        if s is None or not s["hechos"]:
            return
        seg = (self.reloj() - s["t0"]) / s["hechos"]
        if s["hechos"] >= MINIMO:
            self._medir("cuadro", f"{self.formato}/{s['tipo']}", seg)
        self(f"  {self._quien()}, {s['nombre']}: {numero(s['hechos'])} cuadros en {duracion(self.reloj() - s['t0'])} "
             f"({decimal(seg)} s por cuadro)")

    def _fin(self, cortada: bool = False) -> None:
        self.terminado, self.cortada = True, cortada
        self.formato = self.dibujo = self.seccion = None

    # -- las medidas ---------------------------------------------------------------------------------------------------
    def _medir(self, que: str, clave: str, valor: float) -> None:
        lista = self.medidas.setdefault(que, {}).setdefault(clave, [])
        lista.append(round(valor, 3))
        del lista[:-GUARDA]

    def _medida(self, que: str, clave: str) -> float | None:
        return _mediana(self.medidas.get(que, {}).get(clave))

    def _clave_nudo(self) -> str:
        return "+".join(self.formatos)

    def _vivo(self) -> float | None:
        """Los segundos por cuadro de la sección en curso, si ya dibujó bastantes para creerle."""
        s = self.seccion
        return (self.reloj() - s["t0"]) / s["hechos"] if s and s["hechos"] >= MINIMO else None

    def _ritmo(self, tipo: str) -> float | None:
        """Los segundos por cuadro de `tipo` en este formato para lo que no se está dibujando: los de la sección en curso
        si es de ese tipo; si no, lo medido antes; si no, los de la sección en curso aunque sea de otro tipo."""
        v = self._vivo()
        if v is not None and self.seccion["tipo"] == tipo:
            return v
        m = self._medida("cuadro", f"{self.formato}/{tipo}")
        return v if m is None else m

    def fines(self) -> dict:
        """Cuándo terminan el formato en curso, el nudo y la cola (en segundos de `reloj`; None si no se sabe), si cada
        hora es estimada, y los formatos que siguen sin ninguna medida."""
        r = {"formato": None, "formato_estimada": False, "nudo": None, "nudo_estimada": False, "cola": None,
             "cola_estimada": False, "sin_medir": []}
        if self.i < 0 or self.terminado:
            return r
        ahora, falta, estimada, sabe = self.reloj(), 0.0, False, True
        siguen = self.formatos[self.formatos.index(self.formato) + 1:] if self.formato in self.formatos else self.formatos
        if self.formato is None:
            # Todavía se prepara el nudo (el atado, «En la práctica» con el motor, las voces): lo que tarda uno entero.
            m = self._medida("nudo", self._clave_nudo())
            if m is not None:
                falta, siguen, estimada = max(0.0, 60 * m - (ahora - self.t_nudo)), [], True
            elif not siguen:
                sabe = False
        elif self.dibujo is None:
            m = self._medida("formato", self.formato)
            sabe, estimada = m is not None, True
            falta = max(0.0, 60 * (m or 0) - (ahora - self.t_formato))
        else:
            s, d = self.seccion, self.dibujo
            for tipo, total in d["total"].items():
                resto = max(0, total - d["hechos"].get(tipo, 0))
                v = self._vivo()
                if s is not None and s["tipo"] == tipo and v is not None:
                    aqui = min(resto, max(0, s["total"] - s["hechos"]))
                    falta, resto = falta + aqui * v, resto - aqui
                if resto:
                    ritmo, estimada = self._ritmo(tipo), True
                    if ritmo is None:
                        sabe = False
                    else:
                        falta += resto * ritmo
        if not sabe:
            return r
        if self.formato is not None:
            r["formato"], r["formato_estimada"] = ahora + falta, estimada
        r["sin_medir"] = [f for f in siguen if self._medida("formato", f) is None]
        if r["sin_medir"]:
            return r
        falta += sum(60 * self._medida("formato", f) for f in siguen)
        fin, estimada = ahora + falta, estimada or bool(siguen)
        r["nudo"], r["nudo_estimada"] = fin, estimada
        quedan = len(self.slugs) - self.i - 1
        if not quedan:
            r["cola"], r["cola_estimada"] = fin, estimada
            return r
        # Los que siguen, lo que tardó cada uno de los que se dibujaron; sin ninguno, lo que va a tardar este.
        m = self._medida("nudo", self._clave_nudo())
        r["cola"], r["cola_estimada"] = fin + quedan * (60 * m if m is not None else fin - self.t_nudo), True
        return r

    # -- lo que se muestra ---------------------------------------------------------------------------------------------
    def _slug(self) -> str:
        return self.slugs[self.i] if 0 <= self.i < len(self.slugs) else ""

    def _quien(self) -> str:
        return f"{self._slug()}, {FORMATO.get(self.formato, self.formato)}"

    def _que(self) -> str:
        if self.seccion is not None:
            return self.seccion["nombre"]
        d = self.dibujo
        if d is not None and sum(d["hechos"].values()) >= sum(d["total"].values()):
            return "armando el video y el audio"
        return "preparando"

    def bloque(self) -> list[str]:
        if self.i < 0 or self.terminado:
            return []
        cab = f"[nudo {self.i + 1} de {len(self.slugs)}] {self._slug()}"
        if self.formato is not None:
            cab += f" · {FORMATO.get(self.formato, self.formato)}"
        cab += f" · {self._que()}"
        d, partes = self.dibujo, []
        if d is not None:
            total, hechos = sum(d["total"].values()), sum(d["hechos"].values())
            if total:
                partes.append(f"cuadros {numero(min(hechos, total))} de {numero(total)} "
                              f"({porcentaje(hechos, total):.2f} %)".replace(".", ","))
            else:
                partes.append("nada que dibujar")
            partes.append(f"tramo {min(d['tramos_hechos'] + 1, d['tramos'])} de {d['tramos']}")
            v = self._vivo()
            if v is not None:
                partes.append(f"{decimal(v)} s por cuadro")
        ahora, f = self.reloj(), self.fines()
        est = {True: " (estimada)", False: ""}
        if f["nudo"] is not None:
            fines = f"este nudo termina {hora(f['nudo'], ahora)}{est[f['nudo_estimada']]}"
            if len(self.slugs) - self.i - 1:
                fines += f" · la cola, {hora(f['cola'], ahora)}{est[f['cola_estimada']]}"
        elif f["formato"] is not None:
            fines = (f"{CUAL[self.formato]} termina {hora(f['formato'], ahora)}{est[f['formato_estimada']]} · "
                     f"{', '.join(CUAL.get(x, x) for x in f['sin_medir'])}, todavía sin medir")
        else:
            fines = "todavía no hay con qué calcular cuándo termina"
        return [cab, "  " + " · ".join(partes or ["preparando"]), "  " + fines]

    def linea(self) -> str:
        return " · ".join(x.strip() for x in self.bloque())

    def _borrar(self) -> str:
        return f"\x1b[{self.mostradas}F\x1b[J" if self.mostradas else ""

    def _escribir(self, texto: str) -> None:
        try:
            self.salida.write(texto)
            self.salida.flush()
        except (OSError, ValueError):
            pass       # que el avance nunca corte el video

    def _pintar(self, forzar: bool = False) -> None:
        ahora = self.reloj()
        if self.terminal and (forzar or ahora - self.t_pantalla >= CADA_PANTALLA):
            self.t_pantalla = ahora
            ancho = max(20, shutil.get_terminal_size().columns - 1)
            lineas = [l[:ancho] for l in self.bloque()]
            self._escribir(self._borrar() + "".join(f"{l}\n" for l in lineas))
            self.mostradas = len(lineas)
        elif not self.terminal and self.i >= 0 and not self.terminado and ahora - self.t_linea >= CADA_LINEA:
            self.t_linea = ahora
            self._escribir(self.linea() + "\n")
        if forzar or ahora - self.t_archivo >= CADA_ARCHIVO:
            self.t_archivo = ahora
            self._guardar()

    # -- el archivo ----------------------------------------------------------------------------------------------------
    def datos(self) -> dict:
        ahora, f = self.reloj(), self.fines()
        iso = lambda t: None if t is None else datetime.datetime.fromtimestamp(t).isoformat(timespec="seconds")  # noqa: E731
        d, s = self.dibujo, self.seccion
        return {"actualizado": iso(ahora), "terminado": self.terminado, "cortada": self.cortada,
                "cola": self.slugs, "nudo": self._slug() or None, "nudo_n": self.i + 1, "nudos": len(self.slugs),
                "formato": self.formato, "formato_nombre": FORMATO.get(self.formato, self.formato),
                "seccion": None if self.formato is None else self._que(),
                "cuadros": None if d is None else {"hechos": min(sum(d["hechos"].values()), sum(d["total"].values())),
                                                   "total": sum(d["total"].values()),
                                                   "porcentaje": porcentaje(sum(d["hechos"].values()),
                                                                            sum(d["total"].values()))},
                "tramos": None if d is None else {"hechos": d["tramos_hechos"], "total": d["tramos"]},
                "segundos_por_cuadro": None if self._vivo() is None else round(self._vivo(), 2),
                "seccion_cuadros": None if s is None else {"hechos": s["hechos"], "total": s["total"]},
                "fin_formato": iso(f["formato"]), "fin_formato_estimada": f["formato_estimada"],
                "fin_nudo": iso(f["nudo"]), "fin_nudo_estimada": f["nudo_estimada"],
                "fin_cola": iso(f["cola"]), "fin_cola_estimada": f["cola_estimada"], "sin_medir": f["sin_medir"],
                "linea": self.linea() if not self.terminado else "", "ultimo_hecho": self.hecho, "medidas": self.medidas}

    def _guardar(self) -> None:
        """Con otro nombre y renombrado: quien lo lea nunca lo encuentra a medias. Si no se puede (alguien lo tiene
        abierto en ese instante), se deja para la próxima."""
        try:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.ruta.with_name(f"{self.ruta.stem}.{os.getpid()}.tmp")
            tmp.write_text(json.dumps(self.datos(), ensure_ascii=False, indent=1), encoding="utf-8")
            for k in range(5):
                try:
                    os.replace(tmp, self.ruta)
                    return
                except PermissionError:
                    time.sleep(0.05 * (k + 1))
            tmp.unlink(missing_ok=True)
        except OSError as e:
            if not self.no_se_guarda:
                self.no_se_guarda = True
                self(f"  no se pudo escribir {self.ruta}: {e}")
