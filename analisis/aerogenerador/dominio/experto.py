"""
Reconstruccion moderna del Sistema Experto de diseno de aerogeneradores.
Fuente original: tesisedwin/vpexpert/aer6.kbs (VP-Expert, 2000, Edwin J. Guevara C.)

Reproduce fielmente la cadena de reglas WHENEVER del KBS:
  densidad -> Valoresck (Weibull K,C) -> Weibull -> Potencia (integracion) -> Rangos
Las unicas diferencias con el original:
  - La densidad se interpola (bilineal) sobre la tabla DENSID migrada en vez de un GET
    exacto, con la correlacion barometrica del PDF como respaldo fuera de la tabla.
  - Se usa el operador ** de Python en vez de los bucles FOR del KBS (VP-Expert
    carecia de operador de potencia); el resultado numerico es identico.

Los datos de referencia (tabla de densidad, catalogo) se pueden inyectar como
argumento; si no se pasan, se leen una sola vez desde datos.locales.
"""
from math import sqrt, exp, fsum, gamma

from ..datos import locales

# Coeficientes del polinomio que aproxima la funcion Gamma (regla Inicializavar)
C0 = 0.886259184149
C1 = 0.00852888014766
C2 = 0.0257748943765
C3 = -0.00211760028167
C4 = 0.0006643584

R = 287.0            # constante del gas (m2 s-2 K-1)
H = 8435.0           # constante de escala de altura (m)
P0 = 101325.0        # presion a nivel del mar (Pa)


def densidad_barometrica(tempe_c: float, altura_m: float) -> float:
    """Densidad del aire (kg/m3) por presion barometrica y temperatura.
    rho = P/(R*T) con P = P0*exp(-z/H). Fallback cuando no hay tabla."""
    T = 273.2 + tempe_c
    P = P0 * exp(-altura_m / H)
    return P / (R * T)


def densidad(tempe_c: float, altura_m: float,
             tabla: dict[tuple[float, float], float] | None = None) -> float:
    """Densidad del aire (kg/m3). Original: GET exacto desde DENSID.DBF.
    Aqui: interpolacion bilineal sobre la tabla real migrada (densid.csv),
    con la correlacion barometrica como respaldo fuera de rango o sin tabla."""
    tabla = locales.tabla_densidad() if tabla is None else tabla
    if not tabla:
        return densidad_barometrica(tempe_c, altura_m)
    alturas = sorted({a for a, _ in tabla})
    temps = sorted({t for _, t in tabla})
    a = min(max(altura_m, alturas[0]), alturas[-1])
    t = min(max(tempe_c, temps[0]), temps[-1])
    a0 = max([x for x in alturas if x <= a], default=alturas[0])
    a1 = min([x for x in alturas if x >= a], default=alturas[-1])
    t0 = max([x for x in temps if x <= t], default=temps[0])
    t1 = min([x for x in temps if x >= t], default=temps[-1])
    try:
        q00, q01 = tabla[(a0, t0)], tabla[(a0, t1)]
        q10, q11 = tabla[(a1, t0)], tabla[(a1, t1)]
    except KeyError:
        return densidad_barometrica(tempe_c, altura_m)
    fa = 0.0 if a1 == a0 else (a - a0) / (a1 - a0)
    ft = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
    c0 = q00 * (1 - ft) + q01 * ft
    c1 = q10 * (1 - ft) + q11 * ft
    return c0 * (1 - fa) + c1 * fa


def factores_weibull(viento: float, K: float | None = None) -> tuple[float, float]:
    """Factor de forma K y de escala C de Weibull.

    - Si K es None (modo original de la tesis, valido para 'varianza media'):
      K = 0.94*sqrt(V) y C = V/polinomio(X) (aproximacion de Gamma del KBS).
    - Si se pasa K (p.ej. estimado de los datos reales del sitio): C se calcula
      con la funcion Gamma exacta, C = V / Gamma(1 + 1/K). Esto hace el modelo
      valido para cualquier regimen de viento, no solo el de Imbabura."""
    if K is None:
        K = 0.94 * sqrt(viento)
        X = 4.0 * (1.0 + 1.0 / K) - 6.0
        Cprime = C0 + C1 * X + C2 * X**2 + C3 * X**3 + C4 * X**4
        return K, viento / Cprime
    return K, viento / gamma(1.0 + 1.0 / K)


def k_desde_datos(velocidades, pesos=None) -> float | None:
    """Estima el factor de forma K de Weibull a partir de la dispersion real de
    los datos, con el estimador empirico k = (sigma/media)^(-1.086) (Justus),
    valido aproximadamente para 1 <= k <= 10. Devuelve None si no hay datos utiles.
    `pesos` (opcional) pondera cada lectura, p. ej. para que cada hora del dia pese igual
    cuando una estacion no mide todas las horas con la misma frecuencia."""
    velocidades = list(velocidades)
    if pesos is None:
        pesos = [1.0] * len(velocidades)
    else:
        pesos = list(pesos)
        if len(pesos) != len(velocidades):
            raise ValueError("pesos y velocidades deben tener la misma longitud")
    pares = [(v, w) for v, w in zip(velocidades, pesos) if v is not None and 0 <= v <= 40]
    if len(pares) < 10:
        return None
    # math.fsum is correctly rounded: the same K on every Python version and in any order
    # (builtin sum() rounds differently since 3.12, and web/datos.js embeds this value).
    total = fsum(w for _, w in pares)
    media = fsum(v * w for v, w in pares) / total
    if media <= 0:
        return None
    var = fsum(w * (v - media) ** 2 for v, w in pares) / total
    sigma = sqrt(var)
    if sigma <= 0:
        return None
    return (sigma / media) ** (-1.086)


