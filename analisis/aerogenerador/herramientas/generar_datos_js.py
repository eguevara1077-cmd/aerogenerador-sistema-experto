"""
Generates web/datos.js (data embedded in the web interface) from datos/*.csv.

The browser cannot read the CSV files directly (the page also works from file://), so the
same reference data the Python engine uses is serialized into JavaScript constants:

    CATALOGO  turbine catalog        <- datos/datosaer_actualizado.csv
    DENSID    air density table      <- datos/densid.csv
    CURVAS    power curves           <- datos/curvas_potencia/*.csv (models in CURVA_DE)
    SITIOS    map sites              <- datos/sitios_mapa.csv; the "real" site (Miraval) gets
                                        its monthly means, useful hours, wind histogram and
                                        Weibull K from the hourly readings (datos/anemometrico.csv)

Usage (from the analisis folder):
    python -m aerogenerador generar-datos-js           # rewrite web/datos.js
    python -m aerogenerador generar-datos-js --check   # exit 1 if web/datos.js is stale
"""
import argparse
import csv
import json
from math import fsum

from .. import rutas
from ..datos import locales
from ..dominio import experto, incertidumbre

CABECERA = "// Generado automaticamente desde analisis/datos/*.csv — no editar a mano\n" \
           "// Regenerar con: python -m aerogenerador generar-datos-js\n"
DESTINO = rutas.WEB / "datos.js"

CUT_IN, CUT_OUT = 3.0, 25.0   # useful hours, same rule as dominio.simulador
ANCHO_BIN, N_BINS = 0.5, 80   # wind histogram: 80 bins of 0.5 m/s (0-40 m/s), as motor.js expects


def _catalogo() -> list[dict]:
    return [{"tipo": r["TIPO"], "kw": float(r["SALIDA"]), "palas": int(float(r["PALAS"])),
             "rotor": float(r["ROTOR"]), "torre": float(r["TORRE"]),
             "fab": r["FABRICANTE"], "fuente": r["FUENTE"], "cut_in": float(r["CUT_IN_MS"])}
            for r in locales.leer_catalogo()]


def _densid() -> list[list[float]]:
    return [[a, t, d] for (a, t), d in sorted(locales.leer_tabla_densidad().items())]


def _curvas() -> dict[str, list[list[float]]]:
    return {tipo: [list(p) for p in locales.leer_curva(archivo)]
            for tipo, archivo in sorted(locales.CURVA_DE.items())}


def _meses_medidos(por_mes: dict) -> list[dict]:
    meses = []
    for mes in locales.MESES:
        vs = [r["v"] for r in por_mes[mes]]
        hist = [0] * N_BINS
        for v in vs:
            hist[min(int(v / ANCHO_BIN), N_BINS - 1)] += 1
        meses.append({"mes": mes, "v": round(fsum(vs) / len(vs), 2) if vs else 0.0,
                      "horas": sum(1 for v in vs if CUT_IN <= v <= CUT_OUT), "hist": hist})
    return meses


def _sitios() -> list[dict]:
    sitios = []
    with open(rutas.DATOS / "sitios_mapa.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s = {"nombre": row["nombre"], "x": float(row["x"]), "y": float(row["y"])}
            real = row["real"].strip() == "1"
            if real:
                por_mes = locales.leer_lecturas()
                por_mes.pop("_descartadas", None)
                todas = [r for m in locales.MESES for r in por_mes[m]]
                temps = [r["t"] for r in todas if r["t"] is not None]
                s["v_anual"] = round(fsum(r["v"] for r in todas) / len(todas), 2)
                s["temp"] = round(fsum(temps) / len(temps), 1)
                s["altura"] = int(float(row["altura"]))
                s["meses"] = _meses_medidos(por_mes)
                # Weibull K from the real dispersion, the same estimate dominio.simulador uses
                s["K"] = experto.k_desde_datos([r["v"] for r in todas])
            else:
                s["v_anual"] = float(row["v_anual"])
                s["temp"] = float(row["temp"])
                s["altura"] = int(float(row["altura"]))
            s["real"] = real
            sitios.append(s)
    return sitios


def _calibracion() -> dict:
    """Uncertainty calibration (dominio/incertidumbre.py, from datos/evidencia_validacion.csv),
    so the web applies exactly the same correction factors, k and spreads as Python."""
    c = incertidumbre.calibracion()
    return {"factor_era5": c.factor_era5, "n_region": c.n_region, "sigma_ln_factor": c.sigma_ln_factor,
            "k": c.k, "sigma_k": c.sigma_k,
            "t90": {r: incertidumbre.t90(gl) for r, gl in c.grados_libertad.items()},
            "cv_interanual": c.cv_interanual, "n_estaciones": c.n_estaciones,
            "altitud_sierra_m": incertidumbre.ALTITUD_SIERRA_M, "sigma_curva": incertidumbre.SIGMA_CURVA,
            "sigma_medicion": incertidumbre.SIGMA_MEDICION, "z90": incertidumbre.Z90}


def generar() -> str:
    """Full text of web/datos.js."""
    def js(nombre, valor):
        return f"const {nombre} = {json.dumps(valor, ensure_ascii=False)};\n"
    return (CABECERA + js("CATALOGO", _catalogo()) + js("DENSID", _densid())
            + js("CURVAS", _curvas()) + js("SITIOS", _sitios()) + js("CALIBRACION", _calibracion()))


def main(argv=None):
    p = argparse.ArgumentParser(prog="aerogenerador generar-datos-js",
                                description="Regenera web/datos.js desde datos/*.csv.")
    p.add_argument("--check", action="store_true",
                   help="no escribe; termina con codigo 1 si web/datos.js no esta al dia")
    a = p.parse_args(argv)
    contenido = generar()
    actual = DESTINO.read_text(encoding="utf-8") if DESTINO.exists() else ""
    if a.check:
        if actual != contenido:
            print(f"{DESTINO.name} no esta al dia: ejecuta  python -m aerogenerador generar-datos-js")
            return 1
        print(f"{DESTINO.name} esta al dia.")
        return 0
    if actual == contenido:
        print(f"{DESTINO.name} ya estaba al dia.")
        return 0
    DESTINO.write_text(contenido, encoding="utf-8", newline="\n")
    print(f"{DESTINO} regenerado.")
    return 0
