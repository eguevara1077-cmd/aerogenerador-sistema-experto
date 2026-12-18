// Motor de calculo: puerto a JavaScript del Sistema Experto (aer6.kbs) y del
// Simulador (Formsimulacion.frm). Equivalente a aerogenerador_experto.py / simulador.py.

const COEF = {C0: 0.886259184149, C1: 0.00852888014766, C2: 0.0257748943765,
              C3: -0.00211760028167, C4: 0.0006643584};
const R = 287.0, H = 8435.0, P0 = 101325.0;
const CUT_IN = 3.0, CUT_OUT = 25.0;

// Densidad: interpolacion bilineal sobre la tabla real DENSID; respaldo barometrico.
function densidad(tempC, alturaM) {
  if (typeof DENSID !== "undefined" && DENSID.length) {
    const alturas = [...new Set(DENSID.map(r => r[0]))].sort((a, b) => a - b);
    const temps = [...new Set(DENSID.map(r => r[1]))].sort((a, b) => a - b);
    const a = Math.min(Math.max(alturaM, alturas[0]), alturas[alturas.length - 1]);
    const t = Math.min(Math.max(tempC, temps[0]), temps[temps.length - 1]);
    const a0 = Math.max(...alturas.filter(x => x <= a));
    const a1 = Math.min(...alturas.filter(x => x >= a));
    const t0 = Math.max(...temps.filter(x => x <= t));
    const t1 = Math.min(...temps.filter(x => x >= t));
    const get = (aa, tt) => {
      const row = DENSID.find(r => r[0] === aa && r[1] === tt);
      return row ? row[2] : null;
    };
    const q00 = get(a0, t0), q01 = get(a0, t1), q10 = get(a1, t0), q11 = get(a1, t1);
    if ([q00, q01, q10, q11].every(x => x !== null)) {
      const fa = a1 === a0 ? 0 : (a - a0) / (a1 - a0);
      const ft = t1 === t0 ? 0 : (t - t0) / (t1 - t0);
      const c0 = q00 * (1 - ft) + q01 * ft;
      const c1 = q10 * (1 - ft) + q11 * ft;
      return c0 * (1 - fa) + c1 * fa;
    }
  }
  const T = 273.2 + tempC;
  return (P0 * Math.exp(-alturaM / H)) / (R * T);
}

// Funcion Gamma (aprox. de Lanczos) — JS no la trae de serie.
function gammaFn(z) {
  const g = 7;
  const c = [0.99999999999980993, 676.5203681218851, -1259.1392167224028,
    771.32342877765313, -176.61502916214059, 12.507343278686905,
    -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];
  if (z < 0.5) return Math.PI / (Math.sin(Math.PI * z) * gammaFn(1 - z));
  z -= 1;
  let x = c[0];
  for (let i = 1; i < g + 2; i++) x += c[i] / (z + i);
  const t = z + g + 0.5;
  return Math.sqrt(2 * Math.PI) * t ** (z + 0.5) * Math.exp(-t) * x;
}

// Estima K de la dispersion real (Justus): k = (sigma/media)^(-1.086).
function kDesdeDatos(velocidades) {
  const vs = velocidades.filter(v => v != null && v >= 0 && v <= 40);
  if (vs.length < 10) return null;
  const media = vs.reduce((a, b) => a + b, 0) / vs.length;
  if (media <= 0) return null;
  const varr = vs.reduce((a, b) => a + (b - media) ** 2, 0) / vs.length;
  const sigma = Math.sqrt(varr);
  if (sigma <= 0) return null;
  return (sigma / media) ** (-1.086);
}

function factoresWeibull(v, K) {
  if (K == null) {
    K = 0.94 * Math.sqrt(v);
    const X = 4 * (1 + 1 / K) - 6;
    const Cp = COEF.C0 + COEF.C1 * X + COEF.C2 * X ** 2 + COEF.C3 * X ** 3 + COEF.C4 * X ** 4;
    return {K, C: v / Cp};
  }
  return {K, C: v / gammaFn(1 + 1 / K)};  // C exacto con Gamma cuando hay K de datos
}