def weibull_pdf(v: float, C: float, k: float = 2.0) -> float:
    """Regla Weibull (k fijo = 2 => distribucion Rayleigh, cap. 2.8.2 de la tesis)."""
    return (k / C) * (v / C) ** (k - 1) * exp(-((v / C) ** k))


def potencia(viento: float, tempe_c: float, altura_m: float,
             C: float | None = None, k: float = 2.0) -> dict:
    """Regla Potencia: integra la densidad de potencia por el metodo del trapecio
    sobre v = 0..~20 m/s (99 pasos de 0.2), tal como el lazo FOR del KBS.
    Original: k=2 (Rayleigh) y C del modo tesis. Si se pasan C y k (derivados de
    los datos del sitio) integra con esa distribucion Weibull real."""
    rho = densidad(tempe_c, altura_m)
    if C is None:
        _, C = factores_weibull(viento)

    def dens_pot(v: float) -> float:
        # 0.5 * rho * v^3 * pdf_weibull(v)
        return 0.5 * rho * v**3 * weibull_pdf(v, C, k)

    # Extremos del trapecio: v=0 y v=20
    T1 = dens_pot(0.0)
    T2 = dens_pot(20.0)
    T3 = (T1 + T2) / 2.0
    v = 0.0
    for _ in range(1, 100):          # FOR I=1 TO 99
        v += 0.2
        T3 += dens_pot(v) * 100      # el KBS multiplica *100 dentro del lazo
    POT = T3 * 0.2                    # paso de integracion
    POTKW = POT / 1000.0
    return {"densidad": rho, "C": C, "POT_W": POT, "POTKW": POTKW}


# Tabla de 51 rangos: mapea la potencia teorica (kW) a potencia comercial estandar.
# Cada entrada: (limite_inferior, limite_superior, ajuste_restado) -> POTKW - ajuste.
# Transcrita literalmente de las reglas Rango1..Rango51 de aer6.kbs.
_RANGOS = [
    (0, 1.10, "p-0.1"), (1.10, 1.91, 0.99), (1.91, 5.99, "p-1"), (6, 6.99, "p-2"),
    (7, 7.99, "p-3"), (8, 8.99, "p-1"), (9, 9.99, "p-2"), (10, 10.99, "p-1"),
    (11, 11.99, "p-2"), (12, 12.99, "p-1"), (13, 13.99, "p-2"), (14, 14.99, "p-3"),
    (15, 15.99, "p-1"), (16, 16.99, "p-2"), (17, 17.99, "p-3"), (18, 18.99, "p-4"),
    (19, 19.99, "p-5"), (20, 24.99, "p-5"), (25, 29.99, "p-10"), (30, 39.99, "p-10"),
    (40, 49.99, "p-10"), (50, 59.99, "p-10"), (60, 69.99, "p-10"), (70, 79.99, "p-10"),
    (80, 89.99, "p-10"), (90, 99.99, "p-10"), (100, 109.99, "p-10"), (110, 119.99, "p-20"),
    (120, 124.99, "p-30"), (125, 149.99, "p-25"), (150, 174.99, "p-25"), (175, 199.99, "p-50"),
    (200, 249.99, "p-50"), (250, 299.99, "p-50"), (300, 349.99, "p-50"), (350, 399.99, "p-50"),
    (400, 449.99, "p-50"), (450, 499.99, "p-50"), (500, 549.99, "p-50"), (550, 599.99, "p-50"),
    (600, 649.99, "p-50"), (650, 699.99, "p-50"), (700, 749.99, "p-50"), (750, 799.99, "p-50"),
    (800, 849.99, "p-50"), (850, 899.99, "p-100"), (900, 949.99, "p-150"), (950, 999.99, "p-200"),
    (1000, 1299.99, 900), (1300, 2499.99, 1200), (2500, float("inf"), 2400),
]


def potencia_comercial(potkw: float) -> float:
    """Reglas Rango1..Rango51: potencia nominal estandar mas cercana."""
    for lo, hi, ajuste in _RANGOS:
        if lo <= potkw <= hi:
            if isinstance(ajuste, str):
                return potkw - float(ajuste.split("-")[1])
            return float(ajuste)
    return potkw


def seleccionar_aerogenerador(potaux: float, catalogo: list[dict] | None = None) -> dict | None:
    """Regla GET del KBS: elige el aerogenerador real cuya SALIDA (kW) es la mas
    cercana a la potencia comercial calculada (POTAUX)."""
    catalogo = locales.catalogo() if catalogo is None else catalogo
    if not catalogo:
        return None
    return min(catalogo, key=lambda r: abs(r["SALIDA"] - potaux))


def disenar(viento: float, tempe_c: float, altura_m: float, K: float | None = None) -> dict:
    es_datos = K is not None
    K, C = factores_weibull(viento, K)
    res = potencia(viento, tempe_c, altura_m, C, K if es_datos else 2.0)
    res["K"] = K
    res["WE"] = weibull_pdf(viento, C)
    res["POTAUX_comercial"] = potencia_comercial(res["POTKW"])
    res["aerogenerador"] = seleccionar_aerogenerador(res["POTAUX_comercial"])
    return res
