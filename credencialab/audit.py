"""Local evidence inspection. Claims are deliberately kept separate."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from typing import Any


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def inspect(path: str | Path) -> dict[str, Any]:
    p = Path(path).expanduser().resolve(strict=True)
    if not p.is_file():
        raise ValueError("La ruta debe apuntar a un archivo regular")
    result: dict[str, Any] = {
        "file": p.name, "bytes": p.stat().st_size, "sha256": digest(p),
        "presence": "not_checked", "integrity": "not_checked",
        "signer_trust": "not_checked", "validation": "sdk_unavailable",
        "sdk": "c2pa-python", "claims": [],
        "meaning": "La procedencia no demuestra que el contenido sea verdadero.",
    }
    try:
        import c2pa  # type: ignore
    except ImportError:
        result["detail"] = "Instala el extra opcional: pip install '.[sdk]'"
        return result
    try:
        reader = c2pa.Reader(str(p))
        raw = reader.json()
        data = json.loads(raw) if isinstance(raw, str) else raw
        result["presence"] = "present"
        state = reader.get_validation_state() if hasattr(reader, "get_validation_state") else None
        result["validation_state"] = state
        result["validation"] = "reader_ok"
        result["integrity"] = "valid" if str(state).lower() == "valid" else ("invalid" if str(state).lower() == "invalid" else "unknown")
        result["manifest_label"] = data.get("active_manifest")
        manifest = data.get("manifests", {}).get(data.get("active_manifest", ""), {})
        result["title"] = manifest.get("title")
        result["claims"] = manifest.get("assertions", [])
        validation_results = reader.get_validation_results() if hasattr(reader, "get_validation_results") else {}
        result["validation_results"] = validation_results
        items = []
        if isinstance(validation_results, dict):
            for group in validation_results.values():
                if isinstance(group, dict):
                    for key in ("success", "failure"):
                        items.extend(group.get(key, []) or [])
        codes = " ".join(str(s.get("code", "")) for s in items if isinstance(s, dict)).lower()
        if "signingcredential.untrusted" in codes:
            result["signer_trust"] = "untrusted"
        elif "signingcredential.trusted" in codes:
            result["signer_trust"] = "trusted_by_sdk_policy"
        else:
            result["signer_trust"] = "unknown"
    except Exception as exc:
        result.update(presence="unknown", integrity="invalid_or_unreadable", validation="reader_error", detail=str(exc))
    return result


def compare(original: str | Path, converted: str | Path) -> dict[str, Any]:
    a, b = inspect(original), inspect(converted)
    return {"original": a, "converted": b, "byte_identical": a["sha256"] == b["sha256"],
            "interpretation": "Comparación descriptiva de dos archivos locales; no es prueba de falsificación ni veracidad."}
