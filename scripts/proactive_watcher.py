#!/usr/bin/env python3
"""Proaktiver Fehler-Wächter — Selbstwartung Stufe 4 (Vorschlag, 20.09.2026).

NÄCHSTE STUFE NACH #111 (Struktur-Wächter, nur MELDEN) UND der Selbst-Handlung
aus `auto_retry_watcher.py` (Stufe 3, aber dort nur EIN Aktionstyp: Retry-
Dispatch nach Fehlschlag). Dieser Wächter sucht AKTIV, ohne Anlass, nach
bekannten Fehlerklassen (Testdaten-Drift, veraltete Kommentare, fehlende
Registry-Einträge, Key-Exposure-Muster, Struktur-Inkonsistenz, fremde
Datenquelle in einem Kandidaten, SESSION_HANDOVER.md hinter main zurück) und
klassifiziert jeden Fund gegen dieselbe rote Linie, die Guardian für
Manual-Merge-PRs bereits prüft.

WICHTIGE GRENZE (bewusst NICHT in diesem Modul enthalten): das eigentliche
AUTOMATISCHE FIXEN eines offenen, semantisch unklaren Fundes (z. B. "dieser
Kommentar widerspricht dem Code — wie soll der Text lauten?") braucht ein
Sprachmodell im Loop, nicht nur deterministische Heuristik. Dieses Modul
liefert die DETEKTION und die KLASSIFIKATION (rote Linie ja/nein) — beides
pure, deterministische, mutationsgeprüfte Funktionen. Die Orchestrierung
("Fix schreiben, testen, Guardian, mergen") lebt bewusst AUSSERHALB dieses
Moduls (Workflow-YAML + ggf. ein Modell-Aufruf) und ist in der Draft-PR-
Beschreibung als offener Entwurf markiert, nicht als fertig gebaut.

ROTE LINIE (siehe Auftrag 20.09.2026, deckungsgleich mit Guardians
Prüfliste): Score-Logik, Sammlungs-Gate, `evaluate.py`, die drei
Qualitäts-Marker (`mark_episode_splits.py`, `mark_in_session_creation.py`,
`mark_stale_market_records.py`), die Auswertungsregel (`EVAL_MIN_N` /
`eval_counts`). Bei Unklarheit gilt IMMER "ja, rote Linie" — nie raten
(Auftrags-Vorgabe, siehe `beruehrt_rote_linie`).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import schutz_zonen as zonen

# ---------------------------------------------------------------------------
# Rote Linie — Klassifikation von Diffs (dieselbe Prüfung wie Guardian für
# Manual-Merge-Fälle: Score/Sammlungs-Gate/evaluate.py/Marker/Auswertungsregel)
# ---------------------------------------------------------------------------

# Pfade, die IMMER als rote Linie gelten — unabhängig davon, welche Zeile
# im Diff geändert wurde. Bewusst datei-, nicht zeilengranular: eine
# zeilengranulare Unterscheidung ("nur ein Kommentar in elliott_pipeline.py")
# würde Fehlklassifikation riskieren, wenn ein Kommentar direkt neben
# Score-Logik steht und das Tool die Grenze falsch zieht. Konservativ nach
# Auftrag ("bei Unklarheit: ja").
#
# EINE QUELLE mit der technischen Schutz-Sperre (Auftrag 3 von 6, Easy-
# Entscheid 24./25.10.2026, `scripts/schutz_sperre.py`/`scripts/
# schutz_zonen.py`): `zonen.GESCHUETZTE_DATEIEN` ist dieselbe Liste, die
# auch der PR-Check liest. Das behebt einen in Schritt 0 dieses Auftrags
# gefundenen Widerspruch: vorher fiel `docs/validation_registry.md` unter
# `SICHERE_DATEIEN_SUFFIXE = (".md",)` (,,nie rote Linie``), obwohl die
# Registry inhaltlich zur Auswertung gehört — die explizite Listung HIER
# greift in `beruehrt_rote_linie` VOR der Suffix-Prüfung und ist jetzt der
# tatsächlich wirksame Fall; andere `.md`-Dateien (README, SESSION_*)
# bleiben über `SICHERE_DATEIEN_SUFFIXE` unverändert sicher. Zusätzlich
# behoben: `mark_invertiertes_risiko_anlage.py` fehlte in der alten,
# lokalen Liste (ohne Auswirkung auf das Verhalten, da der Default-Fall
# unten jeden nicht gelisteten `scripts/*.py`-Pfad ohnehin als rote Linie
# behandelt hat — jetzt explizit statt implizit).
#
# `config.py` bleibt HIER zusätzlich als ganze Datei gelistet (gröber als
# die Symbol-Ebene, die NUR die Schutz-Sperre prüft) — unverändert
# gegenüber dem bisherigen Verhalten dieses Moduls.
ROTE_LINIE_PFADE = zonen.GESCHUETZTE_DATEIEN | {"config.py"}

# Pfade/Präfixe, die NIE rote Linie sind — reine Tests, Doku, Kosmetik.
# Bewusst eng gefasst (Allowlist, nicht Blockliste): alles außerhalb dieser
# Liste UND außerhalb ROTE_LINIE_PFADE fällt in den Default unten (= rote
# Linie), nicht in "sicher".
SICHERE_PFADE_PRAEFIXE = (
    "tests/",
    ".claude/agents/",
)
SICHERE_DATEIEN_SUFFIXE = (".md",)  # README.md, SESSION_*.md, validation_registry.md, …

# Explizit AUSGENOMMEN von der Doku-Sicherheit: docs/index.html ist Frontend-
# CODE (liest report.json-Felder direkt, keine reine Doku) und Workflow-YAML
# (.github/workflows/*) — beides braucht laut Guardians eigener Prüfliste
# ohnehin einen Zweitblick, hier zusätzlich konservativ als rote Linie
# behandelt (der Wächter darf sich nicht selbst die eigenen Leitplanken
# umschreiben und mergen).


def beruehrt_rote_linie(geaenderte_dateien: Sequence[str]) -> bool:
    """True, wenn IRGENDEINE der geänderten Dateien die rote Linie berührt.

    Konservativ nach Auftrag: jede Datei, die weder explizit als sicher
    (Test/Doku) noch explizit als rote Linie gelistet ist, gilt als rote
    Linie (Default-Fall unten). Eine leere Liste gilt als rote Linie
    (nichts geändert zu melden ist kein Fall, der hier vorkommen sollte —
    fail-soft in die sichere Richtung).
    """
    if not geaenderte_dateien:
        return True
    for pfad in geaenderte_dateien:
        p = pfad.replace("\\", "/").lstrip("/")
        if p in ROTE_LINIE_PFADE:
            return True
        if any(p.startswith(praefix) for praefix in SICHERE_PFADE_PRAEFIXE):
            continue
        if p.endswith(SICHERE_DATEIEN_SUFFIXE):
            continue
        # Default: unbekannter/nicht gelisteter Pfad -> rote Linie.
        return True
    return False


# ---------------------------------------------------------------------------
# Funde — gemeinsames Schema
# ---------------------------------------------------------------------------
@dataclass
class Fund:
    klasse: str              # eine der 5 Fehlerklassen (Kurzname, siehe unten)
    datei: str
    zeile: Optional[int]
    beschreibung: str
    betroffene_dateien: List[str] = field(default_factory=list)
    rote_linie: bool = True

    def __post_init__(self) -> None:
        # Wird IMMER aus betroffene_dateien neu berechnet, nie roh übergeben
        # -> ein Detektor kann rote_linie nicht versehentlich falsch setzen.
        #
        # AUSNAHME, FEST VERDRAHTET (21.09.2026, Easy): Key-/Secret-Exposure
        # ist NIE rote Linie — unabhängig davon, in welcher Datei der Fund
        # liegt. Begründung: ein gültiger Fix dieser Klasse ist per
        # Konstruktion eine reine Sicherheits-/Kosmetik-Änderung (ein
        # f-String-Literal wird in `_redact(..., key_var)` gewrappt,
        # `proactive_fixer.pruefe_fix_wirkung()` verlangt vorher/nachher
        # denselben Detektor-Beweis) — es gibt KEINEN Pfad, über den ein
        # solcher Fix Score-/Sammlungs-/Auswertungslogik verändern könnte,
        # selbst wenn die Fund-Datei (z. B. elliott_pipeline.py) sonst als
        # rote Linie gilt. Das ist eine Ausnahme nach FUND-KLASSE, nicht
        # nach Datei — `beruehrt_rote_linie()` selbst bleibt unverändert
        # dateibasiert und gilt für alle anderen 5 Klassen unverändert
        # konservativ (Auftrags-Grenze: nur diese eine Klasse ausnehmen,
        # nicht die Datei als Ganzes freigeben).
        if self.klasse == KLASSE_KEY_EXPOSURE:
            self.rote_linie = False
            return
        dateien = self.betroffene_dateien or [self.datei]
        self.rote_linie = beruehrt_rote_linie(dateien)

    def to_dict(self) -> Dict:
        return {
            "klasse": self.klasse, "datei": self.datei, "zeile": self.zeile,
            "beschreibung": self.beschreibung,
            "betroffene_dateien": self.betroffene_dateien or [self.datei],
            "rote_linie": self.rote_linie,
        }


KLASSE_TESTDATEN_DRIFT = "testdaten_drift"
KLASSE_VERALTETE_DOKU = "veraltete_doku"
KLASSE_FEHLENDE_REGISTRY = "fehlende_registry"
KLASSE_KEY_EXPOSURE = "key_exposure"
KLASSE_STRUKTUR_INKONSISTENZ = "struktur_inkonsistenz"
KLASSE_FREMDE_DATENQUELLE = "fremde_datenquelle"
KLASSE_HANDOVER_LUECKE = "handover_luecke"


# ---------------------------------------------------------------------------
# 1) Testdaten-Drift — hartkodierte Werte, die mit der wachsenden Sammlung
#    altern (Muster #115/#117/#120). Heuristik: ein Test vergleicht eine
#    Variable, die aus einer PRODUKTIONS-Datendatei gelesen wurde (nicht aus
#    einer lokalen Fixture), gegen eine hartkodierte Zahl/ein hartkodiertes
#    Datum. Bewusst eng: lieber einen echten Fall verpassen als Fixtures
#    fälschlich als Drift markieren.
# ---------------------------------------------------------------------------
_PROD_LADE_MUSTER = re.compile(
    r"(json\.load\(open\([\"'][^\"']*(?:forward_collection|report)\.json|"
    r"fc\.load_collection\(\))"
)
_KOPIERT = re.compile(r"copy\.deepcopy|\.copy\(\)")
# Eng auf das ECHTE #115/#117/#120-Muster: eine LÄNGE/ANZAHL (nicht ein
# beliebiger Wert) wird gegen eine hartkodierte Zahl geprüft — genau das,
# was mit wachsender Sammlung altert. Ein einzelner fixer Feldwert
# (Score, Datum, Preis) in einer weiter unten selbst gebauten Fixture ist
# KEIN Drift-Kandidat und wird hier bewusst NICHT erfasst (sonst Rauschen,
# siehe Kalibrierungslauf 20.09.2026: 76 von 97 Funden waren das).
_HARTKODIERTE_ANZAHL = re.compile(r"\blen\([^)]*\)\s*==\s*(\d+)\b")
_LOOKBACK_ZEILEN = 6

# Zweites Muster (22.09.2026, AOF.DE-Diagnose): eine hartkodierte LISTE/
# MENGE, die per Namenskonvention dieses Repos ("ERWARTETE_...", siehe
# ERWARTETE_MARKIERUNGEN/ERWARTETE_SECRETS/ERWARTETE_FAELLE) einen
# vollständigen historischen/produktionsnahen Sollzustand behauptet, UND
# per `==`/`sorted(...) ==` direkt gegen sie geprüft wird. Bewusst NICHT an
# eine Produktionsdaten-Ladezeile in der gleichen Funktion gekoppelt (anders
# als die Längen-Prüfung oben): der reale Fall (`ERWARTETE_MARKIERUNGEN` in
# tests/test_sammlungs_schutz.py) lädt die Historie über eine PYTEST-FIXTURE
# (`replay`), nicht direkt im Testkörper — ein Zeilen-Fenster sähe diesen
# Zusammenhang nie. Die `ERWARTET*`-Namenskonvention selbst ist deshalb das
# Signal: eine Konstante, deren Name eine vollständige Erwartung behauptet
# UND als Liste/Tupel-Literal definiert ist (nicht ein einzelner Schwellwert
# wie `EVAL_MIN_N`), ist strukturell genau der Kandidat, der mit wachsender
# echter Historie veraltet. Guardian/Easy filtern verbleibende Fehlalarme
# (z. B. bewusst geschlossene Mengen wie ERWARTETE_SECRETS) beim Review —
# dieselbe Abwägung wie beim Rest der Klasse: lieber melden als schweigen.
_ERWARTET_LISTE_DEF = re.compile(r"^(ERWARTET\w*)\s*=\s*[\[\(]")
_ERWARTET_VERGLEICH = re.compile(
    r"assert\s+.+==\s*(?:sorted\(\s*)?(ERWARTET\w*)\s*\)?"
)

# AUSNAHMEN (17.12.2026, Easy-Entscheid „Fehlalarme abstellen"; Befund
# 11.11.2026: 8 der Funde dieser Klasse waren Fehlalarme). Zwei eng
# geschnittene Wege, beide ausdrücklich und im Diff sichtbar — KEINE
# stille Heuristik:
#   1. Marker-Kommentar `# waechter: eingefroren (<Grund>)` auf der
#      geprüften Zeile ODER der Zeile direkt darüber. Gedacht für Tests,
#      die bewusst gegen einen eingefrorenen Stand prüfen (Pin-Commit,
#      Stichtags-Fenster) und deshalb NICHT mit der Sammlung altern. Der
#      Grund in Klammern ist Pflicht — ein Marker ohne Grund zählt nicht.
#   2. Die eigene Testdatei des Wächters: sie enthält die gesuchten Muster
#      notwendig als Beispiel-Texte (Fixtures) und meldete sich sonst
#      dauerhaft selbst.
_EINGEFROREN_MARKER = re.compile(r"#\s*waechter:\s*eingefroren\s*\(\s*\S[^)]*\)")
_DRIFT_SELBSTTEST_DATEIEN = frozenset({"tests/test_proactive_watcher.py"})


def _bewusst_eingefroren(zeilen: List[str], i: int) -> bool:
    """True, wenn Zeile ``i`` oder die Zeile direkt darüber den Marker
    ``# waechter: eingefroren (<Grund>)`` trägt."""
    if _EINGEFROREN_MARKER.search(zeilen[i]):
        return True
    return i > 0 and bool(_EINGEFROREN_MARKER.search(zeilen[i - 1]))


