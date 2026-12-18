# Análisis técnico — Tesis "Modelo Informático para el Diseño de Aerogeneradores mediante la Simulación y Sistemas Expertos"

> Universidad Técnica del Norte (Ibarra, Ecuador) · 2000
> Autor: Ing. Edwin J. Guevara C. · Director: Ing. Rodrigo Naranjo, Msc. · Codirector: Ing. José Ortiz Leoro
> Documento de análisis generado a partir de la revisión completa del proyecto.

## 1. Qué es el proyecto

Sistema híbrido **experto + simulación** para evaluar el potencial eólico de la provincia
de Imbabura y recomendar un aerogenerador comercial con su proyección energética anual.
Nace de la crisis energética del Ecuador (apagones por sequía, déficit de ~6000 MWh-día,
25 % del consumo nacional) como propuesta de energía renovable.

Dos herramientas construidas:

1. **Sistema experto** (VP-Expert / DOS) — responde *"¿qué aerogenerador conviene aquí?"*
2. **Simulador** (Visual Basic 6) — responde *"¿cuánta energía producirá durante su vida útil?"*

## 2. Arquitectura real

```
Datos anemométricos (.DBF) ──► Simulador VB (prosistema.exe)
   + Mapa de Imbabura             │
                                  ├─► invoca ─► Sistema Experto (aer6.kbs)
                                  │                entra:  V, T, altura
                                  │                calcula: densidad, Weibull(K,C),
                                  │                         potencia (integración),
                                  │                mapea:   potencia comercial estándar
                                  │                devuelve: potencia nominal + modelo real
                                  │
                                  └─► energía mensual/anual = horas_hábiles(V≥3) × potencia
                                           └─► gráficas de viento y energía
```

## 3. Inventario de la documentación

### Cuerpo de la tesis
| Archivo | Contenido |
|---|---|
| `tesisedwin/diapotesis/tesis1ab.doc` | **Cap. 1** (Energía del viento) y **Cap. 2** (Sistema conversor SCEE). ~20.900 palabras. |
| `tesisedwin/diapotesis/tesis2ab.doc` | **Cap. 3** (IA, Sistemas Expertos y Simulación). ~13.100 palabras. |
| `tesisedwin/diapotesis/bibliografia.doc` | Referencias: Wilson & Lissaman, OLADE, Hewson, Abbott & von Doenhoff. |
| `tesisedwin/diapotesis/*.ppt` | ~16 diapositivas de la defensa. |
| `proyecto.pdf` | Resumen técnico (fórmulas y reglas del experto). |

### Documentos de proyecto (anteproyecto / concurso, no capítulos)
| Archivo | Contenido |
|---|---|
| `tesisedwin/AEREOGENERADORES.doc`, `AEREOGE1.doc` | Formato de postulación a concurso CUICYT-UTN. |
| `tesisedwin/gene1.doc`, `aerogeneradores.doc` | Anteproyecto de investigación (versiones). |
| `tesisedwin/graficacion.doc`, `pobjetos.doc` | Notas de apoyo (~320 palabras c/u). |

### Código fuente
| Ruta | Contenido |
|---|---|
| `tesisedwin/vpexpert/aer6.kbs` | **Sistema experto** (versión final). Núcleo de cálculo. |
| `tesisedwin/vpexpert/expaero.kbs`, `aerborra6.kbs` | Versiones previas/borrador. |
| `tesisedwin/vpexpert/*.DBF` | Tablas: `datosaer`, `densid`, `valpot`. |
| `tesisedwin/tesis2/prosistema.vbp` | Proyecto VB6 → `prosistema.exe`. |
| `tesisedwin/tesis2/Formsimulacion.frm` | Motor de simulación anual. |
| `tesisedwin/tesis2/funciones.bas` | `VELOMEDIA()`: media mensual + conteo de horas hábiles (V≥3). |
| `tesisedwin/tesis2/MapaImb.frm` | Selección del sitio sobre el mapa de Imbabura. |
| `tesisedwin/tesis2/Formgenedat.frm` | Gestión de la base anemométrica. |

## 4. Fundamento científico (Cap. 2)

- **2.2.2 Número de palas:** velocidad específica λ = v. tangencial de punta / v. del viento.
  Menos palas → más rpm → generador más pequeño y barato (turbinas rápidas 1–4 palas).
- **2.8.1 Weibull:** densidad de probabilidad con factor de escala C y de forma K.
- **2.8.2 Rayleigh:** caso Weibull con **K = 2**. La tesis la adopta como modelo de implementación.
- **2.8.3 Tiempo fuera de operación:** depende de velocidad de arranque (*cut-in*) y máxima (*cut-out*).
- **2.11.1 Ecuación de Betz:** `Pmax = ½·ρ·A·V³·Cp`, con **Cp máx = 16/27 ≈ 0.593**.

## 5. Algoritmo del sistema experto (`aer6.kbs`)

