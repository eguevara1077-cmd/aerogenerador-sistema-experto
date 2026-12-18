"""
Parity tests between the Python engine and its JavaScript port (web/motor.js).

The web interface runs web/datos.js + web/motor.js in the browser; the CLI runs the
Python modules. Both must give the same numbers, otherwise the "verifiable
reconstruction" claim only holds for one of them. These tests evaluate the same
cases in both engines and compare the results.

Requires Node.js on PATH; the whole module is skipped when it is not available.

    cd analisis
    python -m unittest tests.test_paridad_js -v
"""
import json
import os
import shutil
import subprocess
import unittest

from aerogenerador import rutas
from aerogenerador.datos import locales
from aerogenerador.dominio import curvas as CP
from aerogenerador.dominio import diseno_fisico as DF
from aerogenerador.dominio import experto as E
from aerogenerador.dominio import incertidumbre as I
from aerogenerador.dominio import simulador as S

_WEB = str(rutas.WEB)
_NODE = shutil.which("node")

# ---- Shared cases (evaluated identically in Python and JS) ----
CASOS_DENSIDAD = [(12, 2500), (15, 0), (10, 3640), (20, 1234), (-60, 9000), (50, -100)]
CASOS_WEIBULL = [(7.0, None), (4.0, None), (10.0, None), (7.0, 1.8), (5.0, 3.2)]
CASOS_DISENO = [(4.0, 14.0, 2200.0, None), (7.0, 12.0, 2500.0, None),
                (10.0, 10.0, 2800.0, None), (7.0, 12.0, 2500.0, 1.8),
                (12.7, 11.0, 2700.0, None)]
CASOS_COMERCIAL = [0.05, 0.5, 1.5, 3.0, 6.5, 14.2, 22.0, 120.0, 130.0, 600.0,
                   980.0, 1100.0, 2000.0, 5000.0]
VELOCIDADES_CURVA = [0.0, 2.9, 3.0, 4.25, 7.5, 11.0, 13.3, 20.0, 25.0, 25.1, 40.0]
CASOS_ROTOR_CP = [(6.0, 15.0, 0.0, 10.0, 10.0), (12.7, 11.0, 2700.0, 70.0, 1500.0),
                  (4.5, 12.0, 2500.0, 3.7, 2.1)]
CASOS_POTENCIA = [(5.0, 12.0, 2500.0, 0.4), (6.0, 12.0, 2500.0, 2.0),
                  (6.0, 15.0, 500.0, 10.0), (7.0, 15.0, 0.0, 100.0),
                  (12.7, 11.0, 2700.0, 1500.0), (9.0, 15.0, 0.0, 4000.0),
                  (6.0, 12.0, 2500.0, 20.0),
                  # Catalog models WITHOUT a power curve and cut-in != 3 m/s (Cp fallback):
                  (5.0, 12.0, 2500.0, 2.5), (6.0, 15.0, 0.0, 50.0), (8.0, 15.0, 0.0, 4260.0)]
# Uncertainty model: (turbine, rho, v50, k, sigma_ln_v, t, sigma_k). Curve, Cp and a low-wind
# case whose P90 hits zero energy.
CASOS_RANGO = [("Bergey Excel 10", 0.9, 3.5, 1.49, 0.14, 1.638, 0.115),
               ("Britwind H5 (R9000)", 0.9, 4.0, 1.49, 0.14, 1.638, 0.115),
               ("Vestas V27", 1.2, 6.0, 2.25, 0.15, 1.638, 0.115),
               ("SWIFT", 0.9, 2.0, 1.5, 0.6, 1.638, 0.1)]
ALTITUDES_REGION = [2500.0, 1500.0, 1499.0, 10.0]

