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


def con_horas(vs, anio=2023):
    """Attach real (year, month, day, hour) keys to a value series: consecutive hours of `anio`
    (and the following years if the series is longer), so every hour is equally sampled."""
    import datetime
    t0 = datetime.datetime(anio, 1, 1)
    claves = [(t0 + datetime.timedelta(hours=i)) for i in range(len(vs))]
    return [((c.year, c.month, c.day, c.hour), v) for c, v in zip(claves, vs)]


class TestSesgoDiurno(unittest.TestCase):
    """Night hours (00-11 UTC, calm: 1 m/s) sampled 1 day in 5, day hours (5 m/s) every day:
    the simple mean is pulled towards the daytime; the hour-balanced mean is exactly 3 m/s."""

    @staticmethod
    def lecturas_sesgadas():
        import datetime
        out = []
        for d in range(365):
            f = datetime.date(2023, 1, 1) + datetime.timedelta(days=d)
            for h in range(24):
                noche = h < 12
                if noche and d % 5:
                    continue
                out.append(((f.year, f.month, f.day, h), 1.0 if noche else 5.0))
        return out

    def test_media_equilibrada_quita_el_sesgo(self):
        lecturas = self.lecturas_sesgadas()
        r = V.estadisticas_equilibradas(lecturas)
        self.assertAlmostEqual(r["media"], 3.0)
        # per day: 12 day readings (5 m/s) vs 2.4 night readings (1 m/s) -> ~5/6 vs ~1/6
        self.assertAlmostEqual(r["media_simple"], (12 * 5.0 + 2.4 * 1.0) / 14.4, places=1)
        self.assertAlmostEqual(r["sesgo_pct"], (r["media_simple"] / 3.0 - 1) * 100)

    def test_pesos_por_hora_igualan_cada_hora(self):
        lecturas = self.lecturas_sesgadas()
        pesos = V.pesos_por_hora(lecturas)
        por_hora = {}
        for ((_, _, _, h), _), w in zip(lecturas, pesos):
            por_hora[h] = por_hora.get(h, 0.0) + w
        self.assertAlmostEqual(min(por_hora.values()), max(por_hora.values()))
        self.assertAlmostEqual(sum(pesos), len(lecturas))   # mean weight 1

    def test_validar_estacion_usa_la_media_equilibrada(self):
        lecturas = self.lecturas_sesgadas()
        era5 = {"v10": 2.0, "serie_10m": serie_weibull(2.0, 2.0)}
        fila = V.validar_estacion(ESTACION, {2023: lecturas}, era5, {"v10": 3.0})
        self.assertAlmostEqual(fila["v_medido"], 3.0)
        self.assertAlmostEqual(fila["factor_era5"], 1.5)
        self.assertGreater(fila["sesgo_muestreo_pct"], 30)
        self.assertEqual(fila["anios"], "2023")

    def test_formato_de_anios(self):
        self.assertEqual(V.formato_anios([2022]), "2022")
        self.assertEqual(V.formato_anios([2022, 2023]), "2022-2023")
        self.assertEqual(V.formato_anios([2022, 2024]), "2022,2024")


class TestValidarEstacion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        vs = serie_weibull(5.0, 1.5)
        tercio = len(vs) // 3
        cls.por_anio = {2022: con_horas(vs[:tercio], 2022), 2023: con_horas(vs[tercio:2 * tercio], 2023),
                        2024: con_horas(vs[2 * tercio:], 2024)}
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
        fila = V.validar_estacion(ESTACION, {2023: con_horas(vs)}, {"v10": 2.0, "serie_10m": vs}, {"v10": 4.0})
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "val.csv"
            V.escribir_csv([fila], destino)
            filas = list(csv.DictReader(open(destino, encoding="utf-8")))
        self.assertEqual(list(filas[0]), V.COLUMNAS)
        self.assertEqual(filas[0]["factor_era5"], "2.0000")


class TestUnSoloAnio(unittest.TestCase):
    def test_un_solo_anio_no_inventa_variabilidad_interanual(self):
        # With one usable year the interannual CV is unknown, not 0: it must not pull the
        # calibration median down (it narrows the range of measured series).
        vs = serie_weibull(4.0, 2.0)
        fila = V.validar_estacion(ESTACION, {2022: con_horas(vs, 2022)}, {"v10": 2.0, "serie_10m": vs}, {"v10": 3.0})
        self.assertIsNone(fila["cv_interanual"])
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "e.csv"
            V.escribir_csv([fila], destino)
            self.assertEqual(list(csv.DictReader(open(destino, encoding="utf-8")))[0]["cv_interanual"], "")

    def test_la_fila_lleva_la_serie_equilibrada_para_la_verificacion(self):
        vs = serie_weibull(4.0, 2.0)
        lecturas = con_horas(vs, 2022)
        fila = V.validar_estacion(ESTACION, {2022: lecturas}, {"v10": 2.0, "serie_10m": vs}, {"v10": 3.0})
        velocidades, pesos = fila["_serie"]
        self.assertEqual(velocidades, [v for _, v in lecturas])
        self.assertEqual(pesos, V.pesos_por_hora(lecturas))


