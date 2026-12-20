"""Sitzungs-Prüfung für GEPLANTE daily-Läufe (08.12.2026, Easy-Entscheid Option 1).

ANLASS: GitHub startet `schedule`-Läufe teils 3½–23 Std. nach dem Cron
(22:45 UTC). Am 01./02./04.12.2026 fielen drei davon in laufende Sitzungen
(11:11, 17:49, 11:15 UTC) und legten 9 Records mit Zwischenkursen an. Das
Hand-Start-Gate griff nicht (nur `workflow_dispatch`).

ZIEL: geplanter Lauf + laufende Sitzung → Tagesbericht JA, Records NEIN
(REPORT_ONLY=1, laut im Log + EIN Push). Außerhalb jeder Sitzung, am
Wochenende und an Feiertagen → voller Lauf. Hand-Start unverändert.

Wie `test_sitzungs_gate.py`: das ECHTE eingebettete Skript wird aus
`daily.yml` extrahiert und per `exec` ausgeführt, nur `datetime.now()` ist
eingefroren. Strukturprüfungen laufen über den Workflow-Text OHNE
Kommentarzeilen (ein Kommentar darf nie einen Test grün machen).
"""
from __future__ import annotations

import datetime as _echt_dt
import json
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import in_session as ins  # noqa: E402
import market_calendar as cal  # noqa: E402

DAILY = (ROOT / ".github/workflows/daily.yml").read_text(encoding="utf-8")

SCHRITT = "- name: Sitzungs-Prüfung (nur geplanter Lauf)"
PUSH_SCHRITT = "- name: Push bei geplantem Lauf in einer Sitzung"


def _ohne_kommentare(text: str) -> str:
    """Nur ausgeführter Inhalt: YAML-Kommentarzeilen raus."""
    return "\n".join(z for z in text.splitlines() if not z.lstrip().startswith("#"))


DAILY_CODE = _ohne_kommentare(DAILY)


def _block(name: str) -> str:
    start = DAILY_CODE.index(name)
    ende = DAILY_CODE.index("- name:", start + 1)
    return DAILY_CODE[start:ende]


def _extrahiere_skript() -> str:
    start = DAILY.index(SCHRITT)
    a = DAILY.index("<<'PY'\n", start) + len("<<'PY'\n")
    e = DAILY.index("\n          PY", a)
    praefix = " " * 10
    return "\n".join(z[len(praefix):] if z.startswith(praefix) else z
                     for z in DAILY[a:e].splitlines())


SKRIPT = _extrahiere_skript()


@pytest.fixture(autouse=True)
def _ohne_echte_sammlung(monkeypatch):
    """Die Tests DIESER Datei prüfen nur die Sitzungs-Logik. Der Schritt liest
    seit 20.12.2026 zusätzlich die echte Sammlung (Regel „Abend-Lauf schon
    erledigt", eigene Tests in test_abend_lauf_erledigt.py) — hier fest auf
    „nicht erledigt", damit kein Test vom Stand der Datei abhängt."""
    import abend_lauf_erledigt as ale
    monkeypatch.setattr(ale, "pruefe_datei", lambda pfad, jetzt: None)


class _EingefrorenesDatetime(_echt_dt.datetime):
    _fest: _echt_dt.datetime

    @classmethod
    def now(cls, tz=None):
        return cls._fest.astimezone(tz) if tz is not None else cls._fest


def _ausfuehren(monkeypatch, tmp_path, iso_utc, capsys):
    """Führt das echte Schritt-Skript mit Zeit `iso_utc` aus.
    Rückgabe: (exit_code, log, GITHUB_ENV-Inhalt, GITHUB_OUTPUT als dict)."""
    fest = _echt_dt.datetime.fromisoformat(iso_utc.replace("Z", "+00:00"))

    class _E(_EingefrorenesDatetime):
        _fest = fest

    fake = types.ModuleType("datetime")
    for n in dir(_echt_dt):
        if not n.startswith("__"):
            setattr(fake, n, getattr(_echt_dt, n))
    fake.datetime = _E
    monkeypatch.setitem(sys.modules, "datetime", fake)
    monkeypatch.chdir(ROOT)
    env_datei = tmp_path / "github_env"
    out_datei = tmp_path / "github_output"
    env_datei.write_text("", encoding="utf-8")
    out_datei.write_text("", encoding="utf-8")
    monkeypatch.setenv("GITHUB_ENV", str(env_datei))
    monkeypatch.setenv("GITHUB_OUTPUT", str(out_datei))
    code = None
    try:
        exec(compile(SKRIPT, "<sitzung-geplant>", "exec"), {"__name__": "__main__"})
    except SystemExit as exc:
        code = exc.code
    log = capsys.readouterr().out
    monkeypatch.setitem(sys.modules, "datetime", _echt_dt)
    out = dict(z.split("=", 1) for z in out_datei.read_text(encoding="utf-8").splitlines() if "=" in z)
    return code, log, env_datei.read_text(encoding="utf-8"), out


