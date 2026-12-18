"""
Single command line entry point:  python -m aerogenerador <comando> [argumentos]

Each command only parses arguments, calls the domain / data layers and prints. Commands
backed by optional modules (assistant, server, tools) are imported lazily, so a missing
optional dependency never breaks the rest.
"""
import argparse
import math
import importlib
import os
import sys
from pathlib import Path

from .. import rutas
from ..dominio import curvas as CP
from ..dominio import diseno_fisico as DF
from ..dominio import experto as E
from ..dominio import simulador as S
from ..datos import locales


# ---------------------------------------------------------------- experto
def cmd_experto(argv):
    p = argparse.ArgumentParser(prog="aerogenerador experto",
                                description="Diseño por sitio con el sistema experto (aer6.kbs).")
    p.add_argument("viento", type=float, nargs="?", help="velocidad media del viento (m/s)")
    p.add_argument("temp", type=float, nargs="?", default=15.0, help="temperatura media (°C)")
    p.add_argument("altura", type=float, nargs="?", default=0.0, help="altitud (m s.n.m.)")
    a = p.parse_args(argv)
    if a.viento is None:
        # Representative Imbabura cases (Ecuadorian highlands, ~2200-2800 m)
        casos = [
            ("Sitio bajo viento",  4.0, 14.0, 2200.0),
            ("Sitio medio",        7.0, 12.0, 2500.0),
            ("Sitio alto viento", 10.0, 10.0, 2800.0),
        ]
    else:
        casos = [("Sitio indicado", a.viento, a.temp, a.altura)]
    print(f"{'Sitio':<18}{'V':>4}{'T':>5}{'alt':>6}{'rho':>8}{'K':>6}{'C':>7}{'kW':>9}{'comerc':>8}  aerogenerador")
    for nombre, v, t, alt in casos:
        r = E.disenar(v, t, alt)
        ag = r["aerogenerador"]
        modelo = f"{ag['TIPO']} ({ag['SALIDA']} kW, {ag['PALAS']} palas, rotor {ag['ROTOR']} m)" if ag else "-"
        print(f"{nombre:<18}{v:>4}{t:>5}{alt:>6.0f}{r['densidad']:>8.3f}"
              f"{r['K']:>6.2f}{r['C']:>7.2f}{r['POTKW']:>9.3f}{r['POTAUX_comercial']:>8.2f}  {modelo}")
    return 0


# ---------------------------------------------------------------- simular
def cmd_simular(argv):
    p = argparse.ArgumentParser(prog="aerogenerador simular",
                                description="Energía mensual y anual de una estación anemométrica.")
    p.add_argument("csv", nargs="?", default=str(rutas.ANEMOMETRICO),
                   help="CSV horario con columnas mes,velocidad[,temperatura] (por defecto Miraval 1999)")
    p.add_argument("altura", type=float, nargs="?", default=2500.0, help="altitud del sitio (m)")
    a = p.parse_args(argv)
    ruta = a.csv
    r = S.simular(ruta, altura_m=a.altura)
    ag = r["aerogenerador"]
    es_miraval = Path(ruta).resolve() == rutas.ANEMOMETRICO.resolve()
    print("Estacion:", os.path.basename(ruta), "- datos reales 1999" if es_miraval else "")
    print("Velocidad media anual : %.2f m/s" % r["v_media_anual"])
    print("Temperatura media      : %.1f °C (altura %.0f m)" % (r["temperatura_c"], r["altura_m"]))
    print("Lecturas descartadas   : %d (errores de sensor)" % r["lecturas_descartadas"])
    print("Potencia nominal       : %.2f kW" % r["potencia_nominal_kw"])
    print("Potencia del experto   : %.2f kW (comercial, reglas Rango1..51)" % r["potencia_comercial_kw"])
    if ag:
        print("Aerogenerador sugerido : %s (%s kW, %s palas, rotor %s m, torre %s m)"
              % (ag["TIPO"], ag["SALIDA"], ag["PALAS"], ag["ROTOR"], ag["TORRE"]))
    print()
    print(f"{'Mes':<12}{'V media (m/s)':>14}{'Horas hábiles':>16}{'Energía (kWh)':>16}")
    for f in r["meses"]:
        print(f"{f['mes']:<12}{f['v_media']:>14.2f}{f['horas_habiles']:>16d}{f['energia_kwh']:>16.1f}")
    print("-" * 58)
    print(f"{'ANUAL':<12}{'':>14}{'':>16}{r['energia_anual_kwh']:>16.1f}")
    return 0