def erkenne_testdaten_drift(dateiinhalt: str, dateiname: str) -> List[Fund]:
    funde: List[Fund] = []
    if dateiname in _DRIFT_SELBSTTEST_DATEIEN:
        return funde
    zeilen = dateiinhalt.splitlines()
    for i, zeile in enumerate(zeilen):
        m = _HARTKODIERTE_ANZAHL.search(zeile)
        if not m or zeile.strip().startswith("#"):
            continue
        if _bewusst_eingefroren(zeilen, i):
            continue
        fenster_start = max(0, i - _LOOKBACK_ZEILEN)
        fenster = "\n".join(zeilen[fenster_start:i + 1])
        if not _PROD_LADE_MUSTER.search(fenster):
            continue
        if _KOPIERT.search(fenster):
            # Produktionsdaten wurden vor der Prüfung dedupliziert/kopiert
            # und typischerweise anschließend zu einer festen Fixture
            # zurechtgeschnitten -> kein Drift-Risiko mehr.
            continue
        funde.append(Fund(
            klasse=KLASSE_TESTDATEN_DRIFT, datei=dateiname, zeile=i + 1,
            beschreibung=(
                f"{dateiname}:{i + 1} prüft eine Länge/Anzahl direkt aus "
                f"unkopierten Produktionsdaten gegen eine hartkodierte "
                f"Zahl — Musterverdacht Testdaten-Drift (#115/#117/#120): "
                f"{zeile.strip()!r}"
            ),
            betroffene_dateien=[dateiname],
        ))

    listen_konstanten = {
        mm.group(1) for zeile in zeilen
        for mm in [_ERWARTET_LISTE_DEF.match(zeile)] if mm
    }
    for i, zeile in enumerate(zeilen):
        if zeile.strip().startswith("#"):
            continue
        m = _ERWARTET_VERGLEICH.search(zeile)
        if not m or m.group(1) not in listen_konstanten:
            continue
        if _bewusst_eingefroren(zeilen, i):
            continue
        funde.append(Fund(
            klasse=KLASSE_TESTDATEN_DRIFT, datei=dateiname, zeile=i + 1,
            beschreibung=(
                f"{dateiname}:{i + 1} vergleicht direkt gegen die "
                f"hartkodierte Liste `{m.group(1)}` — Musterverdacht "
                f"Testdaten-Drift (AOF.DE-Diagnose #22.09.2026, Muster wie "
                f"#115/#117/#120, hier als Listen- statt Längen-Vergleich): "
                f"{zeile.strip()!r}"
            ),
            betroffene_dateien=[dateiname],
        ))
    return funde


