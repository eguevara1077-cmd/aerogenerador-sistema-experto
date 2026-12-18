"""
Tests for the web bridge server (servidor_web.py) and the LLM output validation
(llm_interprete.normalizar_parametros).

The server is started on a free local port in a background thread; the LLM call is
replaced by a stub, so no network access or API key is needed.

    cd analisis
    python -m unittest test_servidor_web -v
"""
import http.client
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest import mock

import llm_interprete as L
import servidor_web as S

RESPUESTA_LLM = {"intencion": "energia", "viento": 6, "temp": 14, "altura": 2550,
                 "lugar": "Otavalo"}


class ServidorBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), S.Handler)
        cls.puerto = cls.srv.server_address[1]
        cls.hilo = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.hilo.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def pedir(self, metodo, ruta, cuerpo=None, cabeceras=None):
        con = http.client.HTTPConnection("127.0.0.1", self.puerto, timeout=10)
        h = {"Host": f"localhost:{self.puerto}"}
        h.update(cabeceras or {})
        datos = cuerpo.encode("utf-8") if isinstance(cuerpo, str) else cuerpo
        con.request(metodo, ruta, body=datos, headers=h)
        r = con.getresponse()
        texto = r.read().decode("utf-8", "replace")
        con.close()
        return r.status, texto

    def interpretar(self, cuerpo='{"texto": "viento 6 en Otavalo"}', cabeceras=None):
        h = {"Content-Type": "application/json"}
        h.update(cabeceras or {})
        return self.pedir("POST", "/api/interpretar", cuerpo, h)


@mock.patch.object(L, "interpretar_con_llm", return_value=dict(RESPUESTA_LLM, _fuente="stub"))
class TestInterpretar(ServidorBase):
    def test_peticion_valida_devuelve_parametros(self, llm):
        status, texto = self.interpretar()
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(texto)["lugar"], "Otavalo")
        llm.assert_called_once_with("viento 6 en Otavalo")

    def test_origen_propio_aceptado(self, llm):
        status, _ = self.interpretar(cabeceras={"Origin": f"http://localhost:{self.puerto}"})
        self.assertEqual(status, 200)
        status, _ = self.interpretar(cabeceras={"Origin": f"http://127.0.0.1:{self.puerto}"})
        self.assertEqual(status, 200)

    def test_rechaza_content_type_no_json(self, llm):
        # A cross-site "simple request" (text/plain, no CORS preflight) must not reach the LLM.
        status, _ = self.interpretar(cabeceras={"Content-Type": "text/plain"})
        self.assertEqual(status, 415)
        llm.assert_not_called()

    def test_rechaza_origen_ajeno(self, llm):
        status, _ = self.interpretar(cabeceras={"Origin": "https://sitio-malicioso.example"})
        self.assertEqual(status, 403)
        llm.assert_not_called()

    def test_rechaza_host_ajeno_dns_rebinding(self, llm):
        status, _ = self.interpretar(cabeceras={"Host": f"atacante.example:{self.puerto}"})
        self.assertEqual(status, 403)
        llm.assert_not_called()

    def test_rechaza_cuerpo_demasiado_grande(self, llm):
        enorme = json.dumps({"texto": "x" * (S.MAX_CUERPO + 1)})
        status, _ = self.interpretar(cuerpo=enorme)
        self.assertEqual(status, 413)
        llm.assert_not_called()

    def test_rechaza_json_invalido_y_texto_vacio(self, llm):
        self.assertEqual(self.interpretar(cuerpo="{no es json")[0], 400)
        self.assertEqual(self.interpretar(cuerpo='["lista"]')[0], 400)
        self.assertEqual(self.interpretar(cuerpo='{"texto": "   "}')[0], 400)
        self.assertEqual(self.interpretar(cuerpo='{"texto": 42}')[0], 400)
        llm.assert_not_called()

    def test_sin_llm_responde_503(self, llm):
        llm.return_value = None
        self.assertEqual(self.interpretar()[0], 503)

    def test_ruta_post_desconocida_404(self, llm):
        status, _ = self.pedir("POST", "/api/otra", "{}", {"Content-Type": "application/json"})
        self.assertEqual(status, 404)


class TestEstadoYEstaticos(ServidorBase):
    def test_estado_responde(self):
        with mock.patch.dict("os.environ", {}, clear=True):
            status, texto = self.pedir("GET", "/api/estado")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(texto), {"disponible": False, "fuente": None})

    def test_estado_rechaza_host_ajeno(self):
        status, _ = self.pedir("GET", "/api/estado", cabeceras={"Host": "atacante.example"})
        self.assertEqual(status, 403)

    def test_sirve_index(self):
        status, texto = self.pedir("GET", "/index.html")
        self.assertEqual(status, 200)
        self.assertIn("<script src=\"motor.js\"></script>", texto)


class TestNormalizarParametros(unittest.TestCase):
    def test_respuesta_correcta_se_conserva(self):
        d = L.normalizar_parametros(dict(RESPUESTA_LLM))
        self.assertEqual(d, {"intencion": "energia", "viento": 6.0, "temp": 14.0,
                             "altura": 2550.0, "lugar": "Otavalo"})

    def test_no_objeto_es_error(self):
        for malo in (["lista"], "texto", 42, None):
            with self.assertRaises(ValueError):
                L.normalizar_parametros(malo)

    def test_valores_fuera_de_rango_o_tipo_se_descartan(self):
        d = L.normalizar_parametros({"intencion": "borrar todo", "viento": -3, "temp": "calor",
                                     "altura": 99999, "lugar": 123})
        self.assertEqual(d, {"intencion": "disenar", "viento": None, "temp": None,
                             "altura": None, "lugar": None})

    def test_numeros_en_texto_y_booleanos(self):
        d = L.normalizar_parametros({"viento": "6.5", "temp": True, "altura": "2225"})
        self.assertEqual((d["viento"], d["temp"], d["altura"]), (6.5, None, 2225.0))

    def test_lugar_largo_se_recorta(self):
        d = L.normalizar_parametros({"lugar": "  " + "a" * 500 + "  "})
        self.assertEqual(len(d["lugar"]), L.MAX_LUGAR)

    def test_llm_que_devuelve_lista_cae_a_none(self):
        with mock.patch.dict("os.environ", {"ANTHROPIC_API_KEY": "x"}, clear=True), \
             mock.patch.object(L, "interpretar_anthropic", return_value=["no", "dict"]):
            self.assertIsNone(L.interpretar_con_llm("hola"))

    def test_llm_valido_se_normaliza(self):
        with mock.patch.dict("os.environ", {"ANTHROPIC_API_KEY": "x"}, clear=True), \
             mock.patch.object(L, "interpretar_anthropic",
                               return_value={"viento": 99, "lugar": "Ibarra"}):
            d = L.interpretar_con_llm("hola")
        self.assertEqual(d["viento"], None)
        self.assertEqual(d["lugar"], "Ibarra")
        self.assertEqual(d["_fuente"], "LLM Anthropic")


if __name__ == "__main__":
    unittest.main()
