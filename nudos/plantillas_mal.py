"""El refuerzo de cabo y el adujado mal hechos: su misma plantilla, con una sola cosa cambiada.

Va aparte para no tocar las plantillas, que entran al sello del atado de los 36: solo se usa en las formas de specs/otros/
(nudos/otros.py, `metodo: {mal: …}`)."""
from __future__ import annotations

from .libre import TrazadoError
from .plantillas import adujado as A
from .plantillas import refuerzo as R

SEPARADAS = 2.3      # d entre dos vueltas flojas; en la plantilla, R.PASO_VUELTA


class _Solo:
    """Traza solo los hitos que se piden: con lo que cambia, los que siguen pueden no caber."""

    def __init__(self, hitos: tuple[str, ...], *args):
        self.pedidos = hitos
        super().__init__(*args)

    def _paso(self, hito: str) -> dict:
        if hito not in {self.alias.get(h, h) for h in self.pedidos}:
            raise TrazadoError(f"mal hecho, «{hito}» no se traza")
        return super()._paso(hito)


class VueltasSeparadas(_Solo, R.Cuerda):
    """Las primeras vueltas, sin apretarlas una contra la otra."""

    def _x_vuelta(self, u):
        return self.x0 + (super()._x_vuelta(u) - self.x0) * SEPARADAS / R.PASO_VUELTA


class SenoAfuera(_Solo, R.Cuerda):
    """Se tiró de más: el seno salió de las vueltas de encima, soltó el chicote y quedó donde terminan las primeras."""

    def _piezas(self, hito: str):
        x_ap = self._libre() + R.ESQUINA + 0.1
        x_cola = max(1.0 - self.cabo.largo, self.x0 - R.COLA - 2 * (self._x_curva() - x_ap))
        return (self._seno(x_ap, x_cola) + self._vueltas(self._u_vuelta(2 * self.p.vueltas)),
                {"antes": None, "despues": (-0.6, -0.8)})


class ExtremoAdentro(_Solo, A.Cuerda):
    """El extremo empieza dentro del primer seno, y no pasa por las puntas de los senos."""

    def _extremo(self, aduja):
        t0 = aduja.t_en(-self.largo + 6.5, delante=True)
        P1, P2 = aduja.punto([t0, t0 + 1e-3], [0.0, 0.0])
        recto = A._recta((-self.largo + 13.0, 0.0), (-self.largo + 5.5, 0.0))
        M = A.np.vstack([recto, A._hermite(recto[-1], (-1.0, 0.0), P1, P2 - P1, tension=1.6)[1:-1]])
        return A._Pieza("extremo", M, 0.0), t0


# Por el tipo de la plantilla y el nombre que lleva en `metodo: {mal: …}`.
MAL = {("refuerzo-de-cabo", "vueltas-separadas"): VueltasSeparadas,
       ("refuerzo-de-cabo", "seno-afuera"): SenoAfuera,
       ("adujado", "extremo-adentro"): ExtremoAdentro}


def cuerda(plantilla, solido, mal: str, hitos: tuple[str, ...]):
    """La cuerda mal hecha, que `plantillas.pasos.construir_paso` usa como la de la plantilla."""
    clase = MAL[plantilla.tipo, mal]
    return clase(hitos, plantilla) if solido is None else clase(hitos, plantilla, solido)
