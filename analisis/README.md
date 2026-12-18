# Diseño de aerogeneradores — reconstrucción ejecutable

Reconstrucción moderna y verificable del *"Modelo Informático para el Diseño de Aerogeneradores
mediante la Simulación y Sistemas Expertos"* (tesis UTN, Ibarra, 2000). El sistema original
(VP-Expert en DOS + Visual Basic 6) ya no corre sin emulación; aquí está portado a **Python** y
**JavaScript**, con los datos reales rescatados y un método de energía por curva de potencia real.

Sirve para **cualquier sitio del mundo**: calcula densidad del aire por altitud, distribución de
viento (Weibull/Rayleigh), potencia y energía anual, y recomienda un aerogenerador comercial.

> Documentación completa del análisis técnico: [`ANALISIS.md`](ANALISIS.md).
> Informe de modernización (con bibliografía IEEE): [`INFORME_MODERNIZACION.md`](INFORME_MODERNIZACION.md).

---

## Requisitos

- **Python 3.10+** (solo biblioteca estándar; no hace falta `pip install`).
- *(Opcional)* un **LLM** para el asistente en lenguaje natural. Recomendado: **Claude**, con
  `ANTHROPIC_API_KEY`. Alternativas: `OPENAI_API_KEY` (OpenAI) u **Ollama** local, gratis y sin
  clave (https://ollama.com → `ollama pull qwen2.5:3b` y `OLLAMA_MODEL`). Sin ninguno, el
  asistente usa una capa simulada.
- *(Opcional)* **Node.js** para la prueba de paridad Python↔JavaScript (`tests/test_paridad_js.py`).
- *(Opcional)* **rasterio** (`pip install rasterio`) solo para el comando `gwa` (Global Wind Atlas).

---

## Uso rápido (línea de comandos)

Todo se ejecuta con un único punto de entrada, desde la carpeta `analisis`:

```bash
cd analisis

python -m aerogenerador --help                  # lista de comandos
python -m aerogenerador experto                 # diseño por sitio: densidad, K, C, potencia y turbina
python -m aerogenerador experto 7 12 2500       # un sitio concreto: viento (m/s), temp (°C), altitud (m)
python -m aerogenerador simular                 # energía mensual y anual con los datos reales de Miraval
python -m aerogenerador curvas                  # energía anual (AEP) por curva real y factor de planta
python -m aerogenerador villonaco               # ruta física por rotor, validada con Villonaco
python -m aerogenerador asistente               # asistente IA: pregunta en español libre + reglas
python -m aerogenerador asistente "¿qué turbina para Otavalo con 5 m/s?"
python -m aerogenerador traza 7 12 2500         # traza regla por regla del sistema experto
```

Cada comando tiene su ayuda: `python -m aerogenerador <comando> -h`.

### Simular otra estación

`simular` acepta cualquier serie de viento con el mismo esquema de columnas:

```bash
python -m aerogenerador simular <ruta_csv_estacion> [altura_m]
python -m aerogenerador simular datos/estacion_ejemplo.csv 2000
```

El CSV debe tener, por fila horaria, al menos: `mes, velocidad` (opcionalmente `temperatura`,
`direccion`, `fecha`, `hora`). Columnas extra se ignoran. Hay un ejemplo listo en
`datos/estacion_ejemplo.csv` (en la web, el botón «Descarga un CSV de ejemplo» genera uno igual).

### Resolver un sitio por coordenadas (lat/lon)

Con latitud y longitud se obtiene el sitio con **dos fuentes gratuitas e independientes**, para
hacer visible la incertidumbre del viento:

- **Altitud** exacta del punto (Open-Meteo).
- **ERA5** (Open-Meteo archive): reanalisis horario **multi-anio** (3 años), viento a 10 m y 100 m.
- **NASA POWER**: climatología de **~25 años** (MERRA-2), viento a 10 m y 50 m.

En cada fuente, la **cizalladura (α) se mide entre sus dos alturas** (no es un valor fijo) y el
viento se extrapola a la altura de buje con la ley de potencia. Se muestran ambas estimaciones y
su **rango** como medida de incertidumbre.

```bash
python -m aerogenerador clima <lat> <lon> [altura_buje_m]
python -m aerogenerador clima 0.2333 -78.2667     # Otavalo (buje 30 m)
python -m aerogenerador clima -53.16 -70.92 50    # Punta Arenas (buje 50 m)
```

En la web, los campos **Latitud/Longitud** + botón **«Resolver por coordenadas»** rellenan altura,
temperatura y viento (**ERA5 corregido** por el factor regional validado; ver más abajo). Requiere **internet** y abrir la página vía
`http://localhost:8000` (no `file://`).

#### Validación contra medición real

```bash
python -m aerogenerador validar-miraval
```

Compara ambas fuentes contra la única serie medida (estación Miraval, 1999, **4,56 m/s**) y calcula
el **factor de corrección** de cada una. Resultado en la sierra ecuatoriana: **ERA5 subestima ×~2,7**
y **NASA POWER ×~1,8**.

> **Nota honesta:** ERA5 (~25 km) y NASA POWER (~55 km) son reanalisis de malla gruesa y
> **subestiman** el viento en terreno complejo frente a una medición local. La altitud sí es
> precisa. Para un estudio serio, valida con datos medidos en el sitio.

#### Validación multi-estación e incertidumbre (P90/P50/P10)

```bash
python -m aerogenerador validar-estaciones   # viento medido NOAA en 5 estaciones de Ecuador (internet)
```

Compara el viento **medido** (2022-2024) de Quito, Latacunga, Cuenca, Guayaquil y Manta con ERA5
y NASA POWER, y guarda la evidencia en `datos/evidencia_validacion.csv`. Resultado: **ERA5
subestima siempre** (sierra ×1,63, costa ×1,37), NASA POWER no tiene un sesgo consistente y el
k medido es ~1,4 en la sierra (Rayleigh k = 2 subestimaba la energía 34-55 %). Las estadísticas se
equilibran por hora del día: dos estaciones casi no medían de noche y su media salía inflada.

Con esa calibración, `clima` y la web **corrigen** el viento de ERA5, usan el k regional y dan la
energía como **P90 / P50 / P10** (P90: se supera con 90 % de probabilidad). En validación cruzada
dejando una estación fuera, la energía medida cayó dentro de [P90, P10] (rango del 80 %) en 16 de
20 casos, lo esperable; los 4 fallos son de Manta, la estación costera atípica.
Detalle y límites en [`ANALISIS.md`](ANALISIS.md#validación-multi-estación-e-incertidumbre-2026).

#### Fuente de alta resolución: Global Wind Atlas (250 m, opcional)

El comando `gwa` añade el **Global Wind Atlas v4** (250 m), de mucha mayor resolución que los
reanalisis. Descarga el GeoTIFF del país (cache en `datos/gwa_cache/`, ~20 MB por altura) y
muestrea el punto. **Dependencia opcional:** `rasterio` (lee el GeoTIFF ZSTD). El resto del
proyecto sigue siendo solo-stdlib; si `rasterio` no esta instalado, `gwa` avisa y no
rompe nada.

```bash
pip install rasterio                            # solo para esta funcion
python -m aerogenerador gwa <lat> <lon> <ISO3> [buje_m]
python -m aerogenerador gwa 0.2333 -78.2667 ECU 30   # Otavalo (buje 30 m)
```

URL de descarga (sin clave): `https://globalwindatlas.info/api/gis/country/<ISO3>/wind-speed/<altura>`
(alturas 10/50/100/150/200 m; redirige al CDN). Solo CLI de Python: la web no puede leer GeoTIFF
en el navegador.

> **Hallazgo honesto:** en el punto de Miraval, GWA da ~1,75 m/s a 10 m, **tambien muy por debajo**
> de los 4,56 m/s medidos. Ni la resolución de 250 m cierra la brecha: la estación esta en un
> **micrositio** mas ventoso que el promedio de la celda. Leccion: mas resolución ayuda, pero **no
> reemplaza la medición in situ**. (En Otavalo, GWA 2,90 m/s queda entre ERA5 2,08 y NASA POWER 4,02.)

> **Sobre las fuentes de viento:** NASA POWER sustituye al Global Wind Atlas como «segunda fuente»
> porque este último no es accesible por punto de forma gratuita (ver arriba). NASA POWER es
> independiente de ERA5 (usa MERRA-2) y, en esta región, se acerca más a la medición.

### Asistente en lenguaje natural (opcional, con LLM real)

```bash
# Windows PowerShell — con Claude (recomendado)
$env:ANTHROPIC_API_KEY = "sk-ant-..."     # una sola vez con setx para dejarla permanente
python -m aerogenerador asistente

# alternativa: Ollama local
$env:OLLAMA_MODEL = "qwen2.5:3b"
python -m aerogenerador asistente
```

Qué LLM se usa: si defines `OLLAMA_MODEL`, se usa Ollama (es una elección explícita); si no,
**Anthropic** (`ANTHROPIC_API_KEY`) → **OpenAI** (`OPENAI_API_KEY`) → capa simulada (fallback,
sin configurar nada). La respuesta del modelo se valida (tipos y rangos físicos) antes de llegar
al motor. La física siempre
la hace el motor de reglas: el modelo entiende la pregunta pero **no inventa** los números.
El modelo Anthropic por defecto es `claude-haiku-5-5` (ligero y económico).

---

## Interfaz web

Aplicación de una sola página con mapa, diseño por sitio, catálogo, curvas y asistente.

- **Doble clic** en `web/index.html`: funciona todo salvo el LLM (por la política `file://`).
- **Con asistente LLM / "Resolver altitud"**: sírvela con el servidor puente, que llama al LLM
  server-side (la clave nunca llega al navegador):

```bash
cd web
servir.bat                 # Windows: abre http://localhost:8000 con el asistente IA
# equivalente multiplataforma (desde la carpeta analisis):
python -m aerogenerador servidor 8000
```

El chat del navegador usa el mismo LLM que el comando `asistente` (Claude si `ANTHROPIC_API_KEY`
está configurada). Si el servidor no tiene LLM, el chat cae a un analizador local simple.

El servidor solo escucha en `127.0.0.1` y solo atiende el API a páginas servidas por él mismo:
rechaza otros `Host`/`Origin`, peticiones que no sean `application/json` y cuerpos de más de
8 KB. Así ninguna otra página abierta en el navegador puede gastar tu clave de API.

Escribe el **nombre de un sitio** (p. ej. *La Paz*, *Madrid*) y el botón **"Resolver altitud"** la
rellena: primero con un gazetteer local instantáneo y, si no, con el LLM. La altura siempre es
editable.

---

## Pruebas

133 pruebas, sin dependencias fuera de la biblioteca estándar (las que usan internet se simulan):

```bash
cd analisis
python -m unittest -v          # descubre y ejecuta todo tests/
```

| Archivo (`tests/`) | Qué fija |
|---|---|
| `test_motor.py` | Valores ya verificados (densidad, Weibull, potencia, selección de turbina, AEP, simulador) e invariantes físicos. |
| `test_diseno_fisico.py` | Ruta por rotor / potencia objetivo, incluido Villonaco. |
| `test_paridad_js.py` | Que `web/motor.js` y `web/datos.js` den **los mismos números** que el motor Python. Requiere **Node.js**; sin él, se omite. |
| `test_servidor_web.py` | Protección del servidor puente y validación de la respuesta del LLM (sin red ni clave). |
| `test_cli.py` | Cada comando de `python -m aerogenerador` y los datos inyectables del dominio. |
| `test_clima.py` | ERA5 por año en paralelo, con API simulada (sin red). |
| `test_estaciones.py` | Lectura de NOAA ISD-Lite, filtro de cobertura y caché. |
| `test_validar_estaciones.py` | Validación multi-estación y verificación cruzada, con series sintéticas. |
| `test_incertidumbre.py` | Calibración, corrección regional y rango P90/P50/P10. |
| `test_datos_js.py` | Que `web/datos.js` esté al día con `datos/*.csv` (si falla: `python -m aerogenerador generar-datos-js`). |

Si cambias una fórmula en Python, cámbiala también en `web/motor.js`: `test_paridad_js.py` falla
si las dos versiones se separan. Si cambias un CSV de `datos/`, regenera `web/datos.js` con
`python -m aerogenerador generar-datos-js`. GitHub Actions ejecuta todas las pruebas en cada push
(`.github/workflows/pruebas.yml`).

---

## Estructura

```
analisis/
├── aerogenerador/                 Paquete Python  (python -m aerogenerador <comando>)
│   ├── __main__.py                Punto de entrada de la CLI
│   ├── rutas.py                   Ubicación de datos/ y web/
│   ├── dominio/                   Física y reglas; no lee archivos al importarse
│   │   ├── experto.py             Sistema experto (densidad, Weibull, potencia, 51 rangos, selección)
│   │   ├── curvas.py              Energía por curva de potencia real + corrección de densidad
│   │   ├── diseno_fisico.py       Diseño por diámetro de rotor / potencia objetivo (utility-scale)
│   │   ├── simulador.py           Energía mensual/anual (cálculo puro + lectura de una estación)
│   │   └── incertidumbre.py       Corrección regional de ERA5, k regional y rango P90/P50/P10
│   ├── datos/                     Acceso a datos
│   │   ├── locales.py             Lectura (con caché) de los CSV: densidad, catálogo, curvas, Miraval
│   │   ├── clima_sitio.py         Sitio por coordenadas: Open-Meteo, ERA5 y NASA POWER
│   │   ├── clima_gwa.py           Global Wind Atlas 250 m (opcional: rasterio)
│   │   └── estaciones_noaa.py     Viento horario medido de NOAA ISD-Lite (validación)
│   ├── interfaces/                Lo que usa la persona
│   │   ├── cli.py                 Comandos e impresión de resultados
│   │   ├── asistente.py           Asistente neuro-simbólico (lenguaje + reglas)
│   │   ├── llm.py                 Cliente LLM (Anthropic / OpenAI / Ollama) con validación
│   │   └── servidor_web.py        Servidor puente: sirve web/ y llama al LLM server-side
│   └── herramientas/              Mantenimiento: generar_datos_js, traza, validar_miraval,
│                                  validar_estaciones, poc_villonaco (histórico), export_mdb.ps1
├── tests/                         Pruebas automatizadas (python -m unittest)
├── datos/                         Catálogo, tabla de densidad, datos reales Miraval, curvas de potencia
├── tesis_texto/                   Cuerpo de la tesis (cap. 1-4) transcrito a Markdown desde los .doc
└── web/                           Interfaz web (index.html, app.js, motor.js, datos.js generado, servir.bat)
```

Dependencias entre capas: `interfaces → dominio → datos.locales`. El dominio recibe los datos de
referencia como argumento opcional (`densidad(..., tabla=)`, `seleccionar_aerogenerador(..., catalogo=)`,
`simular_lecturas(...)`); si no se pasan, los lee una sola vez de `datos/locales.py`.

---

## De dónde salen los números (resumen)

- **Densidad** del aire: tabla real `DENSID.DBF` interpolada por altura y temperatura (o
  correlación barométrica `ρ = P/(R·T)` fuera de la tabla).
- **Distribución de viento**: Weibull; con solo la velocidad media se usa el **k regional medido**
  (sierra 1,38; costa 2,24) en vez de Rayleigh (k = 2), que fallaba hasta un 55 % en la sierra.
- **Potencia**: integración de `½·ρ·v³·pdf(v)` (método del trapecio), mapeada a potencia comercial.
- **Energía real**: suma hora a hora de la curva del fabricante, corregida por densidad
  (IEC 61400-12 simplificado: `P_sitio = P_curva × ρ_sitio/1,225`). El método nominal × horas
  **sobreestima** la energía entre 3× y 7× según la turbina; por eso la curva real es el método correcto.

> Datos reales disponibles: estación **Miraval (Ibarra), año 1999**, 8.760 lecturas horarias
> (viento medio 4,56 m/s). No existen más estaciones/años en las bases originales.

---

## Diseño de parques utility-scale (por rotor / potencia objetivo)

Además de la ruta experta legada, el motor permite dimensionar por **diámetro de rotor** o por
**potencia objetivo** y estima la energía anual con la curva real del fabricante (o un modelo Cp si
no hay curva), con factor de pérdidas de parque. Reproduce casos reales:

```bash
python -m aerogenerador villonaco                # valida el Parque Eólico Villonaco (11 x GW70/1500)
python -m unittest tests.test_diseno_fisico -v
```

En la web, la pestaña **Diseño** incluye el panel «Parque / utility-scale» con los botones
«Por potencia objetivo» y «Por diámetro de rotor». Villonaco (12,7 m/s, 2700 m, 11×1,5 MW, 18 %
de pérdidas) → ~59 GWh/año, factor de planta ~41 %, coincidiendo con el dato real publicado.
