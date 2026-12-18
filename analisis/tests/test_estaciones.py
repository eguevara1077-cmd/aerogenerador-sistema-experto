"""
Tests for the NOAA ISD-Lite adapter (datos/estaciones_noaa.py), network-free:
downloads are stubbed and the cache lives in a temporary directory.
"""
import gzip
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from aerogenerador.datos import estaciones_noaa as N

# ISD-Lite fixed-width rows: year month day hour temp dew slp wdir wspd(m/s*10) sky p1 p6
MUESTRA = """\
2023 01 01 00   183   139 -9999   190    31 -9999 -9999 -9999
2023 01 01 01   178   139 -9999   180    46 -9999 -9999 -9999
2023 01 01 02   172   139 -9999 -9999 -9999 -9999 -9999 -9999
2023 01 01 03   170   140 -9999     0     0 -9999 -9999 -9999
2023 07 15 23   250   200 -9999   200   120 -9999 -9999 -9999
"""


def anio_sintetico(anio, horas=range(24), cada_n_dias=None, v=3.0):
    """Readings for every real day of `anio` at the given UTC hours; an hour listed in
    `cada_n_dias` only appears every n-th day."""
    import datetime
    cada_n_dias = cada_n_dias or {}
    inicio = datetime.date(anio, 1, 1)
    dias = (datetime.date(anio + 1, 1, 1) - inicio).days
    lecturas = []
    for d in range(dias):
        f = inicio + datetime.timedelta(days=d)
        for h in horas:
            if d % cada_n_dias.get(h, 1) == 0:
                lecturas.append(((f.year, f.month, f.day, h), v))
    return lecturas


class TestParseo(unittest.TestCase):
    def test_lee_viento_y_omite_faltantes(self):
        r = N.parsear_isd_lite(MUESTRA)
        self.assertEqual(r, [((2023, 1, 1, 0), 3.1), ((2023, 1, 1, 1), 4.6),
                             ((2023, 1, 1, 3), 0.0), ((2023, 7, 15, 23), 12.0)])

    def test_texto_vacio(self):
        self.assertEqual(N.parsear_isd_lite(""), [])


class TestCobertura(unittest.TestCase):
    def test_cobertura_cuenta_horas_y_horas_distintas(self):
        lecturas = N.parsear_isd_lite(MUESTRA)
        self.assertEqual(N.cobertura(lecturas), (4, 4))

    def test_filtro_anio_completo_pasa(self):
        self.assertTrue(N.pasa_filtro(anio_sintetico(2023), 2023))

    def test_filtro_rechaza_pocas_lecturas_y_horas_ausentes(self):
        # only 5 hours of the day (daytime synoptic) -> other hours never covered
        self.assertFalse(N.pasa_filtro(anio_sintetico(2023, horas=(0, 12, 15, 18, 21)), 2023))
        self.assertFalse(N.pasa_filtro(anio_sintetico(2023)[: 8760 // 3], 2023))

    def test_filtro_exige_cada_hora_del_dia_en_15_por_ciento_de_los_dias(self):
        # All 24 hours appear during the year, but the night hours (05-10 UTC) only on some days:
        # the old ">= 20 distinct hours" rule accepted this; the mean would be biased to daytime.
        noche = range(5, 11)
        pocas = anio_sintetico(2023, cada_n_dias={h: 10 for h in noche})    # ~10 % of days
        bastantes = anio_sintetico(2023, cada_n_dias={h: 5 for h in noche})  # ~20 % of days
        self.assertFalse(N.pasa_filtro(pocas, 2023))
        self.assertTrue(N.pasa_filtro(bastantes, 2023))

    def test_cobertura_por_hora(self):
        cob = N.cobertura_por_hora(anio_sintetico(2023, cada_n_dias={3: 5}), 2023)
        self.assertEqual(set(cob), set(range(24)))
        self.assertAlmostEqual(cob[0], 1.0)
        self.assertAlmostEqual(cob[3], 73 / 365)   # days 0, 5, ..., 360


class TestDescargaConCache(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cache = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_descarga_una_vez_y_luego_usa_cache(self):
        comprimido = gzip.compress(MUESTRA.encode())
        respuesta = mock.MagicMock()
        respuesta.__enter__.return_value.read.return_value = comprimido
        with mock.patch.object(N.urllib.request, "urlopen", return_value=respuesta) as abrir:
            a = N.lecturas_anio("841170", "99999", 2023, cache=self.cache)
            b = N.lecturas_anio("841170", "99999", 2023, cache=self.cache)
        self.assertEqual(abrir.call_count, 1)
        self.assertIn("isd-lite/data/2023/841170-99999-2023.gz", abrir.call_args[0][0])
        self.assertEqual(a, b)
        self.assertEqual(len(a), 4)

    def test_cache_corrupta_se_descarga_de_nuevo(self):
        # An interrupted earlier download left a truncated file: it must be replaced, not kept.
        (self.cache / "841170-99999-2023.gz").write_bytes(gzip.compress(MUESTRA.encode())[:20])
        respuesta = mock.MagicMock()
        respuesta.__enter__.return_value.read.return_value = gzip.compress(MUESTRA.encode())
        with mock.patch.object(N.urllib.request, "urlopen", return_value=respuesta) as abrir:
            lecturas = N.lecturas_anio("841170", "99999", 2023, cache=self.cache)
        self.assertEqual(abrir.call_count, 1)
        self.assertEqual(len(lecturas), 4)
        self.assertEqual(gzip.decompress((self.cache / "841170-99999-2023.gz").read_bytes()).decode(), MUESTRA)

    def test_descarga_fallida_no_deja_archivo(self):
        with mock.patch.object(N.urllib.request, "urlopen", side_effect=TimeoutError("lento")):
            with self.assertRaises(TimeoutError):
                N.lecturas_anio("841170", "99999", 2023, cache=self.cache)
        self.assertEqual(list(self.cache.iterdir()), [])

    def test_escritura_fallida_no_deja_temporal(self):
        respuesta = mock.MagicMock()
        respuesta.__enter__.return_value.read.return_value = gzip.compress(MUESTRA.encode())
        # the temporary file is written, then the rename fails (e.g. disk full / locked file)
        with mock.patch.object(N.urllib.request, "urlopen", return_value=respuesta), \
             mock.patch.object(N.os, "replace", side_effect=OSError("disco lleno")):
            with self.assertRaises(OSError):
                N.lecturas_anio("841170", "99999", 2023, cache=self.cache)
        self.assertEqual([p.name for p in self.cache.iterdir()], [])

    def test_estaciones_de_validacion(self):
        est = N.estaciones_validacion()
        self.assertEqual({e["usaf"] for e in est}, {"840725", "842030", "841170", "841230", "842390"})
        for e in est:
            self.assertIn(e["region"], ("sierra", "costa"))
            self.assertTrue(-5 < e["lat"] < 2 and -81 < e["lon"] < -75)


if __name__ == "__main__":
    unittest.main()