Cadena de reglas `WHENEVER` encadenadas:

1. **Inicializavar** — coeficientes del polinomio que aproxima la función Gamma
   (`C0..C4`).
2. **Valoresck** — `K = 0.94·√V`; `X = 4·(1+1/K) − 6`;
   `C' = C0+C1·X+C2·X²+C3·X³+C4·X⁴`; `C = V/C'`.
3. **Weibull** — `WE = (2/C)·(V/C)·e^(−(V/C)²)` (pdf con k=2).
4. **Potencia** — integra `P(v) = ½·ρ·v³·pdf(v)` por el trapecio sobre v = 0..20 m/s
   (99 pasos de 0.2). Resultado `POTKW`.
5. **Rango1..Rango51** — mapean `POTKW` a la **potencia comercial estándar** más cercana.
6. **GET** sobre `.DBF` — recuperan tipo/marca, nº de palas, diámetro y altura de torre.

> La densidad del aire se obtenía por interpolación desde `densid.dbf` según
> temperatura y altura.

## 6. Algoritmo del simulador (`Formsimulacion.frm` + `funciones.bas`)

- `VELOMEDIA(tabla, dir, cont)`: media de velocidad de un mes y **conteo de horas
  hábiles** (lecturas con V ≥ 3 m/s, el *cut-in* típico).
- El botón de simulación recorre los **12 meses**: `energía_mes = horas_hábiles × potencia_nominal`,
  convertida a kWh. Alimenta los arreglos `velocidad(12)` y `energia(12)` y los grafica.
- Coincide con la fórmula del PDF: `E = P · T`.

## 7. Reconstrucción verificada

El archivo `aerogenerador/dominio/experto.py` reconstruye fielmente el motor del experto en
Python moderno (VP-Expert ya no es ejecutable sin emulación). Resultados de prueba
para sitios de Imbabura (2200–2800 m):

| Sitio | V (m/s) | T (°C) | alt (m) | ρ (kg/m³) | K | C | kW teór. | kW comercial |
|---|---|---|---|---|---|---|---|---|
| Bajo viento | 4 | 14 | 2200 | 0.947 | 1.88 | 4.51 | 5.76 | 4.76 |
| Medio | 7 | 12 | 2500 | 0.920 | 2.49 | 7.89 | 29.28 | 19.28 |
| Alto viento | 10 | 10 | 2800 | 0.894 | 2.97 | 11.21 | 60.45 | 50.45 |

Los valores son físicamente coherentes: densidad reducida por altitud, K de Weibull
en rango esperado y potencia creciendo con el cubo del viento.

> Diferencias con el original: la densidad se calcula con la correlación barométrica
> del PDF (`ρ = P/(R·T)`, `P = P0·e^(−z/H)`) en lugar de leerla de `densid.dbf`, y se usa
> el operador de potencia de Python en vez de los bucles `FOR` del KBS (resultado idéntico).

## 8. Observaciones críticas

**Fortalezas**
- Base científica sólida y bien referenciada (Weibull/Rayleigh, Betz, OLADE).
- Separación limpia de responsabilidades: experto = diseño, simulador = operación.
- La tabla de 51 rangos traduce el cálculo continuo a equipos comerciales reales.

**Deuda técnica**
- Rutas absolutas rígidas en el KBS (`C:\vpexpert\tesis\…`): solo funciona con esa instalación.
- `Formsimulacion.frm` repite el mismo bloque 12 veces (uno por mes) en vez de iterar
  sobre un arreglo de nombres de mes.
- **Bug latente:** en cada mes `energia(i)` se asigna dos veces seguidas
  (`/10000` e inmediatamente `/1000`); la primera asignación nunca tiene efecto.
- Tecnología obsoleta: VP-Expert (DOS 16 bits) y VB6 + DAO 3.51 no corren sin emulación.

**Nota de consistencia (aclaración):** el PDF menciona `K = 0.94·√V` como estimación del
factor de forma, mientras el código fija `k = 2` dentro de la pdf de Weibull. No es
contradicción: la tesis (2.8.2) adopta **Rayleigh (k=2)** como modelo de distribución
implementado, y usa `0.94·√V` solo para derivar el factor de escala C.

## 9. Puerto a Python (reconstrucción ejecutable)

El sistema original (VP-Expert DOS + VB6) ya no corre sin emulación. Se reconstruyó
completo y verificado en Python, bajo `analisis/`:

| Archivo | Rol |
|---|---|
| `aerogenerador/dominio/experto.py` | Motor del experto: densidad (tabla real interpolada), Weibull(K,C), integración de potencia, 51 rangos y **selección del aerogenerador real** del catálogo. |
| `aerogenerador/dominio/simulador.py` | Simulador de energía anual: media mensual, horas hábiles (3 ≤ V ≤ 25 m/s) y energía mensual y anual con la **potencia nominal de la turbina recomendada** (igual que la web). |
| `datos/datosaer.csv` | Catálogo de **45 aerogeneradores reales** migrado de `DATOSAER.DBF` (modelo, kW, palas, rotor, torre). |
| `datos/densid.csv` | Tabla de **densidad** (41 alturas × 7 temperaturas) migrada de `DENSID.DBF`. |
| `datos/anemometrico.csv` | Muestra ilustrativa de lecturas horarias (esquema idéntico a `MIRAVAL.MDB`). |

