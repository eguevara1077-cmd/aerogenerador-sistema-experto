# Informe técnico — Modernización y validación del modelo informático de diseño de aerogeneradores (2000 → hoy)

> Revisión retrospectiva del proyecto desarrollado en la tesis *"Modelo Informático para el
> Diseño de Aerogeneradores mediante la Simulación y Sistemas Expertos"* (Universidad Técnica
> del Norte, Ibarra, 2000), realizada aproximadamente dos décadas después desde una perspectiva
> profesional actual, con fines de preservación, validación y extensión del trabajo.
> Autor: Ing. Edwin J. Guevara C. (autor del proyecto original). Reconstrucción y validación
> técnica a partir de la revisión completa del código fuente y los datos originales.

---

## 1. Introducción

Dos décadas después de su desarrollo, este informe retoma el modelo informático de 2000 desde
una perspectiva profesional actual: no para completar un trabajo académico, sino para
**preservarlo, validarlo y extenderlo** con tecnología vigente, y para contrastar su enfoque con
el estado del arte de hoy.

El sistema original se construyó con dos tecnologías de su época: un **sistema
experto en VP-Expert** (DOS, 16 bits) para decidir *qué* aerogenerador conviene en un sitio, y
un **simulador en Visual Basic 6** (con acceso a datos DAO/JET) para estimar *cuánta* energía
produciría. Ambas herramientas resolvían bien el problema, pero hoy **ya no se ejecutan sin
emulación**: VP-Expert no corre en sistemas de 64 bits y VB6 + DAO 3.51 dependen de componentes
retirados.

Este capítulo documenta la **modernización** del modelo: una reconstrucción fiel, verificable y
multiplataforma del motor de cálculo, la recuperación de los datos reales medidos, la
actualización del catálogo de equipos, la incorporación de un método de energía más riguroso
(curva de potencia real) y una demostración de cómo la **inteligencia artificial actual** (un
modelo de lenguaje) se integra con el sistema experto sin reemplazar su rigor físico. El
objetivo no es cambiar la tesis, sino **preservarla y validarla** con herramientas vigentes.

---

## 2. Diagnóstico del sistema original

### 2.1 Arquitectura

```
Datos anemométricos (.DBF/.MDB) ─► Simulador VB6 (prosistema.exe)
   + Mapa de Imbabura                 │
                                      ├─► invoca ─► Sistema experto (aer6.kbs, VP-Expert)
                                      │              entra:  V, T, altura
                                      │              calcula: densidad, Weibull(K,C),
                                      │                       potencia (integración)
                                      │              devuelve: potencia nominal + modelo real
                                      └─► energía = horas_hábiles(V≥3) × potencia nominal
```

El experto encadena reglas `WHENEVER`: aproxima la función Gamma con un polinomio, obtiene el
factor de escala **C** de Weibull [1] a partir de la velocidad media, integra la densidad de
potencia `P(v) = ½·ρ·v³·pdf(v)` por el método del trapecio (v = 0…20 m/s) y mapea el resultado a
la **potencia comercial estándar** más cercana mediante una tabla de 51 rangos. El simulador
recorre los doce meses y acumula la energía.

### 2.2 Limitaciones detectadas

- **Rutas absolutas rígidas** en el código del experto (`C:\vpexpert\tesis\…`): solo funciona
  con esa instalación concreta.
- **Código repetido**: el simulador duplica el mismo bloque doce veces, uno por mes, en lugar de
  iterar sobre un arreglo.
- **Bug latente de energía**: en cada mes la energía se asignaba dos veces seguidas (una
  división por 10000 e inmediatamente otra por 1000); la primera asignación nunca tenía efecto.
- **Tabla de curvas de potencia vacía**: la base `GENERADO.MDB` preveía una tabla `curpot` con
  curvas reales de potencia, pero **quedó sin cargar**; por eso el programa solo podía estimar la
  energía con *potencia nominal × horas*, método que —como se demuestra más adelante—
  sobreestima la producción real.
- **Tecnología obsoleta**: VP-Expert y VB6/DAO no corren en equipos actuales.

---

## 3. Objetivos de la modernización

1. **Reconstruir** el motor del experto y el simulador en tecnología vigente, con resultados
   **idénticos** al original (ingeniería inversa fiel, no reinterpretación).
2. **Recuperar** los datos reales medidos (estación Miraval, 1999) que estaban atrapados en
   formatos antiguos.
