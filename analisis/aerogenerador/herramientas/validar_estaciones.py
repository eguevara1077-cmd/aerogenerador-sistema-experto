"""
Multi-station validation of the engine against MEASURED wind (NOAA ISD-Lite, 2022-2024).

For each station that passes the coverage filter (datos/estaciones_noaa.csv):
  1. Reanalysis bias: measured 10 m mean vs ERA5 (same years, 10 m) and NASA POWER (10 m).
  2. Weibull shape: measured k vs ERA5 hourly k.
  3. Interannual variability: coefficient of variation of the yearly means.
  4. Energy of the "mean wind only" shortcut vs the hour-by-hour energy of the measured series
     (real power curves, same density basis), with k = 2 (Rayleigh), the thesis formula
     k = 0.94*sqrt(V), the measured k and the ERA5 k.
  5. Leave-one-out check of the uncertainty model (dominio/incertidumbre.py): how often the
     measured energy falls inside the predicted [P90, P10] range.

Writes the evidence table datos/evidencia_validacion.csv. Requires internet (cached).

    python -m aerogenerador validar-estaciones
"""
import argparse
import csv
import statistics
from collections import Counter
from math import fsum, sqrt

from .. import rutas
from ..datos import clima_sitio, estaciones_noaa, locales
from ..dominio import curvas, diseno_fisico, experto, incertidumbre

ANIOS = (2022, 2023, 2024)
# Real power curves spanning small to medium machines (the energy check is per curve).
TURBINAS = ("Bergey Excel 10", "Distributed Wind DW20", "Northern Power NPS 100C-24", "Vestas V27")
METODOS = ("k2", "ktesis", "kmedido", "kera5")
DESTINO = rutas.DATOS / "evidencia_validacion.csv"
COLUMNAS = ["usaf", "nombre", "region", "elev_m", "anios", "n_lecturas", "v_medido", "sesgo_muestreo_pct", "k_medido",
            "cv_interanual", "v_era5", "factor_era5", "k_era5", "v_power", "factor_power",
            "err_k2_pct", "err_ktesis_pct", "err_kmedido_pct", "err_kera5_pct"]


def _media(xs):
    return fsum(xs) / len(xs)


def pesos_por_hora(lecturas) -> list[float]:
    """Weight of each reading so that every hour of the day weighs the same (mean weight 1).
    Stations that miss the calm night hours on many days would otherwise bias the mean wind
    upwards (measured: Latacunga +13.5 %, Cuenca +10.2 %)."""
    por_hora = Counter(clave[3] for clave, _ in lecturas)
    return [len(lecturas) / (len(por_hora) * por_hora[clave[3]]) for clave, _ in lecturas]


def _ponderada(vs, pesos):
    return fsum(v * w for v, w in zip(vs, pesos)) / fsum(pesos)


def estadisticas_equilibradas(lecturas) -> dict:
    """Hour-balanced mean, the simple mean and the sampling bias between them."""
    vs = [v for _, v in lecturas]
    pesos = pesos_por_hora(lecturas)
    media, simple = _ponderada(vs, pesos), _media(vs)
    return {"media": media, "media_simple": simple, "sesgo_pct": (simple / media - 1) * 100,
            "velocidades": vs, "pesos": pesos}


def formato_anios(anios) -> str:
    anios = sorted(anios)
    if len(anios) == 1:
        return str(anios[0])
    if anios == list(range(anios[0], anios[-1] + 1)):
        return f"{anios[0]}-{anios[-1]}"
    return ",".join(map(str, anios))


def energia_real(vs: list[float], tipo: str, pesos=None) -> float:
    """Annual kWh from the measured series itself (each reading weighted, hour-balanced),
    with the real power curve at the reference density; readings above 40 m/s are errors."""
    curva = curvas.cargar_curva(curvas.CURVA_DE[tipo])
    pesos = pesos or [1.0] * len(vs)
    validos = [(v, w) for v, w in zip(vs, pesos) if v <= 40]
    potencia = fsum(curvas.potencia_en(v, curva) * w for v, w in validos) / fsum(w for _, w in validos)
    return potencia * 8760