**Ejecución:**
```
cd analisis
python -m aerogenerador experto     # diseño por sitio
python -m aerogenerador simular     # energía mensual y anual
```

**Bug corregido:** en `Formsimulacion.frm` la energía mensual se asignaba dos veces
(`/10000` y luego `/1000`); en el puerto se calcula una sola vez, de forma consistente,
en kWh.

**Migración de las tablas Access:** la base `MIRAVAL.MDB` (Access 97 / JET3) tiene 12
tablas mensuales con campos `id_codigo, fecha, hora, velocidad, direccion`. Parsear JET3
sin herramientas (`mdbtools` no está instalado) no es fiable, así que el simulador lee un
CSV con ese mismo esquema (columna `mes` añadida). Para usar los datos reales basta
exportar las 12 tablas a `datos/anemometrico.csv`:
```
for m in enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre; do
  mdb-export MIRAVAL.MDB $m | awk -v M=$m 'NR==1{print "mes,"$0} NR>1{print M","$0}'
done > datos/anemometrico.csv
```

## 10. Datos reales exportados de Access

La base `MIRAVAL.MDB` (Access 97 / JET3) se exportó con el proveedor **Jet 4.0 de 32 bits**
vía PowerShell (`aerogenerador/herramientas/export_mdb.ps1`), ya que el proveedor ACE moderno rechaza el formato
antiguo. Resultado en `datos/anemometrico.csv`: **8.760 lecturas horarias reales del año
1999** (estación Miraval), con campos `mes, id_codigo, fecha, hora, velocidad, temperatura,
direccion`.

Resumen de los datos reales:
- Viento medio anual: **4,56 m/s** (tras descartar 6 lecturas erróneas > 40 m/s).
- Temperatura media: **13,7 °C**.
- Energía anual simulada: **~43 MWh** con el aerogenerador asignado (Britwind H5, 5 kW).

Re-exportar en cualquier momento:
```
powershell -ExecutionPolicy Bypass -File analisis/aerogenerador/herramientas/export_mdb.ps1
```

## 11. Catálogo de aerogeneradores actualizado (internet)

`datos/datosaer_actualizado.csv` reemplaza el catálogo histórico con **14 modelos
comerciales actuales**, cada uno con fabricante y fuente, cubriendo de 0,4 kW a 6 MW:
Primus Air 40, Kingspan KW2.5, Britwind H5, Bergey Excel 10/15, Endurance E-3120,
Northern Power NPS 100C-24, Vestas V27/V163/V150, EWT DW54/DW61, Enercon E-138 EP3,
Nordex N163/5.X. El experto usa automáticamente este catálogo si existe.

## 12. Interfaz web (`analisis/web/`)

Aplicación de una sola página, **sin servidor** (se abre con doble clic en `index.html`):

| Archivo | Rol |
|---|---|
| `index.html` | Estructura y estilos. 3 pestañas: Diseño por sitio, Catálogo, Método. |
| `app.js` | Lógica de interfaz: mapa, selector de turbina, tablas y gráficos (canvas). |
| `motor.js` | Puerto a JavaScript del experto + simulador (equivalente a los `.py`). |
| `datos.js` | Datos embebidos: catálogo (19), 9 curvas, tabla de densidad, agregados Miraval. |
| `imbabura.jpg` | Mapa provincial con cantones (de `tesis2/Imba2.jpg`). |

Funciones del frontend:
- **Diseño por sitio:** mapa interactivo (🟠 Miraval real, 🔵 cantones editables), entrada de
  viento/temperatura/altura, KPIs del experto (densidad, K, C, potencia), turbina recomendada.
- **Selección manual de turbina:** desplegable con los 19 modelos (★ = con curva real) para
  comparar cualquiera en el sitio; recalcula energia y factor de planta al instante.
- **Gráfico de curva de potencia:** muestra la curva del fabricante y su version corregida por
  la altitud del sitio.
- **Energia:** KPIs (teórico vs curva real, factor de planta, factor densidad), tabla mensual
  y gráfico de barras comparativo.
- **Catálogo:** tabla navegable de los 19 modelos; un clic diseña con ese modelo.
- **Método:** explicacion del experto, el simulador y las fuentes.

Se abre con doble clic en `index.html` (sin servidor: todos los datos van embebidos).

