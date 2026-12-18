"""Pruebas de la ruta física generalizada (diseno_fisico): diseño por diámetro de rotor
y por potencia objetivo, con validación del caso real Parque Eólico Villonaco.

Correr: python -m unittest tests.test_diseno_fisico -v
"""
import math
import unittest

from aerogenerador.dominio import diseno_fisico as df


class TestWeibull(unittest.TestCase):
    def test_rayleigh_por_defecto(self):
        k, C = df.weibull_desde_media(12.7)
        self.assertEqual(k, 2.0)                       # Rayleigh por defecto
        self.assertAlmostEqual(C, 14.3304154, places=4)

    def test_C_crece_con_la_media(self):
        _, c_bajo = df.weibull_desde_media(5.0)
        _, c_alto = df.weibull_desde_media(10.0)
        self.assertGreater(c_alto, c_bajo)


class TestVillonacoPorRotor(unittest.TestCase):
    """GW70/1500: 1.5 MW, rotor 70 m, 12.7 m/s, 2700 msnm, curva real, 18% pérdidas."""

    def setUp(self):
        self.r = df.disenar_por_rotor(
            12.7, 11.0, 2700.0, d_rotor_m=70.0, rated_kw=1500.0,
            curva_archivo="GW70-1500.csv", perdidas=0.18, n_turbinas=11)

    def test_usa_curva_real(self):
        self.assertEqual(self.r["metodo"], "curva")

    def test_densidad_a_2700m(self):
        self.assertAlmostEqual(self.r["densidad"], 0.906, places=3)

    def test_aep_por_turbina_golden(self):
        self.assertAlmostEqual(self.r["aep_kwh"], 5_368_326.39, places=0)

    def test_factor_planta_realista(self):
        # ~41% coincide con la generación real reportada de Villonaco
        self.assertAlmostEqual(self.r["factor_planta"], 0.4085, places=3)
        self.assertTrue(0.38 <= self.r["factor_planta"] <= 0.45)

    def test_aep_parque_cercano_a_59_gwh(self):
        gwh = self.r["aep_parque_kwh"] / 1e6
        self.assertAlmostEqual(gwh, 59.05, places=1)     # real ~59 GWh/año
        self.assertEqual(self.r["pot_instalada_kw"], 16_500.0)


class TestPorPotenciaObjetivo(unittest.TestCase):
    def test_selecciona_gw70_para_1500kw(self):
        r = df.disenar_por_potencia(12.7, 11.0, 2700.0, p_objetivo_kw=1500.0,
                                    perdidas=0.18, n_turbinas=11)
        self.assertEqual(r["aerogenerador"]["TIPO"], "GW70/1500")
        self.assertEqual(r["metodo"], "curva")
        self.assertAlmostEqual(r["aep_parque_kwh"] / 1e6, 59.05, places=1)

    def test_maquina_sin_curva_usa_fallback_cp(self):
        # EWT DW61-1MW (1000 kW) no tiene curva registrada -> modelo Cp
        r = df.disenar_por_potencia(12.7, 11.0, 2700.0, p_objetivo_kw=1000.0)
        self.assertEqual(r["aerogenerador"]["TIPO"], "EWT DW61-1MW")
        self.assertEqual(r["metodo"], "cp")
        self.assertAlmostEqual(r["cp"], df.CP_DEFECTO)


class TestInvariantesFisicas(unittest.TestCase):
    def test_mas_viento_mas_energia(self):
        base = df.disenar_por_rotor(6.0, 12.0, 2700.0, 70.0, 1500.0,
                                    curva_archivo="GW70-1500.csv")
        alto = df.disenar_por_rotor(9.0, 12.0, 2700.0, 70.0, 1500.0,
                                    curva_archivo="GW70-1500.csv")
        self.assertGreater(alto["aep_kwh"], base["aep_kwh"])

    def test_mas_altitud_menos_energia(self):
        # Misma máquina y viento: a mayor altitud, menor densidad -> menor AEP (fallback Cp)
        baja = df.disenar_por_rotor(9.0, 12.0, 500.0, 70.0, 1500.0)
        alta = df.disenar_por_rotor(9.0, 12.0, 3500.0, 70.0, 1500.0)
        self.assertGreater(baja["aep_kwh"], alta["aep_kwh"])

    def test_perdidas_reducen_energia(self):
        bruto = df.disenar_por_rotor(12.7, 11.0, 2700.0, 70.0, 1500.0,
                                     curva_archivo="GW70-1500.csv", perdidas=0.0)
        neto = df.disenar_por_rotor(12.7, 11.0, 2700.0, 70.0, 1500.0,
                                    curva_archivo="GW70-1500.csv", perdidas=0.18)
        self.assertAlmostEqual(neto["aep_kwh"], bruto["aep_kwh"] * 0.82, places=0)

    def test_factor_planta_no_supera_1(self):
        r = df.disenar_por_rotor(25.0, 11.0, 2700.0, 70.0, 1500.0,
                                 curva_archivo="GW70-1500.csv")
        self.assertLessEqual(r["factor_planta"], 1.0)


class TestFuncionEnergia(unittest.TestCase):
    """energia(v_media, k) of a catalog turbine: real curve when there is one, else Cp model."""

    def _ag(self, tipo):
        from aerogenerador.datos import locales
        return next(r for r in locales.catalogo() if r["TIPO"] == tipo)

    def test_con_curva_igual_a_aep_por_curva(self):
        from aerogenerador.dominio import curvas as cp
        ag = self._ag("Bergey Excel 10")
        energia = df.funcion_energia(ag, rho=1.0)
        _, c = df.weibull_desde_media(6.0, 1.5)
        esperado = df.aep_por_curva(cp.cargar_curva(cp.CURVA_DE["Bergey Excel 10"]), 1.5, c, 1.0, 10.0)["aep_kwh"]
        self.assertAlmostEqual(energia(6.0, 1.5), esperado)

    def test_sin_curva_usa_modelo_cp_con_rotor_y_cut_in_del_catalogo(self):
        ag = self._ag("Britwind H5 (R9000)")
        energia = df.funcion_energia(ag, rho=1.1)
        _, c = df.weibull_desde_media(6.0, 2.0)
        area = math.pi * (float(ag["ROTOR"]) / 2) ** 2
        esperado = df.aep_por_cp(area, 2.0, c, 1.1, 5.0, cut_in=float(ag["CUT_IN_MS"]))["aep_kwh"]
        self.assertAlmostEqual(energia(6.0, 2.0), esperado)

    def test_energia_crece_con_el_viento(self):
        energia = df.funcion_energia(self._ag("Vestas V27"), rho=1.0)
        self.assertLess(energia(4.0, 2.0), energia(6.0, 2.0))


if __name__ == "__main__":
    unittest.main()