# ---------------------------------------------------------------------------
# (1) Verhalten — echte Zeitpunkte aus der Diagnose + Kalender-Grenzfälle
# ---------------------------------------------------------------------------
def test_us_sitzung_laeuft_schaltet_auf_report_only(monkeypatch, tmp_path, capsys):
    """Echter Lauf #187, 02.12.2026 17:49:53Z: US-Sitzung offen, Xetra zu."""
    assert ins.im_sitzungsfenster("US", "2026-12-02T17:49:53Z") is True
    assert ins.im_sitzungsfenster("DE", "2026-12-02T17:49:53Z") is False
    code, log, env, out = _ausfuehren(monkeypatch, tmp_path, "2026-12-02T17:49:53Z", capsys)
    assert code is None, "der geplante Lauf darf NICHT abbrechen"
    assert "REPORT_ONLY=1" in env.splitlines()
    assert out["report_only"] == "1"
    assert "US: Sitzung läuft" in out["grund"] and "DE:" not in out["grund"]
    assert "::warning::" in log


def test_de_sitzung_laeuft_schaltet_auf_report_only(monkeypatch, tmp_path, capsys):
    """Echter Lauf #186, 01.12.2026 11:11:51Z: Xetra offen, NYSE noch zu."""
    assert ins.im_sitzungsfenster("DE", "2026-12-01T11:11:51Z") is True
    assert ins.im_sitzungsfenster("US", "2026-12-01T11:11:51Z") is False
    code, log, env, out = _ausfuehren(monkeypatch, tmp_path, "2026-12-01T11:11:51Z", capsys)
    assert code is None
    assert "REPORT_ONLY=1" in env.splitlines()
    assert out["report_only"] == "1"
    assert "DE: Sitzung läuft" in out["grund"] and "US:" not in out["grund"]


def test_beide_sitzungen_laufen(monkeypatch, tmp_path, capsys):
    code, _, env, out = _ausfuehren(monkeypatch, tmp_path, "2026-12-02T15:00:00Z", capsys)
    assert code is None
    assert "REPORT_ONLY=1" in env.splitlines()
    assert "US: Sitzung läuft" in out["grund"] and "DE: Sitzung läuft" in out["grund"]


@pytest.mark.parametrize("stempel", [
    "2026-12-03T21:47:46Z",   # echter Lauf #188 — beide Märkte zu
    "2026-12-05T03:49:14Z",   # echter Lauf #190 — Samstag früh
    "2026-11-24T06:23:33Z",   # echter Lauf #181 — vor beiden Öffnungen
])
def test_beide_maerkte_zu_voller_lauf(monkeypatch, tmp_path, capsys, stempel):
    code, log, env, out = _ausfuehren(monkeypatch, tmp_path, stempel, capsys)
    assert code is None
    assert env == "", "außerhalb jeder Sitzung darf REPORT_ONLY NICHT gesetzt werden"
    assert out["report_only"] == "0" and out["grund"] == ""
    assert "voller Lauf" in log and "::warning::" not in log


@pytest.mark.parametrize("stempel,art", [
    ("2026-12-05T15:00:00Z", "Samstag"),
    ("2026-12-06T15:00:00Z", "Sonntag"),
    ("2026-12-25T15:00:00Z", "Feiertag (FULL_CLOSURE)"),
])
def test_wochenende_und_feiertag_voller_lauf(monkeypatch, tmp_path, capsys, stempel, art):
    # Gegenprobe: die reine Uhrzeit läge im Fenster beider Märkte …
    assert ins.im_sitzungsfenster("US", stempel) is True
    assert ins.im_sitzungsfenster("DE", stempel) is True
    # … aber es ist kein Handelstag.
    assert not cal.is_trading_day(_echt_dt.date.fromisoformat(stempel[:10]))
    code, _, env, out = _ausfuehren(monkeypatch, tmp_path, stempel, capsys)
    assert code is None
    assert env == "", f"{art}: keine Sitzung, voller Lauf erwartet"
    assert out["report_only"] == "0"