# ---------------------------------------------------------------- curvas
def cmd_curvas(argv):
    argparse.ArgumentParser(prog="aerogenerador curvas",
                            description="Método teórico vs curva real con los datos de Miraval.").parse_args(argv)
    por_mes = S.cargar_lecturas()
    por_mes.pop("_descartadas", None)
    velocidades = [r["v"] for vs in por_mes.values() for r in vs]
    print("Lecturas horarias reales (Miraval 1999):", len(velocidades))
    nominal = {r["TIPO"]: float(r["SALIDA"]) for r in locales.catalogo()}
    horas_habiles = sum(1 for v in velocidades if 3 <= v <= 25 and v <= 40)
    rho = E.densidad(13.7, 2500)  # Miraval: ~2500 m, mean temperature 13.7 C
    print("Horas con 3<=V<=25 m/s:", horas_habiles, "| densidad sitio %.3f kg/m3\n" % rho)
    print(f"{'Modelo':<24}{'nom kW':>8}{'teorico':>12}{'curva(s.n.m)':>14}{'curva(altura)':>15}{'FP%':>7}")
    for modelo, archivo in CP.CURVA_DE.items():
        snm = CP.energia_anual_por_curva(velocidades, archivo)
        alt = CP.energia_anual_por_curva(velocidades, archivo, densidad_sitio=rho)
        nom = nominal.get(modelo, 0)
        teorico = nom * horas_habiles           # original method: nominal x useful hours
        fp = (alt["energia_anual_kwh"] / (nom * 8760) * 100) if nom else 0
        print(f"{modelo:<24}{nom:>8.1f}{teorico:>12,.0f}{snm['energia_anual_kwh']:>14,.0f}"
              f"{alt['energia_anual_kwh']:>15,.0f}{fp:>6.1f}%")
    print("\nEl metodo teorico (potencia nominal x horas) sobreestima varias veces la")
    print("energia real: la curva de potencia muestra que la maquina solo entrega su")
    print("potencia nominal cerca de la velocidad nominal, no en todo el rango util.")
    return 0


# ---------------------------------------------------------------- villonaco
def cmd_villonaco(argv):
    argparse.ArgumentParser(prog="aerogenerador villonaco",
                            description="Valida la ruta física contra el Parque Eólico Villonaco.").parse_args(argv)
    # 11 x GW70/1500 (1.5 MW, rotor 70 m), 12.7 m/s, 2700 m.
    print("== Villonaco por ROTOR (GW70/1500 directo, curva representativa) ==")
    r = DF.disenar_por_rotor(12.7, 11.0, 2700.0, d_rotor_m=70.0, rated_kw=1500.0,
                             curva_archivo="GW70-1500.csv", perdidas=0.18, n_turbinas=11)
    print(f"  método={r['metodo']} rho={r['densidad']:.3f} k={r['k']:.2f} C={r['C']:.2f}")
    print(f"  AEP/turbina = {r['aep_kwh']/1e6:.2f} GWh/año  FP = {r['factor_planta']*100:.1f}%")
    print(f"  parque(x{r['n_turbinas']}) = {r['aep_parque_kwh']/1e6:.1f} GWh/año  "
          f"({r['pot_instalada_kw']/1000:.1f} MW)")
    print("  (real reportado ~59 GWh/año, FP ~41%)")
    return 0


