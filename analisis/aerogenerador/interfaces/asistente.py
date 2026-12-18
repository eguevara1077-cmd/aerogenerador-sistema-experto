"""
DEMOSTRACION NEURO-SIMBOLICA con el proyecto de aerogeneradores.

Idea: combinar las DOS ramas de la IA.
  - Capa NEURONAL (el "lenguaje"): entiende una pregunta en espanol libre y extrae
    la intencion y los parametros. En un sistema real esto seria un LLM (Claude, etc.).
    Aqui se simula con reglas de extraccion simples, PERO marcado claramente donde
    entraria el modelo moderno.
  - Capa SIMBOLICA (la "verdad"): tu sistema experto (aer6.kbs reconstruido) + el
    modelo de curva de potencia. Es deterministico, hace la fisica real y es explicable.

La clave: el lenguaje lo pone el modelo neuronal; los NUMEROS y la DECISION los pone
el motor de reglas. El modelo nunca inventa la fisica: la delega. Y la respuesta en
lenguaje natural esta "aterrizada" (grounded) en el calculo real, no alucinada.
"""
import argparse
import re
from math import exp, gamma

from ..dominio import curvas as CP
from ..dominio import experto as E
from ..dominio import incertidumbre as I
from . import llm as llm_interprete  # enchufe para un LLM real (opcional, via entorno)

# Pequeno gazetteer de ejemplo para el modo SIN LLM (fallback por regex).
# Con un LLM real no se usa: el modelo infiere la altitud de cualquier lugar del
# mundo. Aqui solo hay algunos sitios conocidos (Imbabura + ejemplos globales) para
# que el modo offline reconozca nombres frecuentes; cualquier otro sitio requiere dar
# la altura explicita.
LUGARES = {
    # Imbabura (ejemplo con datos reales de la tesis)
    "miraval": 2500, "ibarra": 2225, "otavalo": 2550, "cotacachi": 2400,
    "urcuqui": 2300, "pimampiro": 2100, "atuntaqui": 2360, "antonio ante": 2360,
    # ejemplos del mundo
    "quito": 2850, "la paz": 3640, "bogota": 2640, "madrid": 667, "ciudad de mexico": 2240,
    "punta arenas": 35, "copenhague": 10, "amsterdam": 2, "cusco": 3400, "nairobi": 1795,
}


# ======================================================================
# CAPA NEURONAL (simulada) — aqui, en un sistema real, iria un LLM.
# Un LLM haria esto mucho mejor y con lenguaje totalmente libre.
# ======================================================================
def interpretar(texto: str) -> dict:
    """Extrae intencion y parametros de una pregunta en lenguaje natural.
    [EN UN SISTEMA REAL: esta funcion seria una llamada a un LLM que devuelve JSON]"""
    t = texto.lower()
    datos = {"intencion": "disenar", "viento": None, "temp": None, "altura": None, "lugar": None}

    # lugar -> altura (solo para los sitios conocidos del gazetteer de ejemplo)
    for lugar, alt in LUGARES.items():
        if lugar in t:
            datos["lugar"] = lugar.title()
            datos["altura"] = alt
            break

    # viento (m/s) PRIMERO, y se elimina del texto para no confundirlo con la altura
    mv = re.search(r"(\d+[.,]?\d*)\s*(m/s|metros por segundo)\b", t)
    if mv:
        datos["viento"] = float(mv.group(1).replace(",", "."))
        t = t.replace(mv.group(0), " ")  # quita '5 m/s' del texto
    mt = re.search(r"(\d+[.,]?\d*)\s*(°c|grados|c\b)", t)
    if mt:
        datos["temp"] = float(mt.group(1).replace(",", "."))
    # altura: solo valores plausibles (>= 100 m) o con msnm/s.n.m explicito
    ma = re.search(r"(\d{3,}[.,]?\d*)\s*(m\b|metros|msnm|s\.?n\.?m)", t)
    if ma:
        datos["altura"] = float(ma.group(1).replace(",", "."))  # altura explicita manda sobre el lugar

    if any(w in t for w in ["energia", "energía", "cuanta", "cuánta", "produce", "genera", "kwh"]):
        datos["intencion"] = "energia"
    return datos


# ======================================================================
# CAPA SIMBOLICA — tu motor de reglas. Deterministico y verificable.
# ======================================================================
def aep_weibull(vmedia: float, archivo_curva: str, densidad: float, k: float = 2.0) -> float:
    """Energia anual (kWh) por curva real sobre una distribucion Weibull de forma k, en bins
    de 0,5 m/s (igual que el histograma sintetico de la web, histWeibull en motor.js)."""
    curva = CP.cargar_curva(archivo_curva)
    c = vmedia / gamma(1 + 1 / k)
    factor = densidad / CP.RHO_REF
    energia = 0.0
    v = 0.0
    while v < 30:
        v0, v1 = v, v + 0.5
        F = lambda x: 1 - exp(-((x / c) ** k))
        horas = (F(v1) - F(v0)) * 8760
        energia += horas * CP.potencia_en(v + 0.25, curva) * factor
        v += 0.5
    return energia


