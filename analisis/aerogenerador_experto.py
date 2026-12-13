"""
Reconstruccion moderna del Sistema Experto de diseno de aerogeneradores.
Fuente original: tesisedwin/vpexpert/aer6.kbs (VP-Expert, 2000, Edwin J. Guevara C.)

Reproduce fielmente la cadena de reglas WHENEVER del KBS:
  densidad -> Valoresck (Weibull K,C) -> Weibull -> Potencia (integracion) -> Rangos
Las unicas diferencias con el original:
  - La densidad se calcula con la correlacion barometrica del PDF en vez de
    leerla de densid.dbf (tabla que no se conserva de forma legible).
  - Se usa el operador ** de Python en vez de los bucles FOR del KBS (VP-Expert
    carecia de operador de potencia); el resultado numerico es identico.
"""
import csv
import os
from math import sqrt, exp, gamma

_DATOS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos")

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


def _cargar_densid():
    """Carga la tabla DENSID migrada (densid.csv): altura x temperatura -> densidad."""
    ruta = os.path.join(_DATOS_DIR, "densid.csv")
    tabla = {}
    if not os.path.exists(ruta):
        return tabla
    with open(ruta, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                tabla[(float(row["ALTURA"]), float(row["TEMPERATU"]))] = float(row["DENSI"])
            except (ValueError, KeyError):
                continue
    return tabla


_DENSID = _cargar_densid()


def densidad(tempe_c: float, altura_m: float) -> float:
    """Densidad del aire (kg/m3). Original: GET exacto desde DENSID.DBF.
    Aqui: interpolacion bilineal sobre la tabla real migrada (densid.csv),
    con la correlacion barometrica como respaldo fuera de rango o sin tabla."""
    if not _DENSID:
        return densidad_barometrica(tempe_c, altura_m)
    alturas = sorted({a for a, _ in _DENSID})
    temps = sorted({t for _, t in _DENSID})
    a = min(max(altura_m, alturas[0]), alturas[-1])
    t = min(max(tempe_c, temps[0]), temps[-1])
    a0 = max([x for x in alturas if x <= a], default=alturas[0])
    a1 = min([x for x in alturas if x >= a], default=alturas[-1])
    t0 = max([x for x in temps if x <= t], default=temps[0])
    t1 = min([x for x in temps if x >= t], default=temps[-1])
    try:
        q00, q01 = _DENSID[(a0, t0)], _DENSID[(a0, t1)]
        q10, q11 = _DENSID[(a1, t0)], _DENSID[(a1, t1)]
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


def k_desde_datos(velocidades) -> float | None:
    """Estima el factor de forma K de Weibull a partir de la dispersion real de
    los datos, con el estimador empirico k = (sigma/media)^(-1.086) (Justus),
    valido aproximadamente para 1 <= k <= 10. Devuelve None si no hay datos utiles."""
    vs = [v for v in velocidades if v is not None and 0 <= v <= 40]
    if len(vs) < 10:
        return None
    media = sum(vs) / len(vs)
    if media <= 0:
        return None
    var = sum((v - media) ** 2 for v in vs) / len(vs)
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


def _cargar_datosaer():
    """Carga el catalogo de aerogeneradores. Prefiere el catalogo actualizado con
    modelos comerciales actuales (datosaer_actualizado.csv); si no existe usa el
    catalogo historico migrado de DATOSAER.DBF (datosaer.csv)."""
    ruta = os.path.join(_DATOS_DIR, "datosaer_actualizado.csv")
    if not os.path.exists(ruta):
        ruta = os.path.join(_DATOS_DIR, "datosaer.csv")
    filas = []
    if not os.path.exists(ruta):
        return filas
    with open(ruta, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                row["SALIDA"] = float(row["SALIDA"])
                filas.append(row)
            except (ValueError, KeyError):
                continue
    return filas


_DATOSAER = _cargar_datosaer()


def seleccionar_aerogenerador(potaux: float) -> dict | None:
    """Regla GET del KBS: elige el aerogenerador real cuya SALIDA (kW) es la mas
    cercana a la potencia comercial calculada (POTAUX)."""
    if not _DATOSAER:
        return None
    return min(_DATOSAER, key=lambda r: abs(r["SALIDA"] - potaux))


def disenar(viento: float, tempe_c: float, altura_m: float, K: float | None = None) -> dict:
    es_datos = K is not None
    K, C = factores_weibull(viento, K)
    res = potencia(viento, tempe_c, altura_m, C, K if es_datos else 2.0)
    res["K"] = K
    res["WE"] = weibull_pdf(viento, C)
    res["POTAUX_comercial"] = potencia_comercial(res["POTKW"])
    res["aerogenerador"] = seleccionar_aerogenerador(res["POTAUX_comercial"])
    return res


if __name__ == "__main__":
    # Casos de prueba representativos de Imbabura (sierra ecuatoriana, ~2200-2800 m)
    casos = [
        ("Sitio bajo viento",  4.0, 14.0, 2200.0),
        ("Sitio medio",        7.0, 12.0, 2500.0),
        ("Sitio alto viento", 10.0, 10.0, 2800.0),
    ]
    print(f"{'Sitio':<18}{'V':>4}{'T':>5}{'alt':>6}{'rho':>8}{'K':>6}{'C':>7}{'kW':>9}{'comerc':>8}  aerogenerador")
    for nombre, v, t, a in casos:
        r = disenar(v, t, a)
        ag = r["aerogenerador"]
        modelo = f"{ag['TIPO']} ({ag['SALIDA']} kW, {ag['PALAS']} palas, rotor {ag['ROTOR']} m)" if ag else "-"
        print(f"{nombre:<18}{v:>4}{t:>5}{a:>6.0f}{r['densidad']:>8.3f}"
              f"{r['K']:>6.2f}{r['C']:>7.2f}{r['POTKW']:>9.3f}{r['POTAUX_comercial']:>8.2f}  {modelo}")
