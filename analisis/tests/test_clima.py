"""
Tests for the climate adapters (datos/clima_sitio.py) without network access:
the HTTP helper is replaced by a stub that serves canned API responses.
"""
import re
import threading
import unittest
from unittest import mock

from aerogenerador.datos import clima_sitio as C


def _respuesta_era5(anio, v10, v100, temp, horas=24):
    return {"hourly": {"wind_speed_10m": [v10] * horas, "wind_speed_100m": [v100] * horas,
                       "temperature_2m": [temp] * horas}}


class TestEra5PorAnio(unittest.TestCase):
    """A cold 3-year ERA5 request takes 3-5 minutes on Open-Meteo (measured: 180 s and
    >300 s), while a 1-year request answers in ~11 s. fuente_era5 must ask one year per
    request, concurrently, and aggregate all hours."""

    def setUp(self):
        self.urls = []
        self.lock = threading.Lock()
        datos = {2023: (2.0, 3.0, 10.0), 2024: (4.0, 5.0, 12.0), 2025: (6.0, 7.0, 14.0)}

        def falso_get(url, timeout=40):
            with self.lock:
                self.urls.append(url)
            ini = re.search(r"start_date=(\d{4})-01-01", url).group(1)
            fin = re.search(r"end_date=(\d{4})-12-31", url).group(1)
            self.assertEqual(ini, fin, "each request must cover exactly one calendar year")
            return _respuesta_era5(int(ini), *datos[int(ini)])

        self.parche = mock.patch.object(C, "_get", side_effect=falso_get)
        self.parche.start()

    def tearDown(self):
        self.parche.stop()

    def test_una_consulta_por_anio(self):
        C.fuente_era5(0.0, 0.0, 30.0, 2023, 2025)
        anios = sorted(re.search(r"start_date=(\d{4})", u).group(1) for u in self.urls)
        self.assertEqual(anios, ["2023", "2024", "2025"])

    def test_medias_sobre_todos_los_anios(self):
        r = C.fuente_era5(0.0, 0.0, 30.0, 2023, 2025)
        self.assertAlmostEqual(r["v10"], 4.0)        # (2 + 4 + 6) / 3, same hours per year
        self.assertAlmostEqual(r["v_alta"], 5.0)
        self.assertAlmostEqual(r["temp"], 12.0)
        self.assertEqual(r["n"], 72)                 # 3 years x 24 canned hours
        self.assertEqual(r["fuente"], "ERA5 2023-2025")
        self.assertEqual(len(r["serie_10m"]), 72)
        self.assertEqual(r["medias_anuales_10m"], [2.0, 4.0, 6.0])  # in year order

    def test_un_anio_sin_datos_no_rompe(self):
        # A year with all-null samples is skipped; the others still count.
        def get_con_hueco(url, timeout=40):
            if "start_date=2024" in url:
                return {"hourly": {"wind_speed_10m": [None] * 24, "wind_speed_100m": [None] * 24,
                                   "temperature_2m": [None] * 24}}
            anio = int(re.search(r"start_date=(\d{4})", url).group(1))
            return _respuesta_era5(anio, 3.0, 4.0, 11.0)
        with mock.patch.object(C, "_get", side_effect=get_con_hueco):
            r = C.fuente_era5(0.0, 0.0, 30.0, 2023, 2025)
        self.assertEqual(r["n"], 48)
        self.assertAlmostEqual(r["v10"], 3.0)

    def test_cada_consulta_usa_el_timeout_de_era5(self):
        recibidos = []

        def get(url, timeout=40):
            recibidos.append(timeout)
            return _respuesta_era5(0, 1.0, 2.0, 10.0)
        with mock.patch.object(C, "_get", side_effect=get):
            C.fuente_era5(0.0, 0.0, 30.0, 2023, 2025)
        self.assertEqual(recibidos, [C.ERA5_TIMEOUT] * 3)

    def test_consultas_simultaneas_y_acotadas(self):
        # Requests overlap (concurrency) but never more than ERA5_MAX_PARALELO at once,
        # so a long range does not flood Open-Meteo (HTTP 429).
        # Deterministic: the first ERA5_MAX_PARALELO requests wait on a barrier that only opens
        # when all of them are running at the same time (a sequential version breaks it).
        import time
        activos, maximo, lock = [0], [0], threading.Lock()
        barrera = threading.Barrier(C.ERA5_MAX_PARALELO, timeout=5)
        llamadas = [0]

        def get(url, timeout=40):
            with lock:
                activos[0] += 1
                maximo[0] = max(maximo[0], activos[0])
                llamadas[0] += 1
                primera_ola = llamadas[0] <= C.ERA5_MAX_PARALELO
            if primera_ola:
                barrera.wait()          # raises BrokenBarrierError if requests do not overlap
            time.sleep(0.01)
            with lock:
                activos[0] -= 1
            return _respuesta_era5(0, 1.0, 2.0, 10.0)
        with mock.patch.object(C, "_get", side_effect=get):
            C.fuente_era5(0.0, 0.0, 30.0, 2000, 2011)  # 12 years
        self.assertEqual(maximo[0], C.ERA5_MAX_PARALELO)

    def test_interrupcion_cancela_los_anios_en_cola(self):
        # If the caller is interrupted (Ctrl+C) while waiting, queued years must not keep being
        # requested in the background (matters in a long-lived process such as the web server).
        # Fully deterministic, no timing: the interrupt is raised only once both workers hold a
        # task, and those tasks stay blocked until the workers have been found and counted.
        import queue
        iniciadas, lock = [0], threading.Lock()
        en_curso, liberar = threading.Semaphore(0), threading.Event()

        def tarea(_):
            with lock:
                iniciadas[0] += 1
            en_curso.release()
            liberar.wait(10)
            return 0
        get_original = queue.Queue.get

        def get_interrumpido(self, *a, **kw):
            if kw.get("timeout") == 0.5:          # only the caller's wait uses this timeout
                for _ in range(2):
                    en_curso.acquire(timeout=10)  # both workers are now inside a task
                raise KeyboardInterrupt
            return get_original(self, *a, **kw)
        try:
            with mock.patch.object(queue.Queue, "get", get_interrumpido):
                with self.assertRaises(KeyboardInterrupt):
                    C._en_paralelo(tarea, list(range(20)), 2, "cancelacion-test")
            trabajadores = [t for t in threading.enumerate() if t.name.startswith("cancelacion-test-")]
            self.assertEqual(len(trabajadores), 2, "workers must be found by name, or the join proves nothing")
        finally:
            liberar.set()
        # With cancellation each worker stops after its in-flight task; without it they would
        # go on to drain all 20 queued tasks.
        for t in trabajadores:
            t.join(timeout=10)
        self.assertFalse(any(t.is_alive() for t in trabajadores))
        self.assertEqual(iniciadas[0], 2)

    def test_hilos_de_era5_no_retienen_la_salida(self):
        # After a fail-fast error, requests still in flight must not keep the process alive
        # (daemon threads), so the CLI exits right after printing the error.
        liberar = threading.Event()

        def get(url, timeout=40):
            if "start_date=2023" in url:
                raise TimeoutError("ERA5 2023 no responde")
            liberar.wait(5)
            return _respuesta_era5(0, 1.0, 2.0, 10.0)
        try:
            with mock.patch.object(C, "_get", side_effect=get):
                with self.assertRaises(TimeoutError):
                    C.fuente_era5(0.0, 0.0, 30.0, 2023, 2025)
                vivos = [t for t in threading.enumerate() if t.name.startswith("era5-")]
                self.assertTrue(vivos, "the slow requests should still be running")
                self.assertTrue(all(t.daemon for t in vivos))
        finally:
            liberar.set()

    def test_un_anio_que_falla_corta_sin_esperar_a_los_demas(self):
        import time

        def get(url, timeout=40):
            if "start_date=2023" in url:
                raise TimeoutError("ERA5 2023 no responde")
            time.sleep(1.5)  # the other years are slow
            return _respuesta_era5(0, 1.0, 2.0, 10.0)
        inicio = time.monotonic()
        with mock.patch.object(C, "_get", side_effect=get):
            with self.assertRaises(TimeoutError):
                C.fuente_era5(0.0, 0.0, 30.0, 2023, 2025)
        self.assertLess(time.monotonic() - inicio, 1.0)

    def test_rango_invertido_es_error_claro(self):
        with self.assertRaisesRegex(ValueError, "ERA5"):
            C.fuente_era5(0.0, 0.0, 30.0, 2025, 2023)

    def test_sin_ningun_dato_es_error(self):
        vacio = {"hourly": {"wind_speed_10m": [], "wind_speed_100m": [], "temperature_2m": []}}
        with mock.patch.object(C, "_get", return_value=vacio):
            with self.assertRaises(ValueError):
                C.fuente_era5(0.0, 0.0, 30.0, 2023, 2025)


if __name__ == "__main__":
    unittest.main()