def responder(texto: str) -> str:
    # CAPA NEURONAL: usa el LLM real si hay clave de API; si no, la capa simulada.
    d = None
    d = llm_interprete.interpretar_con_llm(texto)  # already validated by normalizar_parametros
    fuente = "LLM" if d else "simulada"
    if d is None:
        d = interpretar(texto)                  # fallback

    # Parametros faltantes: valores neutros y honestos (no atados a ningun sitio).
    notas = []
    if d.get("viento") in (None, ""):
        d["viento"] = 4.5
        notas.append("viento no indicado (se asume 4,5 m/s)")
    if d.get("temp") in (None, ""):
        d["temp"] = 15.0
    if d.get("altura") in (None, ""):
        d["altura"] = 0.0
        notas.append("altitud no determinada (se asume nivel del mar; indicala para corregir por densidad)")
    d["viento"] = float(d["viento"]); d["temp"] = float(d["temp"]); d["altura"] = float(d["altura"])
    diseno = E.disenar(d["viento"], d["temp"], d["altura"])   # <- CAPA SIMBOLICA
    ag = diseno["aerogenerador"]
    sitio = d["lugar"] or "el sitio indicado"

    out = []
    out.append(f'  Pregunta : "{texto}"')
    out.append(f'  [neuronal:{d.get("_fuente", fuente)}] entiende -> viento={d["viento"]} m/s, '
               f'temp={d["temp"]} C, altura={d["altura"]} m, intencion={d["intencion"]}')
    out.append(f'  [simbolico] calcula (reglas) -> densidad={diseno["densidad"]:.3f}, '
               f'K={diseno["K"]:.2f}, C={diseno["C"]:.2f}, potencia={diseno["POTKW"]:.1f} kW')
    out.append(f'  [simbolico] recomienda -> {ag["TIPO"]} '
               f'({ag["SALIDA"]} kW, {ag["PALAS"]} palas, rotor {ag["ROTOR"]} m)')

    # respuesta en lenguaje natural ATERRIZADA en el calculo real
    rho = diseno["densidad"]
    menos_denso = (1 - rho / CP.RHO_REF) * 100
    aire = (f'el aire es {menos_denso:.0f} % menos denso que a nivel del mar'
            if menos_denso >= 1 else 'el aire esta casi a densidad de nivel del mar')
    resp = (f'Para {sitio} (viento medio {d["viento"]:.1f} m/s a {d["altura"]:.0f} m), el sistema '
            f'recomienda un {ag["TIPO"]} de {ag["SALIDA"]} kW, de {ag["PALAS"]} palas y rotor '
            f'{ag["ROTOR"]} m. A esa altitud {aire} (densidad {rho:.3f} kg/m3), por eso la '
            f'potencia aprovechable baja respecto a una maquina a nivel del mar.')
    if d["intencion"] == "energia":
        archivo = CP.CURVA_DE.get(ag["TIPO"])
        if archivo:
            # Weibull shape by region (validated with measured stations), not Rayleigh k = 2
            k, sigma_k = I.k_regional(d["altura"])
            aep = aep_weibull(d["viento"], archivo, rho, k)
            fp = aep / (float(ag["SALIDA"]) * 8760) * 100
            # metodo "ingenuo" original: potencia nominal x horas habiles (V>=3 m/s)
            c = d["viento"] / gamma(1 + 1 / k)
            horas_habiles = exp(-((3.0 / c) ** k)) * 8760
            teorico = float(ag["SALIDA"]) * horas_habiles
            factor_sobre = teorico / aep if aep > 0 else 0
            # range: the typed wind's accuracy is unknown -> corrected-reanalysis uncertainty
            corr = I.correccion_era5(d["altura"])
            rng = I.rango_energia(lambda v, kk: aep_weibull(v, archivo, rho, kk), d["viento"], k,
                                  corr["sigma_ln"], corr["t"], sigma_k)
            resp += (f' Energia anual estimada por la CURVA REAL del fabricante: '
                     f'{aep:,.0f} kWh/ano (factor de planta {fp:.0f} %; Weibull k = {k:.2f}, '
                     f'region {corr["region"]}), con un rango P90-P10 de '
                     f'{rng["p90"]:,.0f} a {rng["p10"]:,.0f} kWh/ano. '
                     f'El metodo original de la tesis (nominal x horas utiles) habria dado '
                     f'~{teorico:,.0f} kWh/ano, es decir {factor_sobre:.1f}x mas: sobreestima, '
                     f'porque la turbina solo entrega su potencia nominal cerca de la velocidad '
                     f'nominal, no en todo el rango.')
        else:
            resp += (' Ese modelo no tiene curva de potencia cargada, asi que no estimo la '
                     'energia (seria poco fiable usar solo la potencia nominal).')
    if notas:
        resp += ' [' + '; '.join(notas) + ']'
    out.append(f'  [respuesta] {resp}')
    return "\n".join(out)


PREGUNTAS_DEMO = [
    "¿Que aerogenerador me conviene en Otavalo (Imbabura) si el viento es de 5 m/s?",
    "Cuanta energia produciria en La Paz, Bolivia, con viento de 7 m/s al ano?",
    "Necesito disenar para un sitio costero a 20 m con viento 9 m/s y 18 grados",
    "¿Cuanta energia en Punta Arenas con 10 m/s?",
]


def main(argv=None):
    p = argparse.ArgumentParser(prog="aerogenerador asistente",
                                description="Pregunta en espanol libre; el motor de reglas calcula.")
    p.add_argument("pregunta", nargs="*", help="pregunta (sin ella se ejecutan 4 preguntas de demostracion)")
    a = p.parse_args(argv)
    preguntas = [" ".join(a.pregunta)] if a.pregunta else PREGUNTAS_DEMO
    print("=" * 74)
    print("  DEMOSTRACION NEURO-SIMBOLICA  (lenguaje + motor de reglas)")
    print("=" * 74)
    for pregunta in preguntas:
        print()
        print(responder(pregunta))
    print()
    print("=" * 74)
    print("  Clave: el LENGUAJE lo pone la capa neuronal; los NUMEROS y la DECISION")
    print("  los pone tu motor de reglas. La respuesta natural esta aterrizada en")
    print("  el calculo real -> no puede inventar la fisica.")
    print("=" * 74)
    return 0
