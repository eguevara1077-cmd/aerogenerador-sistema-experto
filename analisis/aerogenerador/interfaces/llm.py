"""
ENCHUFE PARA UN LLM REAL (capa neuronal del sistema neuro-simbolico).

Reemplaza la capa de lenguaje "de juguete" de interfaces/asistente.py por una llamada a
un modelo real (Claude de Anthropic u OpenAI-compatible). El LLM solo hace UNA cosa:
entender la pregunta en espanol libre y devolver un JSON con los parametros. La fisica
la sigue haciendo tu motor de reglas (capa simbolica), que es la que no puede inventar.

TRES FORMAS DE USARLO. La recomendada es Claude (B). Si OLLAMA_MODEL esta definido,
el codigo usa Ollama primero, porque definirlo es una eleccion explicita del usuario.

  A) OLLAMA LOCAL  (gratis, sin clave, privado, sin internet)
     1. Instala Ollama desde https://ollama.com
     2. Descarga un modelo (en una terminal):   ollama pull llama3.1
        (alternativas ligeras:  ollama pull qwen2.5:3b   o   ollama pull gemma2:2b)
     3. Asegurate de que Ollama este corriendo (se inicia solo tras instalar;
        para verificar:  ollama list ).
     4. Activa el modo local y ejecuta:
           Windows PowerShell:  $env:OLLAMA_MODEL = "llama3.1"
           Linux/Mac:           export OLLAMA_MODEL="llama3.1"
           python -m aerogenerador asistente
     (host por defecto http://localhost:11434; cambialo con OLLAMA_HOST si hace falta)

  B) API Anthropic (Claude):  $env:ANTHROPIC_API_KEY = "sk-ant-..."  (de pago)  <-- recomendado
  C) API OpenAI:              $env:OPENAI_API_KEY = "sk-..."         (de pago)

Si no hay nada configurado, el asistente usa la capa simulada (fallback, gratis).
No requiere instalar paquetes de Python: usa urllib de la libreria estandar.
"""
import json
import os
import re
import urllib.request
import urllib.error

# ---- Prompt del sistema: define EXACTAMENTE que debe devolver el LLM ----
SYSTEM_PROMPT = """\
Eres un extractor de parametros para un sistema experto de diseno de aerogeneradores
que funciona para CUALQUIER sitio del mundo. Lee la pregunta del usuario en espanol y
devuelve UNICAMENTE un objeto JSON valido, sin texto adicional, con estas claves:

  "intencion": "disenar" | "energia"   (energia si pregunta cuanta energia/produccion)
  "viento":    number|null (velocidad media del viento en m/s; null si no se menciona)
  "temp":      number|null (temperatura media en grados C; null si no se menciona)
  "altura":    number|null (altura sobre el nivel del mar en m)
  "lugar":     string|null (nombre del sitio/ciudad/pais si se menciona)

Para la altura usa tu conocimiento geografico: si se menciona un lugar, infiere su
altitud real sobre el nivel del mar (por ejemplo La Paz ~3640, Madrid ~667, Punta
Arenas ~35, Quito ~2850, Ibarra 2225, Otavalo 2550, Miraval 2500). Si el usuario da
una altura explicita, esa manda. Si no puedes determinar la altitud y no la dan, deja
"altura": null. No inventes un valor por defecto de altura.

No expliques nada. Devuelve solo el JSON."""


# ---- Validation of the LLM output: the model is never trusted blindly ----
# Plausible physical ranges; anything outside is treated as "not given" (None).
RANGOS = {"viento": (0.0, 40.0), "temp": (-60.0, 60.0), "altura": (-500.0, 9000.0)}
INTENCIONES = ("disenar", "energia")
MAX_LUGAR = 100


def _numero(valor, lo: float, hi: float):
    """float within [lo, hi], or None (bools, non-numeric text and out-of-range values)."""
    if isinstance(valor, bool):
        return None
    try:
        x = float(valor)
    except (TypeError, ValueError):
        return None
    return x if lo <= x <= hi else None


def normalizar_parametros(d) -> dict:
    """Return exactly the keys the engine expects, with validated types and ranges.
    Raises ValueError if the model did not return a JSON object."""
    if not isinstance(d, dict):
        raise ValueError("el modelo no devolvio un objeto JSON")
    intencion = d.get("intencion")
    lugar = d.get("lugar")
    lugar = lugar.strip()[:MAX_LUGAR] if isinstance(lugar, str) and lugar.strip() else None
    out = {"intencion": intencion if intencion in INTENCIONES else "disenar"}
    for clave, (lo, hi) in RANGOS.items():
        out[clave] = _numero(d.get(clave), lo, hi)
    out["lugar"] = lugar
    return out


