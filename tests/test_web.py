import json
import sys
import threading
import types
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer

import pytest

from credencialab.web import Handler, PAGE, serve


def test_ui_distinguishes_hash_from_validation():
    assert "Calcular SHA-256" in PAGE
    assert "Integridad: no comprobada" in PAGE
    assert "crypto.subtle.digest('SHA-256'" in PAGE


def test_server_refuses_non_loopback():
    with pytest.raises(ValueError, match="loopback"):
        serve("0.0.0.0", 0)


def test_api_scan_and_bad_payload(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, "c2pa", None)
    target = tmp_path / "local.bin"
    target.write_bytes(b"local bytes")
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        conn = HTTPConnection("127.0.0.1", server.server_port, timeout=3)
        conn.request("POST", "/api/scan", json.dumps({"path": str(target)}), {"Content-Type": "application/json"})
        response = conn.getresponse()
        result = json.loads(response.read())
        assert response.status == 200
        assert result["presence"] == "not_checked"
        assert result["integrity"] == "not_checked"
        conn.request("POST", "/api/scan", "{}", {"Content-Type": "application/json"})
        response = conn.getresponse()
        error = json.loads(response.read())
        assert response.status == 400
        assert "local.bin" not in error["error"]
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