# ---------------------------------------------------------------------------
# 2) Veraltete Kommentare/Doku — ein Docstring/Kommentar behauptet, eine
#    Funktion lese Feld X oder Schwelle Y, das aktuelle Code liest aber ein
#    anderes Feld/Zahl. Eng geschnitten auf das Muster, das die 19.09.-
#    Diagnose real gezeigt hat: ein Kommentar referenziert ein Feld per
#    Namen (`diag.<feld>` o. ä.), die Funktion direkt darunter liest aber
#    ein ANDERES Feld.
# ---------------------------------------------------------------------------
_FELD_REFERENZ = re.compile(r"`?diag\.([a-z][a-z0-9_]*)`?")
_FELD_LESUNG = re.compile(r"\.get\([\"']([a-z_]+)[\"']\)")
# dict-Zugriffsmethoden, die KEIN Feldname sind (sonst matcht "diag.get(...)"
# sich selbst als Referenz auf ein Feld namens "get").
_KEINE_FELDNAMEN = frozenset({"get", "keys", "items", "values", "pop",
                               "setdefault", "update", "copy"})
# "diag" selbst ist der CONTAINER, kein Feld darin — `(x.get("diag") or {})
# .get("last_bar_date")` matcht `_FELD_LESUNG` sonst zweimal (Container +
# echtes Feld) und macht jede Fensterprüfung künstlich mehrdeutig, obwohl
# nur EIN echtes Feld gelesen wird. Ohne diesen Ausschluss hätte der
# Kalibrierungsfund health_check.py:269 (der reale, in Phase 1 gefundene
# Fall) als "mehrdeutig" gegolten und wäre in Phase 2 nie automatisch
# fixbar gewesen.
_CONTAINER_FELDER = frozenset({"diag"})


def erkenne_veraltete_feldreferenz(dateiinhalt: str, dateiname: str) -> List[Fund]:
    funde: List[Fund] = []
    zeilen = dateiinhalt.splitlines()
    for i, zeile in enumerate(zeilen):
        ref = _FELD_REFERENZ.search(zeile)
        if not ref:
            continue
        referenziertes_feld = ref.group(1)
        if referenziertes_feld in _KEINE_FELDNAMEN:
            continue
        # Suchfenster: die nächsten 15 Zeilen nach dem Kommentar (die
        # Funktion/den Codeblock, den der Kommentar beschreibt).
        fenster = "\n".join(zeilen[i:i + 15])
        gelesene_felder = set(_FELD_LESUNG.findall(fenster)) - _CONTAINER_FELDER
        if not gelesene_felder:
            continue
        if referenziertes_feld not in gelesene_felder:
            funde.append(Fund(
                klasse=KLASSE_VERALTETE_DOKU, datei=dateiname, zeile=i + 1,
                beschreibung=(
                    f"{dateiname}:{i + 1} referenziert `diag.{referenziertes_feld}`, "
                    f"der Code direkt darunter liest aber "
                    f"{sorted(gelesene_felder)} — Kommentar/Code könnten "
                    f"auseinandergelaufen sein (Muster: bar_lag_trading_days "
                    f"vs. bar_lag_session_days, siehe #131-Diagnose)."
                ),
                betroffene_dateien=[dateiname],
            ))
    return funde


