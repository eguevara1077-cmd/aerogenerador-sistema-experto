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

Uso:
    python clima_sitio.py <lat> <lon> [altura_buje_m]
    python clima_sitio.py 0.2333 -78.2667          # Otavalo, buje 30 m
    python clima_sitio.py -53.16 -70.92 50         # Punta Arenas, buje 50 m

Nota honesta: ERA5 (~25 km) y NASA POWER (~55 km) son modelos de malla gruesa; en
terreno complejo SUBESTIMAN el viento frente a una medicion local (ver validar_miraval.py).
El Global Wind Atlas (250 m) seria mejor para terreno, pero no ofrece una API de punto
gratuita: se distribuye como GeoTIFF por pais (ver README). La altitud si es precisa.
"""
import datetime
import json
import math
import sys
import urllib.request

import aerogenerador_experto as E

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


def fuente_era5(lat, lon, hub_m, anio_ini, anio_fin):
    arch = _get(ERA5_URL % (lat, lon, f"{anio_ini}-01-01", f"{anio_fin}-12-31"))
    h = arch["hourly"]
    w10 = [x for x in h["wind_speed_10m"] if x is not None]
    w100 = [x for x in h["wind_speed_100m"] if x is not None]
    t = [x for x in h["temperature_2m"] if x is not None]
    if not w10:
        raise ValueError("ERA5 sin datos para ese punto")
    v10 = sum(w10) / len(w10)
    v100 = sum(w100) / len(w100)
    a = shear_alpha(v10, v100, 10, 100)
    return {"fuente": f"ERA5 {anio_ini}-{anio_fin}", "v10": v10, "v_alta": v100, "h_alta": 100,
            "alpha": a, "viento_hub": extrapolar(v10, 10, hub_m, a),
            "temp": sum(t) / len(t), "n": len(w10)}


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


def _imprimir_fuente(s, altitud, hub_m):
    r = E.disenar(s["viento_hub"], s["temp"], altitud)
    ag = r["aerogenerador"]
    print(f"  [{s['fuente']}] viento {s['v10']:.2f} m/s (10 m) / {s['v_alta']:.2f} ({s['h_alta']} m) "
          f"-> alpha={s['alpha']:.3f} -> {s['viento_hub']:.2f} m/s a {hub_m:.0f} m | T={s['temp']:.1f} C")
    print(f"       densidad={r['densidad']:.3f}  potencia={r['POTKW']:.1f} kW  "
          f"-> {ag['TIPO']} ({ag['SALIDA']} kW)" if ag else "       (sin catalogo)")


def main(argv):
    if len(argv) < 3:
        print("Uso: python clima_sitio.py <lat> <lon> [altura_buje_m]")
        return 1
    lat, lon = float(argv[1]), float(argv[2])
    hub = float(argv[3]) if len(argv) > 3 else 30.0
    try:
        s = resolver_coordenadas(lat, lon, hub)
    except Exception as e:
        print("No se pudo consultar las APIs (revisa internet/coordenadas):", e)
        return 2
    print(f"Sitio ({lat}, {lon})  -  altitud {s['altitud']:.0f} m s.n.m.  -  buje {hub:.0f} m")
    print("Dos fuentes independientes de viento (cizalladura real medida entre dos alturas):")
    _imprimir_fuente(s["era5"], s["altitud"], hub)
    _imprimir_fuente(s["power"], s["altitud"], hub)
    dif = abs(s["era5"]["viento_hub"] - s["power"]["viento_hub"])
    print(f"  Diferencia entre fuentes a {hub:.0f} m: {dif:.2f} m/s "
          f"(usa el rango como medida de incertidumbre).")
    print("  Nota: ambas son reanalisis de malla gruesa; en terreno complejo subestiman el")
    print("  viento real. Valida con medicion local (ver validar_miraval.py).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