3. **Actualizar** el catálogo de aerogeneradores a modelos comerciales actuales.
4. **Rigorizar** el cálculo de energía con el método de **curva de potencia real**, cerrando el
   hueco que dejó la tabla `curpot` vacía.
5. **Generalizar** la herramienta para que sirva a **cualquier sitio del mundo**, no solo a
   Imbabura.
6. **Demostrar** la integración con IA actual (modelo de lenguaje) manteniendo la física
   verificable del sistema experto.

---

## 4. Metodología de reconstrucción

La reconstrucción siguió un principio de **fidelidad verificable**: cada fórmula se transcribió
desde el código fuente original (`aer6.kbs`, `Formsimulacion.frm`, `funciones.bas`) y se
comprobó que los resultados coincidieran. Donde el original leía un dato de una tabla
(por ejemplo, la densidad del aire desde `densid.dbf`), la reconstrucción conserva **la misma
tabla** migrada a CSV y la interpola igual, en lugar de sustituirla por una fórmula distinta.

El motor se portó dos veces —a **Python** y a **JavaScript**— y ambos se contrastaron entre sí y
contra los datos reales, de modo que cualquier divergencia señalara un error de transcripción.

---

## 5. Resultados de la modernización

### 5.1 Motor del experto reconstruido

`aerogenerador/dominio/experto.py` reproduce el núcleo del experto: densidad del aire (tabla real
interpolada por altura y temperatura), factores de Weibull **K** y **C**, integración de la
densidad de potencia y selección del aerogenerador real desde el catálogo. Resultados de prueba
para sitios de Imbabura (2200–2800 m):

| Sitio | V (m/s) | T (°C) | alt (m) | ρ (kg/m³) | K | C | kW teór. | kW comercial |
|---|---|---|---|---|---|---|---|---|
| Bajo viento | 4 | 14 | 2200 | 0,947 | 1,88 | 4,51 | 5,76 | 4,76 |
| Medio | 7 | 12 | 2500 | 0,920 | 2,49 | 7,89 | 29,28 | 19,28 |
| Alto viento | 10 | 10 | 2800 | 0,894 | 2,97 | 11,21 | 60,45 | 50,45 |

Los valores son físicamente coherentes: densidad reducida por la altitud, K de Weibull en el
rango esperado y potencia creciendo con el cubo del viento (límite de Betz [2]).

### 5.2 Migración de los datos reales

- Las tablas `.DBF` del experto (`datosaer`, `densid`, `valpot`) se migraron a CSV.
- La base `MIRAVAL.MDB` (Access 97 / JET3) se exportó con el proveedor **Jet 4.0 de 32 bits** vía
  PowerShell (`aerogenerador/herramientas/export_mdb.ps1`), ya que los proveedores modernos rechazan el formato antiguo.
  Resultado: **8.760 lecturas horarias reales del año 1999** (viento medio anual **4,56 m/s**,
  temperatura media **13,7 °C**).
- La base `GENERADO.MDB` (44 MB) contiene un catálogo histórico enriquecido (`genedat`, 47 filas)
  y la tabla de curvas `curpot` **vacía**. Se confirmó un hallazgo importante: los `.MDB` solo
  contienen la estación **Miraval (1999)**; no existen más estaciones ni años que integrar.

### 5.3 Catálogo de equipos actualizado

El catálogo histórico se complementó con **modelos comerciales actuales** (de 0,4 kW a varios MW)
con fabricante y fuente citada: Primus Air 40, Kingspan KW2.5, Britwind H5, Bergey Excel 10/15,
Endurance E-3120, Northern Power, Vestas V27/V150, EWT, Enercon, Nordex, entre otros. El motor
usa automáticamente este catálogo actualizado cuando está disponible.

### 5.4 Energía por curva de potencia real (cierre de `curpot`)

Se cerró el hueco que dejó la tabla vacía. Se incorporaron **curvas de potencia reales** de
fabricante (archivo NREL *turbine-models* [4] y hojas de especificación), se interpola la
potencia hora a hora según la velocidad medida y se corrige por la densidad de altitud con el
escalado IEC 61400-12 [3] simplificado `P_sitio = P_curva × (ρ_sitio / 1,225)`. También se calcula el
**factor de planta** = AEP / (nominal × 8760 h).

**Conclusión clave:** el método original (*potencia nominal × horas hábiles*) **sobreestima la
energía real entre 3× y 5× frente a la curva a nivel del mar, y entre 4× y 7× con la corrección por altitud de Miraval** (hasta 8× y 11× en la microturbina SWIFT), porque una turbina solo entrega su potencia nominal cerca de la
velocidad nominal, no en todo el rango útil. La curva de potencia real es el método correcto, y
la herramienta muestra ambas estimaciones lado a lado para hacer visible esa diferencia.

