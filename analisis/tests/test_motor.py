"""
Pruebas automatizadas del motor reconstruido (experto + curvas + simulador).

Fijan los resultados ya verificados ("golden values") para detectar regresiones y
respaldar la afirmacion de "reconstruccion verificable". No requieren instalar nada:

    cd analisis
    python -m unittest tests.test_motor -v

Si un valor de referencia cambia a proposito (por ejemplo, al actualizar el catalogo
o una curva), actualiza el golden correspondiente con una nota del motivo.
"""
import unittest

from aerogenerador.datos import locales
from aerogenerador.dominio import curvas as CP
from aerogenerador.dominio import experto as E
from aerogenerador.dominio import simulador as S


class TestDensidad(unittest.TestCase):
    def test_densidad_tabla_sitio(self):
        # Tabla real DENSID interpolada (Imbabura, 2500 m, 12 C)
        self.assertAlmostEqual(E.densidad(12, 2500), 0.922, places=3)

    def test_densidad_nivel_del_mar(self):
        self.assertAlmostEqual(E.densidad(15, 0), 1.21, places=2)

    def test_densidad_barometrica_referencia(self):
        # Correlacion barometrica del PDF: ~1.225 kg/m3 a nivel del mar, 15 C
        self.assertAlmostEqual(E.densidad_barometrica(15, 0), 1.225, places=3)

    def test_densidad_decrece_con_altitud(self):
        # Invariante fisico: a mayor altitud, menor densidad (monotono)
        rho_mar = E.densidad(15, 0)
        rho_2500 = E.densidad(12, 2500)
        rho_3640 = E.densidad(10, 3640)
        self.assertGreater(rho_mar, rho_2500)
        self.assertGreater(rho_2500, rho_3640)


class TestWeibull(unittest.TestCase):
    def test_factores_weibull_modo_tesis(self):
        K, C = E.factores_weibull(7.0)
        self.assertAlmostEqual(K, 2.487, places=3)
        self.assertAlmostEqual(C, 7.8916, places=3)

    def test_pdf_weibull(self):
        _, C = E.factores_weibull(7.0)
        self.assertAlmostEqual(E.weibull_pdf(7.0, C), 0.102351, places=5)

    def test_pdf_integra_cerca_de_uno(self):
        # La pdf de Weibull debe integrar ~1 sobre v=0..40 (trapecio fino)
        _, C = E.factores_weibull(7.0)
        area, v, paso = 0.0, 0.0, 0.01
        prev = E.weibull_pdf(v, C)
        while v < 40:
            v += paso
            cur = E.weibull_pdf(v, C)
            area += (prev + cur) / 2 * paso
            prev = cur
        self.assertAlmostEqual(area, 1.0, places=2)


class TestKDesdeDatos(unittest.TestCase):
    def test_k_es_identico_en_cualquier_orden_y_version(self):
        # web/datos.js embeds this K and CI compares it character by character on
        # Python 3.10 and 3.12, whose builtin sum() round differently. K must not depend
        # on summation order or Python version (math.fsum is correctly rounded).
        por_mes = S.cargar_lecturas()
        por_mes.pop("_descartadas", None)
        vs = [r["v"] for m in S.MESES for r in por_mes[m]]
        k = E.k_desde_datos(vs)
        self.assertEqual(k, E.k_desde_datos(list(reversed(vs))))
        self.assertEqual(k, E.k_desde_datos(sorted(vs)))
        self.assertAlmostEqual(k, 1.8231, places=4)


class TestKPonderado(unittest.TestCase):
    def test_pesos_iguales_dan_el_mismo_k(self):
        vs = [1.0, 2.0, 3.5, 4.0, 6.0, 2.5, 3.0, 5.0, 7.5, 1.5, 4.5, 2.0]
        self.assertAlmostEqual(E.k_desde_datos(vs, [1.0] * len(vs)), E.k_desde_datos(vs), places=12)
        self.assertAlmostEqual(E.k_desde_datos(vs, [3.0] * len(vs)), E.k_desde_datos(vs), places=12)

    def test_peso_doble_equivale_a_duplicar_la_lectura(self):
        vs = [1.0, 2.0, 3.5, 4.0, 6.0, 2.5, 3.0, 5.0, 7.5, 1.5, 4.5, 2.0]
        pesos = [2.0] * 4 + [1.0] * 8
        self.assertAlmostEqual(E.k_desde_datos(vs, pesos), E.k_desde_datos(vs + vs[:4]), places=12)

    def test_pesos_de_otra_longitud_es_error(self):
        with self.assertRaises(ValueError):
            E.k_desde_datos([1.0] * 12, [1.0] * 11)