Funciona así: el usuario elige un sitio en el mapa (🟠 Miraval = datos reales, 🔵 cantones =
estimaciones editables), ajusta viento/temperatura/altura, y obtiene densidad, Weibull(K,C),
potencia teórica, **aerogenerador recomendado** y la **energía mensual/anual** en tabla y
gráfico de barras.

**Consistencia verificada:** el motor JS reproduce los resultados del motor Python
(7,29 vs 7,31 kW; misma turbina; densidad/K/C idénticas; diferencia < 0,3 %).

## 13. GENERADO.MDB y la tabla de curvas vacía

`GENERADO.MDB` (44 MB) se exploró y exportó con el mismo método (Jet 4.0 32-bit). Contiene
dos tablas, **no datos de más estaciones**:

- `genedat` (47 filas) → catálogo histórico rico (añade `rapidezv`, `cortev`, `precio`,
  `duracion`, `empresa`, `pais`). Exportado a `datos/genedat_historico.csv`.
- `curpot` (**0 filas**) → tabla de **curva de potencia** (`IDgenera, metseg, kilovatios`)
  que quedó **vacía**: la tesis previó usar curvas de potencia reales pero nunca las
  cargó, por eso el programa solo podía estimar la energía con potencia nominal × horas.

Hallazgo: los `.MDB` solo contienen la estación **Miraval (1999)**; no hay más estaciones
ni años reales que integrar.

## 14. Modelo de energía por curva de potencia real

Se cierra el hueco que dejó `curpot`. Se descargaron las **curvas de potencia reales**
(archivo NREL *turbine-models*, `NatLabRockies/turbine-models`) de cuatro modelos del
catálogo, en `datos/curvas_potencia/`:

| Modelo | Archivo |
|---|---|
| Bergey Excel 10 | `BergeyExcel10.csv` |
| Bergey Excel 15 | `BergeyExcel15.csv` |
| Vestas V27 | `VestasV27.csv` |
| Northern Power NPS 100C-24 | `NorthernPower100.csv` |

Se ampliaron a **9 curvas** y **19 modelos**: pequena eolica (SWIFT 1 kW, Skystream 3.7,
Bergey Excel 10/15, Jacobs 31-20, Distributed Wind DW20), media (Northern Power 95, Vestas
V27) y **utility-scale** (Vestas V150-4.0 MW, curva real de la hoja Vestas Performance Spec
0067-7067). Nota: las turbinas MW no son aptas para los vientos bajos de Imbabura; se
incluyen solo para demostrar que el metodo por curva se extiende a cualquier escala.

**Correccion de densidad por altitud:** las curvas de fabricante se miden a nivel del mar
(rho = 1,225 kg/m3). En Imbabura (~2500 m, rho ~0,915) la maquina entrega menos. Se aplica
el escalado IEC 61400-12 simplificado `P_sitio = P_curva x (rho_sitio / 1,225)` (factor ~0,75,
es decir ~25 % menos). Tambien se calcula el **factor de planta** = AEP / (nominal x 8760 h).

`aerogenerador/dominio/curvas.py` calcula la energia anual real (AEP) sumando, hora a hora, la potencia
interpolada de la curva para la velocidad medida. Resultado con los datos reales de Miraval
(densidad del sitio 0,915 kg/m3):

| Modelo | nominal | Teórico | Curva (s.n.m) | Curva (altura) | Factor planta |
|---|---|---|---|---|---|
| SWIFT | 1 kW | 5.907 | 747 | **558** | 6,4 % |
| Skystream 3.7 | 2,1 kW | 12.405 | 2.956 | **2.209** | 12,0 % |
| Bergey Excel 10 | 10 kW | 59.070 | 11.757 | **8.784** | 10,0 % |
| Jacobs 31-20 | 12 kW | 70.884 | 13.807 | **10.315** | 9,8 % |
| Bergey Excel 15 | 15,6 kW | 92.149 | 25.766 | **19.250** | 14,1 % |
| Distributed Wind DW20 | 20 kW | 118.140 | 40.012 | **29.893** | 17,1 % |
| Northern Power 95 | 95 kW | 561.165 | 170.506 | **127.386** | 15,3 % |
| Vestas V27 | 225 kW | 1.329.075 | 259.677 | **194.005** | 9,8 % |
| GW70/1500 | 1.500 kW | 8.860.500 | 2.595.852 | **1.939.366** | 14,8 % |
| Vestas V150-4.0MW | 4.000 kW | 23.628.000 | 7.294.119 | **5.449.451** | 15,6 % |

**Conclusión clave:** el método original (potencia nominal × horas hábiles) **sobreestima la
energía real entre 3× y 5× frente a la curva a nivel del mar, y entre 4× y 7× con la corrección por altitud de Miraval** (hasta 8× y 11× en la microturbina SWIFT), porque una turbina solo entrega su potencia nominal cerca
de la velocidad nominal, no en todo el rango útil. La curva de potencia real es el método
correcto. La interfaz web muestra ambas estimaciones lado a lado cuando el modelo tiene
curva (barras verde=teórico, naranja=curva real), y el motor JS reproduce el AEP de Python
con ~1 % de diferencia (discretización por histograma de 0,5 m/s).