_JS_HARNESS = r"""
const C = JSON.parse(process.argv[process.argv.length - 1]);
const out = {};
out.densidad = C.densidad.map(([t, a]) => densidad(t, a));
out.weibull = C.weibull.map(([v, k]) => { const r = factoresWeibull(v, k === null ? undefined : k); return [r.K, r.C]; });
out.diseno = C.diseno.map(([v, t, a, k]) => {
  const r = disenar(v, t, a, k === null ? undefined : k);
  return {densidad: r.densidad, K: r.K, C: r.C, POTKW: r.POTKW, WE: r.WE,
          POTAUX: r.POTAUX, tipo: r.aerogenerador ? r.aerogenerador.tipo : null};
});
out.comercial = C.comercial.map(p => potenciaComercial(p));
out.curvas = {};
for (const tipo of Object.keys(CURVAS)) {
  out.curvas[tipo] = {puntos: CURVAS[tipo], valores: C.vcurva.map(v => potenciaCurva(v, CURVAS[tipo]))};
}
out.catalogo = CATALOGO.map(r => [r.tipo, r.kw, r.rotor, r.cut_in]);
const pick = r => ({metodo: r.metodo, aep_kwh: r.aep_kwh, factor_planta: r.factor_planta,
                    densidad: r.densidad, C: r.C, aep_parque_kwh: r.aep_parque_kwh,
                    tipo: r.aerogenerador ? r.aerogenerador.tipo : null});
out.rotor_cp = C.rotor_cp.map(([v, t, a, d, kw]) => pick(disenarPorRotor(v, t, a, d, kw)));
out.villonaco = pick(disenarPorRotor(12.7, 11, 2700, 70, 1500,
  {curva: CURVAS["GW70/1500"], perdidas: 0.18, nTurbinas: 11}));
try {  // isolated: a failure here must only fail test_simulador_miraval
  const sim = simular(SITIOS.find(s => s.real));
  out.simulador = {tipo: sim.modelo.tipo, potencia: sim.potencia_nominal, K: sim.diseno.K,
                   horas: sim.meses.map(m => m.horas), energia: sim.meses.map(m => m.energia),
                   anual: sim.energia_anual};
} catch (e) { out.simulador = {error: String(e)}; }
out.potencia = C.potencia.map(([v, t, a, p]) => pick(disenarPorPotencia(v, t, a, p, {perdidas: 0.1})));
try {  // isolated: a failure here must only fail the uncertainty parity tests
  out.incert = {
    corr: C.altitudes.map(a => correccionEra5(a)),
    k: C.altitudes.map(a => kRegional(a)),
    medido: [1, 3].map(n => sigmaVientoMedido(n)),
    rangos: C.rangos.map(([tipo, rho, v, k, s, t, sk]) =>
      rangoEnergia(funcionEnergia(CATALOGO.find(m => m.tipo === tipo), rho), v, k, s, t, sk)),
  };
} catch (e) { out.incert = {error: String(e)}; }
process.stdout.write(JSON.stringify(out));
"""


def _ejecutar_js() -> dict:
    with open(os.path.join(_WEB, "datos.js"), encoding="utf-8") as f:
        datos = f.read()
    with open(os.path.join(_WEB, "motor.js"), encoding="utf-8") as f:
        motor = f.read()
    casos = {"densidad": CASOS_DENSIDAD, "weibull": CASOS_WEIBULL, "diseno": CASOS_DISENO,
             "comercial": CASOS_COMERCIAL, "vcurva": VELOCIDADES_CURVA,
             "rotor_cp": CASOS_ROTOR_CP, "potencia": CASOS_POTENCIA,
             "rangos": CASOS_RANGO, "altitudes": ALTITUDES_REGION}
    # The script goes through stdin (Windows caps the command line at ~32 KB).
    script = datos + "\n" + motor + "\n" + _JS_HARNESS
    proc = subprocess.run([_NODE, "-", json.dumps(casos)], input=script,
                          capture_output=True, text=True, encoding="utf-8", timeout=60)
    if proc.returncode != 0:
        raise RuntimeError("node failed: " + proc.stderr[-2000:])
    return json.loads(proc.stdout)


def _pick(r: dict) -> dict:
    ag = r.get("aerogenerador")
    return {"metodo": r["metodo"], "aep_kwh": r["aep_kwh"], "factor_planta": r["factor_planta"],
            "densidad": r["densidad"], "C": r["C"], "aep_parque_kwh": r["aep_parque_kwh"],
            "tipo": ag["TIPO"] if ag else None}