### 5.5 Interfaz web

Se construyó una aplicación web de una sola página, **sin servidor obligatorio**, con el motor
del experto y el simulador portados a JavaScript. Ofrece: diseño por sitio (con entrada de
viento, temperatura y altura), selección manual de turbina para comparar modelos, gráfico de
curva de potencia corregida por altitud, energía mensual y anual, catálogo navegable y una
sección de método con las fuentes.

### 5.6 Generalización a cualquier sitio del mundo

El motor físico siempre fue **agnóstico del sitio** (calcula densidad, Weibull, potencia y
energía para cualquier altitud y viento). La dependencia de Imbabura estaba solo en la "piel":
los textos de la interfaz y el conocimiento geográfico de los nombres de lugar. Se generalizó:

- La interfaz y la capa de lenguaje aceptan **cualquier sitio del mundo**; Imbabura/Miraval
  quedan como el **ejemplo con datos reales medidos**.
- Un campo **"Nombre del sitio"** resuelve la altitud automáticamente: primero con un pequeño
  gazetteer local (instantáneo, sin conexión) y, si el sitio no está en él, con el modelo de
  lenguaje, que infiere la altitud real del lugar. Cuando no es posible, pide la altura a mano.

Verificación (densidad cayendo correctamente con la altitud):

| Sitio | V (m/s) | altitud | ρ (kg/m³) | recomendación |
|---|---|---|---|---|
| Otavalo (Imbabura) | 5 | 2550 m | 0,905 | Bergey Excel 10 |
| La Paz (Bolivia) | 7 | 3640 m | 0,796 | Bergey Excel 15 (AEP ≈ 37,7 MWh) |
| Sitio costero | 9 | 20 m | 1,198 | Endurance E-3120 |

La resolución de altitud por nombre se probó además con ciudades fuera del gazetteer local:
por ejemplo Denver (EE. UU.) se resolvió a 1610 m, inferida por el modelo de lenguaje (ver 5.7).

### 5.7 Demostración neuro-simbólica (IA actual + sistema experto)

Para enlazar la tesis con la inteligencia artificial de hoy, se añadió una demostración que
combina las **dos ramas de la IA**:

- **Capa neuronal (el lenguaje):** un modelo de lenguaje (vía API como Claude, o en local con
  Ollama) entiende una pregunta en español libre y extrae los parámetros
  `{viento, temperatura, altitud, intención}`.
- **Capa simbólica (la verdad):** el sistema experto reconstruido + las curvas reales hacen la
  física, que es determinista, explicable y **no puede inventarse**.

La clave pedagógica: *el lenguaje lo pone el modelo neuronal; los números y la decisión los pone
el motor de reglas.* La respuesta en lenguaje natural queda **aterrizada** (grounded) en el
cálculo real. Ejemplo de respuesta generada para La Paz (7 m/s, 3640 m):

> «Se recomienda un Bergey Excel 15 de 15,6 kW, de 3 palas y rotor 9,6 m. A esa altitud el aire
> es 35 % menos denso que a nivel del mar (densidad 0,796 kg/m³), por eso la potencia
> aprovechable baja. Energía anual por la curva real: 37.701 kWh/año (factor de planta 28 %). El
> método original de la tesis habría dado ~118.307 kWh/año, es decir 3,1× más: sobreestima.»

**Nota sobre la precisión.** La exactitud de la capa neuronal depende del modelo empleado. Con
un modelo local pequeño (`qwen2.5:3b`) la inferencia de altitud acierta en la mayoría de ciudades
conocidas (p. ej. Denver, 1610 m), pero puede equivocarse en sitios menos frecuentes: en una
prueba asignó 3640 m a Katmandú, cuya altitud real es ~1400 m. Por eso la altitud **siempre es
editable**, y un modelo mayor o una base de datos geográfica reducen el error. Esto no afecta a la
capa simbólica: la física se calcula igual con la altitud que finalmente se use.

En conjunto, la arquitectura de la tesis (separar lenguaje/decisión de cálculo/verdad) **es
compatible con** el diseño neuro-simbólico que hoy se considera buena práctica para usar modelos
de lenguaje de forma confiable.

---

## 6. Validación y consistencia

