"""
Access to the local reference data migrated from the original databases (datos/*.csv).

Every reader is pure I/O and returns plain Python structures; the cached accessors
(`tabla_densidad`, `catalogo`, `curva`) load each file once, on first use, so importing
the domain never touches the disk.
"""
import csv
from functools import lru_cache
from pathlib import Path

from .. import rutas

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio",
         "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

V_MAX_VALIDA = 40.0  # readings above this are discarded as sensor errors

# Catalog model -> real manufacturer power curve file (datos/curvas_potencia/)
CURVA_DE = {
    "SWIFT": "SWIFT.csv",
    "Skystream 3.7": "Skystream37.csv",
    "Jacobs 31-20": "Jacobs31-20.csv",
    "Distributed Wind DW20": "DistributedWindDW20.csv",
    "Bergey Excel 10": "BergeyExcel10.csv",
    "Bergey Excel 15": "BergeyExcel15.csv",
    "Vestas V27": "VestasV27.csv",
    "Northern Power NPS 100C-24": "NorthernPower100.csv",
    "Vestas V150-4.0MW": "VestasV150-4.0MW.csv",
    "GW70/1500": "GW70-1500.csv",
}


def leer_tabla_densidad(ruta: Path = rutas.DATOS / "densid.csv") -> dict[tuple[float, float], float]:
    """DENSID table (densid.csv): (altitude m, temperature C) -> air density kg/m3."""
    tabla = {}
    if not Path(ruta).exists():
        return tabla
    with open(ruta, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                tabla[(float(row["ALTURA"]), float(row["TEMPERATU"]))] = float(row["DENSI"])
            except (ValueError, KeyError):
                continue
    return tabla


def leer_catalogo(directorio: Path = rutas.DATOS) -> list[dict]:
    """Turbine catalog. Prefers the updated catalog with current commercial models
    (datosaer_actualizado.csv); falls back to the historical DATOSAER.DBF migration."""
    ruta = Path(directorio) / "datosaer_actualizado.csv"
    if not ruta.exists():
        ruta = Path(directorio) / "datosaer.csv"
    filas = []
    if not ruta.exists():
        return filas
    with open(ruta, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                row["SALIDA"] = float(row["SALIDA"])
                filas.append(row)
            except (ValueError, KeyError):
                continue
    return filas


def leer_curva(nombre_archivo: str, directorio: Path = rutas.CURVAS) -> list[tuple[float, float]]:
    """Power curve as sorted (wind m/s, power kW) points."""
    pts = []
    with open(Path(directorio) / nombre_archivo, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            pts.append((float(row["viento_ms"]), float(row["potencia_kw"])))
    pts.sort()
    return pts


def leer_lecturas(ruta: Path = rutas.ANEMOMETRICO) -> dict[str, list[dict]]:
    """Valid hourly readings grouped by month: {mes: [{"v": m/s, "t": C|None}, ...]}.
    Readings above V_MAX_VALIDA are dropped; their count is under "_descartadas"."""
    por_mes: dict = {m: [] for m in MESES}
    descartadas = 0
    with open(ruta, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            mes = row.get("mes", "").strip().lower()
            if mes not in por_mes:
                continue
            try:
                v = float(row["velocidad"])
            except (ValueError, KeyError):
                continue
            if v > V_MAX_VALIDA:
                descartadas += 1
                continue
            try:
                t = float(row.get("temperatura", ""))
            except ValueError:
                t = None
            por_mes[mes].append({"v": v, "t": t})
    por_mes["_descartadas"] = descartadas
    return por_mes


def leer_validacion(ruta: Path = rutas.DATOS / "validacion_estaciones.csv") -> list[dict]:
    """Evidence rows of the multi-station validation (written by validar-estaciones)."""
    with open(ruta, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@lru_cache(maxsize=None)
def tabla_densidad() -> dict[tuple[float, float], float]:
    return leer_tabla_densidad()


@lru_cache(maxsize=None)
def _catalogo() -> tuple[dict, ...]:
    return tuple(leer_catalogo())


def catalogo() -> list[dict]:
    """Cached turbine catalog (a fresh list each call; rows are shared, do not mutate)."""
    return list(_catalogo())


@lru_cache(maxsize=None)
def _curva(nombre_archivo: str) -> tuple[tuple[float, float], ...]:
    return tuple(leer_curva(nombre_archivo))


def curva(nombre_archivo: str) -> list[tuple[float, float]]:
    """Cached power curve by file name."""
    return list(_curva(nombre_archivo))