# ---------------------------------------------------------------------------
# 3) Fehlende Registry-Einträge — Hausregel: Änderungen an Schwellen/Gate/
#    Score-Parametern brauchen einen Eintrag in validation_registry.md.
#    Heuristik: ein config.py-Konstanten-Name taucht im Registry-Dokument
#    NICHT auf, obwohl er zu den bekannten "brauchen-einen-Eintrag"-Namen
#    gehört (Schwellen/Gate-Parameter, an Großschreibung + bekanntem Suffix
#    erkennbar).
# ---------------------------------------------------------------------------
_REGISTRY_PFLICHT_MUSTER = re.compile(
    r"^([A-Z][A-Z0-9_]*(?:_CRIT|_MIN_N|_THRESHOLD|_MAX|_LIMIT))\s*="
)


def erkenne_fehlende_registry_eintraege(
    config_inhalt: str, registry_inhalt: str,
) -> List[Fund]:
    funde: List[Fund] = []
    for i, zeile in enumerate(config_inhalt.splitlines(), start=1):
        m = _REGISTRY_PFLICHT_MUSTER.match(zeile.strip())
        if not m:
            continue
        name = m.group(1)
        if name not in registry_inhalt:
            funde.append(Fund(
                klasse=KLASSE_FEHLENDE_REGISTRY, datei="config.py", zeile=i,
                beschreibung=(
                    f"config.py:{i} definiert Gate-/Schwellen-Parameter "
                    f"`{name}`, der laut Hausregel einen Eintrag in "
                    f"docs/validation_registry.md braucht — dort nicht "
                    f"gefunden."
                ),
                betroffene_dateien=["config.py", "docs/validation_registry.md"],
            ))
    return funde


# ---------------------------------------------------------------------------
# 4) Key-/Secret-Exposure — unredigierte Exception-Details bei API-Calls
#    (Muster #134/#136/#137: Twelve-Data-/Alpha-Vantage-API-Key landete
#    unredigiert im Log/Detail-Feld). Heuristik: eine Zeile baut einen
#    Log-/Detail-String aus einer Exception (`{exc}`) UND es existiert in
#    Reichweite eine BENANNTE Key-Variable (`<name> = os.environ...`) —
#    aber `_redact(` taucht NICHT in den letzten Zeilen davor auf.
#
# KALIBRIERUNGSFUND 21.09.2026: die vorige Fassung prüfte JEDE
# `os.environ`-Lesung mit „KEY" im Namen, auch eine, die NIE einer Variable
# zugewiesen wird (`os.environ.get("ANTHROPIC_API_KEY", "")` direkt als
# Funktionsargument, wie in `elliott_pipeline.py` für den Agent-Kommentar).
# Ergebnis: 8 Fehl-Funde in völlig unabhängigen `except`-Blöcken (Health-
# Check, Forward-Sammlung, In-Session-Marker, …) im 60-Zeilen-Radius um
# diese beiden Stellen — keiner davon transportiert überhaupt einen
# API-Key im Exception-Text (der Anthropic-Key geht als HTTP-Header,
# nicht als URL-Parameter wie bei Twelve Data/Alpha Vantage — strukturell
# ein anderes, sehr viel kleineres Risiko). Jetzt: nur eine ZUGEWIESENE
# Key-Variable zählt als Nähe-Anker — GENAU das, was ein Fix (`_redact(
# ..., key_var)`) überhaupt referenzieren könnte. Erkennung und Fixbarkeit
# sind damit strukturell dieselbe Bedingung, kein Auseinanderlaufen mehr.
# ---------------------------------------------------------------------------
_EXC_IN_STRING = re.compile(r"f[\"'].*\{(?:exc|e)\}")
_API_KEY_ZUWEISUNG = re.compile(r"^\s*\w*[Kk]ey\w*\s*=\s*os\.environ")
# Fenster um eine Key-VARIABLEN-Zuweisung, in dem eine unredigierte
# Exception als tatsächlich riskant gilt (dieselbe Fetch-Funktion).
_KEY_NAEHE_ZEILEN = 60


def erkenne_key_exposure(dateiinhalt: str, dateiname: str) -> List[Fund]:
    funde: List[Fund] = []
    zeilen = dateiinhalt.splitlines()
    key_zeilen = [i for i, z in enumerate(zeilen) if _API_KEY_ZUWEISUNG.search(z)]
    if not key_zeilen:
        return funde
    for i, zeile in enumerate(zeilen):
        in_naehe_einer_key_lesung = any(
            abs(i - k) <= _KEY_NAEHE_ZEILEN for k in key_zeilen)
        if not in_naehe_einer_key_lesung:
            continue
        # Mehrzeiliger Aufruf: `_redact(` kann auf einer VORHERGEHENDEN
        # Zeile stehen (`detail=_redact(\n    f"...",\n    api_key,\n)`),
        # nicht nur in derselben — sonst meldet der Detektor bereits
        # redigierten Code fälschlich (Kalibrierungsfund 20.09.2026: genau
        # die beiden echten #134/#137-Stellen sehen so aus).
        vorherige_zeilen = "\n".join(zeilen[max(0, i - 3):i + 1])
        if _EXC_IN_STRING.search(zeile) and "_redact(" not in vorherige_zeilen:
            funde.append(Fund(
                klasse=KLASSE_KEY_EXPOSURE, datei=dateiname, zeile=i + 1,
                beschreibung=(
                    f"{dateiname}:{i + 1} baut einen Log-/Detail-String direkt "
                    f"aus einer Exception in einer Datei, die einen API-Key "
                    f"aus der Umgebung liest, OHNE `_redact(...)` — "
                    f"Musterverdacht Key-Exposure (#134/#136/#137): "
                    f"{zeile.strip()!r}"
                ),
                betroffene_dateien=[dateiname],
            ))
    return funde


