"""
Reconstruccion moderna del Simulador de energia anual.
Fuente original: tesisedwin/tesis2/Formsimulacion.frm + funciones.bas
(Visual Basic 6, 2000, Edwin J. Guevara C.)

Reproduce la logica del boton de simulacion:
  - Por cada mes: velocidad media y conteo de HORAS HABILES (lecturas con 3 <= V <= 25 m/s:
    entre la velocidad de arranque / cut-in, cap. 2.8.3 de la tesis, y la de corte / cut-out).
  - Energia mensual = horas_habiles * potencia_nominal  (kWh).
  - Energia anual = suma de las 12 energias mensuales.
  - La potencia nominal es la del AEROGENERADOR REAL que recomienda el Sistema Experto
    (experto.disenar, evaluado con la velocidad media anual del sitio). La potencia
    comercial abstracta del experto (POTAUX) solo se usa si el catalogo esta vacio.
    Asi la energia corresponde a una maquina que existe, y coincide con la web (motor.js).

CORRECCION DE BUG respecto al original:
  En Formsimulacion.frm, dentro de cada mes, energia(i) se asignaba dos veces seguidas
  (`energia(i) = (ha*potgene)/10000` e inmediatamente `energia(i) = (ha*potgene)/1000`),
  por lo que la primera linea nunca tenia efecto y la escala quedaba ambigua. Aqui la
  energia se calcula una sola vez, de forma consistente, en kWh.

ENTRADA (analisis/datos/anemometrico.csv, leida por datos.locales.leer_lecturas):
  esquema identico al de MIRAVAL.MDB -> mes,id_codigo,fecha,hora,velocidad,direccion
  (una fila por lectura horaria). Para usar datos reales basta exportar las 12 tablas
  mensuales de la base Access a este CSV (p. ej. con mdbtools o desde Access).
"""
from math import fsum

from .. import rutas
from ..datos import locales
from . import experto

MESES = locales.MESES
CUT_IN = 3.0    # velocidad de arranque (m/s): minimo para generar
CUT_OUT = 25.0  # velocidad de corte (m/s): por encima la maquina se frena
V_MAX_VALIDA = locales.V_MAX_VALIDA  # lecturas mayores se descartan como error de sensor
cargar_lecturas = locales.leer_lecturas


def simular(ruta=rutas.ANEMOMETRICO, tempe_c: float | None = None,
            altura_m: float = 2500.0) -> dict:
    """Simulate a station from its CSV file (default: Miraval 1999)."""
    por_mes = cargar_lecturas(ruta)
    descartadas = por_mes.pop("_descartadas", 0)
    if not any(por_mes.values()):
        raise ValueError(f"No hay lecturas anemometricas en {ruta}")
    return simular_lecturas(por_mes, tempe_c, altura_m, descartadas)


def simular_lecturas(por_mes: dict[str, list[dict]], tempe_c: float | None = None,
                     altura_m: float = 2500.0, descartadas: int = 0) -> dict:
    """Pure simulation on readings grouped by month ({mes: [{"v", "t"}, ...]})."""
    todas = [r for m in MESES for r in por_mes.get(m, [])]
    if not todas:
        raise ValueError("No hay lecturas anemometricas")

    v_media_anual = fsum(r["v"] for r in todas) / len(todas)
    # Temperatura: media real de los datos salvo que se fije explicitamente
    temps = [r["t"] for r in todas if r["t"] is not None]
    if tempe_c is None:
        tempe_c = fsum(temps) / len(temps) if temps else 12.0

    # K estimado de la dispersion real de los datos del sitio (valido en cualquier
    # region); si no hay datos suficientes, disenar usa el modo tesis (0.94*sqrt V).
    K_datos = experto.k_desde_datos([r["v"] for r in todas])
    diseno = experto.disenar(v_media_anual, tempe_c, altura_m, K_datos)
    potencia_comercial_kw = diseno["POTAUX_comercial"]
    ag = diseno["aerogenerador"]
    potencia_nominal_kw = float(ag["SALIDA"]) if ag else potencia_comercial_kw

    filas = []
    energia_anual = 0.0
    for m in MESES:
        vs = por_mes.get(m, [])
        v_media = fsum(r["v"] for r in vs) / len(vs) if vs else 0.0
        # horas de operacion real: cut-in <= V <= cut-out
        horas_habiles = sum(1 for r in vs if CUT_IN <= r["v"] <= CUT_OUT)
        energia_kwh = horas_habiles * potencia_nominal_kw   # bug corregido: una sola vez
        energia_anual += energia_kwh
        filas.append({
            "mes": m, "v_media": v_media,
            "horas_habiles": horas_habiles, "energia_kwh": energia_kwh,
        })

    return {
        "K_fuente": "datos" if K_datos else "formula 0.94*sqrt(V)",
        "K": diseno["K"],
        "v_media_anual": v_media_anual,
        "temperatura_c": tempe_c,
        "altura_m": altura_m,
        "lecturas_descartadas": descartadas,
        "potencia_nominal_kw": potencia_nominal_kw,
        "potencia_comercial_kw": potencia_comercial_kw,
        # which power the energy used: the real turbine, or the expert's POTAUX (empty catalog)
        "potencia_fuente": "aerogenerador" if ag else "comercial",
        "aerogenerador": diseno["aerogenerador"],
        "meses": filas,
        "energia_anual_kwh": energia_anual,
    }