def error_energia_metodos(vs: list[float], k_medido: float, k_era5: float,
                          turbinas=TURBINAS, pesos=None) -> dict[str, float]:
    """Mean energy error (%) over the turbines of each mean-only shortcut vs the hourly truth."""
    v_media = _ponderada(vs, pesos) if pesos else _media(vs)
    ks = {"k2": 2.0, "ktesis": 0.94 * sqrt(v_media), "kmedido": k_medido, "kera5": k_era5}
    errores = {m: [] for m in METODOS}
    for tipo in turbinas:
        verdad = energia_real(vs, tipo, pesos)
        if verdad <= 0:
            continue
        energia = energia_weibull(tipo)
        for metodo, k in ks.items():
            errores[metodo].append((energia(v_media, k) / verdad - 1) * 100)
    return {m: _media(e) if e else float("nan") for m, e in errores.items()}


def validar_estacion(estacion: dict, por_anio: dict[int, list], era5: dict, power: dict) -> dict:
    """One evidence row from already-downloaded data: measured readings per usable year as
    [((year, month, day, hour), m/s), ...], and ERA5 / NASA POWER over the same years.
    Means, k and energy are hour-balanced (every hour of the day weighs the same)."""
    lecturas = [x for anio in sorted(por_anio) for x in por_anio[anio]]
    est = estadisticas_equilibradas(lecturas)
    vs, pesos, v_medido = est["velocidades"], est["pesos"], est["media"]
    medias = [estadisticas_equilibradas(por_anio[a])["media"] for a in sorted(por_anio) if por_anio[a]]
    k_medido = experto.k_desde_datos(vs, pesos)
    k_era5 = experto.k_desde_datos(era5["serie_10m"])
    errores = error_energia_metodos(vs, k_medido, k_era5, pesos=pesos)
    return {
        "usaf": estacion["usaf"], "nombre": estacion["nombre"], "region": estacion["region"],
        "elev_m": estacion["elev_m"], "anios": formato_anios(por_anio), "n_lecturas": len(vs),
        "v_medido": v_medido, "sesgo_muestreo_pct": est["sesgo_pct"], "k_medido": k_medido,
        # unknown with a single year (None -> empty in the CSV), never a measured 0
        "cv_interanual": statistics.pstdev(medias) / v_medido if len(medias) > 1 else None,
        "v_era5": era5["v10"], "factor_era5": v_medido / era5["v10"], "k_era5": k_era5,
        "v_power": power["v10"], "factor_power": v_medido / power["v10"],
        **{f"err_{m}_pct": errores[m] for m in METODOS},
        # hour-balanced series for the cross-validation (not written to the CSV)
        "_serie": (vs, pesos),
    }


def era5_de_anios(lat: float, lon: float, anios: list[int]) -> dict:
    """ERA5 10 m over exactly the given years (they may not be contiguous): mean and series."""
    serie = []
    for anio in sorted(anios):
        serie += clima_sitio.fuente_era5(lat, lon, 10.0, anio, anio)["serie_10m"]
    if not serie:
        raise ValueError(f"ERA5 sin datos para los anios {sorted(anios)}")
    return {"v10": fsum(serie) / len(serie), "serie_10m": serie}


def energia_weibull(tipo: str):
    """energia(v_mean, k) of a catalog turbine, through the SAME function the CLI and the web
    use (diseno_fisico.funcion_energia), at the density of the hourly truth (rho_ref)."""
    ag = next(r for r in locales.catalogo() if r["TIPO"] == tipo)
    return diseno_fisico.funcion_energia(ag, curvas.RHO_REF)


def anios_sin_cobertura(lecturas_por_anio: dict[int, list]) -> list[int]:
    """Years that fail the coverage filter (estaciones_noaa.pasa_filtro): a degraded year
    (3-hourly, daytime-only or empty) would bias the calibration."""
    return [anio for anio, lecturas in sorted(lecturas_por_anio.items())
            if not estaciones_noaa.pasa_filtro(lecturas, anio)]


def estaciones_faltantes(filas: list[dict], esperadas: list[str]) -> list[str]:
    """Expected stations missing from a run. The evidence table is the single calibration
    source, so it is only rewritten when none is missing (a run that lost, e.g., both coast
    stations would remove the coast calibration and break every coastal estimate)."""
    obtenidas = {f["usaf"] for f in filas}
    return [u for u in esperadas if u not in obtenidas]


