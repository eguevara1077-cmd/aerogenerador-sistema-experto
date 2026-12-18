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
from ..datos import locales

# Catalog model -> power curve file, and the cached curve reader (data access).
CURVA_DE = locales.CURVA_DE
cargar_curva = locales.curva

RHO_REF = 1.225  # densidad de referencia de las curvas (nivel del mar, IEC)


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

