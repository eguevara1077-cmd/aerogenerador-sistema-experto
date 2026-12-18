# Diseño de Aerogeneradores — del VP-Expert de 2000 a una reconstrucción ejecutable

Reconstrucción moderna, verificable y multiplataforma del trabajo originalmente titulado
**"Modelo Informático para el Diseño de Aerogeneradores mediante la Simulación y Sistemas
Expertos"** (Universidad Técnica del Norte, Ibarra, Ecuador, **2000**).

> En el año 2000 fue una **tesis de grado**; **hoy es un proyecto de software de código abierto**
> que la reconstruye, valida y moderniza. No es una tesis en curso ni una entrega académica actual.

> **Autor:** Ing. Edwin José Guevara Castillo · **Director:** Ing. Rodrigo Naranjo, MSc ·
> **Codirector:** Ing. José Ortiz Leoro.

---

## Para qué sirve hoy

**Herramienta abierta de pre-dimensionamiento eólico, validada con mediciones en Ecuador.** Con
las coordenadas de un sitio (o su viento medio) estima la altitud, el viento corregido, la
turbina adecuada y la **energía anual como rango P90 / P50 / P10**, en segundos, sin instalar nada.

| Si quieres… | Usa |
|---|---|
| Evaluar rápido un sitio en Ecuador | `python -m aerogenerador clima <lat> <lon>` o la web («Resolver por coordenadas») |
| Simular con tus datos de viento horarios | `python -m aerogenerador simular <tu.csv>` o «Sitio nuevo» en la web |
| Reproducir la tesis de 2000 (experto + simulador) | `python -m aerogenerador experto`, `simular`, `traza` |
| Comprobar la calibración con viento medido | `python -m aerogenerador validar-estaciones` |
| Preguntar en español libre | `python -m aerogenerador asistente` o la pestaña «Asistente IA» |

**Lo que no es:** no reemplaza una campaña de medición en el sitio ni un estudio bancable. Sirve
para descartar o priorizar sitios y dimensionar en primera aproximación; el rango P90–P10 dice
cuánto puede variar la realidad con datos de reanálisis.

## De qué se trata

El proyecto original (año 2000) resolvía dos preguntas sobre el potencial eólico de Imbabura:

1. **¿Qué aerogenerador conviene en un sitio?** → un **sistema experto** en VP-Expert (DOS).
2. **¿Cuánta energía produciría?** → un **simulador** en Visual Basic 6.

Ambas herramientas funcionaban, pero **hoy ya no corren sin emulación** (VP-Expert es de 16 bits;
VB6 + DAO dependen de componentes retirados). Este repositorio es un **proyecto de software** que
**preserva, valida y extiende** aquel trabajo con tecnología vigente, portado a
**Python** y **JavaScript**, con los datos reales rescatados. No es una tesis nueva.

## Qué aporta la reconstrucción

- **Funciona hoy y en cualquier equipo**, con solo la biblioteca estándar de Python (sin `pip`).
- **Datos reales rescatados** de las bases originales (estación Miraval, Ibarra, 1999).
- **Método de energía más riguroso:** usa la **curva de potencia real** del fabricante y corrige
  por **densidad del aire según altitud**. Hallazgo clave: el método original de la tesis
  (potencia nominal × horas útiles) **sobreestima la energía entre 3× y 7×** según la turbina
  (datos reales de Miraval; detalle en `analisis/ANALISIS.md`).
- **Validación honesta** contra medición real: Miraval y **5 estaciones medidas de NOAA** (2022-2024).
  ERA5 subestima siempre el viento (×1,37 costa, ×1,63 sierra) y suponer k = 2 fallaba hasta un 55 %
  en la sierra; el motor corrige ambos y da la energía como **rango P90/P50/P10**, verificado por
  validación cruzada (16 de 20 casos dentro del rango del 80 %, lo esperado).
