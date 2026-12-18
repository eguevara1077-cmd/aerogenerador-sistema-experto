"""Ruta física generalizada del motor: diseño por DIÁMETRO DE ROTOR o por POTENCIA
OBJETIVO, para reproducir casos utility-scale (p. ej. Parque Eólico Villonaco).

No modifica la ruta legada (`experto.disenar`): solo reutiliza su densidad
del aire y su catálogo, más las curvas de potencia reales de `curvas`.

Método (validado en herramientas/poc_villonaco.py contra Villonaco: 59.1 GWh/año, FP 40.9% vs real ~59/41%):
  - Distribución de viento: Weibull. Por defecto Rayleigh (k=2) cuando solo se conoce la media
    (el modo tesis k=0.94·√V sobreestima en sitios de viento alto). C = V / Γ(1+1/k).
  - Energía anual (AEP): integra P(v)·f(v) sobre v, ·8760 h.
      * Curva de potencia REAL del fabricante cuando existe (se escala por densidad IEC ρ/1.225).
      * Fallback Cp analítico: P(v) = min(0.5·ρ·A·v³·Cp, P_rated) entre cut-in y cut-out.
  - Factor de pérdidas de parque (estela + disponibilidad + eléctricas + hielo), por defecto 0.
    Para un parque real se usa ~0.15–0.20 (bruto → neto).
"""
from math import pi, gamma, exp, sqrt

from . import experto as ae
from . import curvas as cp
from ..datos import locales

HORAS_ANIO = 8760.0
RHO_REF = cp.RHO_REF  # 1.225 kg/m3 (referencia IEC de las curvas de fabricante)
CP_DEFECTO = 0.42     # coeficiente de potencia típico (bajo Betz 0.593) para el fallback
CUT_OUT_DEFECTO = 25.0


def weibull_desde_media(v_media: float, k: float = 2.0) -> tuple[float, float]:
    """(k, C) de Weibull a partir de la velocidad media. k=2 (Rayleigh) por defecto."""
    if v_media <= 0 or k <= 0:
        return k, 0.0
    return k, v_media / gamma(1.0 + 1.0 / k)


def _pdf(v: float, k: float, C: float) -> float:
    if C <= 0 or v < 0:
        return 0.0
    return (k / C) * (v / C) ** (k - 1) * exp(-((v / C) ** k))


def _esperanza_v3(C: float, k: float) -> float:
    """E[v^3] de Weibull = C^3 · Γ(1+3/k)."""
    return C ** 3 * gamma(1.0 + 3.0 / k)


def aep_por_curva(curva, k: float, C: float, rho: float, rated_kw: float,
                  perdidas: float = 0.0, paso: float = 0.1) -> dict:
    """AEP (kWh/año) y factor de planta integrando una curva de potencia sobre Weibull."""
    factor = rho / RHO_REF
    energia_bruta, v = 0.0, paso / 2
    while v < 30.0:
        p = cp.potencia_en(v, curva) * factor
        energia_bruta += p * _pdf(v, k, C) * paso * HORAS_ANIO
        v += paso
    energia_neta = energia_bruta * (1.0 - perdidas)
    fp = energia_neta / (rated_kw * HORAS_ANIO) if rated_kw > 0 else 0.0
    return {"metodo": "curva", "aep_bruta_kwh": energia_bruta, "aep_kwh": energia_neta,
            "factor_planta": fp, "perdidas": perdidas}


def aep_por_cp(area_m2: float, k: float, C: float, rho: float, rated_kw: float,
               coef_cp: float = CP_DEFECTO, cut_in: float = 3.0,
               cut_out: float = CUT_OUT_DEFECTO, perdidas: float = 0.0,
               paso: float = 0.1) -> dict:
    """AEP (kWh/año) y factor de planta con modelo Cp: P(v)=min(0.5·ρ·A·v³·Cp, rated)."""
    energia_bruta, v = 0.0, paso / 2
    while v < 30.0:
        if cut_in <= v <= cut_out:
            p = min(0.5 * rho * area_m2 * v ** 3 * coef_cp / 1000.0, rated_kw)
        else:
            p = 0.0
        energia_bruta += p * _pdf(v, k, C) * paso * HORAS_ANIO
        v += paso
    energia_neta = energia_bruta * (1.0 - perdidas)
    fp = energia_neta / (rated_kw * HORAS_ANIO) if rated_kw > 0 else 0.0
    return {"metodo": "cp", "cp": coef_cp, "aep_bruta_kwh": energia_bruta,
            "aep_kwh": energia_neta, "factor_planta": fp, "perdidas": perdidas}