class TestEra5DeAnios(unittest.TestCase):
    def test_anios_no_contiguos_y_media_de_todas_las_horas(self):
        from unittest import mock
        from aerogenerador.datos import clima_sitio
        pedidos = []

        def fuente(lat, lon, hub, ini, fin):
            pedidos.append((ini, fin))
            return {"serie_10m": [2.0] * 10 if ini == 2022 else [4.0] * 30}
        with mock.patch.object(clima_sitio, "fuente_era5", side_effect=fuente):
            r = V.era5_de_anios(-1.0, -78.0, [2024, 2022])
        self.assertEqual(pedidos, [(2022, 2022), (2024, 2024)])
        self.assertAlmostEqual(r["v10"], (10 * 2.0 + 30 * 4.0) / 40)
        self.assertEqual(len(r["serie_10m"]), 40)

    def test_sin_datos_es_error_claro(self):
        from unittest import mock
        from aerogenerador.datos import clima_sitio
        with mock.patch.object(clima_sitio, "fuente_era5", return_value={"serie_10m": []}):
            with self.assertRaisesRegex(ValueError, "ERA5"):
                V.era5_de_anios(-1.0, -78.0, [2022])


class TestVerificacionCruzada(unittest.TestCase):
    def test_sitio_coherente_con_los_demas_cae_en_el_rango(self):
        # Three highland stations whose measured/ERA5 factor and k are consistent: each one,
        # predicted from the other two, must land inside its [P90, P10] range near the P50.
        filas, series = [], {}
        for i, (factor, k) in enumerate(((1.70, 1.5), (1.75, 1.45), (1.80, 1.55))):
            usaf = f"00000{i}"
            vs = serie_weibull(5.0, k)
            series[usaf] = (vs, None)
            filas.append({"usaf": usaf, "nombre": f"E{i}", "region": "sierra", "elev_m": 2500.0,
                          "factor_era5": factor, "k_medido": k, "cv_interanual": 0.05,
                          "v_era5": 5.0 / factor})
        casos = V.verificacion_cruzada(filas, series, turbinas=("Bergey Excel 10",))
        self.assertEqual(len(casos), 3)
        for c in casos:
            self.assertTrue(c["dentro"], c)
            self.assertLess(abs(c["p50"] / c["real"] - 1), 0.25)
            self.assertLess(c["p90"], c["p50"])
            self.assertLess(c["p50"], c["p10"])

    def test_region_sin_otras_estaciones_se_omite(self):
        vs = serie_weibull(4.0, 2.0)
        filas = [{"usaf": "1", "nombre": "A", "region": "sierra", "elev_m": 2500.0, "factor_era5": 1.7,
                  "k_medido": 1.5, "cv_interanual": 0.05, "v_era5": 2.0},
                 {"usaf": "2", "nombre": "B", "region": "costa", "elev_m": 10.0, "factor_era5": 1.4,
                  "k_medido": 2.2, "cv_interanual": 0.05, "v_era5": 2.0}]
        self.assertEqual(V.verificacion_cruzada(filas, {"1": (vs, None), "2": (vs, None)}), [])


class TestEscrituraSegura(unittest.TestCase):
    """The evidence table is the single calibration source: a partial run must never replace it."""

    def test_solo_escribe_si_estan_todas_las_estaciones(self):
        esperadas = ["1", "2", "3"]
        self.assertEqual(V.estaciones_faltantes([{"usaf": u} for u in esperadas], esperadas), [])
        self.assertEqual(V.estaciones_faltantes([{"usaf": "1"}, {"usaf": "3"}], esperadas), ["2"])

    def test_anios_sin_cobertura_suficiente(self):
        completo = con_horas([3.0] * 8760, 2023)
        sinoptico = [l for l in con_horas([3.0] * 8760, 2022) if l[0][3] in (0, 6, 12, 18)]
        self.assertEqual(V.anios_sin_cobertura({2022: sinoptico, 2023: completo}), [2022])
        self.assertEqual(V.anios_sin_cobertura({2023: completo, 2024: []}), [2024])