- **Demostración neuro-simbólica:** un modelo de lenguaje (Claude) entiende la pregunta en
  español libre y el **motor de reglas** hace la física — *el lenguaje lo pone la IA; los números
  y la decisión los pone el motor, que no puede inventar.*
- Generalizado a **cualquier sitio del mundo** (densidad por altitud, Weibull/Rayleigh, AEP).

## Inicio rápido

```bash
cd analisis
python -m aerogenerador --help      # lista de comandos
python -m aerogenerador experto     # diseño por sitio: densidad, Weibull, potencia, turbina
python -m aerogenerador simular     # energía mensual y anual (datos reales de Miraval)
python -m aerogenerador curvas      # energía por curva real (AEP) y factor de planta
python -m aerogenerador asistente   # asistente IA: pregunta en español + motor de reglas
```

Interfaz web (mapa, diseño, catálogo, curvas y chat):

```bash
cd analisis/web
servir.bat                          # Windows: abre http://localhost:8000 con el asistente IA
# cualquier sistema, desde analisis/:
python -m aerogenerador servidor    # y abre http://localhost:8000
```

> El asistente usa Claude si `ANTHROPIC_API_KEY` está configurada; si no, cae a un analizador
> local. La clave nunca se expone al navegador (la usa un servidor puente en Python).

## Documentación

| Documento | Contenido |
|---|---|
| [`analisis/README.md`](analisis/README.md) | Guía de uso completa (CLI, web, datos, pruebas). |
| [`analisis/ANALISIS.md`](analisis/ANALISIS.md) | Análisis técnico del proyecto original y la reconstrucción. |
| [`analisis/INFORME_MODERNIZACION.md`](analisis/INFORME_MODERNIZACION.md) | Informe de modernización y validación, con bibliografía IEEE. |

## Estado

- **Versión 1.0.1** (`python -m aerogenerador --version`). Cambios por versión en [`CHANGELOG.md`](CHANGELOG.md).
- **165 pruebas** automatizadas (más una prueba de la web en Chrome) en verde: motor físico, incertidumbre, validación, diseño por rotor/potencia, **paridad
  Python↔JavaScript** (la web da los mismos números que la CLI), `datos.js` al día con los CSV,
  comandos de la CLI y protección del servidor puente. Ejecutar: `cd analisis && python -m unittest`.
- **Integración continua:** GitHub Actions ejecuta todas las pruebas en Ubuntu y Windows en cada push.
- Código organizado en capas (`dominio/`, `datos/`, `interfaces/`) dentro del paquete
  `analisis/aerogenerador/`; estructura detallada en [`analisis/README.md`](analisis/README.md#estructura).
- Sin dependencias obligatorias fuera de la biblioteca estándar de Python 3.10+.

## Hoja de ruta

1. **Más estaciones medidas.** En NOAA no hay más estaciones de Ecuador con cobertura horaria
   suficiente (revisado en 2026-12: las demás son trihorarias incompletas o solo diurnas). Torres
   anemométricas de INAMHI o de proyectos eólicos reducirían el rango P90–P10, sobre todo en la
   costa (2 estaciones muy distintas), y validarían sitios ventosos de cresta.
2. **Motor único.** Hoy el cálculo existe en Python y en JavaScript, unidos por pruebas de paridad
   a 1e-9. Ejecutar el motor de Python en el navegador (Pyodide) eliminaría la duplicación, a
   cambio de una descarga inicial de ~10 MB y de reescribir la interfaz; se pospone mientras la
   paridad siga garantizada por pruebas.
3. ~~Pruebas de interfaz automatizadas en la CI~~ — hecho: la CI prueba la web en Chrome sin
   conexión a las APIs externas (`analisis/tests/web/probar_web.mjs`).

## Licencia

Ver el archivo [`LICENSE`](LICENSE).

---

*Reconstrucción realizada aproximadamente dos décadas después del trabajo original, con fines de
preservación, validación y extensión.*