function weibullPdf(v, C, k = 2) {
  return (k / C) * (v / C) ** (k - 1) * Math.exp(-((v / C) ** k));
}

function potencia(viento, tempC, alturaM, C, k = 2) {
  const rho = densidad(tempC, alturaM);
  if (C == null) C = factoresWeibull(viento).C;
  const densPot = v => 0.5 * rho * v ** 3 * weibullPdf(v, C, k);
  let T3 = (densPot(0) + densPot(20)) / 2, v = 0;
  for (let i = 1; i <= 99; i++) { v += 0.2; T3 += densPot(v) * 100; }
  const POT = T3 * 0.2;
  return {densidad: rho, C, POT_W: POT, POTKW: POT / 1000};
}

// Reglas Rango1..Rango51: potencia teorica -> potencia comercial estandar.
const RANGOS = [
  [0, 1.10, "-0.1"], [1.10, 1.91, 0.99], [1.91, 5.99, "-1"], [6, 6.99, "-2"],
  [7, 7.99, "-3"], [8, 8.99, "-1"], [9, 9.99, "-2"], [10, 10.99, "-1"],
  [11, 11.99, "-2"], [12, 12.99, "-1"], [13, 13.99, "-2"], [14, 14.99, "-3"],
  [15, 15.99, "-1"], [16, 16.99, "-2"], [17, 17.99, "-3"], [18, 18.99, "-4"],
  [19, 19.99, "-5"], [20, 24.99, "-5"], [25, 29.99, "-10"], [30, 39.99, "-10"],
  [40, 49.99, "-10"], [50, 59.99, "-10"], [60, 69.99, "-10"], [70, 79.99, "-10"],
  [80, 89.99, "-10"], [90, 99.99, "-10"], [100, 109.99, "-10"], [110, 119.99, "-20"],
  [120, 124.99, "-30"], [125, 149.99, "-25"], [150, 174.99, "-25"], [175, 199.99, "-50"],
  [200, 249.99, "-50"], [250, 299.99, "-50"], [300, 349.99, "-50"], [350, 399.99, "-50"],
  [400, 449.99, "-50"], [450, 499.99, "-50"], [500, 549.99, "-50"], [550, 599.99, "-50"],
  [600, 649.99, "-50"], [650, 699.99, "-50"], [700, 749.99, "-50"], [750, 799.99, "-50"],
  [800, 849.99, "-50"], [850, 899.99, "-100"], [900, 949.99, "-150"], [950, 999.99, "-200"],
  [1000, 1299.99, 900], [1300, 2499.99, 1200], [2500, Infinity, 2400],
];

function potenciaComercial(potkw) {
  for (const [lo, hi, aj] of RANGOS) {
    if (potkw >= lo && potkw <= hi) {
      return (typeof aj === "string") ? potkw + parseFloat(aj) : aj;
    }
  }
  return potkw;
}

function seleccionarAerogenerador(potaux) {
  if (typeof CATALOGO === "undefined" || !CATALOGO.length) return null;
  return CATALOGO.reduce((best, r) =>
    Math.abs(r.kw - potaux) < Math.abs(best.kw - potaux) ? r : best);
}

function disenar(viento, tempC, alturaM, Kdato) {
  const esDatos = Kdato != null;
  const {K, C} = factoresWeibull(viento, Kdato);
  const p = potencia(viento, tempC, alturaM, C, esDatos ? K : 2);
  p.K = K;
  p.WE = weibullPdf(viento, C);
  p.POTAUX = potenciaComercial(p.POTKW);
  p.aerogenerador = seleccionarAerogenerador(p.POTAUX);
  return p;
}

// Potencia (kW) interpolada de una curva real para una velocidad v.
function potenciaCurva(v, curva) {
  if (!curva || !curva.length || v < curva[0][0] || v > curva[curva.length - 1][0]) return 0;
  for (let i = 1; i < curva.length; i++) {
    const [v0, p0] = curva[i - 1], [v1, p1] = curva[i];
    if (v <= v1) {
      if (v1 === v0) return Math.max(0, p1);
      return Math.max(0, p0 + (p1 - p0) * (v - v0) / (v1 - v0));
    }
  }
  return Math.max(0, curva[curva.length - 1][1]);
}