def test_nicht_berechenbar_wird_laut_als_sitzung_behandelt(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(ins, "im_sitzungsfenster", lambda m, s: None)
    code, log, env, out = _ausfuehren(monkeypatch, tmp_path, "2026-12-03T21:47:46Z", capsys)
    assert code is None
    assert "REPORT_ONLY=1" in env.splitlines()
    assert "nicht berechenbar" in out["grund"]
    assert "::warning::" in log


# ---------------------------------------------------------------------------
# (2) Ende zu Ende: Schritt-Ergebnis → Pipeline → Bericht ja, Records nein
# ---------------------------------------------------------------------------
def _env_anwenden(monkeypatch, env_text):
    monkeypatch.delenv("REPORT_ONLY", raising=False)
    for zeile in env_text.splitlines():
        k, v = zeile.split("=", 1)
        monkeypatch.setenv(k, v)


def test_e2e_sitzung_bericht_ja_records_nein(monkeypatch, tmp_path, capsys):
    from test_report_only_modus import _sandbox
    import elliott_pipeline as pipe

    _, _, env, _ = _ausfuehren(monkeypatch, tmp_path, "2026-12-02T17:49:53Z", capsys)
    assert "REPORT_ONLY=1" in env.splitlines()
    sand = tmp_path / "repo"
    sand.mkdir()
    vorher = _sandbox(sand, monkeypatch)
    _env_anwenden(monkeypatch, env)
    assert pipe.main() == 0
    for rel in ("data/forward_collection.json", "docs/data/forward_collection.json"):
        assert (sand / rel).read_text(encoding="utf-8") == vorher, f"{rel} verändert"
    rep = json.loads((sand / "data/report.json").read_text(encoding="utf-8"))
    assert rep.get("mode") == "report_only"


def test_e2e_ausserhalb_records_ja(monkeypatch, tmp_path, capsys):
    from test_report_only_modus import _sandbox
    import elliott_pipeline as pipe

    _, _, env, _ = _ausfuehren(monkeypatch, tmp_path, "2026-12-03T21:47:46Z", capsys)
    sand = tmp_path / "repo"
    sand.mkdir()
    vorher = _sandbox(sand, monkeypatch)
    _env_anwenden(monkeypatch, env)
    assert pipe.main() == 0
    nachher = (sand / "data/forward_collection.json").read_text(encoding="utf-8")
    assert nachher != vorher, "außerhalb der Sitzung muss die Sammlung wie gewohnt laufen"
    rep = json.loads((sand / "data/report.json").read_text(encoding="utf-8"))
    assert "mode" not in rep


# ---------------------------------------------------------------------------
# (3) Struktur — nur ausgeführter Inhalt
# ---------------------------------------------------------------------------
def test_schritt_nur_bei_schedule():
    assert "if: github.event_name == 'schedule'" in _block(SCHRITT)


def test_schritt_steht_vor_install_und_pipeline():
    pos = DAILY_CODE.index(SCHRITT)
    assert pos < DAILY_CODE.index("- name: Install dependencies")
    assert pos < DAILY_CODE.index("- name: Run pipeline")
    assert DAILY_CODE.index(PUSH_SCHRITT) < DAILY_CODE.index("- name: Run pipeline")


def test_schritt_prueft_beide_maerkte_und_bricht_nie_ab():
    code = _ohne_kommentare(SKRIPT)
    assert 'for markt in ("US", "DE")' in code
    assert "ins.im_sitzungsfenster(markt, jetzt)" in code
    assert "cal.is_trading_day(" in code
    assert "sys.exit" not in code
    assert "sitzung_beendet" not in code, "die Vormittags-Bedingung gilt hier bewusst NICHT"


def test_push_schritt_genau_einmal_nur_bei_report_only_ohne_direkte_ausdruecke():
    assert DAILY_CODE.count(PUSH_SCHRITT) == 1
    b = _block(PUSH_SCHRITT)
    assert "if: steps.sitzung_geplant.outputs.report_only == '1'" in b
    assert "NTFY_TOPIC: ${{ secrets.NTFY_TOPIC }}" in b
    run_teil = b[b.index("run: |"):]
    assert "${{" not in run_teil, "keine ${{ }}-Ausdrücke direkt im run-Block"
    assert run_teil.count("curl ") == 1


def test_md5_netz_nur_im_report_only():
    assert "if: env.REPORT_ONLY == '1'" in _block("- name: Sammlung-Prüfsumme vorher (nur Report-Only)")
    assert "if: env.REPORT_ONLY == '1'" in _block("- name: Verifiziere Sammlung unverändert (nur Report-Only)")
    assert DAILY_CODE.index("- name: Verifiziere Sammlung unverändert (nur Report-Only)") \
        < DAILY_CODE.index("- name: Commit report + collection if changed")


def test_hand_start_gate_unveraendert():
    b = _block("- name: Sitzungs-Gate (nur bei manuellem Dispatch)")
    assert "if: github.event_name == 'workflow_dispatch'" in b
    assert "sys.exit(1)" in b
    assert "cal.sitzung_beendet(markt, jetzt_dt)" in b
    assert "REPORT_ONLY" not in b
    assert DAILY_CODE.count("- cron:") == 1 and 'cron: "45 22 * * 1-5"' in DAILY_CODE


def test_skript_deterministisch_kein_netz():
    for verboten in ("requests", "yfinance", "random", "urllib", "socket"):
        assert verboten not in SKRIPT
