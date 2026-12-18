"""
Multi-station validation of the engine against MEASURED wind (NOAA ISD-Lite, 2022-2024).

For each station that passes the coverage filter (datos/estaciones_validacion.csv):
  1. Reanalysis bias: measured 10 m mean vs ERA5 (same years, 10 m) and NASA POWER (10 m).
  2. Weibull shape: measured k vs ERA5 hourly k.
  3. Interannual variability: coefficient of variation of the yearly means.
  4. Energy of the "mean wind only" shortcut vs the hour-by-hour energy of the measured series
     (real power curves, same density basis), with k = 2 (Rayleigh), the thesis formula
     k = 0.94*sqrt(V), the measured k and the ERA5 k.
  5. Leave-one-out check of the uncertainty model (dominio/incertidumbre.py): how often the
     measured energy falls inside the predicted [P90, P10] range.

Writes the evidence table datos/validacion_estaciones.csv. Requires internet (cached).

    python -m aerogenerador validar-estaciones
"""
import argparse
import csv
import statistics
from math import fsum, sqrt

from .. import rutas
from ..datos import clima_sitio, estaciones_noaa, locales
from ..dominio import curvas, diseno_fisico, experto, incertidumbre

ANIOS = (2022, 2023, 2024)
# Real power curves spanning small to medium machines (the energy check is per curve).
TURBINAS = ("Bergey Excel 10", "Distributed Wind DW20", "Northern Power NPS 100C-24", "Vestas V27")
METODOS = ("k2", "ktesis", "kmedido", "kera5")
DESTINO = rutas.DATOS / "validacion_estaciones.csv"
COLUMNAS = ["usaf", "nombre", "region", "elev_m", "anios", "n_lecturas", "v_medido", "k_medido",
            "cv_interanual", "v_era5", "factor_era5", "k_era5", "v_power", "factor_power",
            "err_k2_pct", "err_ktesis_pct", "err_kmedido_pct", "err_kera5_pct"]


def _media(xs):
    return fsum(xs) / len(xs)


def error_energia_metodos(vs: list[float], k_medido: float, k_era5: float,
                          turbinas=TURBINAS) -> dict[str, float]:
    """Mean energy error (%) over the turbines of each mean-only shortcut vs the hourly truth."""
    v_media = _media(vs)
    ks = {"k2": 2.0, "ktesis": 0.94 * sqrt(v_media), "kmedido": k_medido, "kera5": k_era5}
    errores = {m: [] for m in METODOS}
    for tipo in turbinas:
        archivo = curvas.CURVA_DE[tipo]
        curva = curvas.cargar_curva(archivo)
        nominal = next(r["SALIDA"] for r in locales.catalogo() if r["TIPO"] == tipo)
        verdad = curvas.energia_anual_por_curva(vs, archivo)["energia_anual_kwh"] * 8760 / len(vs)
        if verdad <= 0:
            continue
        for metodo, k in ks.items():
            _, c = diseno_fisico.weibull_desde_media(v_media, k)
            aep = diseno_fisico.aep_por_curva(curva, k, c, curvas.RHO_REF, nominal)["aep_kwh"]
            errores[metodo].append((aep / verdad - 1) * 100)
    return {m: _media(e) if e else float("nan") for m, e in errores.items()}


def validar_estacion(estacion: dict, por_anio: dict[int, list[float]], era5: dict, power: dict) -> dict:
    """One evidence row from already-downloaded data (measured readings per year, ERA5, POWER)."""
    vs = [v for anio in sorted(por_anio) for v in por_anio[anio]]
    v_medido = _media(vs)
    medias = [_media(por_anio[a]) for a in sorted(por_anio) if por_anio[a]]
    k_medido = experto.k_desde_datos(vs)
    k_era5 = experto.k_desde_datos(era5["serie_10m"])
    errores = error_energia_metodos(vs, k_medido, k_era5)
    return {
        "usaf": estacion["usaf"], "nombre": estacion["nombre"], "region": estacion["region"],
        "elev_m": estacion["elev_m"], "anios": f"{min(por_anio)}-{max(por_anio)}", "n_lecturas": len(vs),
        "v_medido": v_medido, "k_medido": k_medido,
        "cv_interanual": statistics.pstdev(medias) / v_medido if len(medias) > 1 else 0.0,
        "v_era5": era5["v10"], "factor_era5": v_medido / era5["v10"], "k_era5": k_era5,
        "v_power": power["v10"], "factor_power": v_medido / power["v10"],
        **{f"err_{m}_pct": errores[m] for m in METODOS},
    }


def energia_weibull(tipo: str):
    """energia(v_mean, k) -> annual kWh of a catalog turbine with a real power curve
    (Weibull wind, same density basis as the hourly truth)."""
    curva = curvas.cargar_curva(curvas.CURVA_DE[tipo])
    nominal = next(r["SALIDA"] for r in locales.catalogo() if r["TIPO"] == tipo)

    def energia(v, k):
        _, c = diseno_fisico.weibull_desde_media(v, k)
        return diseno_fisico.aep_por_curva(curva, k, c, curvas.RHO_REF, nominal)["aep_kwh"]
    return energia


