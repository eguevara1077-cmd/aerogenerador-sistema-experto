"""
Reconstruccion moderna del Simulador de energia anual.
Fuente original: tesisedwin/tesis2/Formsimulacion.frm + funciones.bas
(Visual Basic 6, 2000, Edwin J. Guevara C.)

Reproduce la logica del boton de simulacion:
  - Por cada mes: velocidad media y conteo de HORAS HABILES (lecturas con V >= 3 m/s,
    la velocidad de arranque / cut-in; cap. 2.8.3 de la tesis).
  - Energia mensual = horas_habiles * potencia_nominal  (kWh).
  - Energia anual = suma de las 12 energias mensuales.
  - La potencia nominal proviene del Sistema Experto (aerogenerador_experto.disenar),
    evaluado con la velocidad media anual del sitio.

CORRECCION DE BUG respecto al original:
  En Formsimulacion.frm, dentro de cada mes, energia(i) se asignaba dos veces seguidas
  (`energia(i) = (ha*potgene)/10000` e inmediatamente `energia(i) = (ha*potgene)/1000`),
  por lo que la primera linea nunca tenia efecto y la escala quedaba ambigua. Aqui la
  energia se calcula una sola vez, de forma consistente, en kWh.

ENTRADA (analisis/datos/anemometrico.csv):
  esquema identico al de MIRAVAL.MDB -> mes,id_codigo,fecha,hora,velocidad,direccion
  (una fila por lectura horaria). Para usar datos reales basta exportar las 12 tablas
  mensuales de la base Access a este CSV (p. ej. con mdbtools o desde Access).
"""
import csv
import os

from aerogenerador_experto import disenar

_DIR = os.path.dirname(os.path.abspath(__file__))
_ANEMO = os.path.join(_DIR, "datos", "anemometrico.csv")

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio",
         "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

CUT_IN = 3.0    # velocidad de arranque (m/s): minimo para generar
CUT_OUT = 25.0  # velocidad de corte (m/s): por encima la maquina se frena
V_MAX_VALIDA = 40.0  # lecturas mayores se descartan como error de sensor


def cargar_lecturas(ruta: str = _ANEMO) -> dict[str, list[dict]]:
    """Agrupa por mes las lecturas validas (velocidad, temperatura).
    Descarta lecturas con velocidad > V_MAX_VALIDA (errores de sensor)."""
    por_mes: dict[str, list[dict]] = {m: [] for m in MESES}
    descartadas = 0
    with open(ruta, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            mes = row.get("mes", "").strip().lower()
            if mes not in por_mes:
                continue
            try:
                v = float(row["velocidad"])
            except (ValueError, KeyError):
                continue
            if v > V_MAX_VALIDA:
                descartadas += 1
                continue
            try:
                t = float(row.get("temperatura", ""))
            except ValueError:
                t = None
            por_mes[mes].append({"v": v, "t": t})
    por_mes["_descartadas"] = descartadas
    return por_mes


def simular(ruta: str = _ANEMO, tempe_c: float | None = None,
            altura_m: float = 2500.0) -> dict:
    por_mes = cargar_lecturas(ruta)
    descartadas = por_mes.pop("_descartadas", 0)
    todas = [r for vs in por_mes.values() for r in vs]
    if not todas:
        raise ValueError("No hay lecturas anemometricas en " + ruta)

    v_media_anual = sum(r["v"] for r in todas) / len(todas)
    # Temperatura: media real de los datos salvo que se fije explicitamente
    temps = [r["t"] for r in todas if r["t"] is not None]
    if tempe_c is None:
        tempe_c = sum(temps) / len(temps) if temps else 12.0

    # K estimado de la dispersion real de los datos del sitio (valido en cualquier
    # region); si no hay datos suficientes, disenar usa el modo tesis (0.94*sqrt V).
    import aerogenerador_experto as _E
    K_datos = _E.k_desde_datos([r["v"] for r in todas])
    diseno = disenar(v_media_anual, tempe_c, altura_m, K_datos)
    potencia_nominal_kw = diseno["POTAUX_comercial"]

    filas = []
    energia_anual = 0.0
    for m in MESES:
        vs = por_mes[m]
        v_media = sum(r["v"] for r in vs) / len(vs) if vs else 0.0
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
        "aerogenerador": diseno["aerogenerador"],
        "meses": filas,
        "energia_anual_kwh": energia_anual,
    }


if __name__ == "__main__":
    import sys
    # Uso: python simulador.py [ruta_csv_estacion] [altura_m]
    # Permite simular cualquier estacion anemometrica con el mismo esquema de columnas.
    ruta = sys.argv[1] if len(sys.argv) > 1 else _ANEMO
    altura = float(sys.argv[2]) if len(sys.argv) > 2 else 2500.0
    r = simular(ruta, altura_m=altura)
    ag = r["aerogenerador"]
    print("Estacion:", os.path.basename(ruta), "- datos reales 1999" if ruta == _ANEMO else "")
    print("Velocidad media anual : %.2f m/s" % r["v_media_anual"])
    print("Temperatura media      : %.1f \u00b0C (altura %.0f m)" % (r["temperatura_c"], r["altura_m"]))
    print("Lecturas descartadas   : %d (errores de sensor)" % r["lecturas_descartadas"])
    print("Potencia nominal       : %.2f kW" % r["potencia_nominal_kw"])
    if ag:
        print("Aerogenerador sugerido : %s (%s kW, %s palas, rotor %s m, torre %s m)"
              % (ag["TIPO"], ag["SALIDA"], ag["PALAS"], ag["ROTOR"], ag["TORRE"]))
    print()
    print(f"{'Mes':<12}{'V media (m/s)':>14}{'Horas hábiles':>16}{'Energía (kWh)':>16}")
    for f in r["meses"]:
        print(f"{f['mes']:<12}{f['v_media']:>14.2f}{f['horas_habiles']:>16d}{f['energia_kwh']:>16.1f}")
    print("-" * 58)
    print(f"{'ANUAL':<12}{'':>14}{'':>16}{r['energia_anual_kwh']:>16.1f}")