// AEP real por curva de potencia, usando el histograma de viento del mes.
// hist: 80 bins de 0.5 m/s. factorDensidad escala la potencia por altitud
// (P_sitio = P_curva * rho_sitio/1.225). Devuelve kWh del mes.
function energiaPorCurvaMes(hist, curva, factorDensidad = 1) {
  if (!hist || !curva) return 0;
  let e = 0;
  for (let b = 0; b < hist.length; b++) {
    const vcentro = b * 0.5 + 0.25;
    e += hist[b] * potenciaCurva(vcentro, curva) * factorDensidad; // horas * kW
  }
  return e;
}

// Synthetic Weibull histogram (80 bins of 0.5 m/s) for sites without hourly data. The shape k
// is the regional one validated with measured stations (sierra ~1.5, coast ~2.25), not k = 2.
function histWeibull(vMedia, k, horasTotales) {
  const c = vMedia / gammaFn(1 + 1 / k);
  const F = x => 1 - Math.exp(-((x / c) ** k)); // Weibull CDF
  const hist = new Array(80).fill(0);
  for (let b = 0; b < 80; b++) hist[b] = (F(b * 0.5 + 0.5) - F(b * 0.5)) * horasTotales;
  return hist;
}

// Simula un MODELO concreto en un sitio. modelo = objeto del CATALOGO.
// energia teorica = horas_operacion(3..25) * nominal; energia por curva real
// corregida por densidad de altitud. Devuelve tablas mensuales y totales.
function simularModelo(sitio, modelo, densidadSitio) {
  const pnom = modelo.kw;
  const curva = (typeof CURVAS !== "undefined" && modelo) ? CURVAS[modelo.tipo] : null;
  const factorDensidad = densidadSitio / 1.225;
  let anual = 0, anualCurva = 0;
  const meses = (sitio.meses || []).map(m => {
    const e = m.horas * pnom;                 // metodo teorico (nominal x horas)
    anual += e;
    let eCurva = 0;
    if (curva) {
      const hist = m.hist || histWeibull(m.v, sitio.kWeibull || 2, m.horas / 0.68);
      eCurva = energiaPorCurvaMes(hist, curva, factorDensidad);
      anualCurva += eCurva;
    }
    return {mes: m.mes, v: m.v, horas: m.horas, energia: e, energiaCurva: eCurva};
  });
  const factorPlanta = (curva && pnom) ? (anualCurva / (pnom * 8760)) : null;
  return {modelo, potencia_nominal: pnom, meses,
          energia_anual: anual, energia_anual_curva: anualCurva,
          factor_densidad: factorDensidad, factor_planta: factorPlanta,
          tiene_curva: !!curva, curva};
}

// Simulador anual con el modelo RECOMENDADO por el experto.
function simular(sitio, modeloForzado) {
  // usa K derivado de los datos del sitio si viene (sitio.K); si no, modo tesis.
  const d = disenar(sitio.v_anual, sitio.temp, sitio.altura, sitio.K != null ? sitio.K : undefined);
  const modelo = modeloForzado || d.aerogenerador;
  const r = simularModelo(sitio, modelo, d.densidad);
  r.diseno = d;
  return r;
}

// ---------- Ruta FISICA generalizada: por DIAMETRO DE ROTOR o POTENCIA OBJETIVO ----------
// Reproduce casos utility-scale (p. ej. Villonaco). Weibull Rayleigh (k=2) por defecto
// cuando solo se conoce la media. AEP = integral P(v)*f(v) dv * 8760, con curva real si
// existe (escalada por densidad rho/1.225) o fallback Cp: P=min(0.5*rho*A*v^3*Cp, rated).
// perdidas: factor de parque (estela+disponibilidad+electricas+hielo), p.ej. 0.15-0.20.
const RHO_REF = 1.225, CP_DEFECTO = 0.42, HORAS_ANIO = 8760;