def verificacion_cruzada(filas: list[dict], series: dict[str, tuple],
                         turbinas=TURBINAS) -> list[dict]:
    """Leave-one-out check of the uncertainty model: calibrate with the other stations, predict
    each station's energy from its ERA5 wind (regional factor and k) and compare with the
    hour-by-hour energy of its measured series."""
    casos = []
    for f in filas:
        otras = [g for g in filas if g["usaf"] != f["usaf"]]
        if not otras:
            continue  # a single station: nothing to calibrate the prediction with
        cal = incertidumbre.calibrar(otras)
        altura = float(f["elev_m"])
        if incertidumbre.region(altura) not in cal.factor_era5:
            continue  # no other station in its region: cannot be predicted
        corr = incertidumbre.correccion_era5(altura, cal)
        k, sigma_k = incertidumbre.k_regional(altura, cal)
        vs, pesos = series[f["usaf"]]   # (velocities, hour-balancing weights or None)
        for tipo in turbinas:
            verdad = energia_real(vs, tipo, pesos)
            r = incertidumbre.rango_energia(energia_weibull(tipo), float(f["v_era5"]) * corr["factor"], k,
                                            corr["sigma_ln"], corr["t"], sigma_k)
            casos.append({"estacion": f["nombre"], "turbina": tipo, "real": verdad, **r,
                          "dentro": r["p90"] <= verdad <= r["p10"]})
    return casos


def resumir(filas: list[dict], campos=("factor_era5", "factor_power", "k_medido", "k_era5",
                                       "cv_interanual", "err_k2_pct", "err_ktesis_pct",
                                       "err_kmedido_pct", "err_kera5_pct")) -> dict:
    """Median, min and max of each field over the stations."""
    resumen = {}
    for c in campos:
        valores = [f[c] for f in filas if f[c] is not None]   # e.g. CV unknown with one year
        resumen[c] = {"mediana": statistics.median(valores), "min": min(valores), "max": max(valores)}
    return resumen


def escribir_csv(filas: list[dict], destino=None):
    # destination resolved at call time (a default bound at definition would ignore DESTINO
    # being redirected, e.g. by tests, and overwrite the real evidence table)
    with open(destino or DESTINO, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS, lineterminator="\n")
        w.writeheader()
        for fila in filas:
            w.writerow({c: (f"{fila[c]:.4f}" if isinstance(fila[c], float) else fila[c]) for c in COLUMNAS})