# ---------------------------------------------------------------------------
# 5) Struktur-Inkonsistenz zwischen ähnlichem Code — zwei Fallback-Pfade
#    (z. B. Twelve-Data vs. Alpha-Vantage), die strukturell dasselbe tun
#    sollten, aber an EINER Stelle abweichen (z. B. nur einer redigiert,
#    nur einer zählt den Fallback-Call). Heuristik: zwei Funktionen mit
#    ähnlichem Namensmuster (`_make_*_with_*_fallback`), bei denen die eine
#    einen der Marker-Aufrufe (`_redact(`, `calls["n"]`, `_log(`) enthält
#    und die andere NICHT.
# ---------------------------------------------------------------------------
_FALLBACK_FUNKTION = re.compile(
    r"def (_make_\w*_with_\w*_fallback)\b.*?(?=\ndef |\Z)", re.DOTALL,
)
_STRUKTUR_MARKER = ("_redact(", 'calls["n"]', "_log(")


def erkenne_struktur_inkonsistenz(dateiinhalt: str, dateiname: str) -> List[Fund]:
    funde: List[Fund] = []
    treffer = _FALLBACK_FUNKTION.findall(dateiinhalt)
    bloecke = {
        m.group(1): m.group(0)
        for m in _FALLBACK_FUNKTION.finditer(dateiinhalt)
    }
    if len(bloecke) < 2:
        return funde
    profile = {name: {mk: (mk in body) for mk in _STRUKTUR_MARKER}
               for name, body in bloecke.items()}
    namen = sorted(profile)
    referenz_name = namen[0]
    referenz = profile[referenz_name]
    for name in namen[1:]:
        abweichungen = [mk for mk in _STRUKTUR_MARKER
                        if profile[name][mk] != referenz[mk]]
        if abweichungen:
            funde.append(Fund(
                klasse=KLASSE_STRUKTUR_INKONSISTENZ, datei=dateiname, zeile=None,
                beschreibung=(
                    f"{referenz_name}() und {name}() sind strukturell "
                    f"parallele Fallback-Pfade, weichen aber ab bei: "
                    f"{', '.join(abweichungen)} — prüfen, ob das Absicht ist "
                    f"oder eine Lücke wie #134/#136/#137."
                ),
                betroffene_dateien=[dateiname],
            ))
    return funde


# ---------------------------------------------------------------------------
# 6) Fremde Datenquelle in einem TATSÄCHLICHEN Kandidaten (Diagnose-Auftrag
#    26.09.2026) — reiner Beobachtungs-Zusatz zum bestehenden Wächter, KEINE
#    neue OHLC->Pivot->Ranking-Konsistenzprüfung (die kommt erst, WENN dieser
#    Wächter tatsächlich anschlägt — Auftrags-Grenze).
#
#    Anders als die fünf Detektoren oben scannt dieser KEINEN Quellcode,
#    sondern die zuletzt committete `data/report.json` (Laufergebnis, keine
#    Diff-Prüfung nötig — der aktuelle Stand allein reicht).
#
#    HINTERGRUND (Diagnose 26.09.2026, gegen 12 committete report.json-Stände
#    seit Einführung der Fallbacks (#134/#136, 20.09.2026) verifiziert): der
#    Twelve-Data-Fallback (US, Ticker EA) zieht praktisch nie (Free-Tier-
#    Limit, HTTP 404). Der Alpha-Vantage-Fallback (DE, KCO.DE/HAB.DE) zieht
#    dagegen regelmäßig — aber beide Ticker haben bis heute in KEINEM
#    committeten Stand ein gültiges Elliott-Setup erzeugt, `data_source` war
#    dort also nie != "yfinance" bei einem TATSÄCHLICHEN Kandidaten (nur
#    Kandidaten tragen das Feld überhaupt — verworfene Ticker ohne Setup
#    nicht). Bewusst `!= "yfinance"`, NICHT gegen eine feste Quellen-Liste
#    (Twelve-Data/Alpha-Vantage) geprüft: eine künftige dritte Fallback-
#    Quelle soll nicht unbemerkt durchrutschen, nur weil sie hier nicht
#    namentlich gelistet ist.
# ---------------------------------------------------------------------------
def erkenne_nicht_yfinance_datenquelle(report: Dict, dateiname: str) -> List[Fund]:
    """Meldet jeden Top-5/-8-Kandidaten (beide Märkte), dessen `data_source`
    nicht "yfinance" ist. Reine Beobachtungs-Meldung (kein Fehler, kein
    Block) — wie die anderen fünf Wächter-Klassen. Fail-soft: eine kaputte/
    unerwartete `report`-Struktur liefert einfach keine Funde (kein Absturz),
    siehe `scan_repo()`."""
    funde: List[Fund] = []
    maerkte = report.get("markets")
    if not isinstance(maerkte, dict):
        return funde
    for markt, daten in sorted(maerkte.items()):
        if not isinstance(daten, dict):
            continue
        for eintrag in daten.get("candidates") or []:
            if not isinstance(eintrag, dict):
                continue
            quelle = eintrag.get("data_source")
            if not quelle or quelle == "yfinance":
                continue
            funde.append(Fund(
                klasse=KLASSE_FREMDE_DATENQUELLE, datei=dateiname, zeile=None,
                beschreibung=(
                    f"{markt}/{eintrag.get('ticker', '?')} ist ein "
                    f"TATSÄCHLICHER Kandidat mit data_source={quelle!r} "
                    f"(nicht yfinance) — laut Diagnose vom 26.09.2026 bisher "
                    f"noch nie beobachtet. Reine Beobachtungs-Meldung, keine "
                    f"automatisierte OHLC->Pivot->Ranking-Konsistenzprüfung "
                    f"vorhanden — die wäre jetzt der nächste sinnvolle "
                    f"Schritt (Easy-Entscheidung, nicht Teil dieses Wächters)."
                ),
                betroffene_dateien=[dateiname],
            ))
    return funde