# ---------------------------------------------------------------- clima
def _imprimir_fuente(s, altitud, hub_m):
    r = E.disenar(s["viento_hub"], s["temp"], altitud)
    ag = r["aerogenerador"]
    print(f"  [{s['fuente']}] viento {s['v10']:.2f} m/s (10 m) / {s['v_alta']:.2f} ({s['h_alta']} m) "
          f"-> alpha={s['alpha']:.3f} -> {s['viento_hub']:.2f} m/s a {hub_m:.0f} m | T={s['temp']:.1f} C")
    print(f"       densidad={r['densidad']:.3f}  potencia={r['POTKW']:.1f} kW  "
          f"-> {ag['TIPO']} ({ag['SALIDA']} kW)" if ag else "       (sin catalogo)")


def cmd_clima(argv):
    p = argparse.ArgumentParser(prog="aerogenerador clima",
                                description="Sitio por coordenadas: altitud + viento de ERA5 y NASA POWER (requiere internet).")
    p.add_argument("lat", type=float)
    p.add_argument("lon", type=float)
    p.add_argument("hub", type=float, nargs="?", default=30.0, help="altura de buje (m), 30 por defecto")
    a = p.parse_args(argv)
    from ..datos import clima_sitio as C
    try:
        s = C.resolver_coordenadas(a.lat, a.lon, a.hub)
    except Exception as e:
        print("No se pudo consultar las APIs (revisa internet/coordenadas):", e)
        return 2
    print(f"Sitio ({a.lat}, {a.lon})  -  altitud {s['altitud']:.0f} m s.n.m.  -  buje {a.hub:.0f} m")
    print("Fuentes de viento SIN corregir (cizalladura real medida entre dos alturas):")
    _imprimir_fuente(s["era5"], s["altitud"], a.hub)
    _imprimir_fuente(s["power"], s["altitud"], a.hub)
    _imprimir_estimacion_corregida(a.lat, a.lon, s, a.hub)
    return 0


def _en_ecuador_continental(lat, lon):
    # Bounding box of mainland Ecuador (Galapagos excluded), where the 5 calibration stations
    # are; only used to warn that the calibration may not apply elsewhere.
    return -5.1 <= lat <= 1.5 and -81.1 <= lon <= -75.1


def _imprimir_estimacion_corregida(lat, lon, s, hub):
    """Validated estimate: ERA5 x regional factor, regional Weibull k and energy P90/P50/P10
    of the recommended turbine (dominio/incertidumbre.py, calibrated with measured stations)."""
    from ..dominio import incertidumbre as I
    cal = I.calibracion()
    corr = I.correccion_era5(s["altitud"], cal)
    k, sigma_k = I.k_regional(s["altitud"], cal)
    v50 = s["era5"]["viento_hub"] * corr["factor"]
    v90, v10 = v50 * math.exp(-corr["t"] * corr["sigma_ln"]), v50 * math.exp(corr["t"] * corr["sigma_ln"])
    print()
    print(f"Viento corregido (ERA5 x {corr['factor']:.2f}, region {corr['region']}): "
          f"{v50:.2f} m/s a {hub:.0f} m  [P90 {v90:.2f} - P10 {v10:.2f} m/s]")
    print(f"k de Weibull regional: {k:.2f} +/- {sigma_k:.2f} (en vez de Rayleigh k = 2)")
    temp = s["era5"]["temp"]
    r = E.disenar(v50, temp, s["altitud"])
    ag = r["aerogenerador"]
    if ag:
        rng = I.rango_energia(DF.funcion_energia(ag, r["densidad"]), v50, k, corr["sigma_ln"],
                              corr["t"], sigma_k)
        metodo = "curva real" if CP.CURVA_DE.get(ag["TIPO"]) else "modelo Cp"
        c = rng["componentes"]
        print(f"Energia anual de {ag['TIPO']} ({ag['SALIDA']} kW, {metodo}, densidad {r['densidad']:.3f}):")
        print(f"  P90 {rng['p90']:,.0f}   P50 {rng['p50']:,.0f}   P10 {rng['p10']:,.0f} kWh/ano")
        print(f"  incertidumbre (sigma en ln E): viento -{c['viento_baja']:.2f}/+{c['viento_alta']:.2f}, "
              f"forma k {c['forma_k']:.2f}, curva/densidad {c['curva_densidad']:.2f}")
    print(f"  Factor y k calibrados con {cal.n_estaciones} estaciones medidas de Ecuador "
          "(python -m aerogenerador validar-estaciones).")
    print("  P90: valor que se supera con 90 % de probabilidad (estimacion conservadora).")
    if not _en_ecuador_continental(lat, lon):
        print("  Aviso: sitio fuera de Ecuador continental; la calibracion puede no aplicar alli.")


