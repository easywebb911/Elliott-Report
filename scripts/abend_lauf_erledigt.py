#!/usr/bin/env python3
"""Hat ein früherer Lauf den letzten Handelstag schon erledigt?

ANLASS (Befund 20.12.2026). Seit 16.12.2026 startet ein Abend-Anstoß den
Tageslauf per ``workflow_dispatch`` kurz nach US-Schluss (~21:40 UTC). Der
geplante Lauf (Cron 22:45 UTC) kommt wegen GitHubs Verzug oft erst nachts
(00–03 UTC) hinterher — und sieht für DE dann noch den Kurs-Stand vom Vortag.
Folge am 18.12.2026: zwei DOPPELTE Episoden (``S92.DE@2026-12-16#2``,
``EOAN.DE@2026-12-16#2``): abends mit frischem Kurs aus den Top-5 gefallen,
nachts mit altem Kurs wieder aufgetaucht.

REGEL (bewusst schlicht, eine Bedingung): Wurde die Sammlung NACH dem
jüngsten Sitzungsende BEIDER Märkte schon fortgeschrieben, hat ein Lauf den
Handelstag bereits verarbeitet — ein weiterer geplanter Lauf legt dann keine
Records mehr an (der Aufrufer schaltet auf ``REPORT_ONLY``).

Fällt der Abend-Anstoß aus, liegt ``updated_utc`` VOR dem Sitzungsende und
der geplante Lauf arbeitet wie bisher — der Rückfall bleibt erhalten.

FAIL-OPEN: Ist irgendetwas nicht bestimmbar (kein Stempel, unbekannter
Markt, fehlende tzdata, Stempel in der Zukunft), gilt „nicht erledigt" — das
ist exakt das Verhalten vor dieser Regel, nie strenger.

Reine Stdlib (läuft im Workflow VOR ``pip install``). Nur lesend.
"""
from __future__ import annotations

import datetime as _dt
import json
from pathlib import Path
from typing import Optional

import market_calendar as cal

MAERKTE = ("US", "DE")


def letztes_sitzungsende(markt, jetzt) -> Optional[_dt.datetime]:
    """UTC-Zeitpunkt, zu dem die jüngste BEENDETE Sitzung von ``markt`` schloss.
    None = nicht bestimmbar."""
    cfg = cal.MARKET_SESSIONS.get(str(markt or "").upper())
    if cfg is None or not isinstance(jetzt, _dt.datetime) or jetzt.tzinfo is None:
        return None
    tag = cal.letzter_beendeter_handelstag(markt, jetzt)
    if tag is None:
        return None
    try:
        from zoneinfo import ZoneInfo
        h, m = cfg["close"]
        lokal = _dt.datetime(tag.year, tag.month, tag.day, h, m,
                             tzinfo=ZoneInfo(cfg["tz"]))
    except Exception:  # noqa: BLE001 — fehlende tzdata o. Ä. -> fail-open
        return None
    return lokal.astimezone(_dt.timezone.utc)


def schon_erledigt(updated_utc_iso, jetzt) -> Optional[str]:
    """Grund-Text, wenn die Sammlung seit dem jüngsten Sitzungsende BEIDER
    Märkte schon fortgeschrieben wurde; sonst None (auch bei Unklarheit)."""
    stand = cal.parse_ts(updated_utc_iso)
    if stand is None or not isinstance(jetzt, _dt.datetime) or jetzt.tzinfo is None:
        return None
    if stand > jetzt:
        return None  # Stempel aus der Zukunft: nicht vertrauen
    enden = [letztes_sitzungsende(m, jetzt) for m in MAERKTE]
    if any(e is None for e in enden):
        return None
    grenze = max(enden)
    if stand < grenze:
        return None
    return (f"Sammlung zuletzt fortgeschrieben {stand:%Y-%m-%dT%H:%MZ}, "
            f"nach dem letzten Sitzungsende {grenze:%Y-%m-%dT%H:%MZ} — "
            f"Handelstag bereits verarbeitet")


def beide_maerkte_frisch(coll, stand) -> bool:
    """War in dem Lauf, der ``updated_utc`` schrieb, JEDER Markt frisch?

    ``updated_utc`` wird bei jedem Sammlungs-Durchlauf gesetzt — auch wenn
    ein Markt wegen veralteter Kurse übersprungen wurde (stale-Gate). Nur
    ``last_fresh_run_date[markt]`` sagt, ob der Markt wirklich verarbeitet
    wurde (forward_collection schreibt es NUR für nicht-stale Märkte fort).
    Ohne diese Prüfung stünde der Nachtlauf zurück, obwohl dem Abend-Lauf
    ein Markt fehlte — und der Handelstag bliebe für diesen Markt leer
    (Guardian-Fund 20.12.2026). Fehlendes/kaputtes Feld -> False."""
    frisch = coll.get("last_fresh_run_date")
    if not isinstance(frisch, dict) or not isinstance(stand, _dt.datetime):
        return False
    lauf_tag = stand.astimezone(_dt.timezone.utc).date().isoformat()
    for markt in MAERKTE:
        wert = frisch.get(markt)
        if not isinstance(wert, str) or wert < lauf_tag:
            return False
    return True


def pruefe_datei(pfad, jetzt) -> Optional[str]:
    """Wie ``schon_erledigt``, liest die Sammlungs-Datei — und verlangt
    zusätzlich, dass der letzte Lauf BEIDE Märkte frisch verarbeitet hat.
    Fehlende/unlesbare Datei -> None (fail-open)."""
    try:
        coll = json.loads(Path(pfad).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(coll, dict):
        return None
    grund = schon_erledigt(coll.get("updated_utc"), jetzt)
    if grund is None:
        return None
    if not beide_maerkte_frisch(coll, cal.parse_ts(coll.get("updated_utc"))):
        return None
    return grund