def disenar_por_rotor(v_media: float, tempe_c: float, altura_m: float,
                      d_rotor_m: float, rated_kw: float,
                      curva_archivo: str | None = None, coef_cp: float = CP_DEFECTO,
                      cut_in: float = 3.0, cut_out: float = CUT_OUT_DEFECTO,
                      perdidas: float = 0.0, k: float = 2.0,
                      n_turbinas: int = 1) -> dict:
    """Desempeño de una máquina de diámetro `d_rotor_m` y potencia nominal `rated_kw`
    en un sitio (v_media, temperatura, altitud). Usa curva real si se da `curva_archivo`,
    si no el modelo Cp. Devuelve AEP, factor de planta y potencia media; escala por
    `n_turbinas` para el total del parque."""
    rho = ae.densidad(tempe_c, altura_m)
    area = pi * (d_rotor_m / 2.0) ** 2
    k, C = weibull_desde_media(v_media, k)
    if curva_archivo:
        r = aep_por_curva(cp.cargar_curva(curva_archivo), k, C, rho, rated_kw, perdidas)
    else:
        r = aep_por_cp(area, k, C, rho, rated_kw, coef_cp, cut_in, cut_out, perdidas)
    r.update({
        "densidad": rho, "area_m2": area, "k": k, "C": C,
        "d_rotor_m": d_rotor_m, "rated_kw": rated_kw, "n_turbinas": n_turbinas,
        "pot_media_kw": r["aep_kwh"] / HORAS_ANIO,
        "aep_parque_kwh": r["aep_kwh"] * n_turbinas,
        "pot_instalada_kw": rated_kw * n_turbinas,
    })
    return r


def funcion_energia(ag: dict, rho: float, perdidas: float = 0.0):
    """energia(v_media, k) -> annual kWh of a catalog turbine at air density rho: its real
    power curve when there is one, otherwise the Cp model with its rotor, rating and cut-in.
    Used to propagate wind and Weibull-shape uncertainty (dominio/incertidumbre.py)."""
    nominal = float(ag["SALIDA"])
    archivo = cp.CURVA_DE.get(ag["TIPO"])
    if archivo:
        curva = cp.cargar_curva(archivo)

        def energia(v, k):
            _, c = weibull_desde_media(v, k)
            return aep_por_curva(curva, k, c, rho, nominal, perdidas)["aep_kwh"]
    else:
        area = pi * (float(ag.get("ROTOR", 0) or 0) / 2.0) ** 2
        cut_in = float(ag.get("CUT_IN_MS", 3.0) or 3.0)

        def energia(v, k):
            _, c = weibull_desde_media(v, k)
            return aep_por_cp(area, k, c, rho, nominal, cut_in=cut_in, perdidas=perdidas)["aep_kwh"]
    return energia


def seleccionar_por_potencia(p_objetivo_kw: float) -> dict | None:
    """Elige del catálogo la máquina cuya potencia nominal (SALIDA) es la más cercana a
    la potencia objetivo. A igual distancia prefiere la de mayor rotor."""
    cat = locales.catalogo()
    if not cat:
        return None
    return min(cat, key=lambda r: (abs(r["SALIDA"] - p_objetivo_kw), -float(r.get("ROTOR", 0) or 0)))


def disenar_por_potencia(v_media: float, tempe_c: float, altura_m: float,
                         p_objetivo_kw: float, perdidas: float = 0.0,
                         k: float = 2.0, n_turbinas: int = 1,
                         coef_cp: float = CP_DEFECTO) -> dict:
    """Selecciona la máquina del catálogo más próxima a `p_objetivo_kw` y calcula su
    desempeño en el sitio. Usa la curva real del modelo si existe; si no, el modelo Cp
    con el rotor del catálogo."""
    ag = seleccionar_por_potencia(p_objetivo_kw)
    if not ag:
        return {"aerogenerador": None, "error": "catálogo vacío"}
    d_rotor = float(ag.get("ROTOR", 0) or 0)
    rated = float(ag["SALIDA"])
    cut_in = float(ag.get("CUT_IN_MS", 3.0) or 3.0)
    curva_archivo = cp.CURVA_DE.get(ag["TIPO"])
    r = disenar_por_rotor(v_media, tempe_c, altura_m, d_rotor, rated,
                          curva_archivo=curva_archivo, coef_cp=coef_cp,
                          cut_in=cut_in, perdidas=perdidas, k=k, n_turbinas=n_turbinas)
    r["aerogenerador"] = ag
    r["p_objetivo_kw"] = p_objetivo_kw
    return r