- **Motor Python ↔ motor JavaScript:** reproducen los mismos resultados (densidad, K, C y
  potencia idénticas; diferencias de energía por debajo del 1 %, atribuibles a la discretización
  del histograma). Una divergencia habría delatado un error de transcripción.
- **Contra datos reales:** con las 8.760 lecturas de Miraval (1999) la energía anual simulada es
  coherente con la velocidad media medida (4,56 m/s) y el aerogenerador asignado.
- **Física:** la densidad disminuye monótonamente con la altitud (1,21 a nivel del mar → 0,796 a
  3640 m), K de Weibull permanece en rango y la potencia escala con el cubo del viento.
- **Contra un parque real (Villonaco):** la ruta física generalizada (diseño por rotor / potencia
  objetivo) reproduce el Parque Eólico Villonaco (11 × GW70/1500 = 16,5 MW, 12,7 m/s a 2700 msnm):
  con la curva de potencia de la clase 1,5 MW, Weibull Rayleigh y un 18 % de pérdidas de parque
  resulta en **~59,1 GWh/año (factor de planta 40,9 %)**, coincidente con la generación real
  reportada (~59 GWh/año, FP ~41 %). El motor legado, atado a un rotor de referencia fijo, solo
  recomendaba una máquina de ~50 kW; la ruta nueva acepta diámetro de rotor y potencia objetivo y
  cierra esa limitación (13 pruebas en `tests/test_diseno_fisico.py`). La curva del GW70/1500 es
  representativa de su clase, no oficial del fabricante.

---

## 7. Hallazgos y correcciones

1. **Bug de energía corregido:** la doble asignación mensual del simulador original se resolvió;
   la energía se calcula una sola vez, de forma consistente, en kWh.
2. **Tabla `curpot` vacía explicada y cerrada:** se documentó por qué el original solo estimaba
   con potencia nominal y se incorporó el método por curva real.
3. **Sobreestimación cuantificada:** el método nominal × horas sobreestima la energía real entre
   3× y 5× frente a la curva a nivel del mar y entre 4× y 7× con la corrección por altitud;
   la herramienta ahora lo muestra explícitamente.
4. **Dependencia de Imbabura eliminada del cálculo:** el motor sirve para cualquier sitio.

---

## 8. Alcance y limitaciones

La modernización es fiel y verificable, pero conviene delimitar su alcance:

- **Datos reales:** solo se dispone de una estación (Miraval) y un año (1999). El simulador
  acepta más series con el mismo esquema de columnas, pero hoy no existen en las bases originales.
- **Curvas de potencia:** el catálogo tiene curvas reales para una parte de los modelos; las de
  algunas turbinas MW están tras muros de pago y aún no se integran.
- **Capa neuronal no determinista:** el modelo de lenguaje puede variar su salida y errar la
  altitud de sitios poco conocidos (ver 5.7). Por eso la altitud es editable y la física nunca
  depende del modelo, solo de los valores finales.
- **Corrección de densidad simplificada:** se aplica el escalado lineal por densidad (IEC
  61400-12 simplificado); un análisis completo consideraría también turbulencia y cortante del
  viento.
- **Distribución de viento:** cuando solo se da la velocidad media se usa el k regional medido
  en 5 estaciones (sierra 1,49; costa 2,25), porque Rayleigh (k = 2), la opción de la tesis,
  subestimaba la energía 21-52 % en la sierra; con series horarias reales se usa la distribución
  medida. La energía se informa como P90/P50/P10 (ver `ANALISIS.md`, «Validación multi-estación e
  incertidumbre»).

---

## 9. Conclusiones y trabajo futuro

La modernización preserva y **valida** la tesis original: el modelo de 2000 es físicamente
correcto, y su arquitectura —separar la decisión experta del cálculo de energía— sigue siendo
sólida. La reconstrucción en Python y JavaScript lo hace ejecutable en cualquier equipo actual,
los datos reales quedaron rescatados de formatos obsoletos, el método de energía se rigorizó con
curvas reales y la herramienta se generalizó a cualquier sitio del mundo. La demostración
neuro-simbólica muestra, además, que el enfoque de la tesis dialoga naturalmente con la IA
contemporánea.

**Trabajo futuro:**

- Integrar **más estaciones y años** de medición cuando existan datos (el simulador ya acepta
  cualquier serie con el mismo esquema de columnas).
- Añadir **curvas de potencia de turbinas MW** a medida que aparezcan fuentes abiertas citables.
- Afinar la inferencia de altitud con un modelo de lenguaje mayor o con una base de datos
  geográfica, para reducir el margen de error en sitios poco conocidos.