def _extraer_json(texto: str) -> dict:
    """Extrae el primer objeto JSON del texto que devuelve el modelo."""
    m = re.search(r"\{.*\}", texto, re.DOTALL)
    if not m:
        raise ValueError("El modelo no devolvio JSON: " + texto[:200])
    return json.loads(m.group(0))


def _post(url: str, headers: dict, payload: dict, timeout: int = 30) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def interpretar_anthropic(texto: str, api_key: str, modelo: str = "claude-haiku-5-5") -> dict:
    """Llama a la API de Anthropic (Claude) y devuelve el JSON de parametros."""
    out = _post(
        "https://api.anthropic.com/v1/messages",
        {"x-api-key": api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
        {"model": modelo, "max_tokens": 300,
         "system": SYSTEM_PROMPT,
         "messages": [{"role": "user", "content": texto}]},
    )
    # Los modelos recientes pueden anteponer un bloque "thinking"; toma el de tipo "text".
    texto_resp = next(b["text"] for b in out["content"] if b.get("type") == "text")
    return _extraer_json(texto_resp)


def interpretar_openai(texto: str, api_key: str, modelo: str = "gpt-4o-mini") -> dict:
    """Llama a una API OpenAI-compatible y devuelve el JSON de parametros."""
    out = _post(
        "https://api.openai.com/v1/chat/completions",
        {"Authorization": "Bearer " + api_key, "content-type": "application/json"},
        {"model": modelo, "temperature": 0,
         "response_format": {"type": "json_object"},
         "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                      {"role": "user", "content": texto}]},
    )
    return _extraer_json(out["choices"][0]["message"]["content"])


def interpretar_ollama(texto: str, modelo: str = "llama3.1",
                       host: str = "http://localhost:11434") -> dict:
    """Llama a un modelo LOCAL servido por Ollama (gratis, sin clave).
    Usa la API nativa /api/chat con format=json para forzar JSON valido."""
    out = _post(
        host.rstrip("/") + "/api/chat",
        {"content-type": "application/json"},
        {"model": modelo, "stream": False, "format": "json",
         "options": {"temperature": 0},
         "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                      {"role": "user", "content": texto}]},
        timeout=120,  # un modelo local puede tardar en la primera carga
    )
    return _extraer_json(out["message"]["content"])


def interpretar_con_llm(texto: str):
    """Punto de entrada. Prioridad: Ollama local (si OLLAMA_MODEL esta definido) ->
    Anthropic -> OpenAI. Si nada esta configurado o falla, devuelve None para que el
    llamador use la capa simulada (fallback)."""
    ollama_modelo = os.environ.get("OLLAMA_MODEL")
    ollama_host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
    ak = os.environ.get("ANTHROPIC_API_KEY")
    ok = os.environ.get("OPENAI_API_KEY")
    try:
        if ollama_modelo:
            d = normalizar_parametros(interpretar_ollama(texto, ollama_modelo, ollama_host))
            d["_fuente"] = f"Ollama local ({ollama_modelo})"
            return d
        if ak:
            d = normalizar_parametros(interpretar_anthropic(texto, ak))
            d["_fuente"] = "LLM Anthropic"
            return d
        if ok:
            d = normalizar_parametros(interpretar_openai(texto, ok))
            d["_fuente"] = "LLM OpenAI"
            return d
    except (urllib.error.URLError, KeyError, ValueError, TimeoutError,
            StopIteration, IndexError, TypeError, RecursionError) as e:
        # Network failures and any unexpected response shape from the provider.
        print(f"  [aviso] fallo la llamada al LLM ({e}); se usa la capa simulada.")
        return None
    return None  # nada configurado -> fallback


if __name__ == "__main__":
    # prueba rapida (requiere clave en el entorno)
    pregunta = "Cuanta energia produciria en Otavalo con viento de 6 m/s?"
    r = interpretar_con_llm(pregunta)
    if r is None:
        print("No hay LLM configurado (OLLAMA_MODEL / ANTHROPIC_API_KEY / OPENAI_API_KEY).")
        print("Para Ollama local:  $env:OLLAMA_MODEL = \"llama3.1\"  y vuelve a ejecutar.")
    else:
        print("Respuesta del LLM:", json.dumps(r, ensure_ascii=False, indent=2))
