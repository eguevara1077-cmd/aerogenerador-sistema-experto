"""
web/datos.js must be exactly what the generator produces from datos/*.csv.

If this fails after editing a CSV, regenerate it:
    python -m aerogenerador generar-datos-js
"""
import unittest

from aerogenerador.herramientas import generar_datos_js as G


class TestDatosJsAlDia(unittest.TestCase):
    def test_datos_js_coincide_con_los_csv(self):
        # read_text uses universal newlines, so a CRLF checkout (core.autocrlf) still matches
        actual = G.DESTINO.read_text(encoding="utf-8")
        self.assertTrue(actual == G.generar(),
                        "web/datos.js is stale: run  python -m aerogenerador generar-datos-js")

    def test_check_detecta_archivo_desactualizado(self):
        from unittest import mock
        import contextlib
        import io
        with mock.patch.object(G, "generar", return_value="// otro contenido\n"), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(G.main(["--check"]), 1)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(G.main(["--check"]), 0)

    def test_miraval_se_calcula_de_las_lecturas(self):
        miraval = next(s for s in G._sitios() if s["real"])
        self.assertEqual(miraval["v_anual"], 4.56)
        self.assertEqual(miraval["temp"], 13.7)
        self.assertEqual(sum(sum(m["hist"]) for m in miraval["meses"]), 8754)  # valid readings
        self.assertEqual([m["horas"] for m in miraval["meses"]][:3], [350, 432, 431])


if __name__ == "__main__":
    unittest.main()
