"""H-EDGE-2 festgenagelt (14.12.2026): Skript, Konstanten und eingefrorenes
Universum gegen den Registry-Abschnitt — wie H-EDGE-1."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import edge_r_zufall as er  # noqa: E402

SHA_SKRIPT = "28ffadc2f1b5d61aa1e62b25359af2d87539297736781056a7a16f35b707bd04"
SHA_UNIVERSUM = "023daa5f49611e0cef4b72e87953996a0d25d6aeb52e93e5e40d89911cd76c91"

REG = (ROOT / "docs/validation_registry.md").read_text(encoding="utf-8")
ABSCHNITT = REG[REG.index("### 14.12.2026 — Präregistrierung H-EDGE-2"):]


def _sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def test_skript_byte_identisch():
    assert _sha("scripts/edge_r_zufall.py") == SHA_SKRIPT


def test_universum_byte_identisch():
    assert _sha("scripts/h_edge_2_universum.json") == SHA_UNIVERSUM


def test_registry_nennt_beide_pruefsummen():
    assert f"`{SHA_SKRIPT}`" in ABSCHNITT and f"`{SHA_UNIVERSUM}`" in ABSCHNITT


def test_konstanten_wie_registry():
    h = er.H_EDGE_2
    assert h["stichtag_utc"] == "2026-12-16T00:00:00Z" and "2026-12-16T00:00:00Z" in ABSCHNITT
    assert h["rendite_tage"] == 126 and "`rendite_tage = 126`" in ABSCHNITT
    assert h["drittel"] == 3 and "`drittel = 3`" in ABSCHNITT
    assert h["abstand_min_pct"] == 3.0 and "`abstand_min_pct = 3.0`" in ABSCHNITT
    assert h["abstand_max_pct"] == 8.0 and "`abstand_max_pct = 8.0`" in ABSCHNITT
    assert h["hoch_tage"] == 20 and "`hoch_tage = 20`" in ABSCHNITT
    assert h["atr_faktor"] == 2.0 and "`atr_faktor = 2.0`" in ABSCHNITT
    assert h["top_n"] == 5 and "`top_n = 5`" in ABSCHNITT
    assert h["n_min"] == 150 and "**150**" in ABSCHNITT
    assert h["universum_datei"] == "scripts/h_edge_2_universum.json"


def test_universum_eingefroren_wie_registry():
    d = json.loads((ROOT / "scripts/h_edge_2_universum.json").read_text(encoding="utf-8"))
    assert (len(d["US"]), len(d["DE"])) == (236, 117)
    assert "US 236, DE 117 Ticker" in ABSCHNITT
    assert er.universum_h_edge_2() == {"US": d["US"], "DE": d["DE"]}
