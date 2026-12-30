from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import ipaddress
import json
from pathlib import Path
from urllib.parse import urlparse
from .audit import inspect

PAGE = r'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CredencialLab · evidencia local</title>
<style>
:root{--ink:#e9f3f2;--muted:#9fb4b2;--bg:#071615;--panel:#102421;--line:#24423d;--mint:#8cf0c7;--lime:#d8f36a;--orange:#ffbd75}*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 75% 0%,#174338 0,transparent 38%),var(--bg);color:var(--ink);font:15px/1.5 Inter,ui-sans-serif,system-ui,sans-serif}.wrap{max-width:1120px;margin:auto;padding:38px 28px 68px}.top{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid var(--line);padding-bottom:18px}.brand{font-weight:800;letter-spacing:.02em}.brand i{font-style:normal;color:var(--mint)}.badge{color:var(--mint);font-size:12px;border:1px solid #387b64;border-radius:99px;padding:5px 10px}h1{font-size:clamp(38px,6vw,66px);line-height:1.02;letter-spacing:-.05em;margin:40px 0 14px;max-width:760px}h1 span{color:var(--mint)}.lede{max-width:700px;color:var(--muted);font-size:17px}.grid{display:grid;grid-template-columns:1.1fr .9fr;gap:18px;margin-top:32px}.card{background:linear-gradient(145deg,#122a26,#0d201d);border:1px solid var(--line);border-radius:18px;padding:24px}.label{font-size:11px;color:var(--mint);letter-spacing:.14em;text-transform:uppercase;font-weight:750}.drop{margin-top:16px;border:1px dashed #4b7669;border-radius:14px;padding:23px;text-align:center;background:#0b1c19}.drop input{max-width:100%;color:var(--muted)}button{background:var(--mint);color:#062018;border:0;border-radius:10px;padding:11px 17px;font-weight:750;cursor:pointer;margin-top:14px}button:hover{background:var(--lime)}.hint{font-size:12px;color:var(--muted);margin-top:13px}.facts{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:22px}.fact{border:1px solid var(--line);border-radius:12px;padding:13px;min-height:93px}.fact b{display:block;margin:8px 0 3px;font-size:14px}.fact small{color:var(--muted)}.dot{display:inline-block;width:8px;height:8px;background:var(--orange);border-radius:50%;margin-right:7px}.explain{color:#c4d8d2;font-size:13px}.side h2{font-size:20px;margin:6px 0 12px}.side p{color:var(--muted);font-size:14px}.rule{height:1px;background:var(--line);margin:18px 0}.mono{font:12px ui-monospace,monospace;color:#a9d8c4;overflow-wrap:anywhere}.result{display:none;margin-top:18px}.result.on{display:block}.disclaimer{border-left:2px solid var(--lime);padding-left:13px;color:#d8e5d9;font-size:13px}.footer{margin-top:28px;color:#7e9990;font-size:12px}@media(max-width:760px){.grid{grid-template-columns:1fr}.wrap{padding:23px 18px}.facts{grid-template-columns:1fr}}
</style><body><main class="wrap"><header class="top"><div class="brand">◉ CREDENCIAL<i>LAB</i></div><div class="badge">LOCAL · REPRODUCIBLE · C2PA</div></header><h1>Lee la <span>evidencia.</span><br>Conoce sus límites.</h1><p class="lede">Una inspección local de credenciales de procedencia. Presencia, integridad y confianza del firmante se presentan por separado; ninguna responde si una imagen cuenta la verdad.</p><section class="grid"><div class="card"><div class="label">01 / Huella local del archivo</div><div class="drop"><input id="file" type="file"><br><button onclick="scan()">Calcular SHA-256</button><div class="hint">El archivo permanece en el navegador. Este cálculo solo produce una huella: no valida manifiestos C2PA ni confianza del firmante. Para validación SDK, usa la CLI o POST /api/scan con una ruta local accesible al servidor.</div></div><div class="result" id="result" aria-live="polite"></div></div><aside class="card side"><div class="label">02 / Lectura responsable</div><h2>Tres preguntas distintas</h2><p><b>Presencia.</b> ¿El SDK pudo leer una credencial C2PA?</p><p><b>Integridad.</b> ¿La validación del manifiesto y sus enlaces de contenido pasó?</p><p><b>Confianza.</b> ¿La política local reconoce la credencial del firmante?</p><div class="rule"></div><p class="disclaimer">Una firma válida acredita una relación criptográfica y un firmante bajo una política. No demuestra que la escena, autoría declarada o afirmación sea verdadera.</p><div class="rule"></div><div class="label">Benchmark / referencia</div><p>20 referencias oficiales C2PA 1.4, con hashes SHA-256 fijados. Los binarios no están dentro del paquete; no hay descargas automáticas.</p><div class="mono">c2pa-org/public-testfiles · CC BY-SA 4.0</div></aside></section><section class="card result" id="apiresult"></section><p class="footer">CredencialLab 0.1 · datos quedan bajo tu control · inspección sin fetch remoto por defecto</p></main><script>async function scan(){const f=document.querySelector('#file').files[0];const r=document.querySelector('#result');r.classList.add('on');if(!f){r.textContent='Elige un archivo primero.';return}r.textContent='Calculando SHA-256 local…';try{const bytes=await f.arrayBuffer();const digest=await crypto.subtle.digest('SHA-256',bytes);const hash=Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,'0')).join('');const box=document.createElement('div');box.className='explain';const title=document.createElement('b');title.textContent=f.name+' · '+f.size.toLocaleString()+' bytes';const hashline=document.createElement('div');hashline.className='mono';hashline.textContent='SHA-256 '+hash;const state=document.createElement('p');state.textContent='Presencia C2PA: no comprobada · Integridad: no comprobada · Confianza del firmante: no comprobada';box.append(title,hashline,state);r.replaceChildren(box)}catch(e){r.textContent='No se pudo calcular la huella local.'}}</script></body></html>'''

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if urlparse(self.path).path == "/api/health":
            body=b'{"status":"ok","remote_fetch_default":false}'
            self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(body); return
        body=PAGE.encode(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        if urlparse(self.path).path != "/api/scan": self.send_error(404); return
        try:
            length=int(self.headers.get('Content-Length','0'))
            if length < 1 or length > 4096: raise ValueError('Cuerpo JSON vacío o demasiado grande')
            payload=json.loads(self.rfile.read(length))
            if not isinstance(payload,dict) or not isinstance(payload.get('path'),str) or not payload['path'].strip():
                raise ValueError('Se requiere path como texto no vacío')
            result=inspect(payload['path'])
            raw=json.dumps(result,ensure_ascii=False).encode()
            self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(raw)
        except Exception:
            raw=json.dumps({'error':'Solicitud inválida o archivo no accesible'},ensure_ascii=False).encode(); self.send_response(400); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(raw)
    def log_message(self,*args): pass

def serve(host="127.0.0.1", port=3000):
    if host != "localhost":
        try:
            if not ipaddress.ip_address(host).is_loopback: raise ValueError
        except ValueError:
            raise ValueError("CredencialLab solo puede exponerse en loopback local; use 127.0.0.1 o localhost")
    server=ThreadingHTTPServer((host,port),Handler)
    print(f'CredencialLab: http://{host}:{port}'); server.serve_forever()
