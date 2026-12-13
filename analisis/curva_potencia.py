"""
Modelo de energia por CURVA DE POTENCIA REAL del fabricante.

Este es el metodo correcto que la tesis original dejo pendiente: en GENERADO.MDB
la tabla `curpot` (curva de potencia: IDgenera, metseg, kilovatios) quedo VACIA, por
lo que el programa solo pudo estimar la energia con la potencia nominal x horas.

Aqui se usa la curva real P(v) de cada modelo (archivo NREL turbine-models) y se
calcula la energia sumando, hora a hora, la potencia interpolada para la velocidad
medida. Es la energia anual (AEP) realista.

Curvas en datos/curvas_potencia/<modelo>.csv (viento_ms, potencia_kw).
"""
import csv
import os

_DIR = os.path.dirname(os.path.abspath(__file__))
_CURVAS = os.path.join(_DIR, "datos", "curvas_potencia")

# Modelo del catalogo -> archivo de curva de potencia real
CURVA_DE = {
    "SWIFT": "SWIFT.csv",
    "Skystream 3.7": "Skystream37.csv",
    "Jacobs 31-20": "Jacobs31-20.csv",
    "Distributed Wind DW20": "DistributedWindDW20.csv",
    "Bergey Excel 10": "BergeyExcel10.csv",
    "Bergey Excel 15": "BergeyExcel15.csv",
    "Vestas V27": "VestasV27.csv",
    "Northern Power NPS 100C-24": "NorthernPower100.csv",
    "Vestas V150-4.0MW": "VestasV150-4.0MW.csv",
    "GW70/1500": "GW70-1500.csv",
}

RHO_REF = 1.225  # densidad de referencia de las curvas (nivel del mar, IEC)


def cargar_curva(nombre_archivo: str) -> list[tuple[float, float]]:
    ruta = os.path.join(_CURVAS, nombre_archivo)
    pts = []
    with open(ruta, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            pts.append((float(row["viento_ms"]), float(row["potencia_kw"])))
    pts.sort()
    return pts


def potencia_en(v: float, curva: list[tuple[float, float]]) -> float:
    """Potencia (kW) para una velocidad v por interpolacion lineal de la curva.
    Fuera de rango (antes del cut-in o tras el ultimo punto) la salida es 0."""
    if not curva or v < curva[0][0] or v > curva[-1][0]:
        return 0.0
    for i in range(1, len(curva)):
        v0, p0 = curva[i - 1]
        v1, p1 = curva[i]
        if v <= v1:
            if v1 == v0:
                return max(0.0, p1)
            p = p0 + (p1 - p0) * (v - v0) / (v1 - v0)
            return max(0.0, p)
    return max(0.0, curva[-1][1])


def energia_anual_por_curva(velocidades_horarias: list[float],
                            nombre_archivo: str,
                            densidad_sitio: float | None = None) -> dict:
    """AEP real: suma de la potencia interpolada en cada hora valida (kWh).

    Correccion por densidad: las curvas de los fabricantes se miden a nivel del
    mar (rho=1.225 kg/m3). En altura (Imbabura ~2500 m, rho~0.9) la maquina entrega
    menos. Se aplica el escalado IEC 61400-12 simplificado P_sitio = P_curva * (rho/1.225),
    valido para turbinas de regulacion por perdida; para paso variable es una cota
    conservadora. Si densidad_sitio es None no se corrige."""
    curva = cargar_curva(nombre_archivo)
    factor = (densidad_sitio / RHO_REF) if densidad_sitio else 1.0
    energia = 0.0
    horas_generando = 0
    for v in velocidades_horarias:
        if v > 40:  # descarta errores de sensor
            continue
        p = potencia_en(v, curva) * factor
        energia += p  # 1 hora -> kWh = kW * 1 h
        if p > 0:
            horas_generando += 1
    return {
        "modelo_curva": nombre_archivo,
        "energia_anual_kwh": energia,
        "horas_generando": horas_generando,
        "potencia_maxima_kw": max(p for _, p in curva) * factor,
        "factor_densidad": factor,
    }


if __name__ == "__main__":
    # Compara metodo teorico vs curva real con los datos horarios reales de Miraval
    import simulador
    por_mes = simulador.cargar_lecturas()
    por_mes.pop("_descartadas", None)
    velocidades = [r["v"] for vs in por_mes.values() for r in vs]
    print("Lecturas horarias reales (Miraval 1999):", len(velocidades))
    # nominal por modelo (del catalogo) para el metodo teorico
    import aerogenerador_experto as exp
    nominal = {r["TIPO"]: float(r["SALIDA"]) for r in exp._DATOSAER}
    horas_habiles = sum(1 for v in velocidades if 3 <= v <= 25 and v <= 40)
    # densidad real del sitio (Miraval ~2500 m, temp media 13.7)
    rho = exp.densidad(13.7, 2500)
    print("Horas con 3<=V<=25 m/s:", horas_habiles, "| densidad sitio %.3f kg/m3\n" % rho)
    print(f"{'Modelo':<24}{'nom kW':>8}{'teorico':>12}{'curva(s.n.m)':>14}{'curva(altura)':>15}{'FP%':>7}")
    for modelo, archivo in CURVA_DE.items():
        snm = energia_anual_por_curva(velocidades, archivo)
        alt = energia_anual_por_curva(velocidades, archivo, densidad_sitio=rho)
        nom = nominal.get(modelo, 0)
        teorico = nom * horas_habiles           # metodo original: nominal x horas habiles
        fp = (alt["energia_anual_kwh"] / (nom * 8760) * 100) if nom else 0
        print(f"{modelo:<24}{nom:>8.1f}{teorico:>12,.0f}{snm['energia_anual_kwh']:>14,.0f}"
              f"{alt['energia_anual_kwh']:>15,.0f}{fp:>6.1f}%")
    print("\nEl metodo teorico (potencia nominal x horas) sobreestima varias veces la")
    print("energia real: la curva de potencia muestra que la maquina solo entrega su")
    print("potencia nominal cerca de la velocidad nominal, no en todo el rango util.")