---

## 10. Referencias

Citación en formato **IEEE**. Las referencias [1]–[4] son las citadas en el texto; la bibliografía
original del proyecto de 2000 se lista aparte [5]–[8].

[1] W. Weibull, "A statistical distribution function of wide applicability," *J. Appl. Mech.*,
vol. 18, no. 3, pp. 293–297, 1951. (La distribución de Rayleigh es su caso particular con k = 2.)

[2] A. Betz, *Das Maximum der theoretisch möglichen Ausnutzung des Windes durch Windmotoren.*
Göttingen, Alemania, 1920. (Límite de Betz: Cp máx = 16/27 ≈ 0,593.)

[3] *Wind Turbines — Part 12-1: Power Performance Measurements of Electricity Producing Wind
Turbines,* norma IEC 61400-12-1, 2.ª ed., International Electrotechnical Commission, Ginebra,
Suiza, 2017. (Corrección de la curva de potencia por densidad del aire.)

[4] National Renewable Energy Laboratory, "Turbine models," repositorio GitHub. [En línea].
Disponible: https://github.com/NREL/turbine-models

**Bibliografía original del proyecto (2000)** — detalles completos en `bibliografia.doc`:

[5] R. E. Wilson y P. B. S. Lissaman, *Applied Aerodynamics of Wind Power Machines.* Corvallis,
OR, EE. UU.: Oregon State University, 1974.

[6] I. H. Abbott y A. E. von Doenhoff, *Theory of Wing Sections.* Nueva York, EE. UU.: Dover, 1959.

[7] Organización Latinoamericana de Energía (OLADE), *Manual de meteorología eólica.* 1984.

[8] E. W. Hewson, "Generation of power from the wind," *Bull. Amer. Meteorol. Soc.*, vol. 56,
no. 7, 1991.

---

## 11. Bibliografía completa del proyecto original (2000)

Transcrita de `bibliografia.doc` (tesis UTN, 2000) en formato **IEEE**, conservando los códigos
originales por categoría para trazabilidad. Se normalizaron acentos y erratas de digitación; un
par de entradas con autor dudoso en el original se marcan para verificar.

### 11.1 Energía eólica

[EE-001] R. E. Wilson y P. B. S. Lissaman, *Applied Aerodynamics of Wind Power Machines.* Oregón, EE. UU.: Universidad Estatal de Oregón.
[EE-002] OLADE, *Metodología sintética para la evaluación del recurso energético eólico.*
[EE-003] Instituto Portola, *Energy Primer.*
[EE-004] *L'Éolienne, Demain,* Revista Arts et Métiers, 1990.
[EE-005] E. W. Hewson, "Generation of power from the wind," *Bull. Amer. Meteorol. Soc.,* vol. 56, no. 7, 1991.
[EE-006] I. H. Abbott y A. E. von Doenhoff, *Theory of Wing Sections* (teoría de secciones de perfil). Nueva York: Dover, 1959.
[EE-007] OLADE, *Manual de meteorología eólica.* 1984.
[EE-008] J. Cádiz, *La energía eólica.* España: Editorial Hermann Blume, 1984.
[EE-009] C. Guy, *Aeromotores y aerogeneradores.* Ediciones Marzo 80, 1984.
[EE-010] E. Lysen, *Introduction to Wind Energy,* publicación SWD 82-1. Amersfoort, Holanda.
[EE-011] GTZ/GATE, *Wind Energy: Status Report.* Alemania, 1985.
[EE-012] Beurskens, *Wind Energy.* Eindhoven, Holanda: Universidad Tecnológica de Eindhoven.
[EE-013] W. F. Durand, *Teoría aerodinámica,* vol. IV. Dover Publications, 1965.
[EE-014] U. Hütter, *Considerations on the Optimum Design of Wind Energy Systems.* Alemania, sept. 1984.
[EE-015] W. A. Jansen, *Literature Survey: Horizontal Axis Fast Running Wind Turbines for Developing Countries.* Holanda, 1976.
[EE-016] F. W. Schmitz, *Aerodynamics of Flying Models, Measurements at Airfoil Sections I.* 1942.
[EE-017] Considine, *Enciclopedia de energía.* 1987.
[EE-018] *World Energy Council.* Londres, 1992.
[EE-019] EVE, *Energía para profesionales* (revista), 1995.
[EE-020] Comisión Europea de Comunidades, *Wind Energy Technology Projects.* Atenas, 1993.
[EE-021] Ministerio de Industria y Energía de Argentina, *Memorias del Centro de Estudios de Energía.* Buenos Aires, 1980.
[EE-022] P. Lundsager, *Status and Needs for Research and Development for Small Wind Turbines Based on Experience with Small Danish Wind Turbines.* Roskilde, Dinamarca, 1981.
[EE-023] Ministerio de Energía y Minas de Venezuela, *Compendio de información eólica de Venezuela.* Caracas, 1981.
[EE-024] Ministério das Minas e Energia, Brasil, *Programa em desenvolvimento: fontes alternativas de energia.* Brasília, 1982.
[EE-025] Instituto de Investigaciones Eléctricas, México, *Sistemas energéticos integrados para comunidades rurales: informe técnico final.* México D. F., 1980.
[EE-026] UNITAR, *The Future of Small Energy Resources.* Nueva York, EE. UU., 1983.
[EE-027] D. A. Spera, *Wind Turbine Technology: Fundamental Concepts of Wind Turbine Engineering.* May 1994.
[EE-028] D. M. Dodge y R. W. Thresher, "Wind technology today," 1989.
[EE-029] R. E. Wilson, *Applied Aerodynamics of Wind Power Machines.* Oregón, EE. UU.: Universidad Estatal de Oregón, 1974.
[EE-030] J. Park, *Simplified Wind Power Systems for Experimenters.* Sylmar, California, EE. UU.: Helion, 1975.
[EE-031] E. W. Golding, *The Generation of Electricity by Wind Power.* 1976.
[EE-032] J. Rodríguez, *Comparación entre modelos de molinos de viento.* Madrid, España.
[EE-033] P. M. Moretti y L. V. Divone, "Modern windmills," *Scientific American,* jun. 1986.
[EE-034] D. M. Eggleston y F. S. Stoddard, *Wind Turbine Engineering Design.* Nueva York, NY, 1987.
[EE-035] R. Moreno, *Guidelines for Assessing Wind Energy Potential.* Washington D. C.: The World Bank, 1986.