class TestPotenciaComercial(unittest.TestCase):
    def test_rangos_representativos(self):
        self.assertEqual(E.potencia_comercial(7.0), 4.0)
        self.assertEqual(E.potencia_comercial(29.28), 19.28)
        self.assertEqual(E.potencia_comercial(0.5), 0.4)


class TestDisenar(unittest.TestCase):
    # (viento, temp, altura) -> (rho, K, C, POTKW, comercial, modelo, kw)
    GOLDEN = [
        (4, 14, 2200, 0.9460, 1.8800, 4.5057, 5.7516, 4.7516, "Britwind H5 (R9000)", 5.0),
        (7, 12, 2500, 0.9220, 2.4870, 7.8916, 29.3312, 19.3312, "Distributed Wind DW20", 20.0),
        (10, 10, 2800, 0.9000, 2.9725, 11.2054, 60.8225, 50.8225, "Endurance E-3120", 50.0),
        (5, 12, 2550, 0.9170, 2.1019, 5.6454, 10.9647, 9.9647, "Bergey Excel 10", 10.0),
    ]

    def test_golden_cases(self):
        for v, t, a, rho, K, C, pot, com, modelo, kw in self.GOLDEN:
            with self.subTest(sitio=(v, t, a)):
                r = E.disenar(v, t, a)
                self.assertAlmostEqual(r["densidad"], rho, places=3)
                self.assertAlmostEqual(r["K"], K, places=3)
                self.assertAlmostEqual(r["C"], C, places=3)
                self.assertAlmostEqual(r["POTKW"], pot, places=2)
                self.assertAlmostEqual(r["POTAUX_comercial"], com, places=2)
                self.assertEqual(r["aerogenerador"]["TIPO"], modelo)
                self.assertAlmostEqual(float(r["aerogenerador"]["SALIDA"]), kw, places=2)

    def test_potencia_crece_con_cubo_del_viento(self):
        # Invariante fisico: a igual sitio, mas viento -> mas potencia (monotono)
        pots = [E.disenar(v, 12, 2500)["POTKW"] for v in (3, 5, 7, 9, 11)]
        self.assertEqual(pots, sorted(pots))

    def test_seleccion_elige_la_salida_mas_cercana(self):
        ag = E.seleccionar_aerogenerador(20.0)
        self.assertIsNotNone(ag)
        # ningun otro modelo del catalogo esta mas cerca de 20 kW
        self.assertLessEqual(abs(float(ag["SALIDA"]) - 20.0), 5.0)


class TestCurvaPotencia(unittest.TestCase):
    def test_referencia_densidad_iec(self):
        self.assertEqual(CP.RHO_REF, 1.225)

    def test_cargar_curva_e_interpolar(self):
        cur = CP.cargar_curva(CP.CURVA_DE["Bergey Excel 15"])
        self.assertEqual(len(cur), 29)
        self.assertAlmostEqual(CP.potencia_en(8.0, cur), 8.5, places=3)
        self.assertAlmostEqual(CP.potencia_en(6.0, cur), 3.824, places=2)

    def test_potencia_cero_bajo_cut_in(self):
        cur = CP.cargar_curva(CP.CURVA_DE["Bergey Excel 15"])
        self.assertEqual(CP.potencia_en(0.0, cur), 0.0)

    def test_correccion_densidad_reduce_energia(self):
        # A menor densidad (mayor altitud) la curva entrega menos -> menos AEP
        vs = [7.0] * 8760
        archivo = CP.CURVA_DE["Bergey Excel 15"]
        aep_mar = CP.energia_anual_por_curva(vs, archivo, 1.225)["energia_anual_kwh"]
        aep_altura = CP.energia_anual_por_curva(vs, archivo, 0.915)["energia_anual_kwh"]
        self.assertGreater(aep_mar, aep_altura)
        # el factor de correccion es proporcional a la densidad
        self.assertAlmostEqual(aep_altura / aep_mar, 0.915 / 1.225, places=2)


