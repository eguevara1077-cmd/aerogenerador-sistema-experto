"""
Resuelve un sitio por COORDENADAS (lat, lon) con DOS fuentes gratuitas e independientes,
para hacer visible la incertidumbre del viento (lo mas delicado del analisis):

  - ALTITUD                -> Open-Meteo (API de elevacion), exacta.
  - Fuente A: ERA5         -> Open-Meteo archive, reanalisis horario multi-anio.
                              Viento a 10 m y 100 m -> cizalladura REAL del sitio (alpha).
  - Fuente B: NASA POWER   -> climatologia de ~25 anios (MERRA-2).
                              Viento a 10 m y 50 m -> cizalladura real (alpha).

En ambas, el viento se extrapola a la altura de buje con la ley de potencia usando el
alpha medido entre dos alturas (no un valor fijo). Requiere internet.

Uso (desde la carpeta analisis):
    python -m aerogenerador clima <lat> <lon> [altura_buje_m]
    python -m aerogenerador clima 0.2333 -78.2667      # Otavalo, buje 30 m
    python -m aerogenerador clima -53.16 -70.92 50     # Punta Arenas, buje 50 m

Nota honesta: ERA5 (~25 km) y NASA POWER (~55 km) son modelos de malla gruesa; en
terreno complejo SUBESTIMAN el viento frente a una medicion local (ver herramientas/validar_miraval.py).
El Global Wind Atlas (250 m) seria mejor para terreno, pero no ofrece una API de punto
gratuita: se distribuye como GeoTIFF por pais (ver README). La altitud si es precisa.
"""
import datetime
import json
import math
import urllib.request
import queue
import threading
from math import fsum

ELEV_URL = "https://api.open-meteo.com/v1/elevation?latitude=%s&longitude=%s"
ERA5_URL = ("https://archive-api.open-meteo.com/v1/archive?latitude=%s&longitude=%s"
            "&start_date=%s&end_date=%s"
            "&hourly=wind_speed_10m,wind_speed_100m,temperature_2m"
            "&wind_speed_unit=ms&timezone=auto")
POWER_URL = ("https://power.larc.nasa.gov/api/temporal/climatology/point"
             "?parameters=WS10M,WS50M,T2M&community=RE&longitude=%s&latitude=%s&format=JSON")

ALPHA_DEFAULT = 0.143  # ley de potencia si no se puede medir la cizalladura


def _get(url, timeout=40):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def shear_alpha(v_lo, v_hi, h_lo, h_hi):
    """Exponente de cizalladura real entre dos alturas: alpha = ln(v_hi/v_lo)/ln(h_hi/h_lo)."""
    if v_lo <= 0 or v_hi <= 0:
        return ALPHA_DEFAULT
    return math.log(v_hi / v_lo) / math.log(h_hi / h_lo)


def extrapolar(v_ref, h_ref, hub_m, alpha):
    """Ley de potencia: v(hub) = v(h_ref) * (hub/h_ref)^alpha."""
    return v_ref * (hub_m / h_ref) ** alpha


def elevacion(lat, lon):
    return _get(ELEV_URL % (lat, lon))["elevation"][0]


ERA5_TIMEOUT = 90  # seconds per one-year request (a cold one answers in ~11 s)
ERA5_MAX_PARALELO = 4  # simultaneous one-year requests at most


