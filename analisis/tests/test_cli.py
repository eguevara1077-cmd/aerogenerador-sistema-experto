"""
Tests for the single CLI (`python -m aerogenerador <comando>`) and for the domain's
injectable reference data (no file access needed when data is passed in).
"""
import contextlib
import io
import os
import subprocess
import sys
import unittest

from aerogenerador import rutas
from aerogenerador.dominio import experto as E
from aerogenerador.dominio import simulador as S
from aerogenerador.interfaces import cli


def ejecutar(*args):
    """Run a CLI command in-process; return (exit code, stdout)."""
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(io.StringIO()):
        try:
            codigo = cli.main(list(args))
        except SystemExit as e:  # argparse errors / -h
            codigo = e.code
    return codigo, salida.getvalue()


class TestComandos(unittest.TestCase):
    def test_experto_demo(self):
        codigo, out = ejecutar("experto")
        self.assertEqual(codigo, 0)
        self.assertIn("Distributed Wind DW20", out)  # golden: 7 m/s, 12 C, 2500 m
        self.assertEqual(len(out.strip().splitlines()), 4)

    def test_experto_un_sitio(self):
        codigo, out = ejecutar("experto", "7", "12", "2500")
        self.assertEqual(codigo, 0)
        self.assertIn("Sitio indicado", out)
        self.assertIn("Distributed Wind DW20", out)

    def test_simular_miraval(self):
        codigo, out = ejecutar("simular")
        self.assertEqual(codigo, 0)
        self.assertIn("datos reales 1999", out)
        self.assertIn("29535.0", out)
        self.assertIn("Potencia nominal       : 5.00 kW", out)
        self.assertIn("Potencia del experto   : 7.16 kW (comercial, reglas Rango1..51)", out)

    def test_simular_otra_estacion(self):
        codigo, out = ejecutar("simular", str(rutas.DATOS / "estacion_ejemplo.csv"), "2000")
        self.assertEqual(codigo, 0)
        self.assertNotIn("datos reales 1999", out)
        self.assertIn("altura 2000 m", out)

    def test_curvas(self):
        codigo, out = ejecutar("curvas")
        self.assertEqual(codigo, 0)
        self.assertIn("Lecturas horarias reales (Miraval 1999): 8754", out)

    def test_villonaco(self):
        codigo, out = ejecutar("villonaco")
        self.assertEqual(codigo, 0)
        self.assertIn("parque(x11) = 59.1 GWh/año", out)

    def test_traza(self):
        codigo, out = ejecutar("traza", "7", "12", "2500")
        self.assertEqual(codigo, 0)
        self.assertIn("Turbina  : Distributed Wind DW20", out)

    def test_asistente_sin_llm(self):
        from unittest import mock
        with mock.patch.dict(os.environ, {}, clear=True):
            codigo, out = ejecutar("asistente", "viento", "de", "5", "m/s", "en", "Otavalo")
        self.assertEqual(codigo, 0)
        self.assertIn("[neuronal:simulada]", out)
        self.assertIn("Bergey Excel 10", out)

    def test_version(self):
        import aerogenerador
        codigo, out = ejecutar("--version")
        self.assertEqual(codigo, 0)
        self.assertEqual(out.strip(), f"aerogenerador {aerogenerador.__version__}")
        self.assertEqual(aerogenerador.__version__, "1.0.1")

    def test_comando_desconocido_falla(self):
        codigo, _ = ejecutar("no-existe")
        self.assertEqual(codigo, 2)

    def test_argumentos_obligatorios(self):
        codigo, _ = ejecutar("clima")
        self.assertEqual(codigo, 2)

    def test_modulo_ejecutable(self):
        # The real entry point: python -m aerogenerador (from the analisis folder)
        proc = subprocess.run([sys.executable, "-m", "aerogenerador", "--help"],
                              cwd=rutas.RAIZ, capture_output=True, text=True,
                              encoding="utf-8", timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        for comando in cli.COMANDOS:
            self.assertIn(comando, proc.stdout)


def _sitio_simulado(lat, lon, altitud, v_era5_hub, v_power_hub, hub=30.0):
    fuente = lambda nombre, v: {"fuente": nombre, "v10": v * 0.8, "v_alta": v * 1.1, "h_alta": 100,
                                "alpha": 0.15, "viento_hub": v, "temp": 12.0, "n": 26280}
    return {"lat": lat, "lon": lon, "hub_m": hub, "altitud": altitud,
            "era5": fuente("ERA5 2023-2025", v_era5_hub), "power": fuente("NASA POWER ~25a", v_power_hub)}


class TestClimaConIncertidumbre(unittest.TestCase):
    def _clima(self, *args, sitio):
        from unittest import mock
        from aerogenerador.datos import clima_sitio
        with mock.patch.object(clima_sitio, "resolver_coordenadas", return_value=sitio):
            return ejecutar("clima", *args)

    def test_sierra_viento_corregido_y_rango_de_energia(self):
        from aerogenerador.dominio import incertidumbre as I
        corr = I.correccion_era5(2550)
        codigo, out = self._clima("0.2333", "-78.2667", sitio=_sitio_simulado(0.2333, -78.2667, 2550, 2.0, 4.0))
        self.assertEqual(codigo, 0)
        self.assertIn("[ERA5 2023-2025]", out)        # raw sources are still shown
        self.assertIn("[NASA POWER ~25a]", out)
        self.assertIn(f"Viento corregido (ERA5 x {corr['factor']:.2f}, region sierra", out)
        self.assertIn(f"{2.0 * corr['factor']:.2f} m/s", out)
        self.assertIn(f"k de Weibull regional: {I.k_regional(2550)[0]:.2f}", out)
        for p in ("P90", "P50", "P10"):
            self.assertIn(p, out)
        self.assertIn("calibrados con 5 estaciones medidas de Ecuador", out)
        self.assertNotIn("fuera de Ecuador", out)

    def test_costa_usa_factor_y_k_de_costa(self):
        from aerogenerador.dominio import incertidumbre as I
        corr = I.correccion_era5(10)
        codigo, out = self._clima("-2.15", "-79.88", sitio=_sitio_simulado(-2.15, -79.88, 10, 3.0, 3.5))
        self.assertEqual(codigo, 0)
        self.assertIn(f"Viento corregido (ERA5 x {corr['factor']:.2f}, region costa", out)
        self.assertIn(f"k de Weibull regional: {I.k_regional(10)[0]:.2f}", out)

    def test_fuera_de_ecuador_avisa(self):
        codigo, out = self._clima("-53.16", "-70.92", "50", sitio=_sitio_simulado(-53.16, -70.92, 55, 8.0, 9.5, 50.0))
        self.assertEqual(codigo, 0)
        self.assertIn("fuera de Ecuador", out)


class TestDatosInyectables(unittest.TestCase):
    def test_densidad_sin_tabla_usa_barometrica(self):
        self.assertAlmostEqual(E.densidad(15, 0, tabla={}), E.densidad_barometrica(15, 0))

    def test_densidad_con_tabla_propia(self):
        tabla = {(0.0, 0.0): 1.0, (0.0, 10.0): 2.0, (100.0, 0.0): 3.0, (100.0, 10.0): 4.0}
        self.assertAlmostEqual(E.densidad(5, 50, tabla=tabla), 2.5)

    def test_seleccion_con_catalogo_propio(self):
        cat = [{"TIPO": "A", "SALIDA": 1.0}, {"TIPO": "B", "SALIDA": 10.0}]
        self.assertEqual(E.seleccionar_aerogenerador(8.0, catalogo=cat)["TIPO"], "B")
        self.assertIsNone(E.seleccionar_aerogenerador(8.0, catalogo=[]))

    def test_simular_lecturas_sin_archivo(self):
        # 12 months x 30 readings at 6 m/s, 10 C: every reading is a useful hour.
        por_mes = {m: [{"v": 6.0, "t": 10.0}] * 30 for m in S.MESES}
        r = S.simular_lecturas(por_mes, altura_m=0.0)
        self.assertAlmostEqual(r["v_media_anual"], 6.0)
        self.assertEqual(r["temperatura_c"], 10.0)
        self.assertTrue(all(f["horas_habiles"] == 30 for f in r["meses"]))
        self.assertAlmostEqual(r["energia_anual_kwh"], 360 * r["potencia_nominal_kw"])

    def test_simular_lecturas_vacias_es_error(self):
        with self.assertRaises(ValueError):
            S.simular_lecturas({m: [] for m in S.MESES})


if __name__ == "__main__":
    unittest.main()
