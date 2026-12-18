"""
Measured hourly wind from NOAA ISD-Lite (Integrated Surface Database), used to validate the
engine against real stations beyond Miraval 1999.

Source (public, no key): https://noaa-isd-pds.s3.amazonaws.com/isd-lite/data/<year>/<USAF>-<WBAN>-<year>.gz
ISD-Lite rows are fixed width: year month day hour temp dew slp wind_dir wind_speed(m/s x 10) ...
with -9999 for missing values. Airport anemometers are nominally at 10 m above ground.

Downloads are cached in datos/noaa_cache/ (regenerable, not versioned).
"""
import csv
import gzip
import os
import urllib.request
import zlib
from pathlib import Path

from .. import rutas

URL = "https://noaa-isd-pds.s3.amazonaws.com/isd-lite/data/{anio}/{usaf}-{wban}-{anio}.gz"
CACHE = rutas.DATOS / "noaa_cache"
FALTANTE = -9999

# Coverage filter per station-year: at least half of the hours of the year, AND every hour of
# the day present on at least 15 % of the days. The second condition matters: a station can
# report all 24 hours at some point of the year and still miss the (calm) night hours on most
# days, which biases its mean wind upwards (Latacunga +13.5 %, Cuenca +10.2 %). With every hour
# reasonably sampled, the hour-balanced statistics of validar_estaciones remove the bias.
FRACCION_MIN = 0.5
FRACCION_HORA_MIN = 0.15


def parsear_isd_lite(texto: str) -> list[tuple[tuple[int, int, int, int], float]]:
    """[((year, month, day, hour_utc), wind m/s), ...] skipping missing wind speeds."""
    lecturas = []
    for linea in texto.splitlines():
        campos = linea.split()
        if len(campos) < 9:
            continue
        velocidad = int(campos[8])
        if velocidad == FALTANTE:
            continue
        clave = (int(campos[0]), int(campos[1]), int(campos[2]), int(campos[3]))
        lecturas.append((clave, velocidad / 10.0))
    return lecturas


def cobertura(lecturas) -> tuple[int, int]:
    """(number of readings, number of distinct UTC hours of the day)."""
    return len(lecturas), len({clave[3] for clave, _ in lecturas})


def _dias_del_anio(anio: int) -> int:
    return 366 if (anio % 4 == 0 and anio % 100 != 0) or anio % 400 == 0 else 365


def cobertura_por_hora(lecturas, anio: int) -> dict[int, float]:
    """{UTC hour: fraction of the year's days with a reading at that hour}."""
    dias = {h: set() for h in range(24)}
    for (y, m, d, h), _ in lecturas:
        dias[h].add((y, m, d))
    total = _dias_del_anio(anio)
    return {h: len(ds) / total for h, ds in dias.items()}


def pasa_filtro(lecturas, anio: int) -> bool:
    if len(lecturas) < FRACCION_MIN * 24 * _dias_del_anio(anio):
        return False
    return min(cobertura_por_hora(lecturas, anio).values()) >= FRACCION_HORA_MIN


def _descargar(usaf: str, wban: str, anio: int, archivo: Path, timeout: int):
    """Download to a temporary file and rename it: an interrupted download never leaves a
    partial file under the final cache name."""
    with urllib.request.urlopen(URL.format(anio=anio, usaf=usaf, wban=wban), timeout=timeout) as r:
        datos = r.read()
    archivo.parent.mkdir(parents=True, exist_ok=True)
    temporal = archivo.with_name(archivo.name + ".tmp")
    try:
        temporal.write_bytes(datos)
        os.replace(temporal, archivo)
    finally:
        temporal.unlink(missing_ok=True)  # no stray temporary file if anything failed


def lecturas_anio(usaf: str, wban: str, anio: int, cache: Path = CACHE, timeout: int = 60):
    """Hourly readings of one station-year, downloaded once and then read from the cache.
    A corrupt cached file (e.g. from an older interrupted run) is downloaded again once."""
    archivo = Path(cache) / f"{usaf}-{wban}-{anio}.gz"
    if not archivo.exists():
        _descargar(usaf, wban, anio, archivo, timeout)
    try:
        crudo = gzip.decompress(archivo.read_bytes())
    except (OSError, EOFError, zlib.error):
        archivo.unlink(missing_ok=True)
        _descargar(usaf, wban, anio, archivo, timeout)
        crudo = gzip.decompress(archivo.read_bytes())
    return parsear_isd_lite(crudo.decode("ascii", "replace"))


def estaciones_validacion(ruta: Path = rutas.DATOS / "estaciones_noaa.csv") -> list[dict]:
    """Stations that passed the coverage filter in 2022-2024 (see odd/tasks)."""
    with open(ruta, newline="", encoding="utf-8") as f:
        return [{**r, "lat": float(r["lat"]), "lon": float(r["lon"]), "elev_m": float(r["elev_m"])}
                for r in csv.DictReader(f)]