def _en_paralelo(funcion, tareas, max_hilos, nombre):
    """funcion(t) for every task in DAEMON threads, at most `max_hilos` at once (no flood of
    simultaneous requests -> HTTP 429). Results come back in task order. The first error is
    raised at once (fail fast): queued tasks are dropped, and requests already in flight are
    daemon threads, so they never keep the process alive after the error is reported."""
    pendientes, hechos = queue.Queue(), queue.Queue()
    for i, t in enumerate(tareas):
        pendientes.put((i, t))
    cancelado = threading.Event()

    def trabajador():
        while not cancelado.is_set():
            try:
                i, t = pendientes.get_nowait()
            except queue.Empty:
                return
            try:
                hechos.put((i, True, funcion(t)))
            except BaseException as e:  # reported to the caller, which re-raises it
                hechos.put((i, False, e))

    for n in range(min(max_hilos, len(tareas))):
        threading.Thread(target=trabajador, name=f"{nombre}-{n}", daemon=True).start()
    resultados = {}
    try:
        while len(resultados) < len(tareas):
            try:
                i, ok, valor = hechos.get(timeout=0.5)  # timeout keeps Ctrl+C responsive
            except queue.Empty:
                continue
            if not ok:
                raise valor
            resultados[i] = valor
    except BaseException:
        cancelado.set()  # worker error or caller interrupted: stop taking queued tasks
        raise
    return [resultados[i] for i in range(len(tareas))]


def _era5_anio(lat, lon, anio):
    """One calendar year of hourly ERA5 (wind 10 m, wind 100 m, temperature)."""
    h = _get(ERA5_URL % (lat, lon, f"{anio}-01-01", f"{anio}-12-31"), timeout=ERA5_TIMEOUT)["hourly"]
    return ([x for x in h["wind_speed_10m"] if x is not None],
            [x for x in h["wind_speed_100m"] if x is not None],
            [x for x in h["temperature_2m"] if x is not None])


def fuente_era5(lat, lon, hub_m, anio_ini, anio_fin):
    # Open-Meteo takes 3-5 minutes to answer a cold multi-year request for a new point,
    # but ~11 s for a single year: ask one year per request, concurrently, and join them.
    if anio_fin < anio_ini:
        raise ValueError(f"ERA5: rango de anios invalido ({anio_ini}-{anio_fin})")
    anios = list(range(anio_ini, anio_fin + 1))
    partes = _en_paralelo(lambda a: _era5_anio(lat, lon, a), anios, ERA5_MAX_PARALELO, "era5")
    w10 = [x for p in partes for x in p[0]]
    w100 = [x for p in partes for x in p[1]]
    t = [x for p in partes for x in p[2]]
    if not w10 or not w100 or not t:
        raise ValueError("ERA5 sin datos para ese punto")
    v10 = fsum(w10) / len(w10)
    v100 = fsum(w100) / len(w100)
    a = shear_alpha(v10, v100, 10, 100)
    return {"fuente": f"ERA5 {anio_ini}-{anio_fin}", "v10": v10, "v_alta": v100, "h_alta": 100,
            "alpha": a, "viento_hub": extrapolar(v10, 10, hub_m, a),
            "temp": fsum(t) / len(t), "n": len(w10),
            # hourly series and yearly means at 10 m: Weibull shape and interannual variability
            "serie_10m": w10,
            "medias_anuales_10m": [fsum(p[0]) / len(p[0]) for p in partes if p[0]]}


def fuente_power(lat, lon, hub_m):
    p = _get(POWER_URL % (lon, lat))["properties"]["parameter"]
    v10 = p["WS10M"]["ANN"]
    v50 = p["WS50M"]["ANN"]
    a = shear_alpha(v10, v50, 10, 50)
    return {"fuente": "NASA POWER ~25a", "v10": v10, "v_alta": v50, "h_alta": 50,
            "alpha": a, "viento_hub": extrapolar(v10, 10, hub_m, a),
            "temp": p["T2M"]["ANN"], "n": None}


def resolver_coordenadas(lat, lon, hub_m=30.0, anios=3):
    """Devuelve altitud y las dos fuentes de viento (ERA5 multi-anio + NASA POWER)."""
    fin = datetime.date.today().year - 1          # ultimo anio completo (ERA5 tiene desfase)
    ini = fin - (anios - 1)
    return {"lat": lat, "lon": lon, "hub_m": hub_m, "altitud": elevacion(lat, lon),
            "era5": fuente_era5(lat, lon, hub_m, ini, fin),
            "power": fuente_power(lat, lon, hub_m)}

