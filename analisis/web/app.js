// Lógica de la interfaz. Usa motor.js (cálculo) y datos.js (catálogo, curvas, sitios).
"use strict";

let sitioSel = SITIOS[0];
// Where the mean wind in the form came from: "era5" (resolved by coordinates and corrected) or
// "manual". It selects the wind uncertainty of the energy range (P90/P50/P10).
let fuenteViento = {tipo: "manual", valor: null};
let ultimoResultado = null;

const $ = id => document.getElementById(id);
// Escapes text from outside sources (user input, APIs, LLM) before it goes into innerHTML.
const esc = x => String(x ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"})[c]);
const fmt = (x, d = 2) => (x == null || isNaN(x)) ? "—" : Number(x).toLocaleString("es", {minimumFractionDigits: d, maximumFractionDigits: d});
const fmt0 = x => (x == null || isNaN(x)) ? "—" : Math.round(x).toLocaleString("es");

// ---------- Navegación ----------
function mostrar(sec) {
  ["diseno", "asistente", "catalogo", "metodo"].forEach(s => {
    $("sec" + s[0].toUpperCase() + s.slice(1)).classList.toggle("hidden", s !== sec);
    $("nav" + s[0].toUpperCase() + s.slice(1)).classList.toggle("active", s === sec);
  });
}

// ---------- Mapa interactivo (Leaflet + OpenStreetMap, gratis y sin clave) ----------
// Coordenadas aprox. de los sitios de ejemplo de Imbabura (para ubicarlos en el mapa).
const COORDS_IMBABURA = {miraval: [0.35, -78.12], otavalo: [0.2333, -78.2667],
  cotacachi: [0.30, -78.267], urcuqui: [0.418, -78.197], pimampiro: [0.389, -77.939]};
function coordsDe(nombre) {
  const t = (nombre || "").toLowerCase();
  for (const k in COORDS_IMBABURA) if (t.includes(k)) return COORDS_IMBABURA[k];
  return null;
}

let lmap = null, lmarker = null;
function ponerMarcador(lat, lon) {
  if (!lmap) return;
  if (lmarker) lmarker.setLatLng([lat, lon]);
  else lmarker = L.marker([lat, lon], {draggable: true}).addTo(lmap)
    .on("dragend", e => { const p = e.target.getLatLng(); sincronizar(p.lat, p.lng); });
  lmap.panTo([lat, lon]);
}

// Sincroniza el campo "Nombre del sitio" y la etiqueta del encabezado.
function fijarNombre(nombre) {
  if (!nombre) return;
  $("nombreSitio").value = nombre;
  $("sitePill").textContent = nombre.length > 42 ? nombre.slice(0, 42) + "\u2026" : nombre;
}

// Punto unico de SINCRONIZACION: desde unas coordenadas pone al dia lat/lon, marcador,
// mapa, nombre y dispara la resolucion (viento/temp/altura). Si no se da nombre, lo
// completa por geocoding inverso.
function sincronizar(lat, lon, nombre) {
  _ocultarParque();   // sitio nuevo: oculta el resultado de parque anterior
  $("lat").value = lat.toFixed(4);
  $("lon").value = lon.toFixed(4);
  if (lmap) { ponerMarcador(lat, lon); lmap.setView([lat, lon], Math.max(lmap.getZoom() || 0, 10)); }
  if (nombre) fijarNombre(nombre); else reverseGeocode(lat, lon);
  resolverCoordenadas();
}

// ---------- Parque / utility-scale: ruta fisica (por potencia objetivo o rotor) ----------
function _sitioParque() {
  return {
    v: parseFloat($("viento").value), t: parseFloat($("temp").value),
    a: parseFloat($("altura").value),
    n: parseInt($("nTurbinas").value) || 1,
    perd: (parseFloat($("perdidas").value) || 0) / 100,
  };
}

function _mostrarParque(r, msg) {
  if (!r || r.error) { msg.textContent = "No se pudo calcular (" + ((r && r.error) || "") + ")."; return; }
  const ag = r.aerogenerador;
  const metodo = r.metodo === "curva" ? "curva real del fabricante" : "modelo Cp (" + r.cp + ")";
  msg.innerHTML = (ag
    ? `Seleccionada <b>${ag.tipo}</b> (${ag.kw} kW, rotor ${ag.rotor} m)`
    : `Rotor ${r.d_rotor_m} m, ${r.rated_kw} kW nominal`) +
    ` · método: ${metodo} · ρ=${r.densidad.toFixed(3)} kg/m³, Weibull k=${r.k}, C=${r.C.toFixed(2)}`;
  $("parqueKpis").style.display = "";
  $("pqMaquina").textContent = ag ? ag.tipo : (r.d_rotor_m + " m");
  $("pqAep").textContent = (r.aep_kwh / 1e6).toFixed(2);
  $("pqFp").textContent = (r.factor_planta * 100).toFixed(1) + "%";
  $("pqParque").textContent = (r.aep_parque_kwh / 1e6).toFixed(1) +
    ` (${(r.pot_instalada_kw / 1000).toFixed(1)} MW)`;
}

// Oculta el bloque de resultados del parque (se vuelve a mostrar al recalcular). Se llama
// al cambiar de sitio para no arrastrar el resultado de un sitio anterior (p. ej. Villonaco).
function _ocultarParque() {
  const k = $("parqueKpis"); if (k) k.style.display = "none";
  const m = $("parqueMsg"); if (m) { m.textContent = ""; m.innerHTML = ""; }
}

function calcularParque(modo) {
  if (modo === "rotor") {   // despliega la fila de rotor y no calcula aun
    const f = $("rotorFila"); f.style.display = f.style.display === "none" ? "" : "none"; return;
  }
  const s = _sitioParque(), p = parseFloat($("pObjetivo").value), msg = $("parqueMsg");
  if (isNaN(s.v) || isNaN(s.t) || isNaN(s.a) || isNaN(p)) {
    msg.textContent = "Completa viento, temperatura, altura y potencia objetivo."; return;
  }
  _mostrarParque(disenarPorPotencia(s.v, s.t, s.a, p, {perdidas: s.perd, nTurbinas: s.n}), msg);
}

function calcularParquePorRotor() {
  const s = _sitioParque(), d = parseFloat($("dRotor").value),
        rated = parseFloat($("ratedKw").value), msg = $("parqueMsg");
  if (isNaN(s.v) || isNaN(s.t) || isNaN(s.a) || isNaN(d) || isNaN(rated)) {
    msg.textContent = "Completa viento, temperatura, altura, diámetro y potencia nominal."; return;
  }
  // Si el catalogo tiene una maquina con ese mismo rotor y curva, usa su curva real.
  let curva = null;
  if (typeof CATALOGO !== "undefined" && typeof CURVAS !== "undefined") {
    const m = CATALOGO.find(x => Math.abs((x.rotor || 0) - d) < 0.5 && CURVAS[x.tipo]);
    if (m) curva = CURVAS[m.tipo];
  }
  _mostrarParque(disenarPorRotor(s.v, s.t, s.a, d, rated,
    {curva, perdidas: s.perd, nTurbinas: s.n}), msg);
}

// Entrada manual: lee los campos lat/lon y sincroniza.
function sincronizarDesdeCampos() {
  const lat = parseFloat($("lat").value), lon = parseFloat($("lon").value);
  if (isNaN(lat) || isNaN(lon)) { $("coordMsg").textContent = "Escribe latitud y longitud."; return; }
  sincronizar(lat, lon);
}

// Geocoding inverso (coordenadas -> nombre) para los clics en el mapa.
async function reverseGeocode(lat, lon) {
  try {
    const r = await fetch(`https://nominatim.openstreetmap.org/reverse?lat=${lat}&lon=${lon}&format=json&zoom=12`,
      {headers: {"Accept": "application/json"}});
    const d = await r.json();
    if (d && d.display_name) fijarNombre(d.display_name);
  } catch (_) { /* sin red: se quedan las coordenadas */ }
}

// Geocoding con posibles MULTIPLES coincidencias -> lista para elegir (desambiguacion).
// Escribe en msgId y pinta las opciones en contId. Devuelve false solo si fallo la red
// (para que el llamador intente un fallback sin conexion).
async function geocodificar(query, contId, msgId) {
  const cont = $(contId), msg = $(msgId);
  const q = (query || "").trim();
  if (cont) cont.innerHTML = "";
  if (!q) { msg.textContent = "Escribe un lugar (p. ej. Loja, Ecuador)."; return true; }
  msg.textContent = `Buscando \u00ab${q}\u00bb\u2026`;
  let d;
  try {
    const r = await fetch(`https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(q)}&format=json&limit=6&addressdetails=0`,
      {headers: {"Accept": "application/json"}});
    if (!r.ok) throw new Error("HTTP " + r.status);
    d = await r.json();
  } catch (e) {
    msg.innerHTML = `No pude buscar en l\u00ednea (${esc(e.message)}).`;
    return false;
  }
  if (!d.length) { msg.innerHTML = `No encontr\u00e9 \u00ab${esc(q)}\u00bb. Prueba con \u00abciudad, pa\u00eds\u00bb.`; return true; }
  if (d.length === 1) { msg.textContent = ""; sincronizar(parseFloat(d[0].lat), parseFloat(d[0].lon), d[0].display_name); return true; }
  msg.innerHTML = `Varias coincidencias para \u00ab${esc(q)}\u00bb, elige una:`;
  d.forEach(item => {
    const b = document.createElement("div");
    b.textContent = item.display_name;
    b.style.cssText = "padding:6px 8px;margin-top:4px;border:1px solid var(--line);border-radius:6px;cursor:pointer;font-size:12px";
    b.onmouseover = () => b.style.background = "#13202c";
    b.onmouseout = () => b.style.background = "";
    b.onclick = () => { if (cont) cont.innerHTML = ""; msg.textContent = ""; sincronizar(parseFloat(item.lat), parseFloat(item.lon), item.display_name); };
    if (cont) cont.appendChild(b);
  });
  return true;
}

// Buscador sobre el mapa.
function buscarLugar() { geocodificar($("buscar").value, "buscarResultados", "coordMsg"); }

function initMapa() {
  if (typeof L === "undefined") {   // Leaflet no cargo (sin internet): degradar con gracia
    const el = $("map");
    if (el) el.innerHTML = "<div class='note' style='padding:14px'>Mapa no disponible sin conexi\u00f3n. " +
      "Usa los campos de latitud/longitud o el nombre del sitio.</div>";
    return;
  }
  lmap = L.map("map").setView([0.33, -78.14], 10);   // Imbabura por defecto
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
    {maxZoom: 18, attribution: "\u00a9 OpenStreetMap"}).addTo(lmap);
  SITIOS.forEach((s, i) => {
    const c = coordsDe(s.nombre); if (!c) return;
    L.marker(c).addTo(lmap).bindPopup(
      `<b>${s.nombre.split(" - ")[0]}</b><br>${s.real ? "datos reales 1999" : "estimado"}` +
      `<br><a href="#" onclick="seleccionarSitio(${i});return false;">usar este sitio</a>`);
  });
  lmap.on("click", e => sincronizar(e.latlng.lat, e.latlng.lng));
}