## 15. Ruta de modernización pendiente

1. ✅ Motor de reglas portado a Python y JavaScript.
2. ✅ Tablas `.DBF` migradas a CSV; simulador portado y bug corregido.
3. ✅ Datos reales exportados de `MIRAVAL.MDB` y `GENERADO.MDB`.
4. ✅ Catálogo actualizado con fabricantes actuales.
5. ✅ Interfaz web con mapa de Imbabura.
6. ✅ Modelo de energía por curva de potencia real (cierra la tabla `curpot` vacía).
7. ✅ 8 curvas de potencia reales y 18 modelos en el catálogo.
8. ✅ Corrección de densidad por altitud + factor de planta (Python y web).
9. ✅ Curva utility-scale real (Vestas V150-4.0 MW) y 9 curvas en total.
10. ✅ Simulador multi-estación: `python -m aerogenerador simular <ruta_csv_estacion> [altura_m]`.
11. ⏳ Datos de más estaciones/años: no existen en los `.MDB` (solo Miraval 1999); el
    simulador ya los acepta en cuanto se exporten al mismo esquema de columnas.
12. ⏳ Curvas Enercon/Nordex MW: sus tablas están tras muros de pago; se añadirán si
    aparece una fuente abierta citable.

## 16. Demostración neuro-simbólica (lenguaje + reglas)

`aerogenerador/interfaces/asistente.py` combina las dos ramas de la IA: una **capa neuronal** entiende la
pregunta en español libre y extrae `{viento, temp, altura, intención}`, y la **capa
simbólica** (el sistema experto + curvas) hace la física real y verificable. La respuesta
en lenguaje natural queda *aterrizada* (grounded) en el cálculo: no puede inventar la física.

`aerogenerador/interfaces/llm.py` es el **enchufe para un LLM real**, con tres modos (sin instalar paquetes de Python):

- **API Anthropic (Claude) — modo configurado en esta instalacion:**
```
# PowerShell (permanente con setx):
$env:ANTHROPIC_API_KEY = "sk-ant-..."
python -m aerogenerador asistente   # mostrara [neuronal:LLM Anthropic]
```
  Modelo por defecto `claude-haiku-5-5` (ligero y economico). `OPENAI_API_KEY` activa OpenAI.
