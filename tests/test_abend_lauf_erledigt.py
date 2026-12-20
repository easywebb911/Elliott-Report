"""Geplanter Lauf steht zurück, wenn der Abend-Anstoß den Handelstag schon
verarbeitet hat (Befund 20.12.2026: doppelte Episoden S92.DE/EOAN.DE „#2").

Zwei Ebenen: (1) die reine Regel `abend_lauf_erledigt` mit den ECHTEN
Zeitpunkten der Läufe #198–#203; (2) der echte eingebettete Schritt aus
`daily.yml` (über den Ausführer aus `test_geplanter_lauf_sitzung`).
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import abend_lauf_erledigt as ale  # noqa: E402
import test_geplanter_lauf_sitzung as gls  # noqa: E402


def _utc(iso: str) -> dt.datetime:
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))


# ---------------------------------------------------------------------------
# (1) Regel
# ---------------------------------------------------------------------------
def test_letztes_sitzungsende_winterzeit():
    jetzt = _utc("2026-12-18T01:45:17Z")
    assert ale.letztes_sitzungsende("US", jetzt) == _utc("2026-12-17T21:00:00Z")
    assert ale.letztes_sitzungsende("DE", jetzt) == _utc("2026-12-17T16:30:00Z")


def test_letztes_sitzungsende_sommerzeit():
    jetzt = _utc("2026-07-08T01:00:00Z")
    assert ale.letztes_sitzungsende("US", jetzt) == _utc("2026-07-07T20:00:00Z")
    assert ale.letztes_sitzungsende("DE", jetzt) == _utc("2026-07-07T15:30:00Z")


@pytest.mark.parametrize("lauf, sammlung_stand", [
    # echter Nachtlauf, davor echter Abend-Start
    ("2026-12-18T01:45:17Z", "2026-12-17T21:41:18Z"),  # #201 nach #200 -> erzeugte die Doppel
    ("2026-12-17T02:48:04Z", "2026-12-16T21:41:04Z"),  # #199 nach #198
    ("2026-12-19T01:40:42Z", "2026-12-18T21:41:17Z"),  # #203 nach #202 (Samstag früh)
    ("2026-12-16T22:45:00Z", "2026-12-16T21:41:04Z"),  # pünktlicher Plan-Lauf am selben Abend
])
def test_abend_start_war_schon_da_plan_lauf_steht_zurueck(lauf, sammlung_stand):
    grund = ale.schon_erledigt(sammlung_stand, _utc(lauf))
    assert grund and "bereits verarbeitet" in grund


@pytest.mark.parametrize("lauf, sammlung_stand", [
    # kein Abend-Start: Sammlung stammt vom Nachtlauf des VORTAGS -> voller Lauf
    ("2026-12-09T07:07:59Z", "2026-12-08T07:52:30Z"),
    ("2026-12-08T22:45:00Z", "2026-12-08T07:52:30Z"),
    # Abend-Start fiel aus: letzter Stand ist der Abend-Start vom Vortag
    ("2026-12-18T01:45:17Z", "2026-12-16T21:41:04Z"),
    # Montag früh nach einem Wochenende ohne Freitag-Abend-Start
    ("2026-12-14T02:00:00Z", "2026-12-11T03:00:00Z"),
])
def test_ohne_abend_start_arbeitet_der_plan_lauf_wie_bisher(lauf, sammlung_stand):
    assert ale.schon_erledigt(sammlung_stand, _utc(lauf)) is None


def test_genau_auf_dem_sitzungsende_zaehlt_als_erledigt():
    assert ale.schon_erledigt("2026-12-17T21:00:00Z", _utc("2026-12-18T01:00:00Z"))
    assert ale.schon_erledigt("2026-12-17T20:59:59Z", _utc("2026-12-18T01:00:00Z")) is None


@pytest.mark.parametrize("stand", [None, "", "kein-datum", "2027-01-01T00:00:00Z"])
def test_unklarer_oder_zukuenftiger_stempel_ist_fail_open(stand):
    """Nie strenger als vor der Regel: im Zweifel voller Lauf."""
    assert ale.schon_erledigt(stand, _utc("2026-12-18T01:45:17Z")) is None


def test_naive_uhrzeit_ist_fail_open():
    assert ale.schon_erledigt("2026-12-17T21:41:18Z", dt.datetime(2026, 12, 18, 1, 45)) is None


def test_pruefe_datei_liest_updated_utc_und_ist_bei_fehler_fail_open(tmp_path):
    jetzt = _utc("2026-12-18T01:45:17Z")
    gut = tmp_path / "c.json"
    gut.write_text(json.dumps({
        "updated_utc": "2026-12-17T21:41:18Z", "records": [],
        "last_fresh_run_date": {"US": "2026-12-17", "DE": "2026-12-17"}}), encoding="utf-8")
    assert ale.pruefe_datei(gut, jetzt)
    assert ale.pruefe_datei(tmp_path / "fehlt.json", jetzt) is None
    kaputt = tmp_path / "k.json"
    kaputt.write_text("{nicht json", encoding="utf-8")
    assert ale.pruefe_datei(kaputt, jetzt) is None
    liste = tmp_path / "l.json"
    liste.write_text("[]", encoding="utf-8")
    assert ale.pruefe_datei(liste, jetzt) is None


@pytest.mark.parametrize("frisch", [
    {"US": "2026-12-17", "DE": "2026-12-16"},   # DE im Abend-Lauf stale gegated
    {"US": "2026-12-16", "DE": "2026-12-17"},   # US gegated
    {"US": "2026-12-17"},                        # DE fehlt
    None, "kaputt", {"US": 5, "DE": "2026-12-17"},
])
def test_abend_lauf_mit_uebersprungenem_markt_legt_den_nachtlauf_nicht_still(tmp_path, frisch):
    """Guardian-Fund 20.12.2026: `updated_utc` wird auch gesetzt, wenn ein
    Markt wegen veralteter Kurse übersprungen wurde. Dann MUSS der Nachtlauf
    voll laufen — sonst bliebe der Handelstag für diesen Markt leer."""
    coll = {"updated_utc": "2026-12-17T21:41:18Z", "records": []}
    if frisch is not None:
        coll["last_fresh_run_date"] = frisch
    datei = tmp_path / "c.json"
    datei.write_text(json.dumps(coll), encoding="utf-8")
    assert ale.pruefe_datei(datei, _utc("2026-12-18T01:45:17Z")) is None


def test_echter_stand_der_sammlung_hat_das_frische_feld():
    """Die Regel hängt an `last_fresh_run_date` — fehlte es in der echten
    Datei, wäre sie lautlos wirkungslos (immer voller Lauf)."""
    coll = json.loads((ROOT / "data/forward_collection.json").read_text(encoding="utf-8"))
    frisch = coll.get("last_fresh_run_date")
    assert isinstance(frisch, dict) and set(ale.MAERKTE) <= set(frisch)
    assert ale.cal.parse_ts(coll.get("updated_utc")) is not None


# ---------------------------------------------------------------------------
# (2) Der echte Workflow-Schritt
# ---------------------------------------------------------------------------
def test_schritt_schaltet_auf_report_only_ohne_push(monkeypatch, tmp_path, capsys):
    """Nachtlauf #201 (18.12.2026 01:45 UTC) mit dem Sammlungs-Stand nach dem
    Abend-Start #200: REPORT_ONLY=1, aber KEIN Push (`report_only` bleibt 0),
    eigener Ausgang `erledigt=1`."""
    monkeypatch.setattr(
        ale, "pruefe_datei",
        lambda pfad, jetzt: ale.schon_erledigt("2026-12-17T21:41:18Z", jetzt))
    code, log, env, out = gls._ausfuehren(monkeypatch, tmp_path, "2026-12-18T01:45:17Z", capsys)
    assert code is None
    assert "REPORT_ONLY=1" in env.splitlines()
    assert out["erledigt"] == "1"
    assert out["report_only"] == "0", "kein Alarm-Push für den Normalfall"
    assert "::notice::" in log and "::warning::" not in log


def test_schritt_ohne_abend_start_voller_lauf(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(
        ale, "pruefe_datei",
        lambda pfad, jetzt: ale.schon_erledigt("2026-12-16T21:41:04Z", jetzt))
    code, log, env, out = gls._ausfuehren(monkeypatch, tmp_path, "2026-12-18T01:45:17Z", capsys)
    assert code is None
    assert "REPORT_ONLY=1" not in env
    assert out["erledigt"] == "0" and out["report_only"] == "0"
    assert "voller Lauf" in log


def test_laufende_sitzung_hat_vorrang_und_pusht_weiter(monkeypatch, tmp_path, capsys):
    """Fällt der Plan-Lauf in eine Sitzung, bleibt es beim bisherigen Weg
    (Warnung + Push) — die neue Regel wird dann gar nicht gefragt."""
    def _darf_nicht(*a, **k):
        raise AssertionError("bei laufender Sitzung nicht prüfen")
    monkeypatch.setattr(ale, "pruefe_datei", _darf_nicht)
    code, log, env, out = gls._ausfuehren(monkeypatch, tmp_path, "2026-12-02T17:49:53Z", capsys)
    assert code is None
    assert out["report_only"] == "1" and out["erledigt"] == "0"
    assert "::warning::" in log


def test_schritt_liest_die_echte_sammlung_und_ruft_die_regel():
    block = gls._block(gls.SCHRITT)
    assert "import abend_lauf_erledigt as ale" in block
    assert 'ale.pruefe_datei("data/forward_collection.json", jetzt_dt)' in block


def test_push_schritt_haengt_weiter_nur_an_report_only():
    """Der Alarm-Push darf NICHT am neuen Ausgang hängen."""
    b = gls._block(gls.PUSH_SCHRITT)
    assert "if: steps.sitzung_geplant.outputs.report_only == '1'" in b
    assert "erledigt" not in b


def test_modul_ist_reine_stdlib():
    """Der Schritt läuft VOR `pip install`."""
    quelle = (ROOT / "scripts/abend_lauf_erledigt.py").read_text(encoding="utf-8")
    importe = [z.split()[1].split(".")[0] for z in quelle.splitlines()
               if z.startswith(("import ", "from ")) and not z.startswith("from __future__")]
    assert set(importe) <= {"datetime", "json", "pathlib", "typing", "market_calendar"}
