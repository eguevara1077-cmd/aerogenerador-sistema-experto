"""
Retro-validacion del viento modelado contra la UNICA medicion real disponible.

Compara el viento medio de los reanalisis gratuitos (ERA5 y NASA POWER) en el punto de
la estacion Miraval contra el viento medido realmente alli (8.760 lecturas horarias de
1999). Devuelve el sesgo y el FACTOR DE CORRECCION de cada fuente, util para ajustar la
estimacion por coordenadas en terreno complejo de la sierra ecuatoriana.

    python -m aerogenerador validar-miraval

Honestidad: es una validacion con un unico punto/anio (lo que existe). El factor de
correccion resultante es indicativo para esta region, no una calibracion general. La
altura del anemometro de Miraval se asume ~10 m (estandar); si fuera otra, ajustala.
"""
from ..datos import clima_sitio as C
from ..dominio import simulador

# Coordenadas aproximadas de la estacion Miraval (Ibarra, Imbabura).
# Ajusta si dispones de las coordenadas exactas del anemometro.
MIRAVAL_LATLON = (0.35, -78.12)
ALTURA_ANEMOMETRO_M = 10.0


def main(argv=None):
    medido = simulador.simular()["v_media_anual"]   # verdad de campo (Miraval 1999)
    lat, lon = MIRAVAL_LATLON
    try:
        s = C.resolver_coordenadas(lat, lon, hub_m=ALTURA_ANEMOMETRO_M)
    except Exception as e:
        print("No se pudieron consultar las APIs (revisa internet):", e)
        return 2

    print("Retro-validacion contra la estacion Miraval (Ibarra, 1999)")
    print(f"  Medicion real (anemometro ~{ALTURA_ANEMOMETRO_M:.0f} m): {medido:.2f} m/s")
    print(f"  Punto consultado: ({lat}, {lon}), altitud modelada {s['altitud']:.0f} m")
    print()
    print(f"  {'Fuente':<20}{'v10 modelado':>14}{'sesgo':>10}{'factor correccion':>20}")
    for clave in ("era5", "power"):
        f = s[clave]
        v10 = f["v10"]
        sesgo = v10 - medido
        factor = medido / v10 if v10 > 0 else float("nan")
        print(f"  {f['fuente']:<20}{v10:>12.2f} m/s{sesgo:>+9.2f}{factor:>18.2f}x")
    print()
    print("  Interpretacion: factor > 1 significa que la fuente SUBESTIMA el viento real;")
    print("  multiplica su estimacion por ese factor para aproximar la medicion en esta zona.")
    print("  (Un solo punto/anio: indicativo regional, no calibracion general.)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