def cmd_gwa(argv):
    p = argparse.ArgumentParser(prog="aerogenerador gwa",
                                description="Global Wind Atlas 250 m por punto (requiere internet y rasterio).")
    p.add_argument("lat", type=float)
    p.add_argument("lon", type=float)
    p.add_argument("iso3", help="código ISO3 del país, p. ej. ECU")
    p.add_argument("hub", type=float, nargs="?", default=30.0, help="altura de buje (m), 30 por defecto")
    a = p.parse_args(argv)
    try:
        import rasterio  # noqa: F401
    except ImportError:
        print("Falta 'rasterio' (dependencia opcional para leer el GeoTIFF de GWA).")
        print("Instala con:  pip install rasterio")
        return 3
    from ..datos import clima_gwa as G
    from ..datos import clima_sitio as C
    lat, lon, iso3, hub = a.lat, a.lon, a.iso3.upper(), a.hub
    try:
        v, muestras = G.viento_gwa(lat, lon, iso3, hub)
    except Exception as e:
        print("No se pudo obtener GWA:", e)
        return 2
    try:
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


# ---------------------------------------------------------------- dispatcher
def _diferido(modulo):
    """Command implemented as `main(argv)` in another module, imported on demand."""
    def ejecutar(argv):
        return importlib.import_module(modulo, __package__.rsplit(".", 1)[0]).main(argv)
    return ejecutar


COMANDOS = {
    "experto": (cmd_experto, "diseño por sitio (densidad, Weibull, potencia, turbina)"),
    "simular": (cmd_simular, "energía mensual y anual de una estación (Miraval por defecto)"),
    "curvas": (cmd_curvas, "energía por curva de potencia real vs método teórico"),
    "villonaco": (cmd_villonaco, "ruta física por rotor: valida el Parque Eólico Villonaco"),
    "asistente": (_diferido(".interfaces.asistente"), "pregunta en español libre + motor de reglas"),
    "servidor": (_diferido(".interfaces.servidor_web"), "interfaz web con el asistente IA (localhost)"),
    "clima": (cmd_clima, "sitio por coordenadas: ERA5 + NASA POWER (internet)"),
    "gwa": (cmd_gwa, "Global Wind Atlas 250 m por punto (internet + rasterio)"),
    "validar-miraval": (_diferido(".herramientas.validar_miraval"), "reanálisis vs medición real de Miraval (internet)"),
    "validar-estaciones": (_diferido(".herramientas.validar_estaciones"),
                           "valida contra viento medido en 5 estaciones NOAA (internet)"),
    "traza": (_diferido(".herramientas.traza_experto"), "traza regla por regla del sistema experto"),
    "generar-datos-js": (_diferido(".herramientas.generar_datos_js"), "regenera web/datos.js desde datos/*.csv"),
}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    ayuda = "\n".join(f"  {n:<18}{d}" for n, (_, d) in COMANDOS.items())
    p = argparse.ArgumentParser(
        prog="python -m aerogenerador",
        description="Diseño de aerogeneradores: sistema experto + simulador reconstruidos.",
        epilog="comandos:\n" + ayuda + "\n\nAyuda de un comando: python -m aerogenerador <comando> -h",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version",
                   version=f"aerogenerador {importlib.import_module('aerogenerador').__version__}")
    p.add_argument("comando", choices=list(COMANDOS), metavar="comando")
    p.add_argument("args", nargs=argparse.REMAINDER, help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    return COMANDOS[a.comando][0](a.args) or 0