def main(argv=None):
    p = argparse.ArgumentParser(prog="aerogenerador validar-estaciones",
                                description="Valida el motor contra viento medido (NOAA ISD-Lite) en varias estaciones.")
    p.add_argument("--sin-csv", action="store_true", help="no reescribe datos/evidencia_validacion.csv")
    a = p.parse_args(argv)
    filas, series = [], {}
    estaciones = estaciones_noaa.estaciones_validacion()
    for e in estaciones:
        print(f"  {e['nombre']}: descargando medicion NOAA, ERA5 y NASA POWER...", flush=True)
        try:
            lecturas = {anio: estaciones_noaa.lecturas_anio(e["usaf"], e["wban"], anio) for anio in ANIOS}
        except Exception as ex:
            print(f"    no se pudo descargar la medicion NOAA ({ex}); se omite")
            continue
        sin_cobertura = anios_sin_cobertura(lecturas)
        utiles = [anio for anio in ANIOS if anio not in sin_cobertura]
        if sin_cobertura:
            print(f"    se descartan {sin_cobertura}: alguna hora del dia falta en mas del "
                  f"{(1 - estaciones_noaa.FRACCION_HORA_MIN) * 100:.0f} % de los dias (o hay menos de la mitad de las horas)")
        if not utiles:
            print("    ningun anio con cobertura suficiente; se omite")
            continue
        por_anio = {anio: lecturas[anio] for anio in utiles}
        try:
            era5 = era5_de_anios(e["lat"], e["lon"], utiles)   # same years as the measurement
            power = clima_sitio.fuente_power(e["lat"], e["lon"], 10.0)
        except Exception as ex:
            print(f"    no se pudo consultar ERA5 / NASA POWER ({ex}); se omite")
            continue
        fila = validar_estacion(e, por_anio, era5, power)
        filas.append(fila)
        series[e["usaf"]] = fila["_serie"]   # the same balanced series as the evidence row
    if not filas:
        print("No se pudo validar ninguna estacion (revisa internet).")
        return 2

    print()
    print(f"{'Estacion':<34}{'reg':<7}{'V med':>6}{'k':>6}{'ERA5':>7}{'xERA5':>7}{'k ERA5':>7}"
          f"{'POWER':>7}{'xPOW':>6}{'CVint':>7}   error energia: k=2   tesis  k med  k ERA5")
    for f in filas:
        print(f"{f['nombre'][:33]:<34}{f['region']:<7}{f['v_medido']:6.2f}{f['k_medido']:6.2f}"
              f"{f['v_era5']:7.2f}{f['factor_era5']:7.2f}{f['k_era5']:7.2f}{f['v_power']:7.2f}"
              f"{f['factor_power']:6.2f}"
              + (f"{f['cv_interanual'] * 100:6.1f}%" if f["cv_interanual"] is not None else "     — ")
              + f"{f['err_k2_pct']:+19.1f}%{f['err_ktesis_pct']:+7.1f}%{f['err_kmedido_pct']:+7.1f}%"
              f"{f['err_kera5_pct']:+7.1f}%")
    r = resumir(filas)
    print()
    print(f"Resumen ({len(filas)} estaciones, {ANIOS[0]}-{ANIOS[-1]}): mediana [min, max]")
    nombres = {"factor_era5": "medido / ERA5", "factor_power": "medido / NASA POWER",
               "k_medido": "k medido", "k_era5": "k ERA5", "cv_interanual": "CV interanual",
               "err_k2_pct": "error energia, k = 2 (%)", "err_ktesis_pct": "error energia, k tesis (%)",
               "err_kmedido_pct": "error energia, k medido (%)", "err_kera5_pct": "error energia, k ERA5 (%)"}
    for c, s in r.items():
        print(f"  {nombres[c]:<30}{s['mediana']:8.2f}   [{s['min']:.2f}, {s['max']:.2f}]")
    casos = verificacion_cruzada(filas, series)
    if casos:
        dentro = sum(c["dentro"] for c in casos)
        errores = [c["p50"] / c["real"] - 1 for c in casos if c["real"] > 0]
        print()
        print("Verificacion cruzada del modelo de incertidumbre (calibra con las demas estaciones y")
        print("predice cada una desde ERA5 con factor y k regionales):")
        print(f"  energia real dentro de [P90, P10]: {dentro}/{len(casos)} "
              f"({dentro / len(casos) * 100:.0f} %; es un rango del 80 %, lo esperado es ~80 %)")
        print(f"  error del P50: mediana {statistics.median(errores) * 100:+.0f} %  "
              f"[{min(errores) * 100:+.0f} %, {max(errores) * 100:+.0f} %]")
    escribir, codigo, mensaje = decidir_escritura(
        estaciones_faltantes(filas, [e["usaf"] for e in estaciones]), a.sin_csv)
    if escribir:
        escribir_csv(filas)
    print("\n" + mensaje)
    return codigo


def decidir_escritura(faltan: list[str], sin_csv: bool) -> tuple[bool, int, str]:
    """(write the evidence table?, exit code, message). A partial run never replaces the
    calibration and always exits 1 (incomplete data must be detectable by scripts/CI); with
    --sin-csv nothing is written, so the message does not talk about overwriting or retrying."""
    try:
        nombre = DESTINO.relative_to(rutas.RAIZ)
    except ValueError:  # destination outside the project folder
        nombre = DESTINO
    if sin_csv:
        if faltan:
            return False, 1, f"--sin-csv: no se escribe {nombre}. Corrida incompleta: faltan las estaciones {faltan}."
        return False, 0, f"--sin-csv: no se escribe {nombre}."
    if faltan:
        return False, 1, (f"No se reescribe {nombre}: faltan las estaciones {faltan}. "
                          "La calibracion vigente se conserva; vuelve a intentarlo.")
    return True, 0, f"Evidencia guardada en {nombre}"
