"""
Traza de ejecucion del sistema experto, regla por regla, mostrando como el motor
de inferencia habria encadenado los hechos. Reproduce el orden de aer6.kbs.
Uso: python -m aerogenerador traza [viento] [temp] [altura]
"""
import argparse
from math import sqrt, exp

from ..dominio import experto as E


def paso(n, regla, txt):
    print(f"  [{n}] {regla:<14} -> {txt}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="aerogenerador traza",
                                description="Traza regla por regla del sistema experto (aer6.kbs).")
    p.add_argument("viento", type=float, nargs="?", default=7.0)
    p.add_argument("temp", type=float, nargs="?", default=12.0)
    p.add_argument("altura", type=float, nargs="?", default=2500.0)
    a = p.parse_args(argv)
    V, T, A = a.viento, a.temp, a.altura

    print("=" * 66)
    print(f"  EJECUCION DEL SISTEMA EXPERTO  (aer6.kbs reconstruido)")
    print("=" * 66)

    print("\nACTIONS: el motor persigue la meta y PREGUNTA (backward chaining)")
    paso("FIND", "Viento", f"Viento = {V} m/s   (ASK al usuario)")
    paso("FIND", "tempe", f"tempe  = {T} C")
    paso("FIND", "altu", f"altu   = {A} m")

    print("\nGET sobre DENSID.DBF (busca densidad por temperatura y altura)")
    rho = E.densidad(T, A)
    paso("GET", "densid", f"densi  = {rho:.4f} kg/m3")

    print("\nCascada de reglas WHENEVER (forward chaining):")

    # Inicializavar
    paso("Inicializavar", "C0..C4", f"C0={E.C0}, C1={E.C1}, C2={E.C2}, C3={E.C3}, C4={E.C4}")

    # Valoresck
    K = 0.94 * sqrt(V)
    X = 4 * (1 + 1 / K) - 6
    Cpoly = E.C0 + E.C1*X + E.C2*X**2 + E.C3*X**3 + E.C4*X**4
    C = V / Cpoly
    print("\n  Valoresck (factores de Weibull):")
    paso("  ", "K", f"K = 0.94*sqrt({V}) = {K:.4f}   (factor de forma)")
    paso("  ", "X", f"X = 4*(1+1/K)-6 = {X:.4f}")
    paso("  ", "poly", f"C' = C0+C1X+C2X^2+C3X^3+C4X^4 = {Cpoly:.4f}  (~funcion Gamma)")
    paso("  ", "C", f"C = V/C' = {C:.4f} m/s   (factor de escala)")

    # Weibull
    WE = (2/C) * (V/C) * exp(-((V/C)**2))
    print("\n  Weibull (densidad de probabilidad en V):")
    paso("  ", "WE", f"WE = (2/C)*(V/C)*e^(-(V/C)^2) = {WE:.5f}")

    # Potencia: integracion
    print("\n  Potencia (integra P(v)=0.5*rho*v^3*pdf(v) de 0 a 20 m/s, 99 pasos):")
    def denspot(v):
        return 0.5 * rho * v**3 * E.weibull_pdf(v, C, 2)
    muestras = [2, 5, 7, 10, 15]
    for v in muestras:
        paso("  ", f"v={v:>2} m/s", f"P(v) = {denspot(v):8.2f} W/m2")
    res = E.potencia(V, T, A)
    paso("  ", "POT", f"integral -> POT = {res['POT_W']:.1f} W")
    paso("  ", "POTKW", f"POTKW = POT/1000 = {res['POTKW']:.4f} kW   (potencia teorica)")

    # Rangos
    pot = res["POTKW"]
    potaux = E.potencia_comercial(pot)
    print("\n  Rango1..Rango51 (mapeo a potencia comercial estandar):")
    # localizar que regla coincide
    for i, (lo, hi, aj) in enumerate(E._RANGOS, 1):
        if lo <= pot <= hi:
            paso("  ", f"Rango{i}", f"{lo} <= {pot:.2f} <= {hi}  ->  POTAUX = {potaux:.2f} kW")
            break

    # GET datosaer
    print("\nGET sobre el catalogo (aerogenerador real mas cercano a POTAUX):")
    ag = E.seleccionar_aerogenerador(potaux)
    if ag:
        paso("GET", "datosaer", f"{ag['TIPO']}")
        paso("  ", "specs", f"{ag['SALIDA']} kW · {ag['PALAS']} palas · rotor {ag['ROTOR']} m · torre {ag['TORRE']} m")

    print("\n" + "=" * 66)
    print("  RESULTADO FINAL")
    print("=" * 66)
    print(f"  Densidad : {rho:.4f} kg/m3")
    print(f"  Weibull  : K = {K:.3f} , C = {C:.3f} m/s")
    print(f"  Potencia : {pot:.3f} kW (teorica)  ->  {potaux:.1f} kW (comercial)")
    print(f"  Turbina  : {ag['TIPO'] if ag else '-'}")
    return 0