# ---------------------------------------------------------------------------
# 7) SESSION_HANDOVER.md fällt hinter main zurück (Diagnose-Auftrag
#    27.09.2026) — reine Beobachtungs-Meldung, kein Block. Hausregel im
#    Handover: "wird bei JEDEM Merge im selben PR aktualisiert" — wurde in
#    kurzer Folge zweimal verfehlt (Lücke 1: #128-#148, Lücke 2: #150-#151,
#    beide erst nachträglich per Hand-Realitätscheck gefunden).
#
#    WIDERSPRUCH ZUR DIAGNOSE-ANNAHME (muss gemeldet, nicht still umgangen
#    werden): eine Auswertung von `git log --first-parent` über ALLE
#    First-Parent main-Commits (nicht nur die Stichprobe der letzten ~25)
#    zeigt einen VIERTEN Commit-Typ neben den drei genannten (Merge-Commit,
#    Squash-Suffix, github-actions[bot]-Datencommit): direkte Pushes von
#    `easywebb911` OHNE PR-Bezug (manuelle Datei-Updates an persönlichen
#    JSON-Dateien außerhalb des Backends, der initiale "Initial commit") —
#    44 von 399 First-Parent-Commits. Das ändert aber nichts an der Umsetzung: da
#    NUR die beiden PR-tragenden Muster (Merge-Commit, Squash-Suffix)
#    überhaupt eine Nummer liefern, aus der eine Lücke prüfbar wäre, braucht
#    dieser vierte Typ (wie der Bot-Datencommit) KEINE explizite Ausschluss-
#    liste — er liefert schlicht kein Regex-Match und wird dadurch bereits
#    strukturell ignoriert. Die in Punkt 2 des Auftrags vorgesehene
#    "explizite" Bot-Filterung ist also für BEIDE PR-losen Fälle bereits
#    durch die Match-Bedingung selbst erledigt, nicht durch eine
#    Autoren-Prüfung.
#
#    Heuristik: `git log --first-parent` auf main liefert die Commit-
#    Subjects; daraus werden PR-Nummern über zwei Muster extrahiert
#    (`^Merge pull request #(\d+)` für echte Merge-Commits, `\(#(\d+)\)$`
#    für Squash-Commits — beide kommen in diesem Repo parallel vor, siehe
#    Diagnose 27.09.2026). Jede so gefundene main-PR-Nummer, die NICHT als
#    `#<Nummer>` irgendwo in SESSION_HANDOVER.md auftaucht, ist ein Fund.
#
#    SHALLOW-CHECKOUT-RISIKO GEPRÜFT UND KORRIGIERT (Mutationsprobe
#    27.09.2026): die erste Fassung hatte hier einen expliziten Guard
#    ("0 extrahierte PR-Nummern -> keine Funde"), mit der (falschen)
#    Begründung, das verhindere hunderte Fehl-Funde bei einem Shallow-
#    Checkout. Eine Mutationsprobe (Guard entfernt) zeigte: KEIN Test schlug
#    fehl — der Guard war wirkungslos. Grund: die Differenz wird als
#    `main_prs - erwaehnte_prs` gebildet, NIE umgekehrt; ist `main_prs`
#    leer, ist diese Differenz mathematisch immer leer, mit oder ohne Guard.
#    Ein Shallow-Checkout (`fetch-depth: 1`, GitHub-Actions-Default) kann
#    mit dieser Subtraktionsrichtung NUR zu WENIGER erkannten main-PRs
#    führen (fehlende ältere Commits jenseits des Fetch-Horizonts) — also
#    höchstens zu übersehenen echten Lücken (false negative), NIE zu
#    erfundenen (false positive). Der tote Guard wurde deshalb entfernt statt
#    beibehalten; die eigentliche Absicherung ist `fetch-depth: 0` im
#    Checkout-Schritt von proactive_watcher.yml (volle Historie, keine
#    Lücke durch Trunkierung).
# ---------------------------------------------------------------------------
_MERGE_COMMIT_PR_NUMMER = re.compile(r"^Merge pull request #(\d+)")
_SQUASH_SUFFIX_PR_NUMMER = re.compile(r"\(#(\d+)\)\s*$")
_HANDOVER_PR_ERWAEHNUNG = re.compile(r"#(\d+)")

# Karenzzeit (Easy-Entscheid 19.10.2026, Folgeauftrag): ein PR kann seine
# eigene Nummer erst NACH dem Anlegen im Handover nennen (nachgetragen im
# selben PR) — ohne Karenz meldet sich deshalb fast jeder frisch gemergte
# PR selbst als Lücke und löst einen Bot-PR aus, den Easy wegklicken muss
# (Muster #187, #190). Eine PR-Nummer gilt daher nur als Lücke, wenn ihr
# Merge-Commit ÄLTER als KARENZ_TAGE ist (strikt, Grenzfall selbst = noch
# geschützt, s. Tests) — genug Zeit für den normalen Nachtrag, aber kein
# Dauer-Freifahrtschein für echt vergessene Einträge. s. SESSION_HANDOVER.md,
# 19.10.2026.
KARENZ_TAGE = 3

# Handover-Sync-Bot (Weg B, Easy-Entscheid 09./10.10.2026, scripts/
# handover_sync.py): legt PRs mit genau diesem Titelpräfix an, die
# AUSSCHLIESSLICH den markierten AUTO-PR-INDEX-Block in SESSION_HANDOVER.md
# ergänzen. Ohne den Ausschluss unten würde der eigene Squash-Merge-Commit
# eines solchen Bot-PRs von `_SQUASH_SUFFIX_PR_NUMMER` genauso erfasst wie
# jeder menschliche PR und am Folgetag fälschlich als neue Lücke an sich
# selbst gemeldet — ein Selbstbezugs-Fehlalarm, kein echter Fund.
_BOT_HANDOVER_SYNC_PRAEFIX = "chore(handover-sync):"


def _main_pr_commits(repo_root: Path) -> Dict[int, Tuple[str, datetime]]:
    """Extrahiert {PR-Nummer: (Commit-Subject, Commit-Datum UTC)} für alle
    auf main gemergten PRs (`git log --first-parent`, beide Commit-Formate:
    Merge-Commit und Squash-Suffix) — schließt Handover-Sync-Bot-PRs aus
    (s. `_BOT_HANDOVER_SYNC_PRAEFIX`). Fail-soft: kein Git-Zugriff oder eine
    unlesbare Datumsangabe liefert `{}` bzw. überspringt nur die eine Zeile,
    kein Absturz. EINE Extraktion (Committer-Datum per `%ct` zusätzlich zum
    bestehenden Subject, ein einziger `git log`-Aufruf) — gemeinsame Quelle
    für `_main_pr_titel`, `_main_pr_luecken` (Klasse 7) und
    `scripts/handover_sync.py`, nicht mehrere parallele."""
    try:
        ausgabe = subprocess.run(
            ["git", "-C", str(repo_root), "log", "--first-parent",
             "--format=%ct%x09%s", "HEAD"],
            capture_output=True, text=True, timeout=30, check=True,
        ).stdout
    except (subprocess.SubprocessError, OSError):
        return {}

    ergebnis: Dict[int, Tuple[str, datetime]] = {}
    for zeile in ausgabe.splitlines():
        epoch_str, _sep, subject = zeile.partition("\t")
        if not _sep:
            continue  # Zeile ohne Tab-Trenner -> nicht auswertbar, überspringen
        if subject.startswith(_BOT_HANDOVER_SYNC_PRAEFIX):
            continue
        treffer = _MERGE_COMMIT_PR_NUMMER.match(subject)
        if not treffer:
            treffer = _SQUASH_SUFFIX_PR_NUMMER.search(subject)
        if not treffer:
            continue
        try:
            commit_dt = datetime.fromtimestamp(int(epoch_str), tz=timezone.utc)
        except (ValueError, OSError, OverflowError):
            continue  # unlesbares Datum -> Zeile überspringen, kein Absturz
        ergebnis[int(treffer.group(1))] = (subject, commit_dt)
    return ergebnis


