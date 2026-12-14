"""H-EDGE-1 festgenagelt (13.12.2026): Registry-Text und Skript sagen dasselbe.

Muster wie `tests/test_sammlungs_schutz.py::test_evaluate_v1_ist_byte_identisch`:
die Prüfsumme des Edge-Skripts ist gepinnt — hier UND in
`docs/validation_registry.md`. Jede Änderung an Kosten, Seed, Ziehungen,
Schwelle, Stichtag oder Regeln macht diesen Test rot und braucht eine neue,
datierte Easy-Entscheidung.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import edge_r_zufall as er  # noqa: E402

SHA_EDGE = "76c26d308fdfff31722e95953f80b1ab52884353cd29f9d30b004c48a18fd150"

REG = (ROOT / "docs/validation_registry.md").read_text(encoding="utf-8")
ABSCHNITT = REG[REG.index("### 13.12.2026 — Präregistrierung H-EDGE-1"):]


def test_edge_skript_ist_byte_identisch():
    ist = hashlib.sha256((ROOT / "scripts/edge_r_zufall.py").read_bytes()).hexdigest()
    assert ist == SHA_EDGE, "edge_r_zufall.py verändert — H-EDGE-1 ist präregistriert"


def test_registry_nennt_dieselbe_pruefsumme():
    assert f"`{SHA_EDGE}`" in ABSCHNITT


def test_konstanten_wie_registry():
    assert er.KOSTEN_PROZENT == {"US": 0.10, "DE": 0.30}
    assert 'KOSTEN_PROZENT = {"US": 0.10, "DE": 0.30}' in ABSCHNITT
    assert er.SEED == 20260728 and "SEED = 20260728" in ABSCHNITT
    assert er.ZIEHUNGEN == 200 and "ZIEHUNGEN = 200" in ABSCHNITT
    assert er.HORIZONT_TAGE == 10 and "HORIZONT_TAGE = 10" in ABSCHNITT
    assert er.BOOTSTRAP_ZIEHUNGEN == 10_000 and "10.000 Ziehungen" in ABSCHNITT
    assert er.CI_NIVEAU == 0.975 and "0,975" in ABSCHNITT
    h = er.H_EDGE_1
    assert h["stichtag_utc"] == "2026-12-15T00:00:00Z" and "2026-12-15T00:00:00Z" in ABSCHNITT
    assert h["schwelle_r"] == 0.3 and "**0,3 R**" in ABSCHNITT
    assert h["t_min"] == 3.0 and "t > **3**" in ABSCHNITT
    assert h["n_min"] == 150 and "**150 rechenbaren Fällen**" in ABSCHNITT
    assert h["spaetestens"] == "2027-06-30" and "**30.06.2027**" in ABSCHNITT


def test_registry_nennt_alle_ausschluss_status():
    for status in ("keine_kurse", "nicht_reif", "kein_einstiegstag",
                   "keine_zufalls_kandidaten", "geometrie_ungueltig",
                   "open_fehlt", "zufall_nicht_rechenbar"):
        assert f"`{status}`" in ABSCHNITT, status


# ---------------------------------------------------------------------------
# Urteil — synthetisch
# ---------------------------------------------------------------------------
def _k(n=150, mittel=0.4, t=3.5, unter=0.1):
    return {"n": n, "mittel_diff": mittel, "t": t, "untergrenze_ticker_block": unter}


def test_verdikt_alle_drei_erfuellt():
    assert er.verdikt_h_edge_1(_k()) == "bestanden"


@pytest.mark.parametrize("aenderung", [
    {"mittel": 0.29}, {"t": 3.0}, {"unter": 0.0},
])
def test_verdikt_ein_kriterium_verfehlt(aenderung):
    assert er.verdikt_h_edge_1(_k(**aenderung)) == "nicht bestanden"


def test_verdikt_genau_auf_der_schwelle():
    assert er.verdikt_h_edge_1(_k(mittel=0.3)) == "bestanden"


def test_verdikt_zu_wenig_faelle():
    assert er.verdikt_h_edge_1(_k(n=149)) == "nicht entscheidbar"


# ---------------------------------------------------------------------------
# Sperren in --auswerten
# ---------------------------------------------------------------------------
def _dateien(tmp_path):
    kurse = tmp_path / "k.json"
    kurse.write_text(json.dumps({"kurse": {}}), encoding="utf-8")
    sammlung = tmp_path / "s.json"
    sammlung.write_text(json.dumps({"records": [
        {"ticker": "A", "market": "US", "created_utc": "2026-12-16T22:00:00Z",
         "entry_close": 100, "invalidation_price": 90, "target_zone": {"low": 120}}]}),
        encoding="utf-8")
    return kurse, sammlung


def test_auswerten_verweigert_altfaelle(tmp_path):
    kurse, sammlung = _dateien(tmp_path)
    rc = er.main(["--auswerten", "--kurse", str(kurse), "--sammlung", str(sammlung),
                  "--ab-datum", "2026-12-14"])
    assert rc == 2


def test_auswerten_vor_n_min_nur_zaehlen(tmp_path, capsys):
    kurse, sammlung = _dateien(tmp_path)
    rc = er.main(["--auswerten", "--kurse", str(kurse), "--sammlung", str(sammlung),
                  "--heute", "2027-01-15"])
    aus = json.loads(capsys.readouterr().out)
    assert rc == 0
    assert set(aus) == {"n_rechenbar", "hinweis"}, "vor n=150 nur zählen, keine Kennzahl"


def test_auswerten_am_stichtag_mit_zu_wenig_faellen(tmp_path, capsys):
    kurse, sammlung = _dateien(tmp_path)
    rc = er.main(["--auswerten", "--kurse", str(kurse), "--sammlung", str(sammlung),
                  "--heute", "2027-06-30"])
    aus = json.loads(capsys.readouterr().out)
    assert rc == 0 and aus == {"n_rechenbar": 0, "verdikt_h_edge_1": "nicht entscheidbar"}


def test_auswerten_verweigert_spaeteres_ab_datum(tmp_path):
    """Guardian N2: keine Teilmenge per späterem Startdatum."""
    kurse, sammlung = _dateien(tmp_path)
    rc = er.main(["--auswerten", "--kurse", str(kurse), "--sammlung", str(sammlung),
                  "--ab-datum", "2027-01-01"])
    assert rc == 2