@unittest.skipIf(_NODE is None, "Node.js is not installed; JS parity not checked")
class TestParidadJS(unittest.TestCase):
    REL = 1e-9  # same formulas in double precision: only rounding noise is tolerated

    @classmethod
    def setUpClass(cls):
        cls.js = _ejecutar_js()

    def assertCerca(self, py, js, msg=""):
        if py is None or js is None:
            self.assertEqual(py, js, msg)
            return
        tol = max(abs(py), abs(js), 1e-12) * self.REL
        self.assertAlmostEqual(py, js, delta=tol, msg=msg)

    def assertDict(self, py: dict, js: dict, ctx: str):
        self.assertEqual(set(py), set(js), ctx)
        for clave, valor in py.items():
            if isinstance(valor, str) or valor is None:
                self.assertEqual(valor, js[clave], f"{ctx} [{clave}]")
            else:
                self.assertCerca(valor, js[clave], f"{ctx} [{clave}]")

    def test_densidad(self):
        for (t, a), js in zip(CASOS_DENSIDAD, self.js["densidad"]):
            self.assertCerca(E.densidad(t, a), js, f"densidad({t}, {a})")

    def test_factores_weibull(self):
        for (v, k), (k_js, c_js) in zip(CASOS_WEIBULL, self.js["weibull"]):
            k_py, c_py = E.factores_weibull(v, k)
            self.assertCerca(k_py, k_js, f"K({v}, {k})")
            # JS uses a Lanczos Gamma, Python math.gamma: agree to ~1e-13 relative
            self.assertCerca(c_py, c_js, f"C({v}, {k})")

    def test_disenar_ruta_legada(self):
        for (v, t, a, k), js in zip(CASOS_DISENO, self.js["diseno"]):
            r = E.disenar(v, t, a, k)
            py = {"densidad": r["densidad"], "K": r["K"], "C": r["C"], "POTKW": r["POTKW"],
                  "WE": r["WE"], "POTAUX": r["POTAUX_comercial"],
                  "tipo": r["aerogenerador"]["TIPO"] if r["aerogenerador"] else None}
            self.assertDict(py, js, f"disenar({v}, {t}, {a}, {k})")

    def test_potencia_comercial(self):
        for p, js in zip(CASOS_COMERCIAL, self.js["comercial"]):
            self.assertCerca(E.potencia_comercial(p), js, f"potencia_comercial({p})")

    def test_catalogo_identico(self):
        py = [[r["TIPO"], r["SALIDA"], float(r["ROTOR"]), float(r["CUT_IN_MS"])]
              for r in locales.catalogo()]
        self.assertEqual(py, self.js["catalogo"])

    def test_curvas_identicas(self):
        self.assertEqual(set(CP.CURVA_DE), set(self.js["curvas"]),
                         "models with a power curve differ between CSV map and datos.js")
        for tipo, archivo in CP.CURVA_DE.items():
            curva = CP.cargar_curva(archivo)
            js = self.js["curvas"][tipo]
            self.assertEqual([list(p) for p in curva], js["puntos"], f"curve points {tipo}")
            for v, vjs in zip(VELOCIDADES_CURVA, js["valores"]):
                self.assertCerca(CP.potencia_en(v, curva), vjs, f"potencia_en({v}) {tipo}")

    def test_disenar_por_rotor_cp(self):
        for (v, t, a, d, kw), js in zip(CASOS_ROTOR_CP, self.js["rotor_cp"]):
            r = DF.disenar_por_rotor(v, t, a, d_rotor_m=d, rated_kw=kw)
            self.assertDict(_pick(r), js, f"disenar_por_rotor({v}, {t}, {a}, {d}, {kw})")

    def test_villonaco_por_curva(self):
        r = DF.disenar_por_rotor(12.7, 11.0, 2700.0, d_rotor_m=70.0, rated_kw=1500.0,
                                 curva_archivo="GW70-1500.csv", perdidas=0.18, n_turbinas=11)
        self.assertDict(_pick(r), self.js["villonaco"], "Villonaco")

    def test_simulador_miraval(self):
        # Same station, same recommended turbine, same useful hours and energy in both engines.
        r = S.simular()
        js = self.js["simulador"]
        self.assertNotIn("error", js, js.get("error"))
        self.assertEqual(r["aerogenerador"]["TIPO"], js["tipo"])
        self.assertEqual(r["potencia_nominal_kw"], js["potencia"])
        self.assertCerca(r["K"], js["K"], "K de Weibull estimado de los datos")
        self.assertEqual([f["horas_habiles"] for f in r["meses"]], js["horas"])
        for f, e in zip(r["meses"], js["energia"]):
            self.assertCerca(f["energia_kwh"], e, f"energia {f['mes']}")
        self.assertCerca(r["energia_anual_kwh"], js["anual"], "energia anual")

    def _incert(self):
        js = self.js["incert"]
        self.assertNotIn("error", js, js.get("error"))
        return js

    def test_incertidumbre_correccion_y_k_regional(self):
        js = self._incert()
        for a, c_js, k_js in zip(ALTITUDES_REGION, js["corr"], js["k"]):
            c_py = I.correccion_era5(a)
            self.assertEqual(c_py["region"], c_js["region"], f"region({a})")
            for campo in ("factor", "sigma_ln", "t"):
                self.assertCerca(c_py[campo], c_js[campo], f"correccion_era5({a}) [{campo}]")
            k_py, sk_py = I.k_regional(a)
            self.assertCerca(k_py, k_js[0], f"k_regional({a})")
            self.assertCerca(sk_py, k_js[1], f"sigma_k({a})")
        for n, s_js in zip((1, 3), js["medido"]):
            self.assertCerca(I.sigma_viento_medido(n), s_js, f"sigma_viento_medido({n})")

    def test_incertidumbre_rango_de_energia(self):
        js = self._incert()
        cat = {r["TIPO"]: r for r in locales.catalogo()}
        for (tipo, rho, v, k, s, t, sk), r_js in zip(CASOS_RANGO, js["rangos"]):
            r_py = I.rango_energia(DF.funcion_energia(cat[tipo], rho), v, k, s, t, sk)
            ctx = f"rango_energia({tipo}, v={v})"
            for campo in ("p50", "p90", "p10", "t"):
                self.assertCerca(r_py[campo], r_js[campo], f"{ctx} [{campo}]")
            for campo, valor in r_py["componentes"].items():
                self.assertCerca(valor, r_js["componentes"][campo], f"{ctx} [{campo}]")

    def test_disenar_por_potencia(self):
        for (v, t, a, p), js in zip(CASOS_POTENCIA, self.js["potencia"]):
            r = DF.disenar_por_potencia(v, t, a, p, perdidas=0.1)
            self.assertDict(_pick(r), js, f"disenar_por_potencia({v}, {t}, {a}, {p})")


if __name__ == "__main__":
    unittest.main()
