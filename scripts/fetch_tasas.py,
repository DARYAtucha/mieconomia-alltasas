#!/usr/bin/env python3
"""Descarga las tasas desde taso-api y las guarda como JSON estatico en data/.

Solo usa la libreria estandar de Python (no hay que instalar nada).
Si un endpoint falla, se conserva su archivo anterior y se avisa en meta.json.
"""
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_BASE = "http://tasalo.duckdns.org:8040"
BASE = (os.environ.get("TASO_API_URL") or DEFAULT_BASE).rstrip("/")
OUT = Path(os.environ.get("OUT_DIR") or "data")
HISTORY_DAYS = os.environ.get("HISTORY_DAYS") or "7"
FETCH_IMAGE = (os.environ.get("FETCH_IMAGE") or "false").lower() == "true"
RETRY_DELAY = float(os.environ.get("RETRY_DELAY") or "2")
TIMEOUT = 20
RETRIES = 3

# nombre del archivo -> endpoint de taso-api
ENDPOINTS = {
    "latest": "/api/v1/tasas/latest",
    "eltoque": "/api/v1/tasas/eltoque",
    "cadeca": "/api/v1/tasas/cadeca",
    "bcc": "/api/v1/tasas/bcc",
    "cubanomic": "/api/v1/tasas/cubanomic",
    "history_local": f"/api/v1/tasas/history/local?days={HISTORY_DAYS}",
}


def http_get(path: str) -> bytes:
    url = BASE + path
    last = None
    for i in range(RETRIES):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "mieconomia-alltasas/1.0"}
            )
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(RETRY_DELAY * (i + 1))
    raise RuntimeError(f"{url}: {last}")


def write_atomic(path: Path, content: bytes) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_bytes(content)
    tmp.replace(path)


def image_ext(raw: bytes) -> str:
    if raw.startswith(b"\x89PNG"):
        return "png"
    if raw.startswith(b"\xff\xd8"):
        return "jpg"
    if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return "webp"
    raise ValueError("el archivo no parece una imagen")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    ok, failed = [], {}

    for name, path in ENDPOINTS.items():
        try:
            data = json.loads(http_get(path))
            if isinstance(data, dict) and data.get("ok") is False:
                raise ValueError("la API respondio ok=false")
            body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
            write_atomic(OUT / f"{name}.json", body)
            ok.append(name)
        except Exception as e:  # noqa: BLE001
            failed[name] = str(e)[:200]

    # Imagen: opcional y desactivada por defecto (FETCH_IMAGE=true para activarla)
    if FETCH_IMAGE:
        try:
            raw = http_get("/api/v1/images/eltoque/file/latest")
            write_atomic(OUT / f"eltoque_image.{image_ext(raw)}", raw)
            ok.append("eltoque_image")
        except Exception as e:  # noqa: BLE001
            failed["eltoque_image"] = str(e)[:200]

    meta = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": BASE,
        "ok": ok,
        "failed": failed,
    }
    write_atomic(OUT / "meta.json", json.dumps(meta, ensure_ascii=False, indent=2).encode("utf-8"))

    print(f"OK: {ok}")
    if failed:
        print(f"FALLARON: {failed}", file=sys.stderr)
    # Si no hay ni 'latest', no se publica nada (el workflow se marca en rojo)
    return 0 if "latest" in ok else 1


if __name__ == "__main__":
    sys.exit(main())