function weibullDesdeMedia(vMedia, k = 2) {
  if (vMedia <= 0 || k <= 0) return {k, C: 0};
  return {k, C: vMedia / gammaFn(1 + 1 / k)};
}

function aepPorCurva(curva, k, C, rho, ratedKw, perdidas = 0, paso = 0.1) {
  const factor = rho / RHO_REF;
  let bruta = 0;
  for (let v = paso / 2; v < 30; v += paso)
    bruta += potenciaCurva(v, curva) * factor * weibullPdf(v, C, k) * paso * HORAS_ANIO;
  const neta = bruta * (1 - perdidas);
  return {metodo: "curva", aep_bruta_kwh: bruta, aep_kwh: neta,
          factor_planta: ratedKw > 0 ? neta / (ratedKw * HORAS_ANIO) : 0, perdidas};
}

function aepPorCp(areaM2, k, C, rho, ratedKw, cp = CP_DEFECTO, cutIn = 3,
                  cutOut = CUT_OUT, perdidas = 0, paso = 0.1) {
  let bruta = 0;
  for (let v = paso / 2; v < 30; v += paso) {
    const p = (v >= cutIn && v <= cutOut)
      ? Math.min(0.5 * rho * areaM2 * v ** 3 * cp / 1000, ratedKw) : 0;
    bruta += p * weibullPdf(v, C, k) * paso * HORAS_ANIO;
  }
  const neta = bruta * (1 - perdidas);
  return {metodo: "cp", cp, aep_bruta_kwh: bruta, aep_kwh: neta,
          factor_planta: ratedKw > 0 ? neta / (ratedKw * HORAS_ANIO) : 0, perdidas};
}

// opts: {curva, cp, cutIn, cutOut, perdidas, k, nTurbinas}
function disenarPorRotor(vMedia, tempC, alturaM, dRotorM, ratedKw, opts = {}) {
  const {cp = CP_DEFECTO, cutIn = 3, cutOut = CUT_OUT,
         perdidas = 0, k: kIn = 2, nTurbinas = 1, curva = null} = opts;
  const rho = densidad(tempC, alturaM);
  const area = Math.PI * (dRotorM / 2) ** 2;
  const {k, C} = weibullDesdeMedia(vMedia, kIn);
  const r = curva ? aepPorCurva(curva, k, C, rho, ratedKw, perdidas)
                  : aepPorCp(area, k, C, rho, ratedKw, cp, cutIn, cutOut, perdidas);
  r.densidad = rho; r.area_m2 = area; r.k = k; r.C = C;
  r.d_rotor_m = dRotorM; r.rated_kw = ratedKw; r.n_turbinas = nTurbinas;
  r.pot_media_kw = r.aep_kwh / HORAS_ANIO;
  r.aep_parque_kwh = r.aep_kwh * nTurbinas;
  r.pot_instalada_kw = ratedKw * nTurbinas;
  return r;
}

function seleccionarPorPotencia(pObjetivoKw) {
  if (typeof CATALOGO === "undefined" || !CATALOGO.length) return null;
  return CATALOGO.reduce((best, r) => {
    const d = Math.abs(r.kw - pObjetivoKw), db = Math.abs(best.kw - pObjetivoKw);
    if (d < db) return r;
    if (d === db && (r.rotor || 0) > (best.rotor || 0)) return r;
    return best;
  });
}

// opts: {perdidas, k, nTurbinas, cp}
function disenarPorPotencia(vMedia, tempC, alturaM, pObjetivoKw, opts = {}) {
  const ag = seleccionarPorPotencia(pObjetivoKw);
  if (!ag) return {aerogenerador: null, error: "catalogo vacio"};
  const curva = (typeof CURVAS !== "undefined") ? CURVAS[ag.tipo] : null;
  // Cut-in from the catalog (same as diseno_fisico.disenar_por_potencia); 3 m/s if missing.
  const r = disenarPorRotor(vMedia, tempC, alturaM, ag.rotor, ag.kw,
    {curva, cp: opts.cp, cutIn: ag.cut_in || 3, perdidas: opts.perdidas, k: opts.k,
     nTurbinas: opts.nTurbinas});
  r.aerogenerador = ag;
  r.p_objetivo_kw = pObjetivoKw;
  return r;
}