class TestDecisionDeEscritura(unittest.TestCase):
    def test_corrida_completa_escribe(self):
        self.assertEqual(V.decidir_escritura([], sin_csv=False)[:2], (True, 0))

    def test_corrida_parcial_no_escribe_y_falla(self):
        escribir, codigo, mensaje = V.decidir_escritura(["842030"], sin_csv=False)
        self.assertEqual((escribir, codigo), (False, 1))
        self.assertIn("842030", mensaje)
        self.assertIn("se conserva", mensaje)

    def test_sin_csv_es_diagnostico_pero_una_corrida_parcial_sigue_fallando(self):
        # --sin-csv never writes, so it does not talk about overwriting or retrying; a run with
        # missing stations still exits non-zero so scripts and CI can detect incomplete data.
        escribir, codigo, mensaje = V.decidir_escritura(["842030"], sin_csv=True)
        self.assertEqual((escribir, codigo), (False, 1))
        self.assertIn("842030", mensaje)
        self.assertNotIn("vuelve a intentarlo", mensaje)
        self.assertNotIn("No se reescribe", mensaje)
        self.assertEqual(V.decidir_escritura([], sin_csv=True)[:2], (False, 0))


class TestMainDePuntaAPunta(unittest.TestCase):
    """main() with every download stubbed: exit code and whether the evidence table is written."""

    ESTACIONES = [
        {"usaf": "000001", "wban": "99999", "nombre": "Sierra A", "region": "sierra", "lat": -0.9, "lon": -78.6, "elev_m": 2800.0},
        {"usaf": "000002", "wban": "99999", "nombre": "Sierra B", "region": "sierra", "lat": -2.9, "lon": -79.0, "elev_m": 2500.0},
        {"usaf": "000003", "wban": "99999", "nombre": "Costa C", "region": "costa", "lat": -2.2, "lon": -79.9, "elev_m": 6.0},
    ]

    def _ejecutar(self, argv, falla=(), solo_2022=()):
        import contextlib
        import io
        from unittest import mock
        from aerogenerador.datos import clima_sitio, estaciones_noaa

        def lecturas(usaf, wban, anio):
            if usaf in falla:
                raise TimeoutError("NOAA no responde")
            vs = serie_weibull(4.0, 1.6)  # 8760 hourly values: passes the coverage filter
            lecturas = con_horas(vs, anio)
            if usaf in solo_2022 and anio != 2022:
                lecturas = [l for l in lecturas if l[0][3] >= 12]   # nights missing every day
            return lecturas

        era5 = {"v10": 2.3, "serie_10m": serie_weibull(2.3, 1.9)}
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "evidencia.csv"
            with mock.patch.object(estaciones_noaa, "estaciones_validacion", return_value=self.ESTACIONES), \
                 mock.patch.object(estaciones_noaa, "lecturas_anio", side_effect=lecturas), \
                 mock.patch.object(clima_sitio, "fuente_era5", return_value=era5), \
                 mock.patch.object(clima_sitio, "fuente_power", return_value={"v10": 3.0}), \
                 mock.patch.object(V, "DESTINO", destino), \
                 contextlib.redirect_stdout(io.StringIO()) as salida:
                codigo = V.main(argv)
            return codigo, destino.exists(), salida.getvalue()

    def test_corrida_completa_escribe_y_termina_en_0(self):
        codigo, escrito, _ = self._ejecutar([])
        self.assertEqual((codigo, escrito), (0, True))

    def test_corrida_parcial_no_escribe_y_termina_en_1(self):
        codigo, escrito, salida = self._ejecutar([], falla=("000003",))
        self.assertEqual((codigo, escrito), (1, False))
        self.assertIn("000003", salida)

    def test_sin_csv_parcial_no_escribe_y_termina_en_1(self):
        codigo, escrito, salida = self._ejecutar(["--sin-csv"], falla=("000003",))
        self.assertEqual((codigo, escrito), (1, False))
        self.assertNotIn("vuelve a intentarlo", salida)

    def test_sin_csv_completa_no_escribe_y_termina_en_0(self):
        codigo, escrito, _ = self._ejecutar(["--sin-csv"])
        self.assertEqual((codigo, escrito), (0, False))

    def test_estacion_con_un_solo_anio_util(self):
        # Station 000002 only has night readings in 2022 (other years fail the per-hour filter):
        # it is kept with one year and an unknown interannual CV, and the table still prints.
        codigo, escrito, salida = self._ejecutar([], solo_2022=("000002",))
        self.assertEqual((codigo, escrito), (0, True))
        self.assertIn("se descartan [2023, 2024]", salida)
        self.assertIn("     — ", salida)

    def test_una_sola_estacion_validada_no_rompe(self):
        # With only one station left there is nobody to cross-validate against: the run must
        # still report and refuse to write, not crash.
        codigo, escrito, salida = self._ejecutar([], falla=("000002", "000003"))
        self.assertEqual((codigo, escrito), (1, False))
        self.assertIn("No se reescribe", salida)          # the incomplete run is reported
        self.assertIn("['000002', '000003']", salida)
        self.assertIn("Resumen (1 estaciones", salida)    # the validated station is still shown
        self.assertNotIn("Verificacion cruzada", salida)  # nothing to cross-validate with one


class TestComando(unittest.TestCase):
    def test_registrado_en_la_cli(self):
        self.assertIn("validar-estaciones", cli.COMANDOS)


if __name__ == "__main__":
    unittest.main()