// Seleccionar un sitio de ejemplo (marcador/popup): usa sus datos guardados y sincroniza
// el nombre, las coordenadas y el marcador (no re-consulta: Miraval conserva su medicion).
function seleccionarSitio(i) {
  _ocultarParque();   // sitio nuevo: oculta el resultado de parque anterior
  const s = SITIOS[i];
  sitioSel = s;
  $("viento").value = s.v_anual;
  $("temp").value = s.temp;
  $("altura").value = s.altura;
  fijarNombre(s.nombre.split(" - ")[0]);
  const c = coordsDe(s.nombre);
  if (c) { $("lat").value = c[0]; $("lon").value = c[1]; if (lmap) { ponerMarcador(c[0], c[1]); lmap.setView(c, 11); } }
  recalcular();
}

// ---------- Resolver un sitio por NOMBRE (campo "Nombre del sitio") ----------
// 1) geocoding en linea (Nominatim) con desambiguacion de multiples coincidencias, que
//    ademas sincroniza mapa y coordenadas; 2) si no hay red, cae al gazetteer local y al
//    LLM (solo altitud) como antes.
async function resolverSitio() {
  _ocultarParque();   // sitio nuevo: oculta el resultado de parque anterior
  const nombre = ($("nombreSitio").value || "").trim();
  const msg = $("sitioMsg");
  if (!nombre) { msg.textContent = "Escribe el nombre de un sitio."; return; }
  const enLinea = await geocodificar(nombre, "nombreResultados", "sitioMsg");
  if (enLinea) return;   // geocoding resolvio o mostro opciones / "no encontrado"
  // --- Fallback SIN conexion: gazetteer local y LLM (solo altitud) ---
  const t = nombre.toLowerCase();
  for (const [lug, alt] of Object.entries(LUGARES)) {
    if (t.includes(lug)) {
      $("altura").value = alt; fijarNombre(nombre);
      msg.innerHTML = `Altitud de <b>${esc(nombre)}</b>: ${alt} m (gazetteer local, sin conexi\u00f3n). Ajusta el viento y pulsa \u00abCalcular\u00bb.`;
      recalcular(); return;
    }
  }
  try {
    const d = await interpretarLLM(`Altitud sobre el nivel del mar de ${nombre}. Solo necesito la altura en metros.`);
    if (d && d.altura != null && !isNaN(Number(d.altura))) {
      const alt = Math.round(Number(d.altura));
      $("altura").value = alt; fijarNombre(nombre);
      msg.innerHTML = `Altitud de <b>${esc(nombre)}</b>: ${alt} m (inferida por ${esc(d._fuente)}).`;
      recalcular();
    } else {
      msg.innerHTML = `No pude determinar \u00ab${esc(nombre)}\u00bb sin conexi\u00f3n. Escribe la altura a mano.`;
    }
  } catch (e) {
    msg.innerHTML = `Sin conexi\u00f3n y \u00ab${esc(nombre)}\u00bb no est\u00e1 en el gazetteer. Escribe la altura a mano.`;
  }
}

