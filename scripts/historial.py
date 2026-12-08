#!/usr/bin/env python3
"""Guarda el historial diario de TODAS las monedas de data/eltoque.json en data/history_all.json.

Se ejecuta en cada corrida automatica (cada 5 min): por cada moneda guarda el ultimo valor de cada dia,
asi la app puede mostrar la tendencia de las monedas que la API principal no trae con historial.
Solo usa la libreria estandar. Si algo falla, no toca el archivo anterior.
"""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
    TZ = ZoneInfo("America/Havana")
except Exception:  # noqa: BLE001
    TZ = timezone.utc

OUT = Path(os.environ.get("OUT_DIR") or "data")
KEEP_DAYS = int(os.environ.get("HISTORY_ALL_DAYS") or "30")


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return None


def main() -> int:
    cur = load(OUT / "eltoque.json")
    rates = (cur or {}).get("rates") if isinstance(cur, dict) else None
    if not isinstance(rates, dict) or not rates:
        print("Sin eltoque.json valido: no se actualiza el historial")
        return 0
    if cur.get("stale") is True:
        print("Los datos de eltoque estan desactualizados: no se actualiza el historial")
        return 0

    prev = load(OUT / "history_all.json")
    series = prev.get("series") if isinstance(prev, dict) and isinstance(prev.get("series"), dict) else {}
    today = datetime.now(TZ).strftime("%Y-%m-%d")

    for code, info in rates.items():
        try:
            value = float(info.get("rate"))
        except Exception:  # noqa: BLE001
            continue
        if not value > 0:
            continue
        lst = series.get(code)
        if not isinstance(lst, list):
            lst = []
        if lst and lst[-1].get("fecha") == today:
            lst[-1]["valor"] = value          # el ultimo valor del dia
        else:
            lst.append({"fecha": today, "valor": value})
        series[code] = lst[-KEEP_DAYS:]

    body = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "days": KEEP_DAYS,
        "series": series,
    }
    tmp = OUT / "history_all.json.tmp"
    tmp.write_text(json.dumps(body, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    tmp.replace(OUT / "history_all.json")
    print(f"Historial actualizado: {len(series)} monedas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
