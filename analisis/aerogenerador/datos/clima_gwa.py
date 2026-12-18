"""
Global Wind Atlas (GWA v4) por PUNTO: descarga el GeoTIFF del pais (250 m) y muestrea el
viento medio en (lat, lon). Es la fuente de MAYOR resolucion para terreno complejo, muy
por encima de ERA5 (~25 km) y NASA POWER (~55 km).

Dependencia OPCIONAL: rasterio (lee GeoTIFF ZSTD). Si no esta instalado, avisa y no rompe
el resto del proyecto (solo-stdlib). Instalar: pip install rasterio

GWA ofrece alturas 10, 50, 100, 150, 200 m. Para la altura de buje se interpola entre las
dos alturas GWA vecinas con un perfil logaritmico (no una ley de potencia fija).

Uso (desde la carpeta analisis):
    python -m aerogenerador gwa <lat> <lon> <ISO3> [altura_buje_m]
    python -m aerogenerador gwa 0.2333 -78.2667 ECU 30   # Otavalo, buje 30 m
    python -m aerogenerador gwa 0.35 -78.12 ECU 10       # Ibarra/Miraval, a 10 m

Los GeoTIFF se cachean en datos/gwa_cache/ (reuso entre consultas; ~20 MB por pais/altura).
"""
import math
import os
import urllib.request

from .. import rutas

GWA_URL = "https://globalwindatlas.info/api/gis/country/%s/wind-speed/%d"
ALTURAS_GWA = [10, 50, 100, 150, 200]
CACHE_DIR = str(rutas.GWA_CACHE)


def descargar_tif(iso3, altura):
    """Descarga (y cachea) el GeoTIFF de viento de un pais a una altura GWA."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    dest = os.path.join(CACHE_DIR, f"{iso3}_wind-speed_{altura}m.tif")
    if os.path.exists(dest) and os.path.getsize(dest) > 100000:
        return dest
    url = GWA_URL % (iso3, altura)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (clima_gwa)"})
    with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
        f.write(r.read())   # urllib sigue el 302 al CDN automaticamente
    if os.path.getsize(dest) < 100000:
        os.remove(dest)
        raise ValueError(f"descarga invalida para {iso3}/{altura}m (ISO3 correcto?)")
    return dest


def muestrear(iso3, altura, lat, lon):
    """Valor de viento (m/s) de GWA en el punto, a una altura GWA exacta."""
    import rasterio  # dependencia opcional
    path = descargar_tif(iso3, altura)
    with rasterio.open(path) as ds:
        val = next(ds.sample([(lon, lat)]))[0]
    return float(val)


def viento_gwa(lat, lon, iso3, hub_m):
    """Viento a la altura de buje: interpola log entre las dos alturas GWA vecinas."""
    hs = ALTURAS_GWA
    if hub_m <= hs[0]:
        lo = hi = hs[0]
    elif hub_m >= hs[-1]:
        lo = hi = hs[-1]
    else:
        lo = max(h for h in hs if h <= hub_m)
        hi = min(h for h in hs if h >= hub_m)
    v_lo = muestrear(iso3, lo, lat, lon)
    if lo == hi:
        return v_lo, {lo: v_lo}
    v_hi = muestrear(iso3, hi, lat, lon)
    v = v_lo + (v_hi - v_lo) * (math.log(hub_m) - math.log(lo)) / (math.log(hi) - math.log(lo))
    return v, {lo: v_lo, hi: v_hi}