### 11.2 Inteligencia artificial

[IA-001] Digital, *Artificial Intelligence “Seadership”* [sic], 1987. *(transcrito tal cual del original; probable “Leadership”, de Digital Equipment Corp.; no verificable desde la fuente.)*
[IA-002] E. Rich, *Inteligencia artificial,* 2.ª ed., 1994.
[IA-003] Digital, *Artificial Intelligence “Seadership”* [sic], 1987. *(duplicado literal de IA-001 en el original.)*
[IA-004] M. Fischler, *Intelligence: The Eye, the Brain and the Computer,* 1987.
[IA-005] CETTICO, *Enciclopedia de informática y computación,* 1997.
[IA-006] K. S. Fu, *Robótica: control, detección, visión e inteligencia artificial,* 1989.

### 11.3 Sistemas expertos

[SE-001] F. Vandamme, *A Primer on Expert Systems,* 1985.
[SE-002] A. Bonnet, *Expert Systems,* 1988.
[SE-003] Siemens, *Sistemas expertos.* Barcelona, 1988.
[SE-004] P. Harmon, *Sistemas especialistas.* Río de Janeiro, Brasil: Editora Campus, 1988.
[SE-005] *VP-Expert* [manual del shell de sistema experto], 1989. *(autor en el original: “Mooose Anee” [sic], nombre ilegible/garabateado; verificar en la fuente primaria.)*
[SE-006] J. Sánchez, *Sistemas expertos,* 1990.

### 11.4 Simulación

[SS-001] G. Gordon, *Simulación de sistemas,* 1981.
[SS-002] T. Naylor, *Simulación y computadoras: técnicas,* s. f.
[SS-003] N. Roberts, *Simulation: Introduction to Computer Simulation,* 1983.
[SS-004] R. Shannon, *Simulación de sistemas.* México, 1988.
[SS-005] M. R. García, "Discrete event simulation methodologies and formalisms," en *Proc. Winter Simulation Conf.,* 1990.

---

### Anexo — Cómo ejecutar la reconstrucción

```
cd analisis
python -m aerogenerador experto     # diseño por sitio (experto)
python -m aerogenerador simular     # energía mensual y anual
python -m aerogenerador curvas      # energía por curva real (AEP) y factor de planta
python -m aerogenerador asistente   # demostración IA (lenguaje + reglas)

# Interfaz web (para el botón "Resolver altitud" y el chat con LLM):
cd web && servir.bat                # sirve en http://localhost:8000 (asistente vía Claude por el puente)
```
