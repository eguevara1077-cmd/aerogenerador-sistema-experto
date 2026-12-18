// Web interface test in a real headless Chrome, driven through the DevTools Protocol (no npm
// packages: Node >= 22 has fetch and WebSocket built in). It starts the bridge server itself and
// BLOCKS every external request (map tiles, Leaflet CDN, geocoding, Open-Meteo, NASA POWER), so it
// is deterministic in CI and also proves the page degrades gracefully offline.
//
//   cd analisis && node tests/web/probar_web.mjs [screenshot_dir]
//
// Chrome: $CHROME, or the usual install paths of Windows / Linux / macOS. Exit code 1 on failure.
import { spawn } from "node:child_process";
import { existsSync, mkdtempSync, rmSync, writeFileSync, mkdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const ANALISIS = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..");
const PUERTO = 8765, CDP = 9334;
const URL = `http://localhost:${PUERTO}/index.html`;
const CAPTURAS = process.argv[2] || null;
const EXTERNOS = ["*unpkg.com*", "*openstreetmap.org*", "*open-meteo.com*", "*nasa.gov*", "*googleapis*"];

const CANDIDATOS = [process.env.CHROME, "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "/usr/bin/google-chrome",
  "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"].filter(Boolean);
const CHROME = CANDIDATOS.find(p => existsSync(p));
if (!CHROME) { console.error("No se encontro Chrome/Chromium (define CHROME)."); process.exit(1); }

const dormir = ms => new Promise(r => setTimeout(r, ms));
const resultados = [], errores = [], dialogos = [];
const comprobar = (nombre, ok, detalle) => resultados.push({ nombre, ok: !!ok, detalle });

const servidor = spawn(process.env.PYTHON || (process.platform === "win32" ? "python" : "python3"),
  ["-m", "aerogenerador", "servidor", String(PUERTO)], { cwd: ANALISIS, stdio: "ignore",
  env: { ...process.env, ANTHROPIC_API_KEY: "", OPENAI_API_KEY: "", OLLAMA_MODEL: "" } });
const perfil = mkdtempSync(join(tmpdir(), "cdp-perfil-"));
const chrome = spawn(CHROME, ["--headless=new", `--remote-debugging-port=${CDP}`, `--user-data-dir=${perfil}`,
  "--no-first-run", "--no-default-browser-check", "--no-sandbox", "about:blank"], { stdio: "ignore" });

let ws, id = 0;
const pendientes = new Map();
function cdp(method, params = {}) {
  return new Promise((ok, mal) => {
    const n = ++id;
    pendientes.set(n, { ok, mal });
    ws.send(JSON.stringify({ id: n, method, params }));
  });
}
async function js(expr) {
  const r = await cdp("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error("eval: " + (r.exceptionDetails.exception?.description || r.exceptionDetails.text));
  return r.result.value;
}
async function esperar(expr, ms = 15000) {
  const fin = Date.now() + ms;
  while (Date.now() < fin) { if (await js(expr)) return true; await dormir(200); }
  throw new Error(`tiempo agotado (${ms} ms) esperando: ${expr}`);  // a clear timeout, not a later mismatch
}
async function captura(nombre) {
  if (!CAPTURAS) return;
  mkdirSync(CAPTURAS, { recursive: true });
  const r = await cdp("Page.captureScreenshot", { format: "png" });
  writeFileSync(join(CAPTURAS, nombre + ".png"), Buffer.from(r.data, "base64"));
}
async function esperarHttp(url, ms) {
  const fin = Date.now() + ms;
  while (Date.now() < fin) {
    try { if ((await fetch(url)).ok) return true; } catch {}
    await dormir(250);
  }
  return false;
}

let codigo = 0;
try {
  if (!await esperarHttp(URL, 20000)) throw new Error("el servidor de la web no arranco");
  let wsUrl = null;
  for (let i = 0; i < 100 && !wsUrl; i++) {
    try { wsUrl = (await (await fetch(`http://127.0.0.1:${CDP}/json`)).json()).find(t => t.type === "page")?.webSocketDebuggerUrl; } catch {}
    if (!wsUrl) await dormir(200);
  }
  if (!wsUrl) throw new Error("Chrome no expuso el protocolo DevTools");
  ws = new WebSocket(wsUrl);
  await new Promise(r => ws.addEventListener("open", r, { once: true }));
  ws.addEventListener("message", ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pendientes.has(m.id)) {
      const p = pendientes.get(m.id); pendientes.delete(m.id);
      m.error ? p.mal(new Error(m.error.message)) : p.ok(m.result);
    } else if (m.method === "Runtime.exceptionThrown") {
      errores.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
    } else if (m.method === "Page.javascriptDialogOpening") {
      dialogos.push(m.params.message);
      cdp("Page.handleJavaScriptDialog", { accept: true });
    }
  });
  await cdp("Page.enable"); await cdp("Runtime.enable"); await cdp("Network.enable");
  await cdp("Network.setBlockedURLs", { urls: EXTERNOS });
  await cdp("Emulation.setDeviceMetricsOverride", { width: 1366, height: 900, deviceScaleFactor: 1, mobile: false });
  await cdp("Page.navigate", { url: URL });
  await esperar("document.readyState === 'complete'");
  await dormir(1000);

  const kSierra = await js("CALIBRACION.k.sierra.toFixed(2)");
  comprobar("Sin conexion: el mapa se degrada con un aviso", /Mapa no disponible/.test(await js("document.getElementById('map').textContent")), null);

  // Miraval (measured data): K from the data and the theoretical energy shared with the CLI
  await js("recalcular(); true"); await dormir(400);
  const mir = await js("({K: kK.textContent, anual: kAnual.textContent, modelo: tName.textContent})");
  comprobar("Miraval: K de los datos y energia teorica = CLI (29.535 kWh)", mir.K === "1,82" && mir.anual === "29.535 kWh", mir);
  await captura("1_miraval");

  // Hand-typed highland site with a power-curve turbine: regional k and P90/P50/P10
  await js(`viento.value='5'; temp.value='15'; altura.value='2550'; sel.value='Bergey Excel 10'; recalcular(true); true`);
  await dormir(400);
  const rango = await js("kRango.textContent");
  comprobar("Sitio a mano (sierra): rango P90/P50/P10 con el k regional calibrado",
    /P90/.test(rango) && /P10/.test(rango) && rango.includes(`k regional ${kSierra}`), rango.slice(0, 220));
  await captura("2_rango");
  await js("sel.value=''; true");

  // Utility-scale park (Villonaco: 12.7 m/s, 11 C, 2700 m, 11 x 1.5 MW, 18 % losses)
  await js(`viento.value='12.7'; temp.value='11'; altura.value='2700'; pObjetivo.value='1500';
    nTurbinas.value='11'; perdidas.value='18'; calcularParque('potencia'); true`);
  await dormir(400);
  const parque = await js("pqParque.textContent");
  comprobar("Parque Villonaco ~59 GWh/ano", /^59\.1/.test(parque), parque);

  // External text is never executed as HTML (offline: the site search falls back to the gazetteer)
  await js(`nombreSitio.value='<img src=x onerror="window.__xss1=1">'; resolverSitio(); true`);
  // offline: "No pude buscar en linea" first, then the gazetteer / LLM fallback message
  await esperar("/gazetteer|No encontr|No pude determinar/.test(sitioMsg.textContent)", 20000);
  const x1 = await js("({ejecutado: !!window.__xss1, img: document.querySelectorAll('#sitioMsg img').length, texto: sitioMsg.textContent})");
  comprobar("Busqueda con HTML se muestra como texto", !x1.ejecutado && x1.img === 0 && x1.texto.includes("<img"), x1);

  // Assistant (local analyzer, no LLM): regional k and range; chat HTML escaped
  await js("mostrar('asistente'); true");
  // wait for a NEW bot reply (two more bubbles: question + answer) that is no longer "pensando"
  let previas = await js("chatLog.children.length");
  await js(`chatInput.value='Cuanta energia en Otavalo con 5 m/s'; enviarChat(); true`);
  await esperar(`chatLog.children.length >= ${previas + 2} && !chatLog.lastElementChild.textContent.includes('pensando')`, 20000);
  const resp = await js("chatLog.lastElementChild.textContent");
  comprobar("Chat: energia con k regional y rango P90-P10",
    /kWh\/año/.test(resp) && resp.includes(`k = ${kSierra.replace(".", ",")}`) && /P90/.test(resp), resp.slice(0, 260));
  previas = await js("chatLog.children.length");
  await js(`chatInput.value='<img src=x onerror="window.__xss2=1"> viento 6 m/s'; enviarChat(); true`);
  await esperar(`chatLog.children.length >= ${previas + 2} && !chatLog.lastElementChild.textContent.includes('pensando')`, 20000);
  const x2 = await js("({ejecutado: !!window.__xss2, img: document.querySelectorAll('#chatLog img').length})");
  comprobar("Chat con HTML se muestra como texto", !x2.ejecutado && x2.img === 0, x2);
  await captura("3_asistente");

  await js("mostrar('catalogo'); true");
  const filas = await js("document.querySelectorAll('#catBody tr').length");
  comprobar("Catalogo con todos los modelos", filas === (await js("CATALOGO.length")) && filas > 0, filas);

  // Phone width: no horizontal overflow, readable coordinates with the button below
  await cdp("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
  await js("mostrar('diseno'); window.scrollTo(0,0); true"); await dormir(500);
  const movil = await js(`(() => { const l = lat.getBoundingClientRect(), b = document.querySelector('.fila-coord > button').getBoundingClientRect();
    return {scroll: document.documentElement.scrollWidth, vista: window.innerWidth, anchoLat: Math.round(l.width), botonDebajo: b.top >= l.bottom - 1}; })()`);
  comprobar("Movil: sin desborde y coordenadas legibles", movil.scroll <= movil.vista + 1 && movil.anchoLat >= 110 && movil.botonDebajo, movil);
  await captura("4_movil");
} catch (e) {
  comprobar("Prueba sin errores de ejecucion", false, String(e));
} finally {
  comprobar("Sin excepciones JavaScript en la pagina", errores.length === 0, errores);
  comprobar("Sin dialogos inesperados", dialogos.length === 0, dialogos);
  try { ws?.close(); } catch {}
  chrome.kill(); servidor.kill();
  await dormir(500);
  try { rmSync(perfil, { recursive: true, force: true }); } catch {}
  for (const r of resultados) console.log(`${r.ok ? "OK   " : "FALLO"} ${r.nombre}` + (r.ok ? "" : ` :: ${JSON.stringify(r.detalle).slice(0, 400)}`));
  const fallos = resultados.filter(r => !r.ok).length;
  console.log(`\n${resultados.length - fallos}/${resultados.length} comprobaciones correctas`);
  codigo = fallos ? 1 : 0;
  process.exit(codigo);
}