def verificacion_cruzada(filas: list[dict], series: dict[str, list[float]],
                         turbinas=TURBINAS) -> list[dict]:
    """Leave-one-out check of the uncertainty model: calibrate with the other stations, predict
    each station's energy from its ERA5 wind (regional factor and k) and compare with the
    hour-by-hour energy of its measured series."""
    casos = []
    for f in filas:
        otras = [g for g in filas if g["usaf"] != f["usaf"]]
        cal = incertidumbre.calibrar(otras)
        altura = float(f["elev_m"])
        if incertidumbre.region(altura) not in cal.factor_era5:
            continue  # no other station in its region: cannot be predicted
        corr = incertidumbre.correccion_era5(altura, cal)
        k, sigma_k = incertidumbre.k_regional(altura, cal)
        vs = series[f["usaf"]]
        for tipo in turbinas:
            verdad = curvas.energia_anual_por_curva(vs, curvas.CURVA_DE[tipo])["energia_anual_kwh"] * 8760 / len(vs)
            r = incertidumbre.rango_energia(energia_weibull(tipo), float(f["v_era5"]) * corr["factor"], k,
                                            corr["sigma_ln"], corr["t"], sigma_k)
            casos.append({"estacion": f["nombre"], "turbina": tipo, "real": verdad, **r,
                          "dentro": r["p90"] <= verdad <= r["p10"]})
    return casos


def resumir(filas: list[dict], campos=("factor_era5", "factor_power", "k_medido", "k_era5",
                                       "cv_interanual", "err_k2_pct", "err_ktesis_pct",
                                       "err_kmedido_pct", "err_kera5_pct")) -> dict:
    """Median, min and max of each field over the stations."""
    return {c: {"mediana": statistics.median(f[c] for f in filas),
                "min": min(f[c] for f in filas), "max": max(f[c] for f in filas)} for c in campos}


def escribir_csv(filas: list[dict], destino=DESTINO):
    with open(destino, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS, lineterminator="\n")
        w.writeheader()
        for fila in filas:
            w.writerow({c: (f"{fila[c]:.4f}" if isinstance(fila[c], float) else fila[c]) for c in COLUMNAS})


def main(argv=None):
    p = argparse.ArgumentParser(prog="aerogenerador validar-estaciones",
                                description="Valida el motor contra viento medido (NOAA ISD-Lite) en varias estaciones.")
    p.add_argument("--sin-csv", action="store_true", help="no reescribe datos/validacion_estaciones.csv")
    a = p.parse_args(argv)
    filas, series = [], {}
    for e in estaciones_noaa.estaciones_validacion():
        print(f"  {e['nombre']}: descargando medicion NOAA, ERA5 y NASA POWER...", flush=True)
        try:
            por_anio = {anio: [v for _, v in estaciones_noaa.lecturas_anio(e["usaf"], e["wban"], anio)]
                        for anio in ANIOS}
            era5 = clima_sitio.fuente_era5(e["lat"], e["lon"], 10.0, ANIOS[0], ANIOS[-1])
            power = clima_sitio.fuente_power(e["lat"], e["lon"], 10.0)
        except Exception as ex:
            print(f"    no se pudo descargar ({ex}); se omite")
            continue
        filas.append(validar_estacion(e, por_anio, era5, power))
        series[e["usaf"]] = [v for anio in ANIOS for v in por_anio[anio]]
    if not filas:
        print("No se pudo validar ninguna estacion (revisa internet).")
        return 2

    print()
    print(f"{'Estacion':<34}{'reg':<7}{'V med':>6}{'k':>6}{'ERA5':>7}{'xERA5':>7}{'k ERA5':>7}"
          f"{'POWER':>7}{'xPOW':>6}{'CVint':>7}   error energia: k=2   tesis  k med  k ERA5")
    for f in filas:
        print(f"{f['nombre'][:33]:<34}{f['region']:<7}{f['v_medido']:6.2f}{f['k_medido']:6.2f}"
              f"{f['v_era5']:7.2f}{f['factor_era5']:7.2f}{f['k_era5']:7.2f}{f['v_power']:7.2f}"
              f"{f['factor_power']:6.2f}{f['cv_interanual'] * 100:6.1f}%"
              f"{f['err_k2_pct']:+19.1f}%{f['err_ktesis_pct']:+7.1f}%{f['err_kmedido_pct']:+7.1f}%"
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
        print(f"  energia real dentro de [P90, P10]: {dentro}/{len(casos)}")
        print(f"  error del P50: mediana {statistics.median(errores) * 100:+.0f} %  "
              f"[{min(errores) * 100:+.0f} %, {max(errores) * 100:+.0f} %]")
    if not a.sin_csv:
        escribir_csv(filas)
        print(f"\nEvidencia guardada en {DESTINO.relative_to(rutas.RAIZ)}")
    return 0