- **Ollama local (gratis, sin clave, privado):** instala Ollama (https://ollama.com),
  `ollama pull qwen2.5:3b`, `$env:OLLAMA_MODEL = "qwen2.5:3b"` y ejecuta.
- **Sin nada configurado:** capa simulada (fallback, gratis).

Prioridad del codigo: Ollama -> Anthropic -> OpenAI -> simulada. Si el LLM falla
(no corre, sin saldo, sin red) avisa y cae a la capa simulada sin romperse.

## 17. Generalizacion a cualquier sitio del mundo

El motor fisico siempre fue agnostico del sitio: calcula densidad desde la altitud,
Weibull(K,C), potencia y energia para cualquier viento/temperatura/altura. Lo unico
atado a Imbabura era la "piel de lenguaje" y la identidad de la interfaz. Se generalizo:

- **Prompt del LLM** (`aerogenerador/interfaces/llm.py`; servido al navegador vía `aerogenerador/interfaces/servidor_web.py`): ya no se restringe a Imbabura.
  Instruye al modelo a usar su conocimiento geografico para inferir la altitud real de
  **cualquier lugar del mundo** (La Paz ~3640, Madrid ~667, Punta Arenas ~35, Quito ~2850,
  etc.). Una altura explicita del usuario siempre manda; si el sitio es desconocido y no
  dan altura, devuelve `altura: null` en vez de forzar 2500.
- **Fallback sin LLM** (regex): el gazetteer `LUGARES` suma ejemplos globales (Quito, La Paz,
  Bogota, Madrid, Ciudad de Mexico, Punta Arenas, Copenhague, Amsterdam, Cusco, Nairobi)
  ademas de los cantones de Imbabura. Para cualquier otro sitio se requiere altura explicita.
- **Parametros faltantes, honestos:** si no hay altitud se asume nivel del mar (0 m) y se
  avisa en la respuesta ("indicala para corregir por densidad"); si no hay viento se asume
  4,5 m/s y se avisa. Nada queda atado a Miraval.
- **Identidad de la UI** (`web/index.html`): titulo y subtitulo pasan a "para cualquier sitio
  del mundo"; Imbabura/Miraval quedan como **ejemplo con datos reales**. La entrada manual de
  viento/temperatura/altura (que ya existia) permite analizar cualquier sitio sin mapa.
- **Campo "Nombre del sitio"** (`web/index.html` + `resolverSitio()` en `app.js`): se escribe
  cualquier lugar del mundo y el boton "Resolver altitud" rellena la altura automaticamente.
  Resuelve primero con el gazetteer local (instantaneo, sin conexion) y, si el sitio no esta
  en el, usa el LLM del servidor (Claude por defecto) para inferir la altitud real; si no hay LLM ni coincidencia,
  avisa para escribir la altura a mano. Solo rellena la altura: viento y temperatura los pone
  el usuario (no hay series de viento de sitios arbitrarios).
- **Resolver por coordenadas (lat/lon)** (`aerogenerador/datos/clima_sitio.py` + campos Lat/Lon en la web): obtiene el
  sitio desde DOS fuentes gratuitas e independientes para exponer la incertidumbre del viento:
  (a) altitud exacta (Open-Meteo); (b) ERA5 multi-anio (Open-Meteo archive, viento 10 y 100 m);
  (c) NASA POWER climatologia ~25 anios (MERRA-2, viento 10 y 50 m). La cizalladura (alpha) se
  MIDE entre las dos alturas de cada fuente (no fija) y el viento se extrapola a la altura de buje.
  Se muestra el rango entre fuentes como incertidumbre. Verificado: Otavalo -> ERA5 2.08 vs POWER
  4.02 m/s a 30 m; Punta Arenas -> ~8-9.5 m/s -> Endurance E-3120.
- **Validacion contra medicion** (`aerogenerador/herramientas/validar_miraval.py`): compara ambas fuentes en el punto de
  Miraval contra los 4.56 m/s medidos (1999). Resultado: ERA5 subestima x~2.7, NASA POWER x~1.8 en
  la sierra ecuatoriana -> factor de correccion regional indicativo. Es el cierre honesto del
  analisis: el motor es exacto, pero el dato de viento de malla gruesa necesita correccion local.
- **Global Wind Atlas (POC, `aerogenerador/datos/clima_gwa.py`)**: SI es accesible por punto, con matices. URL real:
  `https://globalwindatlas.info/api/gis/country/<ISO3>/wind-speed/<altura>` (302 -> CDN). Devuelve un
  BigTIFF float32 de 250 m comprimido en ZSTD (~20 MB/pais/altura, alturas 10/50/100/150/200 m,
  EPSG:4326). No se puede leer con solo-stdlib (PIL no trae ZSTD); se uso **rasterio** (dependencia
  OPCIONAL, instalada para el POC). aerogenerador/datos/clima_gwa.py descarga+cachea (datos/gwa_cache/), muestrea el
  punto e interpola log entre alturas vecinas. Solo CLI de Python (la web no lee GeoTIFF). NASA
  POWER sigue como 2a fuente en web/CLI porque GWA no corre en el navegador.
- **Hallazgo clave del POC GWA**: en el punto de Miraval, GWA da ~1.75 m/s a 10 m, TAMBIEN muy por
  debajo de los 4.56 medidos (ERA5 1.66, POWER 2.54). Ni 250 m cierra la brecha: la estacion esta en
  un micrositio mas ventoso que el promedio de celda. Conclusion honesta: la alta resolucion mejora,
  pero no reemplaza la medicion in situ. En Otavalo GWA (2.90) queda entre ERA5 (2.08) y POWER (4.02).
- La cizalladura: el viento de 10 m se extrapolaba antes con alpha fijo 0.143; ahora se mide por
  sitio/fuente. Requiere internet; la altitud si es precisa.
  (Nota historica previa: se uso alpha=0.143 fijo y una sola fuente ERA5; y se creyo que GWA no
  tenia API de punto -el endpoint correcto lleva el prefijo country/-.)
- **Lanzador** (`web/servir.bat`): sirve la web en `http://localhost:8000` con el **servidor
  puente** (`aerogenerador/interfaces/servidor_web.py`), que llama al LLM server-side (Claude por defecto; la clave no se
  expone al navegador). Es necesario para que el boton "Resolver altitud" y el chat funcionen,
  porque abrir con `file://` lo bloquea por CORS. Equivale a:
  `cd analisis && python -m aerogenerador servidor 8000` y abrir http://localhost:8000. Con doble clic
  (`file://`) el gazetteer local sigue funcionando; solo el LLM necesita el servidor.

**Verificacion (LLM real + fallback; corrida historica con `qwen2.5:3b`):**

| Sitio | viento | altitud inferida | densidad | recomendacion |
|---|---|---|---|---|
| Otavalo (Imbabura) | 5 m/s | 2550 m | 0,905 | Bergey Excel 10 |
| La Paz (Bolivia) | 7 m/s | 3640 m | 0,796 | Bergey Excel 15 (AEP ~37,7 MWh) |
| Sitio costero | 9 m/s | 20 m | 1,198 | Endurance E-3120 |
| Punta Arenas | 10 m/s | 35 m | 1,210 | Endurance E-3120 |
| Pueblo remoto (sin altura) | 8 m/s | 0 m (asumido + aviso) | 1,210 | Endurance E-3120 |

La densidad cae correctamente con la altitud (0,796 en La Paz vs 1,21 a nivel del mar) y la
recomendacion y la energia se ajustan solas: el metodo sirve para cualquier sitio, no solo
Imbabura.

## 18. Ruta física generalizada: diseño por rotor / potencia objetivo (utility-scale)

El motor legado (`disenar`) selecciona la máquina a partir de `POTAUX`, una potencia atada a un
**rotor de referencia fijo pequeño** heredado del artefacto `*100` del KBS de 2000. Por eso para un
sitio excelente como el Parque Eólico Villonaco (12,7 m/s a 2700 m) recomendaba una máquina de
~50 kW, muy por debajo de los GW70/1500 (1,5 MW) reales. El catálogo ya incluía máquinas hasta 6 MW;
el límite era el método de selección, no el catálogo.

Se añadió una **ruta física nueva** (`aerogenerador/dominio/diseno_fisico.py`; en web `disenarPorRotor`/`disenarPorPotencia`
de `motor.js`) **sin tocar** la ruta legada ni sus 16 pruebas golden:

- **Entrada**: diámetro de rotor (modo A) o potencia objetivo (modo B, que elige la máquina del
  catálogo más cercana).
- **Distribución**: Weibull **Rayleigh (k = 2)** por defecto cuando solo se conoce la media (el modo
  tesis `k = 0,94·√V` da k ≈ 3,35 y sobreestima en sitios de viento alto).
  Esta ruta utility-scale conserva k = 2 (validada con la producción real de Villonaco); el resto
  del motor usa el k regional medido (ver «Validación multi-estación e incertidumbre»).
- **Energía anual (AEP)**: integra `P(v)·f(v)` y multiplica por 8760 h. Usa la **curva de potencia
  real** del fabricante cuando existe (escalada por densidad `ρ/1,225`) o un **modelo Cp** analítico
  `P(v) = mín(0,5·ρ·A·v³·Cp, P_nominal)` cuando no hay curva.
- **Factor de pérdidas de parque** (estela + disponibilidad + eléctricas + hielo), típico 15–20 %.

**Validación Villonaco** (11 × GW70/1500, 12,7 m/s, 2700 m, curva representativa, 18 % de pérdidas):
AEP ≈ **5,37 GWh/año por turbina**, factor de planta **40,9 %**, parque ≈ **59,1 GWh/año (16,5 MW)**,
que coincide con la generación real reportada (~59 GWh/año, FP ~41 %). Pruebas en
`tests/test_diseno_fisico.py` (13 casos). La curva del GW70/1500 es **representativa** de la clase 1,5 MW,
no oficial del fabricante.

---

## Validación multi-estación e incertidumbre (2026)

Hasta aquí la validación del viento descansaba en **una sola estación y un solo año** (Miraval,
1999), y la energía se daba como **un solo número**. Esta sección amplía la evidencia con viento
**medido** en varias estaciones y convierte la energía en un **rango P90/P50/P10**.

### Datos

Viento horario medido de **NOAA ISD-Lite** (público, sin clave; bucket `noaa-isd-pds`), 2022-2024.
De 40 estaciones de Ecuador, solo 5 tienen datos útiles. Un año de una estación se usa solo si tiene
al menos la mitad de las horas y **cada hora del día aparece al menos el 15 % de los días**; las
estadísticas (media, k, energía de referencia) se **equilibran por hora**, de modo que cada hora del
día pesa lo mismo.

Por qué importa: el primer filtro («20 horas distintas en el año») aceptaba a Latacunga y Cuenca
aunque les faltaba la noche local, las horas más calmadas, en el 66-80 % de los días. Su media
simple salía inflada un **13,5 %** y un **10,2 %**, y con ella el factor de corrección de la sierra
(1,75 en lugar de 1,63). Ahora Cuenca usa solo 2022 (el único año con noches) y Latacunga 2022-2023,
con la media equilibrada; ERA5 se compara en los mismos años.

```bash
python -m aerogenerador validar-estaciones    # reproduce todo y reescribe datos/evidencia_validacion.csv
```

| Estación | Región | Altitud | Años | V medida (equilibrada) | Sesgo de la media simple | k medido | Medido / ERA5 | Medido / NASA POWER | CV interanual |
|---|---|---|---|---|---|---|---|---|---|
| Quito - Tababela | sierra | 2400 m | 2022-2024 | 2,52 m/s | −0,2 % | 1,35 | 1,60 | 0,72 | 0,9 % |
| Latacunga | sierra | 2806 m | 2022-2023 | 3,49 m/s | +12,2 % | 1,44 | 1,73 | 1,44 | 5,6 % |
| Cuenca | sierra | 2532 m | 2022 | 2,18 m/s | +0,5 % | 1,38 | 1,58 | 0,67 | — |
| Guayaquil | costa | 6 m | 2022-2024 | 3,43 m/s | +0,0 % | 2,31 | 1,54 | 0,93 | 6,2 % |
| Manta | costa | 15 m | 2022-2024 | 3,42 m/s | +0,8 % | 2,17 | 1,23 | 0,81 | 4,1 % |

### Hallazgos

1. **ERA5 subestima el viento en todas las estaciones**, más en la sierra (×1,58–1,73, muy
   homogénea) que en la costa (×1,23–1,54, heterogénea). Coherente con Miraval (×2,74).
2. **NASA POWER no tiene un sesgo consistente** (×0,67–1,44): no sirve para corregir con un factor
   fijo; se muestra solo como referencia.
3. **Suponer Rayleigh (k = 2) es el mayor error del motor en la sierra.** El k medido allí es
   1,35–1,44; con k = 2 la energía (con curvas reales, contra la serie medida equilibrada por hora)
   sale entre **−34 % y −55 %**. En la costa (k ≈ 2,2) sale **+12 % a +15 %**. Con el k medido, el
   error baja a **−8 % … +2 %**. El k de ERA5 apenas ayuda (−46 % … +17 %).
4. La variabilidad interanual del viento medio es moderada: 1–6 %.

### Modelo de incertidumbre (`aerogenerador/dominio/incertidumbre.py`)

- **Corrección del valor central** (decisión del proyecto): viento = ERA5 × factor **regional**
  (sierra 1,63; costa 1,37, medias geométricas) y k **regional** (sierra 1,38; costa 2,24). La
  región se decide por altitud (sierra desde 1500 m). Los valores sin corregir se siguen mostrando.
- **Viento** en escala logarítmica. Una región con 3 estaciones o más usa su propia dispersión
  (sierra); con menos (costa, 2 estaciones) se usa la dispersión de todas las estaciones, que incluye
  las diferencias entre regiones y es más amplia. Se amplía por √(1 + 1/n) para predecir un sitio
  **nuevo**, con cuantil t de Student (hay pocas estaciones).
- La energía se evalúa **en los cuantiles del viento** (la energía crece ~v²–v³, así que el rango es
  asimétrico). Forma k (k ± σk) y curva/densidad (5 %) se suman en cuadratura sobre ln E.
- Con series horarias medidas, el viento solo lleva anemómetro (3 %) y variabilidad interanual.
- La calibración se **lee de la tabla de evidencia**; volver a ejecutar `validar-estaciones`
  recalibra. La web recibe la misma calibración vía `web/datos.js`.

**Validación cruzada dejando una estación fuera** (se calibra con las otras 4 y se predice la quinta
desde ERA5): la energía medida cae dentro de [P90, P10] en **16 de 20** casos estación-turbina. Como
[P90, P10] es un rango del 80 %, eso es justo lo esperable de un modelo bien calibrado. El P50 tiene
un error mediano de **−4 %** (extremos −56 % y +107 %). Los 12 casos de la sierra caen dentro; los
4 que quedan fuera son de Manta, cuyo factor (1,23) está por debajo del de todas las demás
estaciones, así que las restantes no pueden anticiparlo: la costa es heterogénea y solo tiene 2
estaciones.

Historia del modelo, por transparencia: una versión lineal con un factor único cubría 12/20; la
versión regional con datos sin equilibrar llegó a 20/20, pero en parte porque el sesgo diurno de
Latacunga y Cuenca ensanchaba artificialmente todos los rangos. Con los datos equilibrados, una
dispersión agrupada entre regiones volvía a cubrir solo 12/20 (rangos costeros demasiado
estrechos); la regla de «3 estaciones para estimar la dispersión propia» da el 16/20 actual.

### Dónde se aplica

- `python -m aerogenerador clima`: viento corregido con su rango, k regional y energía P90/P50/P10
  de la turbina recomendada.
- Web: «Resolver por coordenadas» usa ERA5 corregido; la energía por curva usa Weibull con k
  regional y muestra P90/P50/P10.
- Asistente (consola y chat): k regional y rango P90–P10.
- **No** se aplica a la ruta utility-scale (Villonaco), que conserva k = 2 porque está validada con
  la producción real del parque.

### Límites

- **Solo 5 estaciones** (3 sierra, 2 costa) y 1-3 años cada una: los factores son evidencia
  regional, no una ley. La costa, con 2 estaciones muy distintas, es la región menos fiable. La
  calibración se hizo en Ecuador; fuera de Ecuador continental la CLI lo advierte.
- Anemómetros de **aeropuerto a 10 m** en terreno relativamente abierto y con poco viento (2,5–4 m/s):
  crestas ventosas como Villonaco pueden tener otro régimen (k más alto).
- El rango es **amplio** (en sitios de poco viento P10/P90 puede superar 5×). Es lo honesto con
  viento de reanálisis; una campaña de medición local en el sitio lo reduce drásticamente.