def _main_pr_titel(repo_root: Path) -> Dict[int, str]:
    """Bestehende Schnittstelle (nur Commit-Subject, OHNE Datum) — dünner
    Wrapper um `_main_pr_commits`, damit `scripts/handover_sync.py` (braucht
    nur den Subject-Text für die Index-Zeile) unverändert bleibt."""
    return {n: subjekt for n, (subjekt, _dt) in _main_pr_commits(repo_root).items()}


def _main_pr_luecken(repo_root: Path, jetzt: Optional[datetime] = None) -> List[int]:
    """Main-PR-Nummern, die WEDER im Handover erwähnt sind NOCH durch die
    Karenzzeit (`KARENZ_TAGE`) geschützt sind — EINE gemeinsame Funktion für
    `erkenne_handover_luecke` (Wächter) UND
    `scripts.handover_sync.fehlende_pr_zeilen` (Bot), damit beide exakt
    dieselbe Lücken-Menge sehen (Easy-Entscheid 19.10.2026).

    `jetzt`: injizierbare UTC-Zeit für deterministische Tests (Default: die
    echte aktuelle UTC-Zeit). Produktionscode ruft ohne `jetzt` auf.

    Grenzfall: GENAU `KARENZ_TAGE` alt ist noch NICHT „älter als" ->
    weiterhin geschützt (strikter Vergleich, s. Tests)."""
    handover_pfad = repo_root / "SESSION_HANDOVER.md"
    if not handover_pfad.is_file():
        return []
    commits = _main_pr_commits(repo_root)
    if not commits:
        return []

    handover_text = handover_pfad.read_text(encoding="utf-8")
    erwaehnte_prs = {int(n) for n in _HANDOVER_PR_ERWAEHNUNG.findall(handover_text)}
    jetzt_eff = jetzt if jetzt is not None else datetime.now(timezone.utc)
    karenz = timedelta(days=KARENZ_TAGE)

    fehlende: List[int] = []
    for nummer, (_subjekt, commit_dt) in commits.items():
        if nummer in erwaehnte_prs:
            continue
        if (jetzt_eff - commit_dt) <= karenz:
            continue  # noch innerhalb der Karenzzeit -> (noch) keine Lücke
        fehlende.append(nummer)
    return sorted(fehlende)


def erkenne_handover_luecke(repo_root: Path,
                             jetzt: Optional[datetime] = None) -> List[Fund]:
    """Meldet main-PR-Nummern, die laut `_main_pr_luecken` weder im Handover
    erwähnt noch durch die Karenzzeit (`KARENZ_TAGE`) geschützt sind. Reine
    Beobachtungs-Meldung, kein Block. Fail-soft: kein Handover oder kein
    Git-Zugriff liefern keine Funde, kein Absturz. Eine leere PR-Extraktion
    (z. B. Shallow-Checkout) kann laut Mutationsprobe nur zu übersehenen,
    nie zu erfundenen Funden führen (siehe Modul-Kommentar zu Klasse 7) —
    kein Sonderfall nötig. Deterministisch über `jetzt` (Default: echte
    UTC-Zeit) — reine Funktion des aktuellen main-Stands UND der injizierten
    Zeit, sonst unverändert reine Funktion des main-Stands."""
    fehlende = _main_pr_luecken(repo_root, jetzt=jetzt)
    if not fehlende:
        return []
    liste = ", ".join(f"#{n}" for n in fehlende)
    return [Fund(
        klasse=KLASSE_HANDOVER_LUECKE, datei="SESSION_HANDOVER.md", zeile=None,
        beschreibung=(
            f"{len(fehlende)} auf main gemergte PR(s) fehlen in "
            f"SESSION_HANDOVER.md: {liste} — Pflegeregel (\"wird bei JEDEM "
            f"Merge im selben PR aktualisiert\") nicht eingehalten (Muster "
            f"wie #149/#152), und älter als die Karenzzeit "
            f"(KARENZ_TAGE={KARENZ_TAGE})."
        ),
        betroffene_dateien=["SESSION_HANDOVER.md"],
    )]


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------
_SCAN_DATEIEN = (
    "scripts/elliott_pipeline.py",
    "scripts/forward_collection.py",
    "scripts/health_check.py",
    "scripts/auto_retry_watcher.py",
)