// ---------- Resolver un sitio por COORDENADAS (lat/lon): DOS fuentes ----------
// Altitud (Open-Meteo elevacion) + viento/temperatura de DOS reanalisis independientes:
//   ERA5 (Open-Meteo archive, multi-anio, 10 m y 100 m) y NASA POWER (~25 anios, 10/50 m).
// La cizalladura (alpha) se mide entre dos alturas de cada fuente (no fija). El viento a
// la altura de buje se rellena con la media de ambas fuentes y se muestra el rango como
// incertidumbre. Requiere internet y abrir la pagina via http://localhost (no file://).
async function resolverCoordenadas() {
  const lat = parseFloat($("lat").value), lon = parseFloat($("lon").value);
  const msg = $("coordMsg");
  if (isNaN(lat) || isNaN(lon)) { msg.textContent = "Escribe latitud y longitud."; return; }
  const HUB = 30;
  const fin = new Date().getFullYear() - 1, ini = fin - 2;  // ERA5: 3 anios completos
  const avg = arr => { const v = arr.filter(x => x != null); return v.reduce((p, c) => p + c, 0) / v.length; };
  msg.textContent = "Consultando dos fuentes (Open-Meteo/ERA5 + NASA POWER)\u2026";
  // Open-Meteo takes minutes to answer a cold multi-year request for a new point but ~11 s
  // for one year: ask one year per request, concurrently, and join the hours
  // (same as aerogenerador/datos/clima_sitio.py).
  const era5Anio = anio => fetch(`https://archive-api.open-meteo.com/v1/archive?latitude=${lat}&longitude=${lon}` +
      `&start_date=${anio}-01-01&end_date=${anio}-12-31` +
      `&hourly=wind_speed_10m,wind_speed_100m,temperature_2m&wind_speed_unit=ms&timezone=auto`)
    .then(r => { if (!r.ok) throw new Error("ERA5 HTTP " + r.status); return r.json(); });
  const anios = Array.from({length: fin - ini + 1}, (_, i) => ini + i);
  try {
    const [elevR, partes, powerR] = await Promise.all([
      fetch(`https://api.open-meteo.com/v1/elevation?latitude=${lat}&longitude=${lon}`),
      Promise.all(anios.map(era5Anio)),
      fetch(`https://power.larc.nasa.gov/api/temporal/climatology/point` +
            `?parameters=WS10M,WS50M,T2M&community=RE&longitude=${lon}&latitude=${lat}&format=JSON`),
    ]);
    if (!elevR.ok) throw new Error("respuesta no OK");
    const elev = (await elevR.json()).elevation[0];
    const unir = clave => partes.flatMap(p => p.hourly[clave]);
    const h = {wind_speed_10m: unir("wind_speed_10m"), wind_speed_100m: unir("wind_speed_100m"),
               temperature_2m: unir("temperature_2m")};
    if (!h.wind_speed_10m.filter(x => x != null).length) throw new Error("ERA5 sin datos para ese punto");
    const e10 = avg(h.wind_speed_10m), e100 = avg(h.wind_speed_100m), eT = avg(h.temperature_2m);
    const aE = Math.log(e100 / e10) / Math.log(10), eHub = e10 * Math.pow(HUB / 10, aE);
    let pHub = null, aP = null, pT = null;
    try {
      const pp = (await powerR.json()).properties.parameter;
      const p10 = pp.WS10M.ANN, p50 = pp.WS50M.ANN; pT = pp.T2M.ANN;
      aP = Math.log(p50 / p10) / Math.log(5); pHub = p10 * Math.pow(HUB / 10, aP);
    } catch (_) { /* NASA POWER opcional: si falla, seguimos solo con ERA5 */ }
    // Validated estimate: ERA5 x regional factor (measured stations; NASA POWER has no
    // consistent bias, so it is shown only as a reference).
    const corr = correccionEra5(elev);
    const vhub = eHub * corr.factor;
    const v90 = vhub * Math.exp(-corr.t * corr.sigma_ln), v10 = vhub * Math.exp(corr.t * corr.sigma_ln);
    const temp = pT != null ? (eT + pT) / 2 : eT;
    $("altura").value = Math.round(elev);
    $("viento").value = vhub.toFixed(2);
    $("temp").value = temp.toFixed(1);
    fuenteViento = {tipo: "era5", valor: $("viento").value};
    const linP = pHub != null
      ? ` \u00b7 NASA POWER ${pHub.toFixed(2)} m/s (\u03b1=${aP.toFixed(2)}, solo referencia)`
      : " \u00b7 NASA POWER no disponible";
    msg.innerHTML = `Altitud <b>${Math.round(elev)} m</b> \u00b7 viento a ${HUB} m: <b>${vhub.toFixed(2)} m/s</b> ` +
      `(ERA5 \u00d7 ${corr.factor.toFixed(2)}, regi\u00f3n ${corr.region}; P90 ${v90.toFixed(2)} \u2013 P10 ${v10.toFixed(2)} m/s)` +
      `<br><span style="color:var(--mut)">Sin corregir: ERA5 ${ini}-${fin} ${eHub.toFixed(2)} m/s (\u03b1=${aE.toFixed(2)})${linP}. ` +
      `ERA5 subestima el viento medido en las ${CALIBRACION.n_estaciones} estaciones de validaci\u00f3n; ` +
      `edita el valor si tienes medici\u00f3n local.</span>`;
    recalcular();
  } catch (e) {
    msg.innerHTML = `No pude consultar las APIs: ${esc(e.message)}. Requiere internet y abrir la p\u00e1gina ` +
      `v\u00eda <b>http://localhost:8000</b> (no file://).`;
  }
}