class TestSobreestimacionMetodoOriginal(unittest.TestCase):
    """Pins the factor quoted in the docs: nominal x useful hours vs real power curve,
    with the Miraval 1999 hourly readings."""

    @classmethod
    def setUpClass(cls):
        por_mes = S.cargar_lecturas()
        por_mes.pop("_descartadas", None)
        cls.vs = [r["v"] for m in S.MESES for r in por_mes[m]]
        horas = sum(1 for v in cls.vs if 3 <= v <= 25)
        nominal = {r["TIPO"]: r["SALIDA"] for r in locales.catalogo()}
        rho = E.densidad(13.7, 2500)
        cls.factores = {}
        for modelo, archivo in CP.CURVA_DE.items():
            teorico = nominal[modelo] * horas
            snm = CP.energia_anual_por_curva(cls.vs, archivo)["energia_anual_kwh"]
            alt = CP.energia_anual_por_curva(cls.vs, archivo, rho)["energia_anual_kwh"]
            cls.factores[modelo] = (teorico / snm, teorico / alt)

    def test_frente_a_curva_nivel_del_mar_3x_a_5x(self):
        resto = {m: f for m, f in self.factores.items() if m != "SWIFT"}
        self.assertGreaterEqual(min(f[0] for f in resto.values()), 2.9)
        self.assertLessEqual(max(f[0] for f in resto.values()), 5.2)
        self.assertAlmostEqual(self.factores["SWIFT"][0], 7.9, delta=0.1)

    def test_con_correccion_por_altitud_4x_a_7x(self):
        resto = {m: f for m, f in self.factores.items() if m != "SWIFT"}
        self.assertGreaterEqual(min(f[1] for f in resto.values()), 3.9)
        self.assertLessEqual(max(f[1] for f in resto.values()), 7.0)
        self.assertAlmostEqual(self.factores["SWIFT"][1], 10.6, delta=0.1)


class TestHorasUtiles(unittest.TestCase):
    def test_horas_utiles_entre_cut_in_y_cut_out(self):
        # Useful hours are 3 <= V <= 25 m/s: both limits count, below cut-in and above
        # cut-out (the machine brakes) do not.
        lecturas = [2.99, 3.0, 10.0, 25.0, 25.01, 30.0] * 10
        por_mes = {m: [{"v": v, "t": 10.0} for v in lecturas] for m in S.MESES}
        r = S.simular_lecturas(por_mes, altura_m=0.0)
        self.assertTrue(all(f["horas_habiles"] == 30 for f in r["meses"]))


class TestSimulador(unittest.TestCase):
    def test_miraval_por_defecto(self):
        r = S.simular()
        self.assertAlmostEqual(r["v_media_anual"], 4.56, places=2)
        self.assertEqual(r["altura_m"], 2500.0)
        self.assertEqual(r["lecturas_descartadas"], 6)
        self.assertEqual(len(r["meses"]), 12)
        # Theoretical energy uses the REAL turbine's rated power (the one the expert
        # recommends), not the abstract commercial power POTAUX: 5907 useful hours x 5 kW.
        self.assertEqual(r["aerogenerador"]["TIPO"], "Britwind H5 (R9000)")
        self.assertEqual(r["potencia_nominal_kw"], 5.0)
        self.assertEqual(r["potencia_fuente"], "aerogenerador")
        self.assertAlmostEqual(r["potencia_comercial_kw"], 7.16, places=2)
        self.assertEqual(sum(f["horas_habiles"] for f in r["meses"]), 5907)
        self.assertAlmostEqual(r["energia_anual_kwh"], 29535.0, places=6)

    def test_sin_catalogo_usa_la_potencia_comercial(self):
        from unittest import mock
        with mock.patch.object(locales, "catalogo", return_value=[]):
            r = S.simular()
        self.assertIsNone(r["aerogenerador"])
        self.assertEqual(r["potencia_fuente"], "comercial")
        self.assertEqual(r["potencia_nominal_kw"], r["potencia_comercial_kw"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