def scan_repo(repo_root: Path) -> List[Fund]:
    """Läuft alle 7 Detektoren über den aktuellen Stand des Repos.

    Rein lesend — keine Datei wird verändert. Gibt die rohe Fundliste
    zurück; die Aufteilung "rote Linie ja/nein" steht bereits an jedem
    einzelnen Fund (siehe ``Fund.__post_init__``)."""
    funde: List[Fund] = []

    tests_dir = repo_root / "tests"
    if tests_dir.is_dir():
        for pfad in sorted(tests_dir.glob("test_*.py")):
            inhalt = pfad.read_text(encoding="utf-8")
            rel = f"tests/{pfad.name}"
            funde += erkenne_testdaten_drift(inhalt, rel)

    for rel in _SCAN_DATEIEN:
        pfad = repo_root / rel
        if not pfad.is_file():
            continue
        inhalt = pfad.read_text(encoding="utf-8")
        funde += erkenne_veraltete_feldreferenz(inhalt, rel)
        funde += erkenne_key_exposure(inhalt, rel)
        funde += erkenne_struktur_inkonsistenz(inhalt, rel)

    config_pfad = repo_root / "config.py"
    registry_pfad = repo_root / "docs" / "validation_registry.md"
    if config_pfad.is_file() and registry_pfad.is_file():
        funde += erkenne_fehlende_registry_eintraege(
            config_pfad.read_text(encoding="utf-8"),
            registry_pfad.read_text(encoding="utf-8"),
        )

    # 6) Fremde Datenquelle in einem tatsächlichen Kandidaten — liest den
    # LAUF-STAND (data/report.json), keinen Quellcode. Fail-soft: fehlende
    # Datei, kaputtes JSON oder eine unerwartete Struktur (Mini-Stopp-Fall,
    # s. Modul-Docstring zu Klasse 6) liefern schlicht keine Funde, statt
    # den ganzen Lauf zu brechen.
    report_pfad = repo_root / "data" / "report.json"
    if report_pfad.is_file():
        try:
            report = json.loads(report_pfad.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            report = None
        if isinstance(report, dict):
            funde += erkenne_nicht_yfinance_datenquelle(report, "data/report.json")

    # 7) SESSION_HANDOVER.md fällt hinter main zurück — vergleicht main-
    # Historie gegen Handover-Erwähnungen. Fail-soft (siehe Funktion): kein
    # Absturz bei fehlendem Git-Zugriff, fehlendem Handover oder leerer
    # PR-Extraktion.
    funde += erkenne_handover_luecke(repo_root)

    return funde


def tagesbericht(funde: Sequence[Fund]) -> str:
    """EIN zusammenfassender Text für Push/Report-Panel (Auftrag Punkt 5) —
    keine Einzelmeldung pro Fund. Reine Formatierung, kein I/O."""
    if not funde:
        return "[proactive-watcher] Keine Funde in diesem Lauf."
    rote = [f for f in funde if f.rote_linie]
    gruene = [f for f in funde if not f.rote_linie]
    zeilen = [
        f"[proactive-watcher] {len(funde)} Fund(e): "
        f"{len(gruene)} ohne rote Linie (Kandidaten für Self-Merge-PR), "
        f"{len(rote)} mit roter Linie (Draft-PR, wartet auf Easy).",
    ]
    for f in gruene:
        zeilen.append(f"  [self-merge-kandidat] {f.klasse}: {f.beschreibung}")
    for f in rote:
        zeilen.append(f"  [draft/easy] {f.klasse}: {f.beschreibung}")
    return "\n".join(zeilen)


# ---------------------------------------------------------------------------
# Push-Kurzform (Auftrag 26.09.2026) — Alltagssprache statt Rohdaten
# ---------------------------------------------------------------------------
# ANLASS: Bisher landete tagesbericht()s kompletter Text (Dateipfade,
# Zeilennummern, Code-Zitate aus Fund.beschreibung) direkt im Push — für den
# Alltag unlesbar. Bestehende Push-Stile im Projekt (health_check.push_body:
# "kurz und handlungsorientiert", notify.py: fester "Elliott: ..."-Titel +
# kompakter Body) sind hier das Vorbild. tagesbericht() selbst bleibt
# UNVERÄNDERT — sie liefert weiterhin die vollen Details für stdout/
# Job-Summary (schreibe_job_summary), nur nicht mehr für den Push.
KATEGORIE_ALLTAGSSPRACHE: Dict[str, str] = {
    KLASSE_TESTDATEN_DRIFT: "Testdaten veraltet",
    KLASSE_VERALTETE_DOKU: "Text veraltet",
    KLASSE_FEHLENDE_REGISTRY: "Dokumentation fehlt",
    KLASSE_KEY_EXPOSURE: "Sicherheits-Hinweis",
    KLASSE_STRUKTUR_INKONSISTENZ: "Unstimmigkeit im Code",
    KLASSE_FREMDE_DATENQUELLE: "Datenquelle ungewöhnlich",
    KLASSE_HANDOVER_LUECKE: "Handover veraltet",
}


def push_kurzform(funde: Sequence[Fund]) -> str:
    """Kurze, alltagssprachliche Push-Zusammenfassung — OHNE Dateipfade,
    Zeilennummern oder Code (Auftrag 26.09.2026, Punkte 1+4). Reine
    Formatierung, kein I/O. Wert-Test mit den echten Funden vom 26.09.2026
    steht in tests/test_proactive_watcher.py."""
    if not funde:
        return "🔍 Wächter: keine Funde"
    rote = sum(1 for f in funde if f.rote_linie)
    gruene = len(funde) - rote
    zaehler = Counter(f.klasse for f in funde)
    # Häufigste Kategorie zuerst, bei Gleichstand alphabetisch — deterministisch,
    # keine Zufalls-Reihenfolge aus dict-Iteration.
    kategorien = ", ".join(
        f"{n}× {KATEGORIE_ALLTAGSSPRACHE.get(klasse, klasse)}"
        for klasse, n in sorted(zaehler.items(), key=lambda kv: (-kv[1], kv[0]))
    )
    return (
        f"🔍 Wächter: {len(funde)} Fund(e) — {gruene} Kosmetik-Kandidat(en), "
        f"{rote} wichtig — {kategorien}"
    )


def schreibe_job_summary(text: str) -> None:
    """Die vollen technischen Details (Dateipfade/Zeilen/Code) landen seit
    dem 26.09.2026 nicht mehr im Push, sondern hier: im GitHub-Actions-
    Job-Summary DIESES Laufs (Auftrag Punkt 3). Fail-soft: ohne
    ``GITHUB_STEP_SUMMARY`` (z. B. ein lokaler Lauf) passiert nichts — kein
    Fehler, kein Absturz. Von proactive_fixer.py mitgenutzt (EINE Stelle,
    keine Kopie)."""
    pfad = os.environ.get("GITHUB_STEP_SUMMARY", "")
    if not pfad:
        return
    try:
        with open(pfad, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")
    except OSError:
        pass  # fail-soft — stdout (print(bericht)) hat den Text bereits


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    funde = scan_repo(repo_root)
    bericht = tagesbericht(funde)
    print(bericht)
    # Volle technische Details (Dateipfade/Zeilen/Code-Zitate) landen seit
    # dem 26.09.2026 NICHT mehr im Push, sondern hier im Job-Summary dieses
    # Laufs (Auftrag Punkt 3) — zusätzlich zur stdout-Ausgabe oben, nicht
    # statt ihr.
    schreibe_job_summary(bericht)

    ntfy_topic = os.environ.get("NTFY_TOPIC", "")
    if ntfy_topic:
        # Kein sys.path.insert nötig: dieses Modul importiert `config` nicht
        # (siehe repo_path.py) und liegt selbst in scripts/ — beim Start als
        # Skript (`python scripts/proactive_watcher.py`) ist scripts/ bereits
        # sys.path[0], `notify` also direkt importierbar.
        import notify  # noqa: WPS433 — lazy wie in auto_retry_watcher.py

        # EIN Push für den GESAMTEN Lauf (Auftrag Punkt 5) — keine
        # Einzelmeldung pro Fund. Push nur, wenn es überhaupt etwas zu
        # berichten gibt; ein Lauf ohne Funde ist kein Alarm. Titel bleibt
        # der bestehende "Elliott: ..."-Stil (health_check.py/notify.py);
        # der eigentliche Inhalt ist seit dem 26.09.2026 die alltags-
        # sprachliche Kurzform (push_kurzform), nicht mehr der volle Bericht.
        if funde:
            notify.send_ntfy(ntfy_topic, "Elliott: proaktiver Wächter",
                              push_kurzform(funde), priority="default",
                              tags="mag_right")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