// ---------- Selector de modelos ----------
const sel = $("selModelo");
CATALOGO.slice().sort((a, b) => a.kw - b.kw).forEach(m => {
  const o = document.createElement("option");
  o.value = m.tipo;
  o.textContent = `${m.tipo} — ${fmt(m.kw, 1)} kW` + (CURVAS[m.tipo] ? " ★" : "");
  sel.appendChild(o);
});

// ---------- Catálogo ----------
function pintarCatalogo() {
  $("catCount").textContent = CATALOGO.length + " modelos";
  const tb = $("catBody");
  tb.innerHTML = "";
  CATALOGO.slice().sort((a, b) => a.kw - b.kw).forEach(m => {
    const tiene = !!CURVAS[m.tipo];
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${m.tipo}</td><td style="text-align:left;color:var(--mut)">${m.fab}</td>` +
      `<td>${fmt(m.kw, 1)}</td><td>${m.palas}</td><td>${fmt(m.rotor, 1)}</td><td>${fmt(m.torre, 0)}</td>` +
      `<td>${tiene ? "🟢" : "—"}</td>`;
    tr.onclick = () => { sel.value = m.tipo; mostrar("diseno"); recalcular(true); };
    tb.appendChild(tr);
  });
}

// ---------- Cálculo principal ----------
function sitioDesdeInputs() {
  const v = parseFloat($("viento").value), t = parseFloat($("temp").value), a = parseFloat($("altura").value);
  // ¿coincide con el sitio seleccionado (para usar su perfil mensual real)?
  if (sitioSel && Math.abs(sitioSel.v_anual - v) < 0.001 && sitioSel.meses) {
    return {v_anual: v, temp: t, altura: a, meses: sitioSel.meses, K: sitioSel.K};
  }
  // hypothetical site: synthetic monthly profile with a Weibull histogram whose shape is the
  // regional k validated with measured stations (not Rayleigh k = 2)
  const meses = ["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"];
  const dias = [31,28,31,30,31,30,31,31,30,31,30,31];
  return {v_anual: v, temp: t, altura: a, kWeibull: kRegional(a)[0], meses: meses.map((mm, i) => ({
    mes: mm, v: v, horas: Math.round(dias[i] * 24 * (v >= 3 ? 0.68 : 0.1))
  }))};
}

// P90/P50/P10 of the power-curve energy (same model as aerogenerador/dominio/incertidumbre.py).
// Measured hourly data: anemometer + one-year interannual uncertainty, measured k.
// Otherwise: corrected-ERA5 uncertainty and the regional k (also for a hand-typed wind, whose
// accuracy is unknown). The relative range is applied to the energy shown in the table.
function textoRango(sitio, r) {
  const medido = !!(sitio.meses && sitio.meses.length && sitio.meses[0].hist);
  let sigmaLn, t, k, sigmaK, origen;
  if (medido) {
    sigmaLn = sigmaVientoMedido(1); t = CALIBRACION.z90; k = r.diseno.K; sigmaK = 0;
    origen = "viento medido (1 año): anemómetro + variabilidad interanual";
  } else {
    const corr = correccionEra5(sitio.altura);
    sigmaLn = corr.sigma_ln; t = corr.t; [k, sigmaK] = kRegional(sitio.altura);
    origen = (fuenteViento.tipo === "era5" && fuenteViento.valor === $("viento").value)
      ? `viento de ERA5 corregido (región ${corr.region}), k regional ${k.toFixed(2)}`
      : `viento ingresado: se asume la incertidumbre de ERA5 corregido; k regional ${k.toFixed(2)} (${corr.region})`;
  }
  const rg = rangoEnergia(funcionEnergia(r.modelo, r.diseno.densidad), sitio.v_anual, k, sigmaLn, t, sigmaK);
  if (!(rg.p50 > 0)) return "";
  const base = r.energia_anual_curva;
  return `Rango de la energía por curva: <b>P90 ${fmt0(base * rg.p90 / rg.p50)}</b> · ` +
    `P50 ${fmt0(base)} · P10 ${fmt0(base * rg.p10 / rg.p50)} kWh/año ` +
    `<span style="color:var(--mut)">(${origen}; calibrado con ${CALIBRACION.n_estaciones} estaciones medidas. ` +
    `P90 = valor que se supera con 90 % de probabilidad.)</span>`;
}

function recalcular(mantenerModelo) {
  const sitio = sitioDesdeInputs();
  const forzado = sel.value ? CATALOGO.find(m => m.tipo === sel.value) : null;
  const r = simular(sitio, forzado);
  ultimoResultado = r;
  const d = r.diseno;

  $("kDens").textContent = fmt(d.densidad, 3);
  $("kK").textContent = fmt(d.K, 2);
  $("kC").textContent = fmt(d.C, 2);
  $("kPot").textContent = fmt(d.POTKW, 2);

  const ag = r.modelo;
  if (ag) {
    const marca = forzado ? " (elegido)" : " (recomendado)";
    $("tName").textContent = `${ag.tipo} · ${fmt(ag.kw, 1)} kW` + marca;
    $("tMeta").innerHTML = `${ag.fab} — ${ag.palas} palas · rotor ${fmt(ag.rotor,1)} m · torre ${fmt(ag.torre,0)} m` +
      `<br><span style="opacity:.7">Potencia comercial del experto: ${fmt(d.POTAUX,1)} kW · fuente: ${ag.fuente}</span>`;
  }

  // Energía
  $("kAnual").textContent = fmt0(r.energia_anual) + " kWh";
  $("kFD").textContent = fmt(r.factor_densidad, 2) + "×";
  const nota = $("notaCurva");
  if (r.tiene_curva) {
    $("kAnualCurva").textContent = fmt0(r.energia_anual_curva) + " kWh";
    $("kFP").textContent = r.factor_planta != null ? fmt(r.factor_planta * 100, 1) + " %" : "—";
    const factor = r.energia_anual_curva ? (r.energia_anual / r.energia_anual_curva) : 0;
    nota.innerHTML = `⚠️ El método teórico sobreestima ~${fmt(factor,1)}× la energía real. ` +
      `La curva real se corrige por altitud (aire ${fmt((1-r.factor_densidad)*100,0)}% menos denso que a nivel del mar).`;
  } else {
    $("kAnualCurva").textContent = "sin curva";
    $("kFP").textContent = "—";
    nota.innerHTML = `Este modelo no tiene curva de potencia cargada; se muestra solo la estimación teórica. ` +
      `Modelos con curva ★ en el selector.`;
  }
  $("kRango").innerHTML = r.tiene_curva ? textoRango(sitio, r) : "";

  // Tabla mensual
  const tb = document.querySelector("#tabla tbody");
  tb.innerHTML = "";
  r.meses.forEach(m => {
    const ec = r.tiene_curva ? fmt0(m.energiaCurva) : "—";
    tb.innerHTML += `<tr><td>${m.mes}</td><td>${fmt(m.v,2)}</td><td>${m.horas}</td><td>${fmt0(m.energia)}</td><td>${ec}</td></tr>`;
  });

  dibujarEnergia(r.meses, r.tiene_curva);
  dibujarCurva(r.curva, ag);
}

// ---------- Gráficos ----------
function ctxFor(id, h) {
  const cv = $(id), dpr = window.devicePixelRatio || 1, w = cv.clientWidth;
  cv.width = w * dpr; cv.height = h * dpr;
  const ctx = cv.getContext("2d"); ctx.scale(dpr, dpr);
  ctx.clearRect(0, 0, w, h);
  return {ctx, w, h};
}

function dibujarEnergia(meses, tieneCurva) {
  const {ctx, w, h} = ctxFor("energiaChart", 170);
  const max = Math.max(...meses.map(m => Math.max(m.energia, m.energiaCurva || 0)), 1);
  const bw = w / meses.length;
  meses.forEach((m, i) => {
    const x = i * bw + 4;
    const half = tieneCurva ? (bw - 10) / 2 : (bw - 8);
    const bh = (m.energia / max) * (h - 28), y = h - 18 - bh;
    let g = ctx.createLinearGradient(0, y, 0, h - 18); g.addColorStop(0, "#2dd4bf"); g.addColorStop(1, "#0e7490");
    ctx.fillStyle = g; ctx.fillRect(x, y, half, bh);
    if (tieneCurva) {
      const bh2 = ((m.energiaCurva || 0) / max) * (h - 28), y2 = h - 18 - bh2;
      let g2 = ctx.createLinearGradient(0, y2, 0, h - 18); g2.addColorStop(0, "#f59e0b"); g2.addColorStop(1, "#b45309");
      ctx.fillStyle = g2; ctx.fillRect(x + half + 2, y2, half, bh2);
    }
    ctx.fillStyle = "#8b9bb0"; ctx.font = "9px sans-serif"; ctx.textAlign = "center";
    ctx.fillText(m.mes.slice(0, 3), x + (bw - 8) / 2, h - 5);
  });
}

function dibujarCurva(curva, modelo) {
  const {ctx, w, h} = ctxFor("curvaChart", 150);
  $("curvaNota").textContent = "";
  if (!curva) {
    ctx.fillStyle = "#8b9bb0"; ctx.font = "12px sans-serif"; ctx.textAlign = "center";
    ctx.fillText("Sin curva de potencia para este modelo", w / 2, h / 2);
    return;
  }
  const vmax = curva[curva.length - 1][0], pmax = Math.max(...curva.map(p => p[1]));
  const padL = 34, padB = 18, padT = 8, padR = 6;
  const sx = v => padL + (v / vmax) * (w - padL - padR);
  const sy = p => h - padB - (p / pmax) * (h - padB - padT);
  // ejes
  ctx.strokeStyle = "#243244"; ctx.lineWidth = 1;
  ctx.beginPath(); ctx.moveTo(padL, padT); ctx.lineTo(padL, h - padB); ctx.lineTo(w - padR, h - padB); ctx.stroke();
  ctx.fillStyle = "#8b9bb0"; ctx.font = "9px sans-serif";
  ctx.textAlign = "right"; ctx.fillText(Math.round(pmax) + " kW", padL - 4, padT + 8);
  ctx.textAlign = "center"; ctx.fillText(vmax + " m/s", w - padR - 10, h - 5);
  ctx.fillText("viento (m/s)", w / 2, h - 5);
  // curva a nivel del mar
  ctx.strokeStyle = "#f59e0b"; ctx.lineWidth = 2; ctx.beginPath();
  curva.forEach((p, i) => { const X = sx(p[0]), Y = sy(p[1]); i ? ctx.lineTo(X, Y) : ctx.moveTo(X, Y); });
  ctx.stroke();
  // curva corregida por altitud (si hay resultado)
  if (ultimoResultado && ultimoResultado.factor_densidad < 0.999) {
    const fd = ultimoResultado.factor_densidad;
    ctx.strokeStyle = "#2dd4bf"; ctx.lineWidth = 2; ctx.setLineDash([4, 3]); ctx.beginPath();
    curva.forEach((p, i) => { const X = sx(p[0]), Y = sy(p[1] * fd); i ? ctx.lineTo(X, Y) : ctx.moveTo(X, Y); });
    ctx.stroke(); ctx.setLineDash([]);
    $("curvaNota").innerHTML = `<span class="swatch" style="background:#f59e0b"></span>nivel del mar ` +
      `<span class="swatch" style="background:#2dd4bf;margin-left:8px"></span>corregida a la altitud del sitio (×${fmt(fd,2)})`;
  }
}

// ===== ASISTENTE NEURO-SIMBOLICO (chat): LLM via servidor puente + motor de reglas =====
// El navegador NO llama al LLM directamente (expondria la clave y CORS lo bloquea).
// Habla con nuestro propio servidor Python (servidor_web.py), que llama a Claude/OpenAI/
// Ollama con la clave guardada en el entorno. Si el servidor no tiene LLM, caemos al
// analizador local (regex). Diccionario de lugares para ese modo de respaldo:
const LUGARES = {ibarra:2225, otavalo:2550, cotacachi:2400, urcuqui:2300, pimampiro:2100, atuntaqui:2360, "antonio ante":2360, miraval:2500,
  quito:2850, "la paz":3640, bogota:2640, madrid:667, "ciudad de mexico":2240, "punta arenas":35, copenhague:10, amsterdam:2, cusco:3400, nairobi:1795};

async function comprobarLLM() {
  try {
    const r = await fetch("/api/estado");
    if (!r.ok) throw new Error();
    const d = await r.json();
    if (!d.disponible) throw new Error("sin llm");
    $("llmEstado").textContent = d.fuente + " \u2713";
    $("llmEstado").className = "pill";
    $("chatAyuda").innerHTML = "El asistente usa <b>" + d.fuente + "</b> para entender tu pregunta; " +
      "la f\u00edsica la calcula el motor de reglas.";
    return true;
  } catch (e) {
    $("llmEstado").textContent = "modo local (sin LLM)";
    $("llmEstado").className = "pill warn";
    $("chatAyuda").innerHTML = "El servidor no tiene un LLM configurado, o abriste la p\u00e1gina con file://. " +
      "Se usar\u00e1 un analizador simple. Para el asistente completo, inicia la web con <code>servir.bat</code> " +
      "y una clave configurada (ANTHROPIC_API_KEY).";
    return false;
  }
}

async function interpretarLLM(texto) {
  const r = await fetch("/api/interpretar", {
    method: "POST", headers: {"content-type": "application/json"},
    body: JSON.stringify({texto}),
  });
  if (!r.ok) throw new Error("HTTP " + r.status);
  const p = await r.json();
  if (!p._fuente) p._fuente = "LLM";
  return p;
}

function interpretarRegex(texto) {
  const t = texto.toLowerCase();
  const d = {intencion: "disenar", viento: null, temp: null, altura: null, lugar: null, _fuente: "analizador local"};
  for (const [lug, alt] of Object.entries(LUGARES)) if (t.includes(lug)) { d.lugar = lug; d.altura = alt; break; }
  let m = t.match(/(\d+[.,]?\d*)\s*(m\/s|metros por segundo)/);
  if (m) d.viento = parseFloat(m[1].replace(",", "."));
  m = t.match(/(\d+[.,]?\d*)\s*(\u00b0c|grados)/);
  if (m) d.temp = parseFloat(m[1].replace(",", "."));
  m = t.replace(/\d+[.,]?\d*\s*m\/s/, "").match(/(\d{3,}[.,]?\d*)\s*(m\b|metros|msnm)/);
  if (m) d.altura = parseFloat(m[1].replace(",", "."));
  if (/(energia|energ\u00eda|cuanta|cu\u00e1nta|produce|genera|kwh)/.test(t)) d.intencion = "energia";
  return d;
}

function construirSitio(v, temp, altura) {
  const meses = ["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"];
  const dias = [31,28,31,30,31,30,31,31,30,31,30,31];
  return {v_anual: v, temp, altura, kWeibull: kRegional(altura)[0],
          meses: meses.map((mm, i) => ({mes: mm, v, horas: Math.round(dias[i]*24*(v>=3?0.68:0.1))}))};
}

function burbuja(quien, html) {
  const log = $("chatLog"), esUser = quien === "user";
  const div = document.createElement("div");
  div.style.cssText = "max-width:85%;padding:10px 12px;border-radius:10px;font-size:13px;" +
    (esUser ? "align-self:flex-end;background:#0e3a34;color:#d7fff6" : "align-self:flex-start;background:#0f1a24;border:1px solid var(--line)");
  div.innerHTML = html; log.appendChild(div); log.scrollTop = log.scrollHeight;
  return div;
}

async function enviarChat() {
  const inp = $("chatInput"), texto = inp.value.trim();
  if (!texto) return;
  inp.value = ""; burbuja("user", esc(texto));
  const pensando = burbuja("bot", "<i>pensando\u2026</i>");
  let d;
  try { d = await interpretarLLM(texto); } catch (e) { d = interpretarRegex(texto); }
  // Parametros faltantes: valores neutros y honestos (no atados a ningun sitio).
  const notas = [];
  if (d.viento == null || d.viento === "") { d.viento = 4.5; notas.push("viento no indicado (se asume 4,5 m/s)"); }
  if (d.temp == null || d.temp === "") d.temp = 15;
  if (d.altura == null || d.altura === "") { d.altura = 0; notas.push("altitud no determinada (se asume nivel del mar; indicala para corregir por densidad)"); }
  d.viento = Number(d.viento); d.temp = Number(d.temp); d.altura = Number(d.altura);
  const sitio = construirSitio(d.viento, d.temp, d.altura);
  const r = simular(sitio);
  const ag = r.modelo, dis = r.diseno;
  const lugar = d.lugar ? d.lugar[0].toUpperCase() + d.lugar.slice(1) : "el sitio indicado";
  let resp = `Para <b>${esc(lugar)}</b> (viento ${fmt(d.viento,1)} m/s, ${fmt0(d.altura)} m) se recomienda un ` +
    `<b>${ag.tipo}</b> de ${fmt(ag.kw,1)} kW (${ag.palas} palas, rotor ${fmt(ag.rotor,1)} m).`;
  if (d.intencion === "energia") {
    if (r.tiene_curva) {
      // same assumption as the Python assistant: typed wind -> corrected-reanalysis uncertainty
      const corr = correccionEra5(sitio.altura), [k, sk] = kRegional(sitio.altura);
      const rg = rangoEnergia(funcionEnergia(r.modelo, r.diseno.densidad), sitio.v_anual, k, corr.sigma_ln, corr.t, sk);
      const base = r.energia_anual_curva, q = x => rg.p50 > 0 ? fmt0(base * x / rg.p50) : "\u2014";
      resp += ` Producir\u00eda del orden de <b>${fmt0(base)} kWh/a\u00f1o</b> (factor de planta ${fmt(r.factor_planta*100,0)} %; ` +
        `Weibull k = ${fmt(k, 2)}, regi\u00f3n ${corr.region}), con un rango P90\u2013P10 de ${q(rg.p90)} a ${q(rg.p10)} kWh/a\u00f1o, corregido por altitud.`;
    }
    else resp += " (Ese modelo no tiene curva de potencia cargada para estimar energ\u00eda.)";
  }
  if (notas.length) resp += ` <span style='color:var(--mut)'>[${notas.join("; ")}]</span>`;
  const traza = "<div style='margin-top:8px;font-size:11px;color:var(--mut);border-top:1px solid var(--line);padding-top:6px'>" +
    `<b>[${esc(d._fuente)}]</b> \u2192 viento=${d.viento}, temp=${d.temp}, altura=${d.altura}, intenci\u00f3n=${esc(d.intencion)}<br>` +
    `<b>[motor de reglas]</b> \u2192 densidad=${fmt(dis.densidad,3)}, K=${fmt(dis.K,2)}, C=${fmt(dis.C,2)}, potencia=${fmt(dis.POTKW,1)} kW</div>`;
  pensando.innerHTML = resp + traza;
  $("chatLog").scrollTop = $("chatLog").scrollHeight;
}

// ---------- Carga de un sitio nuevo (CSV de viento + mapa) ----------
const MESES_N = ["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"];

function histDe(vs) {
  const h = new Array(80).fill(0);
  vs.forEach(v => { if (v <= 40) h[Math.min(79, Math.floor(v / 0.5))]++; });
  return h;
}

function parsearCSVViento(texto) {
  const lineas = texto.split(/\r?\n/).filter(l => l.trim());
  if (!lineas.length) throw new Error("CSV vacío");
  const sep = lineas[0].includes(";") && !lineas[0].includes(",") ? ";" : ",";
  const cab = lineas[0].split(sep).map(s => s.trim().toLowerCase().replace(/^\ufeff/, ""));
  const iv = cab.indexOf("velocidad"), it = cab.indexOf("temperatura"), im = cab.indexOf("mes");
  if (iv < 0) throw new Error("El CSV debe tener una columna 'velocidad'");
  const porMes = {}; MESES_N.forEach(m => porMes[m] = []);
  const sinMes = [], temps = [];
  for (let i = 1; i < lineas.length; i++) {
    const c = lineas[i].split(sep);
    const v = parseFloat((c[iv] || "").replace(",", "."));
    if (isNaN(v) || v > 40) continue;
    if (it >= 0) { const t = parseFloat((c[it] || "").replace(",", ".")); if (!isNaN(t)) temps.push(t); }
    const mes = im >= 0 ? (c[im] || "").trim().toLowerCase() : null;
    if (mes && porMes[mes]) porMes[mes].push(v); else sinMes.push(v);
  }
  // si no hay columna mes, reparte todas las lecturas en los 12 meses por igual
  let meses;
  const todas = [...sinMes, ...Object.values(porMes).flat()];
  if (!todas.length) throw new Error("No se encontraron velocidades válidas");
  if (im >= 0 && sinMes.length === 0) {
    meses = MESES_N.map(m => {
      const vs = porMes[m];
      return {mes: m, v: vs.length ? vs.reduce((a, b) => a + b, 0) / vs.length : 0,
              horas: vs.filter(v => v >= 3 && v <= 25).length, hist: histDe(vs)};
    });
  } else {
    const media = todas.reduce((a, b) => a + b, 0) / todas.length;
    const histAnual = histDe(todas), horasAnual = todas.filter(v => v >= 3 && v <= 25).length;
    meses = MESES_N.map(m => ({mes: m, v: media, horas: Math.round(horasAnual / 12),
              hist: histAnual.map(x => x / 12)}));
  }
  const vAnual = todas.reduce((a, b) => a + b, 0) / todas.length;
  const tMedia = temps.length ? temps.reduce((a, b) => a + b, 0) / temps.length : 12;
  return {v_anual: +vAnual.toFixed(2), temp: +tMedia.toFixed(1), meses,
          K: kDesdeDatos(todas), nLecturas: todas.length};
}

// Genera y descarga un CSV de estacion de ejemplo (mismo esquema que el parser espera),
// para que el usuario vea el formato y pueda probar la carga sin datos propios.
function descargarEjemploCSV() {
  const base = [7.5, 7.8, 7.2, 6.5, 6.0, 6.3, 7.0, 7.6, 8.0, 7.9, 7.4, 7.1];
  let csv = "mes,velocidad,temperatura\n";
  MESES_N.forEach((m, mi) => {
    for (let d = 0; d < 4; d++) for (let h = 0; h < 24; h++) {
      const diurno = 1 + 0.25 * Math.sin((h - 9) / 24 * 2 * Math.PI);
      const v = Math.max(0, base[mi] * diurno + (Math.random() * 2.4 - 1.2)).toFixed(1);
      const t = (16 + 4 * Math.sin((mi - 3) / 12 * 2 * Math.PI) + (Math.random() * 2 - 1)).toFixed(1);
      csv += `${m},${v},${t}\n`;
    }
  });
  const blob = new Blob([csv], {type: "text/csv"});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "estacion_ejemplo.csv";
  document.body.appendChild(a); a.click(); a.remove();
  URL.revokeObjectURL(a.href);
}

$("fileViento").addEventListener("change", ev => {
  const f = ev.target.files[0]; if (!f) return;
  const lector = new FileReader();
  lector.onload = () => {
    try {
      const s = parsearCSVViento(lector.result);
      const altura = parseFloat($("altura").value) || 2500;
      sitioSel = {nombre: f.name.replace(/\.csv$/i, ""), v_anual: s.v_anual, temp: s.temp,
                  altura, meses: s.meses, K: s.K, real: true};
      $("viento").value = s.v_anual; $("temp").value = s.temp;
      $("sitePill").textContent = sitioSel.nombre;
      document.querySelectorAll(".marker").forEach(x => x.classList.remove("sel"));
      $("cargaEstado").innerHTML = `✓ Cargadas ${s.nLecturas} lecturas · viento medio ` +
        `${s.v_anual} m/s · K estimado de tus datos = ${s.K ? s.K.toFixed(2) : "—"}`;
      recalcular();
    } catch (e) { $("cargaEstado").innerHTML = "⚠️ " + e.message; }
  };
  lector.readAsText(f);
});

// ---------- Init ----------
pintarCatalogo();
initMapa();
seleccionarSitio(0);
comprobarLLM();
