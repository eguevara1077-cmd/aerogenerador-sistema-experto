"""PoC: ¿puede el enfoque físico (curva real + fallback Cp) reproducir el Parque
Eólico Villonaco? 11 x GW70/1500 (1.5 MW, rotor 70 m), 12.7 m/s medio, 2700 msnm.

No toca la ruta legada. Solo valida el método antes de integrarlo en el motor
(ya integrado en dominio/diseno_fisico.py). Se conserva como evidencia histórica:
    python -m aerogenerador.herramientas.poc_villonaco
Compara dos caminos para la energía anual (AEP) y el factor de planta (FP):
  A) Curva de potencia real del fabricante (aquí una curva representativa del GW70/1500).
  B) Modelo Cp analítico: P_media = 0.5*rho*A*E[v^3]*Cp, limitada a la potencia nominal.
Integra sobre una distribución de Weibull obtenida del viento medio.
"""
from math import pi, gamma, exp, sqrt

from ..dominio import experto as ae

# --- Datos del sitio (publicación) ---
V_MEDIA = 12.7     # m/s
ALT = 2700.0       # msnm
TEMP = 11.0        # degC aprox a esa altitud
N_TURBINAS = 11
RATED_KW = 1500.0
D_ROTOR = 70.0     # m
HORAS_ANIO = 8760.0
RHO_REF = 1.225    # densidad de referencia IEC de las curvas

# --- Curva de potencia REPRESENTATIVA del GW70/1500 (kW a rho=1.225) ---
# Puntos públicos aproximados de una máquina clase 1.5 MW / rotor 70 m
# (cut-in ~3, rated ~11, cut-out ~22). Marcada como representativa, no oficial.
CURVA_GW70 = [
    (0, 0), (2, 0), (3, 25), (4, 95), (5, 200), (6, 360), (7, 580),
    (8, 850), (9, 1150), (10, 1400), (11, 1500), (12, 1500), (13, 1500),
    (14, 1500), (15, 1500), (16, 1500), (18, 1500), (20, 1500), (22, 1500),
    (23, 0), (25, 0),
]


def potencia_en(v, curva):
    if v <= curva[0][0] or v >= curva[-1][0]:
        return 0.0
    for i in range(1, len(curva)):
        v0, p0 = curva[i - 1]
        v1, p1 = curva[i]
        if v0 <= v <= v1:
            return p0 + (p1 - p0) * (v - v0) / (v1 - v0) if v1 != v0 else p0
    return 0.0


def weibull_pdf(v, k, C):
    if C <= 0 or v < 0:
        return 0.0
    return (k / C) * (v / C) ** (k - 1) * exp(-((v / C) ** k))


def aep_por_curva(curva, k, C, rho):
    """AEP (kWh/año) y FP integrando la curva sobre Weibull, con corrección de densidad."""
    factor = rho / RHO_REF
    dv = 0.1
    energia = 0.0
    v = dv / 2
    while v < 30:
        p = potencia_en(v, curva) * factor
        energia += p * weibull_pdf(v, k, C) * dv * HORAS_ANIO
        v += dv
    fp = energia / (RATED_KW * HORAS_ANIO)
    return energia, fp


def aep_por_cp(area, k, C, rho, cp, rated_kw):
    """AEP (kWh/año) y FP con modelo Cp: P(v)=min(0.5*rho*A*v^3*Cp, rated)."""
    dv = 0.1
    energia = 0.0
    v = dv / 2
    while v < 30:
        if 3.0 <= v <= 22.0:
            p = min(0.5 * rho * area * v ** 3 * cp / 1000.0, rated_kw)
        else:
            p = 0.0
        energia += p * weibull_pdf(v, k, C) * dv * HORAS_ANIO
        v += dv
    fp = energia / (rated_kw * HORAS_ANIO)
    return energia, fp


def main(argv=None):
    rho = ae.densidad(TEMP, ALT)
    area = pi * (D_ROTOR / 2) ** 2
    Ev3_factor = lambda C, k: C ** 3 * gamma(1 + 3.0 / k)

    print(f"Sitio Villonaco: V={V_MEDIA} m/s, alt={ALT:.0f} m, T={TEMP} degC")
    print(f"rho = {rho:.4f} kg/m3   area rotor({D_ROTOR} m) = {area:.0f} m2")
    print(f"Real: {N_TURBINAS} x GW70/1500 = {N_TURBINAS*RATED_KW/1000:.1f} MW instalados\n")

    # Dos regímenes de Weibull: modo tesis (k=0.94*sqrt(v)) y Rayleigh estándar (k=2)
    for etiqueta, k in [("modo tesis k=0.94*sqrt(V)", 0.94 * sqrt(V_MEDIA)),
                        ("Rayleigh k=2", 2.0)]:
        C = V_MEDIA / gamma(1 + 1.0 / k)
        print(f"--- Weibull {etiqueta}: k={k:.2f}, C={C:.2f} ---")
        # A) curva real
        e_c, fp_c = aep_por_curva(CURVA_GW70, k, C, rho)
        print(f"  A) curva GW70/1500: AEP/turbina = {e_c/1e6:.2f} GWh/año  FP = {fp_c*100:.1f}%"
              f"   parque(x{N_TURBINAS}) = {e_c*N_TURBINAS/1e6:.1f} GWh/año")
        # B) Cp
        for cp in (0.40, 0.45):
            e_p, fp_p = aep_por_cp(area, k, C, rho, cp, RATED_KW)
            print(f"  B) Cp={cp}: AEP/turbina = {e_p/1e6:.2f} GWh/año  FP = {fp_p*100:.1f}%"
                  f"   parque(x{N_TURBINAS}) = {e_p*N_TURBINAS/1e6:.1f} GWh/año")
        print()

    # Pérdidas reales de parque (estela + disponibilidad + eléctricas + hielo): ~15-20%
    print("--- Neto con pérdidas de parque (Rayleigh k=2, curva GW70/1500) ---")
    C = V_MEDIA / gamma(1 + 1.0 / 2.0)
    e_c, fp_c = aep_por_curva(CURVA_GW70, 2.0, C, rho)
    for perdidas in (0.15, 0.18, 0.20):
        neto = e_c * (1 - perdidas) * N_TURBINAS / 1e6
        print(f"  pérdidas {perdidas*100:.0f}%: parque = {neto:.1f} GWh/año  "
              f"FP = {fp_c*(1-perdidas)*100:.1f}%")
    print()
    print("Referencia real reportada de Villonaco: ~59 GWh/año (FP ~41%).")
    return 0


if __name__ == "__main__":
    main()
