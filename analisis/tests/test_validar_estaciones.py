"""
Tests for the multi-station validation (herramientas/validar_estaciones.py) on synthetic,
network-free data: a deterministic Weibull series with a known shape k.
"""
import csv
import tempfile
import unittest
from math import gamma, log
from pathlib import Path

from aerogenerador.herramientas import validar_estaciones as V
from aerogenerador.interfaces import cli


def serie_weibull(media: float, k: float, n: int = 8760) -> list[float]:
    """Deterministic Weibull sample (inverse CDF on an even grid of probabilities)."""
    c = media / gamma(1 + 1 / k)
    return [c * (-log(1 - (i + 0.5) / n)) ** (1 / k) for i in range(n)]


ESTACION = {"usaf": "000001", "nombre": "Sintetica", "region": "sierra", "elev_m": 2500.0}


class TestValidarEstacion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        vs = serie_weibull(5.0, 1.5)
        tercio = len(vs) // 3
        cls.por_anio = {2022: vs[:tercio], 2023: vs[tercio:2 * tercio], 2024: vs[2 * tercio:]}
        era5 = {"v10": 2.5, "serie_10m": serie_weibull(2.5, 2.0)}
        power = {"v10": 4.0}
        cls.fila = V.validar_estacion(ESTACION, cls.por_anio, era5, power)

    def test_sesgo_de_los_reanalisis(self):
        self.assertAlmostEqual(self.fila["v_medido"], 5.0, places=2)
        self.assertAlmostEqual(self.fila["factor_era5"], 2.0, places=2)   # 5.0 / 2.5
        self.assertAlmostEqual(self.fila["factor_power"], 1.25, places=2)  # 5.0 / 4.0

    def test_k_medido_y_k_era5(self):
        self.assertAlmostEqual(self.fila["k_medido"], 1.5, delta=0.1)
        self.assertAlmostEqual(self.fila["k_era5"], 2.0, delta=0.1)

    def test_error_de_energia_por_metodo(self):
        # True k = 1.5: assuming Rayleigh (k = 2) underestimates the energy of a low-k site,
        # while the measured k reproduces the hourly energy closely.
        self.assertLess(self.fila["err_k2_pct"], -5)
        self.assertLess(abs(self.fila["err_kmedido_pct"]), abs(self.fila["err_k2_pct"]))
        self.assertLess(abs(self.fila["err_kmedido_pct"]), 5)

    def test_metadatos(self):
        self.assertEqual(self.fila["anios"], "2022-2024")
        self.assertEqual(self.fila["n_lecturas"], 8760)


class TestResumenYCsv(unittest.TestCase):
    def test_resumen_mediana_min_max(self):
        filas = [{c: x for c in ("factor_era5", "factor_power", "k_medido", "k_era5", "cv_interanual",
                                 "err_k2_pct", "err_ktesis_pct", "err_kmedido_pct", "err_kera5_pct")}
                 for x in (1.0, 3.0, 2.0)]
        r = V.resumir(filas)
        self.assertEqual(r["factor_era5"], {"mediana": 2.0, "min": 1.0, "max": 3.0})

    def test_escribe_csv_con_todas_las_columnas(self):
        vs = serie_weibull(4.0, 2.0)
        fila = V.validar_estacion(ESTACION, {2023: vs}, {"v10": 2.0, "serie_10m": vs}, {"v10": 4.0})
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "val.csv"
            V.escribir_csv([fila], destino)
            filas = list(csv.DictReader(open(destino, encoding="utf-8")))
        self.assertEqual(list(filas[0]), V.COLUMNAS)
        self.assertEqual(filas[0]["factor_era5"], "2.0000")


class TestComando(unittest.TestCase):
    def test_registrado_en_la_cli(self):
        self.assertIn("validar-estaciones", cli.COMANDOS)


if __name__ == "__main__":
    unittest.main()
