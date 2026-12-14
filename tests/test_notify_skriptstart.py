"""``notify.py`` muss auch dann funktionieren, wenn es SELBST das Skript ist.

Warum es diese Datei gibt (Befund 01.08.2026): ``config.py`` liegt im
Repo-ROOT, ``notify.py`` legte aber nur ``REPO_ROOT/"scripts"`` auf
``sys.path``. Beim Start als Skript (``python scripts/notify.py --mode daily``)
setzt Python ``sys.path[0]`` auf das SKRIPT-Verzeichnis, nicht auf das
Arbeitsverzeichnis — der Repo-Root stand also nirgends auf dem Pfad.
``import config`` scheiterte, und weil ``forward_collection`` seinerseits
``config`` importiert, scheiterte auch der. Beide Fehler sind in ``try/except``
gekapselt: es war STILL. ``_evaluable_count`` lieferte dauerhaft 0, der
Meilenstein-Push bei n>=EVAL_MIN_N konnte NIE feuern — dieselbe Klasse wie der
tote Score-Alarm vor #66.

Die Tests hier starten ``notify.py`` deshalb als ECHTEN SUBPROZESS. Ein
``import notify`` in pytest würde den Fehler garantiert verfehlen: pytest hat
den Repo-Root längst auf dem Pfad, und genau diese Bequemlichkeit hat den
Defekt acht Tage lang verdeckt.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import forward_collection as fc  # noqa: E402
import notify  # noqa: E402

NOTIFY = ROOT / "scripts/notify.py"
FEHLZEILE = "forward_collection nicht verfügbar"


def _starte(*args: str) -> subprocess.CompletedProcess:
    """``notify.py`` als Skript — ohne NTFY_TOPIC, also garantiert stumm.

    Ohne Topic ist jeder Sendepfad ein no-op (``send_ntfy`` steigt vorher aus).
    Der Lauf ist damit nebenwirkungsfrei; die einzige Datei, die notify je
    schreibt, ist der Meilenstein-Marker — und der bleibt aus, solange die
    Schwelle nicht erreicht ist (eigener Test weiter unten).
    """
    env = dict(os.environ)
    env.pop("NTFY_TOPIC", None)
    env.pop("PYTHONPATH", None)      # nichts von außen unterschieben
    return subprocess.run([sys.executable, str(NOTIFY), *args],
                          cwd=tempdir_neutral(), env=env,
                          capture_output=True, text=True, timeout=60)


def tempdir_neutral() -> str:
    """Bewusst NICHT das Repo-Root als Arbeitsverzeichnis.

    BERICHTIGUNG (Guardian-Nit 01.08.2026): für den SKRIPT-Start ist das kein
    Wirkfaktor — bei ``python <skript>`` ist ``sys.path[0]`` **immer** das
    Skript-Verzeichnis, nie das Arbeitsverzeichnis. Der Defekt trat also auch
    mit ``cwd=REPO_ROOT`` auf, genau wie in `daily.yml`. Das fremde
    Arbeitsverzeichnis beweist hier etwas anderes, ebenfalls Nützliches:
    notify löst alle Pfade über ``REPO_ROOT`` auf und ist nicht auf das
    Arbeitsverzeichnis angewiesen.

    Für die Negativ-Kontrolle unten ist das Arbeitsverzeichnis dagegen sehr
    wohl entscheidend: dort läuft ``python -c``, und da IST ``sys.path[0]``
    das Arbeitsverzeichnis (``''``). Stünde der Test im Repo-Root, wäre er
    blind für den Fehler, den er nachstellen soll.
    """
    return str(Path(sys.prefix))


# ---------------------------------------------------------------------------
# 1) Der Skript-Start selbst
# ---------------------------------------------------------------------------
def test_notify_als_skript_findet_forward_collection():
    """Der Kernbeweis: als Skript gestartet, zählt notify ECHT statt still 0."""
    p = _starte("--mode", "daily")
    assert p.returncode == 0, p.stderr
    ausgabe = p.stdout + p.stderr
    assert FEHLZEILE not in ausgabe, (
        f"forward_collection ist beim Skript-Start immer noch unerreichbar:\n"
        f"{ausgabe}")
    # ... und die Zählung nennt die ECHTE Zahl, nicht den Rückfall.
    # BERICHTIGT 05.08.2026: hier stand die 0 als Literal — ein SNAPSHOT, kein
    # Invariant. Der Tageslauf vom 05.08. reifte die ersten Records aus, und der
    # Test wurde rot, ohne dass sich am geprüften Verhalten (Skript findet
    # forward_collection) irgendetwas geändert hätte. Geprüft wird jetzt, was
    # der Test MEINT: die Zeile nennt die tatsächlich gezählte Zahl aus der
    # geladenen Sammlung — nicht den stillen Rückfall.
    import re
    m = re.search(rf"Meilenstein: (\d+)/{fc.EVAL_MIN_N} auswertbar", ausgabe)
    assert m, ausgabe
    # `auswertbar` kommt aus fc.eval_counts — NICHT hier nachgebaut: „gereift"
    # und „auswertbar" sind verschieden (PRU-Guard schließt aus), und eine
    # zweite Definition im Test wäre genau der Fehler, den das Projekt sonst
    # vermeidet.
    echt = fc.eval_counts(fc.load_collection())[2]
    assert int(m.group(1)) == echt, (
        f"notify meldet {m.group(1)}, die Sammlung zählt {echt} auswertbare "
        f"Records — genau die stille Fehlstelle, die dieser Test verhindern soll")


@pytest.mark.parametrize("modus", ["daily", "selftest", "staleness"])
def test_alle_drei_skript_modi_starten_ohne_stille_fehlstelle(modus):
    """Alle drei Einstiege aus den Workflows (daily.yml, staleness_check.yml)."""
    p = _starte("--mode", modus)
    assert p.returncode == 0, p.stderr
    assert FEHLZEILE not in (p.stdout + p.stderr)


def test_der_ALTE_pfad_aufbau_wuerde_wirklich_scheitern():
    """Negativ-Kontrolle: ohne den Repo-Root auf dem Pfad ist der Import tot.

    Ohne diesen Test bewiese der obige nur, dass es GERADE geht — nicht, dass
    er den Defekt bemerkt hätte. Hier wird die alte Lage exakt nachgestellt:
    ``sys.path[0]`` ist das Skript-Verzeichnis, sonst nichts Projektbezogenes.
    """
    code = (
        "import sys, os, json\n"
        "sys.path.pop(0)\n"                                  # '' (cwd) weg
        f"sys.path.insert(0, {str(ROOT / 'scripts')!r})\n"    # nur scripts/
        "ergebnis = {}\n"
        "for name in ('config', 'forward_collection', 'market_calendar'):\n"
        "    try:\n"
        "        __import__(name); ergebnis[name] = 'ok'\n"
        "    except Exception as e:\n"
        "        ergebnis[name] = type(e).__name__\n"
        "print(json.dumps(ergebnis))\n"
    )
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    p = subprocess.run([sys.executable, "-c", code], cwd=tempdir_neutral(),
                       env=env, capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr
    ergebnis = json.loads(p.stdout)
    assert ergebnis["config"] == "ModuleNotFoundError"
    assert ergebnis["forward_collection"] == "ModuleNotFoundError"
    # market_calendar liegt in scripts/ und gelang schon immer — das ist der
    # Grund, warum der Staleness-Modus nie auffiel.
    assert ergebnis["market_calendar"] == "ok"


def test_config_liegt_im_repo_root_nicht_in_scripts():
    """Die strukturelle Tatsache hinter dem Defekt. Zieht config.py je um,
    wird dieser Test rot und der Kommentar in notify.py ist fällig."""
    assert (ROOT / "config.py").is_file()
    assert not (ROOT / "scripts/config.py").exists()


def test_notify_legt_BEIDE_verzeichnisse_auf_den_pfad():
    """BERICHTIGT 08.08.2026: hier stand eine TEXT-Suche im Quelltext
    (``'str(REPO_ROOT), str(REPO_ROOT / "scripts")' in quelle``). Die prüfte die
    Schreibweise, nicht die Wirkung — und wurde rot, als derselbe Aufbau in den
    gemeinsamen Baustein ``scripts/repo_path.py`` zog, obwohl sich am Verhalten
    NICHTS geändert hatte. Ein Test, der bei unverändertem Verhalten rot wird,
    misst die falsche Sache.

    Geprüft wird jetzt die WIRKUNG, und zwar so, wie `daily.yml` startet: als
    Skript, aus einem fremden Arbeitsverzeichnis. Beide Verzeichnisse müssen
    danach auf ``sys.path`` stehen.
    """
    code = (
        "import sys, json\n"
        # Ausgangslage wie beim Skript-Start: sys.path[0] ist das
        # Skript-Verzeichnis, das Arbeitsverzeichnis ('') ist weg.
        "sys.path.pop(0)\n"
        f"sys.path.insert(0, {str(ROOT / 'scripts')!r})\n"
        "import notify\n"
        f"print(json.dumps({{'root': {str(ROOT)!r} in sys.path,"
        f" 'scripts': {str(ROOT / 'scripts')!r} in sys.path,"
        " 'config_da': notify.config is not None}))\n"
    )
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    env.pop("NTFY_TOPIC", None)
    p = subprocess.run([sys.executable, "-c", code], cwd=tempdir_neutral(),
                       env=env, capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr
    lage = json.loads(p.stdout.strip().splitlines()[-1])
    assert lage["root"], "der Repo-Root ist wieder aus dem sys.path-Aufbau " \
                         "verschwunden — `import config` stirbt beim Skript-Start"
    assert lage["scripts"], "scripts/ fehlt auf dem Pfad"
    assert lage["config_da"], "`import config` ist beim Skript-Start gescheitert"


# ---------------------------------------------------------------------------
# 2) Die stille Fehlstelle ist nicht mehr still
# ---------------------------------------------------------------------------
class _Blockiert:
    """Meta-Path-Finder, der genau EIN Modul unimportierbar macht."""

    def __init__(self, name: str):
        self.name = name

    def find_spec(self, name, path=None, target=None):
        if name == self.name:
            raise ImportError(f"Testfall: {self.name} nicht importierbar")
        return None


@pytest.mark.parametrize("blockiert", ["forward_collection", "config"])
def test_der_ECHTE_import_fehlerpfad_haelt_den_grund_fest(blockiert):
    """Die ``except``-Zweige in notify.py werden WIRKLICH ausgelöst.

    Guardian-Nit 01.08.2026: `_IMPORT_FEHLER["forward_collection"] = …` durch
    `pass` zu ersetzen ließ alle 45 Notify-Tests grün — die beiden Grund-Tests
    setzen das Dict direkt, statt die Zuweisung auszulösen. Damit war
    ausgerechnet die **Diagnose-Hälfte** des Fixes ungeschützt: ihr Zweck ist
    ja, dass im Log steht, WORAN es lag. Beim Nachziehen zeigte sich, dass der
    ``config``-Zweig dieselbe Lücke hatte — beide sind jetzt abgedeckt.

    Der Import wird echt zum Scheitern gebracht (Meta-Path-Finder) und
    ``notify`` neu geladen; der Zweig läuft, und was er festhält, wird geprüft.
    Wird ``config`` blockiert, fällt ``forward_collection`` mit — es importiert
    ``config`` seinerseits. Genau diese Kette war der reale Defekt.
    """
    import contextlib
    import importlib
    import io

    blocker = _Blockiert(blockiert)
    gemerkt = {n: sys.modules.pop(n, None)
               for n in ("config", "forward_collection")}
    sys.meta_path.insert(0, blocker)
    try:
        neu = importlib.reload(notify)
        assert neu._fc is None, "der Blocker hat nicht gegriffen"
        assert blockiert in neu._IMPORT_FEHLER, \
            f"der echte except-Zweig für {blockiert} hält den Grund NICHT fest"
        assert f"Testfall: {blockiert} nicht importierbar" \
            in neu._IMPORT_FEHLER[blockiert]
        # ... und die Logzeile trägt einen echten Grund nach draußen.
        puffer = io.StringIO()
        with contextlib.redirect_stdout(puffer):
            assert neu._evaluable_count({"records": [{"matured": True}]}) == 0
        assert neu._IMPORT_FEHLER["forward_collection"] in puffer.getvalue()
    finally:
        sys.meta_path.remove(blocker)
        for n, mod in gemerkt.items():
            if mod is not None:
                sys.modules[n] = mod
        importlib.reload(notify)
    # Sauber wiederhergestellt — sonst verseucht dieser Test die ganze Suite.
    assert notify._fc is not None and notify._IMPORT_FEHLER == {}


def test_die_fehlzeile_nennt_jetzt_den_grund(monkeypatch, capsys):
    monkeypatch.setattr(notify, "_fc", None)
    monkeypatch.setattr(notify, "_IMPORT_FEHLER",
                        {"forward_collection": "ModuleNotFoundError: no config"})
    assert notify._evaluable_count({"records": [{"matured": True}]}) == 0
    text = capsys.readouterr().out
    assert FEHLZEILE in text
    assert "ModuleNotFoundError: no config" in text, \
        "der Grund fehlt — genau das machte den Defekt unsichtbar"


def test_die_fehlzeile_bleibt_lesbar_wenn_kein_grund_festgehalten_ist():
    """Fail-soft heißt auch: der Logger darf nie am fehlenden Grund scheitern."""
    import io
    import contextlib
    puffer = io.StringIO()
    alt_fc, alt_err = notify._fc, notify._IMPORT_FEHLER
    try:
        notify._fc, notify._IMPORT_FEHLER = None, {}
        with contextlib.redirect_stdout(puffer):
            assert notify._evaluable_count({"records": []}) == 0
    finally:
        notify._fc, notify._IMPORT_FEHLER = alt_fc, alt_err
    # Leere records -> frueher Ausstieg, keine Zeile. Jetzt mit Inhalt:
    puffer = io.StringIO()
    try:
        notify._fc, notify._IMPORT_FEHLER = None, {}
        with contextlib.redirect_stdout(puffer):
            notify._evaluable_count({"records": [{"matured": True}]})
    finally:
        notify._fc, notify._IMPORT_FEHLER = alt_fc, alt_err
    assert "Grund nicht festgehalten" in puffer.getvalue()


# ---------------------------------------------------------------------------
# 3) SICHERHEITS-PRÜFUNG: der Fix löst den Meilenstein-Push NICHT aus
# ---------------------------------------------------------------------------
def test_der_meilenstein_push_geht_durch_den_fix_NICHT_los():
    """Nach dem Fix (01.08.2026) zählt notify echte Werte statt
    fehlergetriebener 0 — die Zählung muss weiterhin exakt mit
    `forward_collection` übereinstimmen, und `milestone_reached()` muss
    exakt der Definition folgen.

    Test-Robustheit (05.09.2026, dieselbe Fehlerklasse wie #115/#117): die
    ursprüngliche Fassung verlangte hartkodiert, dass die reale Sammlung
    NOCH UNTER der Schwelle liegt (Stand 01.08.2026: 50 gesammelt, 0 gereift,
    0 auswertbar) — das musste altern, sobald die Sammlung wuchs (04./
    05.09.2026: 101 auswertbar, Schwelle real erreicht). Jetzt dynamisch:
    `milestone_reached()` wird gegen die DEFINITION geprüft, nicht gegen eine
    Momentaufnahme, ob wir gerade darüber oder darunter stehen — der
    eigentliche Zweck (notify feuert nicht UNGEWOLLT als Nebenwirkung eines
    Zähl-Fixes) bleibt für beide Fälle abgedeckt.
    """
    coll = json.loads(
        (ROOT / "data/forward_collection.json").read_text(encoding="utf-8"))
    gesammelt, gereift, auswertbar = fc.eval_counts(coll)
    assert gesammelt > 0, "Testvoraussetzung: die Sammlung ist nicht leer"
    assert auswertbar == notify._evaluable_count(coll), \
        "notify zählt anders als forward_collection — genau das soll nicht sein"
    assert notify.milestone_reached(auswertbar, marker_exists=False) == (
        auswertbar >= fc.EVAL_MIN_N), (
        "milestone_reached() weicht von der eigenen Definition ab "
        f"(auswertbar={auswertbar}, EVAL_MIN_N={fc.EVAL_MIN_N})")


def test_der_einmal_marker_bleibt_unberuehrt():
    """Ein Skript-Lauf darf den Einmal-Marker-Zustand nicht selbst verändern
    (weder neu anlegen noch entfernen) — er ist einmalig und damit endgültig.

    Test-Robustheit (05.09.2026, dieselbe Fehlerklasse wie #115/#117): die
    ursprüngliche Fassung verlangte hartkodiert, dass der Marker VOR dem Lauf
    noch nicht existiert — das musste altern, sobald die reale Sammlung
    n>=EVAL_MIN_N erreichte und der Meilenstein-Marker dadurch legitim
    committet wurde (05.09.2026, Commit 8db857c). Jetzt dynamisch: der
    Zustand VOR und NACH dem Lauf muss identisch sein, unabhängig davon, ob
    der Marker gerade existiert oder nicht — genau das ist die eigentliche
    Garantie, die dieser Test geben soll."""
    marker = ROOT / notify.MILESTONE_MARKER
    existierte_vorher = marker.exists()
    p = _starte("--mode", "daily")
    assert p.returncode == 0
    assert marker.exists() == existierte_vorher, (
        "ein Skript-Lauf hat den Einmal-Marker-Zustand verändert "
        f"(vorher: {existierte_vorher}, nachher: {marker.exists()})")


def test_die_schwelle_kommt_aus_forward_collection_nicht_aus_dem_rueckfall():
    """Vorher fiel EVAL_MIN_N auf das Literal 100 zurück, weil `_fc` None war.
    Dass die Zahl zufällig stimmte, war Glück — jetzt ist es die Quelle."""
    assert notify._fc is not None
    assert notify.EVAL_MIN_N == fc.EVAL_MIN_N


# ---------------------------------------------------------------------------
# 4) Der Review-Wecker war MITBETROFFEN — zweiter toter Push im selben Defekt
# ---------------------------------------------------------------------------
def test_der_review_wecker_kennt_sein_datum_wieder():
    """Beim Skript-Start fiel auch ``SCORE_REVIEW_BY`` auf None zurück, weil es
    aus ``config`` kommt — und ``review_due(None, …)`` ist immer False.

    Im Actions-Log vom 31.07.2026 steht deshalb wörtlich
    ``Review-Wecker: review_by=None``, obwohl in config.py ein Datum steht.
    Der Wecker war also genauso tot wie der Meilenstein-Push; das war beim
    ersten Befund noch nicht quantifiziert.
    """
    import config
    assert notify.SCORE_REVIEW_BY == config.SCORE_REVIEW_BY == "2027-06-30"
    assert notify.STATUS_REVIEW_WEEKDAY == config.STATUS_REVIEW_WEEKDAY == 0
    p = _starte("--mode", "daily")
    assert "review_by=None" not in (p.stdout + p.stderr), \
        "der Wecker kennt sein Datum immer noch nicht"
    assert f"review_by={config.SCORE_REVIEW_BY}" in (p.stdout + p.stderr)


def test_der_review_wecker_geht_durch_den_fix_NICHT_sofort_los():
    """Dieselbe Sicherheitsfrage wie beim Meilenstein: der Fix erweckt einen
    Push, der acht Tage lang tot war. Er darf nicht sofort losgehen.

    Von Hand: review_by = 2027-06-30 (Mittwoch; Easy 14.12.2026, vorher
    2026-12-07), Drossel-Wochentag = Montag. Fällig ist er erst, wenn BEIDES
    stimmt — Datum überschritten UND Montag. Der erste wirkliche Auslöser ist
    Montag, der **05.07.2027**.
    """
    import datetime as dt
    heute = dt.datetime(2026, 8, 1, 22, 45, tzinfo=dt.timezone.utc)
    assert notify.review_due(notify.SCORE_REVIEW_BY, heute) is False
    for tag, soll in (("2027-06-28", False),   # Montag, aber noch nicht drüber
                      ("2027-06-30", False),   # Stichtag selbst, Mittwoch
                      ("2027-07-01", False),   # drüber, aber Donnerstag
                      ("2027-07-04", False),   # drüber, aber Sonntag
                      ("2027-07-05", True)):   # Montag UND drüber -> fällig
        jetzt = dt.datetime.fromisoformat(tag + "T22:45:00+00:00")
        assert notify.review_due(notify.SCORE_REVIEW_BY, jetzt) is soll, tag
