# CredencialLab

**Auditor local y reproducible de evidencia de procedencia C2PA.** CredencialLab separa la presencia de una credencial, la integridad validada por el SDK y el estado de confianza del firmante. Ninguno de esos resultados demuestra que el contenido o sus afirmaciones sean verdaderos.

## Inicio rápido (ES)

```bash
python -m venv .venv
. .venv/bin/activate                 # Windows: .venv\Scripts\activate
pip install -e '.[sdk,test]'
credencialab scan ./foto.jpg
credencialab compare ./foto.jpg ./exportada.jpg
credencialab fixtures
credencialab serve
```

La interfaz queda disponible en `http://localhost:3000` y calcula SHA-256 en el navegador sin transmitir el archivo. Ese hash no valida manifiestos C2PA. Para validación SDK usa la CLI o `POST /api/scan` con JSON `{"path":"/ruta/archivo.jpg"}`; el proceso debe poder leer la ruta en el equipo servidor. `GET /api/health` es un control de disponibilidad. El servidor solo acepta loopback para evitar exponer el lector de rutas a la red. **No se hace fetch remoto por defecto.** `fixtures` solo imprime la referencia de benchmark. El registro `fixtures.json` enumera 20 archivos oficiales C2PA 1.4 con URL inmutable por commit, Git blob SHA-1 y SHA-256; los binarios no se incluyen.

Si `c2pa-python` no está instalado, la CLI devuelve hashes y `sdk_unavailable`: no simula una validación. La comprobación de confianza refleja solo estados explícitos comunicados por el SDK/política local; en ausencia de un estado claro dice `unknown`.

## Lectura de resultados

- **Presencia:** el Reader del SDK pudo leer una credencial C2PA.
- **Integridad:** el Reader abrió y validó el manifiesto y los enlaces protegidos del archivo. Un error puede significar que no hay credencial, que está dañada o que el formato no es compatible; revisa `validation` y `detail`.
- **Confianza del firmante:** `trusted_by_sdk_policy`, `untrusted` o `unknown`, conforme a la salida/política disponible del SDK. No equivale a identidad fuera de esa política.
- **Veracidad:** no es una salida del producto. Una firma válida no prueba quién tomó la foto, si la escena sucedió o si la declaración es cierta.

## Corpus de referencia y licencias

El set `CredencialLab official corpus reference set` tiene 20 referencias al repositorio [c2pa-org/public-testfiles](https://github.com/c2pa-org/public-testfiles), commit `22beccc075707475b038d8789d0136c009e43143`, bajo **CC BY-SA 4.0** según el repositorio. Se fija versión y hash del archivo. Los archivos binarios no se redistribuyen en este ZIP. Si se obtienen por separado, aplica los términos de la licencia y los avisos de cada directorio/archivo. Se prohíbe interpretar la etiqueta propia `official-c2pa-1.4` como certificación o score del benchmark upstream.

El SDK [contentauth/c2pa-python](https://github.com/contentauth/c2pa-python) se declara MIT OR Apache-2.0 en su `pyproject.toml`; se instala opcionalmente y no se copia código suyo aquí. El SDK nativo puede traer avisos propios; consulta sus licencias al instalar/distribuir. El código original de este repositorio está bajo MIT en `LICENSE`. Inventario y atribución adicional: [`SOURCES.md`](SOURCES.md).

## Comparaciones reproducibles

`compare` compara dos archivos ya presentes en disco mediante SHA-256 y corre el mismo lector local en ambos. Esto sirve para describir si una conversión normal produjo bytes distintos y si cada copia mantiene evidencia legible. No realiza mutaciones, no altera o evade firmas, no clasifica medios sintéticos y no infiere engaño.

## Checks

```bash
python -m pytest
```

La batería usa bytes temporales sintéticos y stubs deterministas para el lector. No afirma medir exactitud del SDK ni resultados del corpus oficial. La UI calcula solo SHA-256 en el navegador; CLI/API validan con el SDK cuando está instalado.

## Quick start (EN)

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e '.[sdk,test]'
credencialab scan ./photo.jpg
credencialab compare ./photo.jpg ./exported.jpg
credencialab fixtures
credencialab serve
```

The local UI listens on port 3000. The JSON API is `POST /api/scan` with `{"path":"/path/to/file.jpg"}`; `/api/health` reports readiness. No remote fetch is performed by default. Without the optional C2PA SDK, the tool reports `sdk_unavailable` and does not claim validation. Presence, integrity, signer trust, and truth are separate concepts; this tool makes no claim about truth.

The `fixtures.json` file is a metadata-only reference set of 20 official C2PA 1.4 files pinned to commit `22beccc075707475b038d8789d0136c009e43143`, with SHA-256 values and upstream Git blob identifiers. It does not bundle corpus bytes. The upstream corpus is CC BY-SA 4.0; see `SOURCES.md` before separately obtaining or redistributing any fixture.
