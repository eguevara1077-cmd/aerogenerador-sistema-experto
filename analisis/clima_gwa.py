"""
Global Wind Atlas (GWA v4) por PUNTO: descarga el GeoTIFF del pais (250 m) y muestrea el
viento medio en (lat, lon). Es la fuente de MAYOR resolucion para terreno complejo, muy
por encima de ERA5 (~25 km) y NASA POWER (~55 km).

Dependencia OPCIONAL: rasterio (lee GeoTIFF ZSTD). Si no esta instalado, avisa y no rompe
el resto del proyecto (solo-stdlib). Instalar: pip install rasterio

GWA ofrece alturas 10, 50, 100, 150, 200 m. Para la altura de buje se interpola entre las
dos alturas GWA vecinas con un perfil logaritmico (no una ley de potencia fija).

Uso:
    python clima_gwa.py <lat> <lon> <ISO3> [altura_buje_m]
    python clima_gwa.py 0.2333 -78.2667 ECU 30      # Otavalo, buje 30 m
    python clima_gwa.py 0.35 -78.12 ECU 10          # Ibarra/Miraval, a 10 m (compara con medicion)

Los GeoTIFF se cachean en datos/gwa_cache/ (reuso entre consultas; ~20 MB por pais/altura).
"""
import math
import os
import sys
import urllib.request

GWA_URL = "https://globalwindatlas.info/api/gis/country/%s/wind-speed/%d"
ALTURAS_GWA = [10, 50, 100, 150, 200]
CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos", "gwa_cache")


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


def main(argv):
    if len(argv) < 4:
        print("Uso: python clima_gwa.py <lat> <lon> <ISO3> [altura_buje_m]")
        return 1
    try:
        import rasterio  # noqa: F401
    except ImportError:
        print("Falta 'rasterio' (dependencia opcional para leer el GeoTIFF de GWA).")
        print("Instala con:  pip install rasterio")
        return 3
    lat, lon, iso3 = float(argv[1]), float(argv[2]), argv[3].upper()
    hub = float(argv[4]) if len(argv) > 4 else 30.0
    try:
        v, muestras = viento_gwa(lat, lon, iso3, hub)
    except Exception as e:
        print("No se pudo obtener GWA:", e)
        return 2

    import aerogenerador_experto as E
    try:
        import clima_sitio as C
        extra = C.resolver_coordenadas(lat, lon, hub_m=hub)
        alt = extra["altitud"]
    except Exception:
        extra, alt = None, 0.0

    print(f"Global Wind Atlas (250 m) - {iso3} - punto ({lat}, {lon}) - buje {hub:.0f} m")
    for h in sorted(muestras):
        print(f"  GWA viento a {h} m : {muestras[h]:.2f} m/s")
    print(f"  GWA viento a {hub:.0f} m (interp): {v:.2f} m/s")
    if extra:
        print(f"  Comparacion a {hub:.0f} m -> ERA5 {extra['era5']['viento_hub']:.2f} | "
              f"NASA POWER {extra['power']['viento_hub']:.2f} | GWA {v:.2f} m/s")
        temp = (extra['era5']['temp'] + extra['power']['temp']) / 2
        r = E.disenar(v, temp, alt)
        ag = r["aerogenerador"]
        print(f"  Con GWA: altitud {alt:.0f} m, densidad {r['densidad']:.3f}, potencia {r['POTKW']:.1f} kW"
              + (f" -> {ag['TIPO']} ({ag['SALIDA']} kW)" if ag else ""))
    print("  Nota: GWA (250 m) resuelve el terreno mucho mejor que los reanalisis de malla gruesa.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
