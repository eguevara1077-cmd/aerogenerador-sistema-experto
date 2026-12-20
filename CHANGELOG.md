# Cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/); versiones según
[SemVer](https://semver.org/lang/es/).

## [1.1.0] — 2026-12-20

### Corregido
- **Sesgo diurno en la validación.** Latacunga y Cuenca pasaban el filtro de cobertura pero les
  faltaba la noche (horas calmadas) en el 66-80 % de los días: su media salía inflada un 13,5 % y
  un 10,2 %. Ahora cada hora del día debe aparecer al menos el 15 % de los días de un año, y la
  media, el k y la energía de referencia se equilibran por hora. ERA5 se compara en los mismos años.
- Una estación con un solo año útil (Cuenca) entraba en la calibración con variabilidad interanual 0
  en vez de desconocida: ahora queda vacía y no cuenta en la mediana (4,8 % en lugar de 4,1 %).

### Cambiado
- Recalibración con los datos equilibrados: factor de ERA5 sierra 1,63 (antes 1,75) y costa 1,37;
  k sierra 1,38 (antes 1,49) y costa 2,24.
- Una región necesita 3 estaciones para usar su propia dispersión; con menos (la costa) se usa la
  de todas las estaciones. Validación cruzada: 16 de 20 casos dentro del rango del 80 % [P90, P10],
  lo esperable (antes 20/20, en parte por el sesgo).

### Añadido
- Pruebas de la interfaz web en Chrome dentro de la CI, con las peticiones externas bloqueadas
  (`analisis/tests/web/probar_web.mjs`).

## [1.0.1] — 2026-12-18

### Corregido
- `validar-estaciones` fallaba (`StatisticsError`) si solo se validaba una estación, en vez de
  informar la corrida incompleta.
- `escribir_csv` fijaba su destino al definirse la función: redirigirlo (por ejemplo, en pruebas)
  no evitaba escribir sobre la tabla de evidencia real.

### Pruebas
- La prueba de cancelación de ERA5 espera a que terminen los hilos en vez de dormir un tiempo fijo
  (detecta la regresión de forma determinista).
- Prueba de punta a punta de `validar-estaciones`: código de salida y escritura de la tabla en
  corridas completas, parciales, con `--sin-csv` y con una sola estación.

## [1.0.0] — 2026-12-18

Primera versión estable: reconstrucción verificable de la tesis de 2000, convertida en una
herramienta de pre-dimensionamiento eólico **validada con mediciones** y con **incertidumbre**.

### Añadido
- **Validación multi-estación** con viento medido de NOAA ISD-Lite (2022-2024) en Quito,
  Latacunga, Cuenca, Guayaquil y Manta: `python -m aerogenerador validar-estaciones`, con la
  evidencia en `datos/evidencia_validacion.csv`.
- **Modelo de incertidumbre** (`dominio/incertidumbre.py`): viento de ERA5 corregido por factor
  regional (sierra 1,75; costa 1,38), Weibull con k regional (sierra 1,49; costa 2,25) y energía
  como **P90 / P50 / P10**. Validación cruzada: 20 de 20 casos dentro del rango, P50 con +2 % de
  error mediano.
- Rango de energía en `clima`, en la web (energía por curva y «Resolver por coordenadas») y en el
  asistente (consola y chat).
- **CLI única** `python -m aerogenerador <comando>` con `--help` y `--version`.
- Generador de `web/datos.js` desde `datos/*.csv` (`generar-datos-js`, con `--check`).
- **Pruebas de paridad** Python↔JavaScript (motor, simulador e incertidumbre, a 1e-9).
- **CI** en GitHub Actions (Ubuntu y Windows, Python 3.10 y 3.12), acciones fijadas por hash y
  Dependabot para mantenerlas al día.

### Cambiado
- Código reorganizado en el paquete `analisis/aerogenerador/` con capas `dominio/`, `datos/`,
  `interfaces/` y `herramientas/`; pruebas en `analisis/tests/`. **Los scripts sueltos se
  reemplazan por comandos** (`python simulador.py` → `python -m aerogenerador simular`).
- Con solo el viento medio, el motor usa el **k regional medido** en vez de Rayleigh (k = 2), que
  subestimaba la energía 21-52 % en la sierra. La ruta utility-scale (Villonaco) conserva k = 2.
- La energía teórica del simulador usa la potencia de la **turbina recomendada** (igual que la
  web): Miraval pasa de 42 319 a 29 535 kWh.
- ERA5 se consulta **un año por petición, en paralelo** (máximo 4): un punto nuevo tarda ~20 s
  en vez de 3-5 minutos.
- `validar-estaciones`: una corrida con estaciones faltantes **nunca reescribe la calibración** y
  termina con código 1, también con `--sin-csv` (que solo informa y nunca escribe).

### Corregido
- La web ignoraba la velocidad de arranque del catálogo en el modelo Cp.
- La web usaba un K distinto al de Python para Miraval.
- `clima` y `validar-miraval` fallaban siempre con sitios nuevos (tiempo de espera de ERA5).
- `datos.js` difería entre Python 3.10 y 3.12 (suma de decimales): ahora con `math.fsum`.
- Vista móvil: latitud y longitud cortadas.
- Documentación: el factor de sobreestimación del método original no coincidía entre documentos.

### Seguridad
- El servidor puente solo atiende al propio sitio (`Host`, `Origin`, `Content-Type`, 8 KB): otra
  página abierta en el navegador ya no puede gastar la clave del LLM.
- La respuesta del LLM se valida (tipos y rangos físicos) antes de llegar al motor.
- El texto externo se escapa antes de insertarse con `innerHTML`.

## [0.1.0] — 2026-12-13

- Reconstrucción ejecutable inicial (Python + JavaScript) del sistema experto (VP-Expert) y del
  simulador (VB6) de la tesis de 2000, con datos reales de Miraval, curvas de potencia reales,
  interfaz web y asistente IA.

[1.1.0]: https://github.com/eguevara1077-cmd/aerogenerador-sistema-experto/releases/tag/v1.1.0
[1.0.1]: https://github.com/eguevara1077-cmd/aerogenerador-sistema-experto/releases/tag/v1.0.1
[1.0.0]: https://github.com/eguevara1077-cmd/aerogenerador-sistema-experto/releases/tag/v1.0.0
[0.1.0]: https://github.com/eguevara1077-cmd/aerogenerador-sistema-experto/commit/3c98326
