from __future__ import annotations
import argparse, json
from pathlib import Path
from .audit import inspect, compare

def main() -> None:
    p = argparse.ArgumentParser(prog="credencialab", description="Auditor local de evidencia C2PA")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan", help="inspecciona un archivo local; nunca descarga")
    s.add_argument("path")
    c = sub.add_parser("compare", help="compara dos copias locales")
    c.add_argument("original"); c.add_argument("converted")
    sub.add_parser("fixtures", help="muestra conteo y fuente del registro de benchmark")
    web = sub.add_parser("serve", help="inicia interfaz web local")
    web.add_argument("--host", default="127.0.0.1", help="interfaz de red (por defecto, solo loopback local)")
    web.add_argument("--port", type=int, default=3000)
    args = p.parse_args()
    if args.cmd == "scan": out = inspect(args.path)
    elif args.cmd == "compare": out = compare(args.original, args.converted)
    elif args.cmd == "fixtures":
        data = json.loads((Path(__file__).parent / "fixtures.json").read_text())
        out = {"benchmark_label": data["benchmark_label"], "count": len(data["fixtures"]), "commit": data["source_commit"], "license": data["license"], "bundled_bytes": 0}
    else:
        from .web import serve
        serve(args.host, args.port); return
    print(json.dumps(out, ensure_ascii=False, indent=2))

if __name__ == "__main__": main()