// ---------- Uncertainty: P90 / P50 / P10 (port of aerogenerador/dominio/incertidumbre.py) ----------
// Calibrated with measured wind at several stations; CALIBRACION comes from datos.js, generated
// from datos/evidencia_validacion.csv, so both engines use the same factors, k and spreads.
function regionDe(alturaM) {
  return alturaM >= CALIBRACION.altitud_sierra_m ? "sierra" : "costa";
}

// Regional factor to apply to ERA5 wind, with the log-space spread and t quantile for a NEW site.
function correccionEra5(alturaM) {
  const region = regionDe(alturaM);
  return {region, factor: CALIBRACION.factor_era5[region],
          sigma_ln: CALIBRACION.sigma_ln_factor[region] * Math.sqrt(1 + 1 / CALIBRACION.n_region[region]),
          t: CALIBRACION.t90[region]};
}

function kRegional(alturaM) {
  return [CALIBRACION.k[regionDe(alturaM)], CALIBRACION.sigma_k];
}

// Log-space wind uncertainty of a measured series of `anios` years.
function sigmaVientoMedido(anios) {
  return Math.sqrt(CALIBRACION.sigma_medicion ** 2 + (CALIBRACION.cv_interanual / Math.sqrt(Math.max(anios, 1e-9))) ** 2);
}

// energia(v, k) -> annual kWh of a catalog turbine: real curve if there is one, else Cp model.
function funcionEnergia(ag, rho, perdidas = 0) {
  const curva = (typeof CURVAS !== "undefined") ? CURVAS[ag.tipo] : null;
  if (curva) return (v, k) => aepPorCurva(curva, k, weibullDesdeMedia(v, k).C, rho, ag.kw, perdidas).aep_kwh;
  const area = Math.PI * ((ag.rotor || 0) / 2) ** 2, cutIn = ag.cut_in || 3;
  return (v, k) => aepPorCp(area, k, weibullDesdeMedia(v, k).C, rho, ag.kw, CP_DEFECTO, cutIn,
                            CUT_OUT, perdidas).aep_kwh;
}

// P90/P50/P10 of the annual energy: the wind quantiles are propagated through energia itself
// (asymmetric range); Weibull shape and power curve/density are added in quadrature on ln E.
function rangoEnergia(energia, v50, k, sigmaLnV, t = CALIBRACION.z90, sigmaK = 0,
                      sigmaCurva = CALIBRACION.sigma_curva) {
  const p50 = energia(v50, k);
  if (p50 <= 0) {
    return {p50: 0, p90: 0, p10: 0, t,
            componentes: {viento_baja: 0, viento_alta: 0, forma_k: 0, curva_densidad: sigmaCurva}};
  }
  const eBaja = energia(v50 * Math.exp(-t * sigmaLnV), k);
  const eAlta = energia(v50 * Math.exp(t * sigmaLnV), k);
  const vientoBaja = eBaja > 0 ? (Math.log(p50) - Math.log(eBaja)) / t : Infinity;
  const vientoAlta = (Math.log(eAlta) - Math.log(p50)) / t;
  let forma = 0;
  if (sigmaK) {
    const e1 = energia(v50, k + sigmaK), e2 = energia(v50, Math.max(k - sigmaK, 0.5));
    if (e1 > 0 && e2 > 0) forma = Math.abs(Math.log(e1) - Math.log(e2)) / 2;
  }
  const otros = sigmaCurva ** 2 + forma ** 2;
  const p90 = vientoBaja === Infinity ? 0 : p50 * Math.exp(-t * Math.sqrt(vientoBaja ** 2 + otros));
  const p10 = p50 * Math.exp(t * Math.sqrt(vientoAlta ** 2 + otros));
  return {p50, p90, p10, t,
          componentes: {viento_baja: vientoBaja, viento_alta: vientoAlta, forma_k: forma, curva_densidad: sigmaCurva}};
}
