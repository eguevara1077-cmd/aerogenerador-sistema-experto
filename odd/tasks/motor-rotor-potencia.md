# Generalización del motor por diámetro de rotor / potencia objetivo

Objetivo: que el motor experto acepte diámetro de rotor y/o potencia objetivo y reproduzca
casos utility-scale como el Parque Eólico Villonaco, sin romper la ruta legada (16 golden tests).
Método elegido: curva de potencia real cuando exista + fallback Cp analítico. Alcance: completo
y progresivo (PoC → motor + validación → CLI/web/tests/docs).

## Specs
- S1: El motor debe aceptar **diámetro de rotor** como entrada y calcular desempeño físico:
  potencia media, factor de planta y energía anual (AEP).
- S2: El motor debe aceptar **potencia objetivo** como entrada y derivar/seleccionar una máquina
  adecuada (por rotor y potencia nominal), no por el POTAUX legado.
- S3: Usar **curva de potencia real** cuando exista para el modelo; **fallback a modelo Cp**
  analítico (P_media = 0.5·ρ·A·E[v³]·Cp, limitada a P_rated) cuando no haya curva.
- S4: Reproducir el caso **Villonaco**: 11 × GW70/1500 (1.5 MW c/u, rotor 70 m), viento medio
  12.7 m/s a 2700 msnm. La publicación dice: "Villonaco cuenta con 11 aerogeneradores del tipo
  GW70/1500 de 1.5 MW cada uno, con una velocidad promedio anual de 12.7 m/s a una altitud de
  2700 msnm." Resultado esperado: factor de planta ~0.40–0.45 y AEP total del orden de ~59 GWh/año
  (≈5.4 GWh/año por turbina), coherente con la generación real reportada.
- S5: **No romper la ruta legada**: `disenar()` y los 16 golden tests de `test_motor.py` siguen
  pasando sin cambios en sus valores.
- S6: Integrar la ruta nueva en la **web** (UI para diámetro de rotor / potencia objetivo).
- S8: El panel de resultados «Parque / utility-scale» debe **ocultarse al cambiar de sitio**
  (búsqueda, selección de ejemplo, coordenadas o nombre) para no mostrar resultados de un sitio
  anterior (p. ej. Villonaco), y **reaparecer** cuando se ejecute un nuevo análisis de parque.
  Requisito verbatim del usuario: "si se va a buscar otro sitio lo referente al parque villonaco
  seria de ocultarlo porque si busco otro sitio de interes no deberia estar ahi ... y aparecer
  nuevamente si el analisis lo requiere".
- S7: **Tests** golden de la ruta nueva (incl. Villonaco) + **documentación** (README, ANALISIS,
  INFORME_MODERNIZACION) describiendo el método y sus límites.

## Tasks
- T1 (S3,S4): PoC — script que reproduzca Villonaco y valide el enfoque (Cp + curva). Inline.
- T2 (S1,S2,S3,S5): Ruta nueva en el motor (`disenar_por_rotor` / `disenar_por_potencia`) con
  curva real + fallback Cp; no tocar `disenar()`. Inline.
- T3 (S4): Añadir GW70/1500 al catálogo + curva de potencia representativa documentada. Inline.
- T4 (S4,S5,S7): Tests golden de la ruta nueva + Villonaco; confirmar 16 legados OK. Inline.
- T5 (S6): UI web (campos rotor/potencia objetivo) + integración en app.js. Inline.
- T6 (S7): Documentación README + ANALISIS + INFORME_MODERNIZACION. Inline.
- T7 (S8): Ocultar el panel de parque al cambiar de sitio; reaparece al recalcular parque. Inline.

## Log
- L1 (solicitud original, verbatim): "exploremos cómo generalizar el motor para que acepte diámetro
  de rotor / potencia objetivo y así reproduzca casos como Villonaco?"
- L2 (decisión): método = curva de potencia real cuando exista + fallback Cp analítico.
- L3 (decisión): alcance = completo y progresivo (PoC → motor + validación Villonaco → CLI/web/tests/docs).
- L4 (dato de validación, verbatim de la publicación): "Villonaco cuenta con 11 aerogeneradores del
  tipo GW70/1500 de 1.5 MW cada uno, con una velocidad promedio anual de 12.7 m/s a una altitud de
  2700 msnm. La Central se desarrolla a lo largo de la línea de cumbre del cerro Villonaco con una
  distancia aproximada de 2 km".
- L5 (hallazgo): el catálogo ya incluye máquinas hasta 6 MW; el límite era que `disenar()` selecciona
  por POTAUX (≈66 kW) atado a un rotor de referencia fijo del artefacto `*100` del BASIC original.
- L8 (T7, S8): `_ocultarParque()` en `web/app.js` llamado desde `sincronizar`, `seleccionarSitio` y
  `resolverSitio`; oculta `#parqueKpis` y limpia `#parqueMsg` al cambiar de sitio y reaparece al
  recalcular parque. Verificado con arnés DOM: calcular→visible, cambiar sitio→oculto+msg vacío,
  recalcular→visible, seleccionar ejemplo→oculto. node --check OK. Risk: none (solo UI, sin lógica
  de cálculo tocada).
- L7 (entregado T1-T6): `diseno_fisico.py` (motor Python, no toca `disenar`), `poc_villonaco.py` (PoC),
  `test_diseno_fisico.py` (13 tests), GW70/1500 en `datos/datosaer_actualizado.csv` +
  `datos/curvas_potencia/GW70-1500.csv` + mapeo en `curva_potencia.py`; web: GW70/1500 en
  `web/datos.js` (CATALOGO+CURVAS), `disenarPorRotor`/`disenarPorPotencia` en `web/motor.js`, panel
  «Parque / utility-scale» en `web/index.html` + `calcularParque`/`calcularParquePorRotor` en
  `web/app.js`; docs en ANALISIS §18, README y INFORME_MODERNIZACION §6. Verificado: Python y JS dan
  59.1 GWh/año, FP 40.9% para Villonaco; 16 golden legados OK, 13 nuevos OK, node --check OK.
  Risk: item 3 (se añade GW70/1500 al catálogo compartido); cubierto porque los 16 tests legados
  siguen pasando (no cambia ninguna selección legada).
- L6 (T1 validado, PoC `poc_villonaco.py`): el enfoque físico reproduce Villonaco. Decisiones derivadas:
  (a) usar Weibull **Rayleigh k=2** por defecto cuando solo se conoce la media (el modo tesis
  k=0.94·√V da k=3.35 y sobreestima a FP ~64%); (b) el modelo bruto sobreestima: hace falta un
  **factor de pérdidas de parque** (~15–20%: estela, disponibilidad, eléctricas, hielo). Resultado:
  curva GW70/1500 + Rayleigh + 18% pérdidas → **59.1 GWh/año, FP 40.9%** (real ~59 GWh, ~41%).
  Bruto por turbina: curva 6.55 GWh (FP 49.8%); Cp=0.4 7.02 GWh; Cp=0.45 7.30 GWh. rho@2700m=0.906.
