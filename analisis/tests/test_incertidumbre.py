"""
Tests for the energy uncertainty model (dominio/incertidumbre.py) and its calibration from the
multi-station evidence table (datos/evidencia_validacion.csv).
"""
import statistics
import unittest
from math import exp, log, sqrt

from aerogenerador.dominio import incertidumbre as I


def fila(factor, region, k, cv=0.05):
    return {"factor_era5": factor, "region": region, "k_medido": k, "cv_interanual": cv}


FILAS = [fila(1.6, "sierra", 1.4, 0.02), fila(2.0, "sierra", 1.6, 0.08), fila(1.8, "sierra", 1.5),
         fila(1.2, "costa", 2.2, 0.04), fila(1.5, "costa", 2.3, 0.06)]


class TestCalibracion(unittest.TestCase):
    def test_factor_regional_media_geometrica(self):
        c = I.calibrar(FILAS)
        self.assertAlmostEqual(c.factor_era5["sierra"], exp(statistics.mean(map(log, (1.6, 2.0, 1.8)))))
        self.assertAlmostEqual(c.factor_era5["costa"], sqrt(1.2 * 1.5))
        self.assertEqual(c.n_region, {"sierra": 3, "costa": 2})

    def test_dispersion_propia_con_3_estaciones_y_global_con_menos(self):
        # A region needs >= 3 stations to estimate its own spread; with fewer (here the coast)
        # the spread of ALL stations is used, which also contains between-region differences
        # (conservative). Leave-one-out showed a pooled spread made the coast ranges too narrow.
        c = I.calibrar(FILAS)
        ls = [log(x) for x in (1.6, 2.0, 1.8)]
        todos = ls + [log(x) for x in (1.2, 1.5)]
        self.assertAlmostEqual(c.sigma_ln_factor["sierra"], statistics.stdev(ls))
        self.assertEqual(c.grados_libertad["sierra"], 2)
        self.assertAlmostEqual(c.sigma_ln_factor["costa"], statistics.stdev(todos))
        self.assertEqual(c.grados_libertad["costa"], 4)
        self.assertAlmostEqual(c.k["sierra"], 1.5)
        self.assertAlmostEqual(c.k["costa"], 2.25)
        self.assertAlmostEqual(c.cv_interanual, 0.05)

    def test_cv_desconocido_no_cuenta_en_la_mediana(self):
        filas = FILAS[:4] + [fila(1.5, "costa", 2.3, "")]   # single-year station: CV unknown
        self.assertAlmostEqual(I.calibrar(filas).cv_interanual, statistics.median([0.02, 0.08, 0.05, 0.04]))

    def test_calibracion_real_desde_la_evidencia(self):
        c = I.calibracion()
        self.assertEqual(c.n_estaciones, 5)
        self.assertEqual(c.n_region, {"sierra": 3, "costa": 2})
        # hour-balanced evidence (2026-12-18): sierra 1.58-1.73, coast 1.23-1.54
        self.assertTrue(1.6 < c.factor_era5["sierra"] < 1.7)
        self.assertTrue(1.3 < c.factor_era5["costa"] < 1.45)
        self.assertTrue(1.3 < c.k["sierra"] < 1.5)
        self.assertTrue(2.1 < c.k["costa"] < 2.4)
        self.assertLess(c.sigma_ln_factor["sierra"], c.sigma_ln_factor["costa"])


class TestRegionYCorreccion(unittest.TestCase):
    def test_region_por_altitud(self):
        self.assertEqual(I.region(2500), "sierra")
        self.assertEqual(I.region(1500), "sierra")
        self.assertEqual(I.region(1499), "costa")

    def test_correccion_para_un_sitio_nuevo(self):
        c = I.calibrar(FILAS)
        r = I.correccion_era5(2800, c)
        self.assertEqual(r["region"], "sierra")
        self.assertAlmostEqual(r["factor"], c.factor_era5["sierra"])
        self.assertAlmostEqual(r["sigma_ln"], c.sigma_ln_factor["sierra"] * sqrt(1 + 1 / 3))
        self.assertEqual(r["t"], 1.886)       # Student t, 2 degrees of freedom (3 stations)
        costa = I.correccion_era5(10, c)
        self.assertAlmostEqual(costa["sigma_ln"], c.sigma_ln_factor["costa"] * sqrt(1 + 1 / 2))
        self.assertEqual(costa["t"], 1.533)   # 4 degrees of freedom (all 5 stations)
        self.assertEqual(I.k_regional(10, c), (2.25, c.sigma_k))

    def test_t90(self):
        self.assertEqual(I.t90(3), 1.638)
        self.assertEqual(I.t90(12), 1.372)    # conservative: nearest lower table entry
        self.assertEqual(I.t90(500), I.Z90)
        with self.assertRaises(ValueError):
            I.t90(0)


class TestRangoEnergia(unittest.TestCase):
    def test_cubica_es_asimetrica_y_exacta(self):
        # E = v^3 (no shape or curve terms): the wind quantiles map exactly to energy quantiles.
        r = I.rango_energia(lambda v, k: v ** 3, v50=5.0, k=2.0, sigma_ln_v=0.1, t=1.5, sigma_curva=0.0)
        self.assertAlmostEqual(r["p50"], 125.0)
        self.assertAlmostEqual(r["p90"], 125.0 * exp(-3 * 1.5 * 0.1))
        self.assertAlmostEqual(r["p10"], 125.0 * exp(3 * 1.5 * 0.1))
        self.assertAlmostEqual(r["componentes"]["viento_baja"], 0.3)

    def test_asimetria_hacia_arriba_cuando_la_curva_satura(self):
        # Energy saturating at rated power: below the median it falls faster than it rises above.
        energia = lambda v, k: min(v, 6.0) ** 3
        r = I.rango_energia(energia, v50=5.0, k=2.0, sigma_ln_v=0.2, t=1.5, sigma_curva=0.0)
        self.assertLess(r["p10"] / r["p50"], r["p50"] / r["p90"])

    def test_forma_y_curva_en_cuadratura(self):
        energia = lambda v, k: v ** 2 * k
        r = I.rango_energia(energia, v50=4.0, k=2.0, sigma_ln_v=0.0, t=1.0, sigma_k=0.2, sigma_curva=0.05)
        forma = (log(2.2) - log(1.8)) / 2
        self.assertAlmostEqual(r["componentes"]["forma_k"], forma)
        self.assertAlmostEqual(r["p90"], 32.0 * exp(-sqrt(forma ** 2 + 0.05 ** 2)))

    def test_energia_nula_en_la_cola_baja_da_p90_cero(self):
        energia = lambda v, k: max(v - 3.0, 0.0)
        r = I.rango_energia(energia, v50=4.0, k=2.0, sigma_ln_v=0.5, t=1.5)
        self.assertEqual(r["p90"], 0.0)
        self.assertGreater(r["p10"], r["p50"])

    def test_sin_energia(self):
        r = I.rango_energia(lambda v, k: 0.0, v50=1.0, k=2.0, sigma_ln_v=0.1)
        self.assertEqual((r["p50"], r["p90"], r["p10"]), (0.0, 0.0, 0.0))


class TestViento(unittest.TestCase):
    def test_sigma_medido_baja_con_mas_anios(self):
        c = I.calibrar(FILAS)
        uno, diez = I.sigma_viento_medido(1, c), I.sigma_viento_medido(10, c)
        self.assertAlmostEqual(uno, sqrt(0.03 ** 2 + 0.05 ** 2))
        self.assertLess(diez, uno)


if __name__ == "__main__":
    unittest.main()
