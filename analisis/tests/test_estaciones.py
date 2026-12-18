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

    def test_filtro_exige_mitad_de_horas_y_20_horas_distintas(self):
        # Full year hourly -> passes; only 5 distinct hours (synoptic, daytime) -> fails.
        completo = [((2023, 1, 1 + d % 28, h), 3.0) for d in range(365) for h in range(24)]
        self.assertTrue(N.pasa_filtro(completo, 2023))
        sinoptico = [((2023, 1, 1 + d % 28, h), 3.0) for d in range(365) for h in (12, 15, 18, 21, 0)]
        self.assertFalse(N.pasa_filtro(sinoptico, 2023))
        escaso = completo[: 8760 // 3]
        self.assertFalse(N.pasa_filtro(escaso, 2023))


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
