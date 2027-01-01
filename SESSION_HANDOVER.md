# SESSION_HANDOVER — Elliott-Report

**Kanonische Arbeits-Quelle. Für den Session-Start reicht DIESE Datei.**
Sie enthält, was gilt und was offen ist: geltende Regeln, aktueller Zustand,
offene Punkte mit Datum, Lessons als Merksätze. Erledigte Stränge stehen mit
ihren vollständigen Belegketten im Archiv.

> **`SESSION_ARCHIVE.md` beim Session-Start NICHT lesen** — nur bei
> Detailfragen zu einem **erledigten** Strang (Lauf-IDs, Commit-Hashes,
> Mutationsproben, alte Live-Verifikationen). Wer hier nichts findet, findet es
> dort; umgekehrt gilt: was dort steht, ist abgeschlossen.

**Stand: 11.10.2026**, nach PR **#180** (Cluster-Sensitivität für die
sekundäre Erfolgsregel „nicht invalidiert", Merge-Commit `50bf39c`) — auf
`main` (frühere Handover-Lücke #154/#156/#157/#158/#160/#161 seinerzeit
durch #165 geschlossen). Zahlen gegen `main` (`50bf39c`) geprüft, nicht
aus dem Gedächtnis:
**1770 Tests, alle grün (0 rot)** · Sammlung **194 Records** (163 gereift,
**157 auswertbar**, `scripts/forward_collection.py::eval_counts`) ·
Marker **65 von 194** tragen mindestens einen (`in_session_creation` 55 ·
`episode_split_suspect` 10 · `stale_market_suspect` 4) · Beweis-Datei
`data/in_session_evidence.json` **17 Einträge** (unverändert) · Universum
**353** Ticker (US 236 · DE 117, unverändert seit #93/#94).

> **AKTUELLER STAND 14.12.2026 (nach PR #225, `main` `230d197`)** — die
> Zeile „Stand: 11.10.2026" oben ist historisch und bleibt stehen. Gegen
> `main` gemessen, nicht aus dem Gedächtnis: **2289 Tests grün** (volle
> Suite) · Sammlung **354 Records** (323 gereift, 317 auswertbar,
> `scripts/forward_collection.py::eval_counts`) · Wartung `--dry-run`
> **0 Befunde**. **Für einen neuen Chat zuerst lesen:** Abschnitt 8, Einträge
> „07./08.12.2026 — Score-Auswertung (offiziell)" und „08.–14.12.2026 —
> Edge-Programm", dazu der Block WIEDERVORLAGEN (Abschnitt 3) und der
> Hygiene-Backlog (Abschnitt 4, P3). **Leitlinie seit 08.12.2026: Alles
> ordnet sich dem Thema Edge unter.**

> **Realitätscheck 29.09.2026 (read-only-Diagnose, s. PR mit diesem
> Update):** dieses Dokument war seit #151 (27.09.2026) nicht mehr auf
> Stand — **1 gemergter PR (#153)** fehlte im PR-Index (Proaktiver
> Wächter: 7. Fehlerklasse `handover_luecke`) — just jene Klasse, die
> genau diese Art Lücke künftig selbst meldet; sie schlug in der Nacht auf
> den 29.09.2026 zum ersten Mal real an (`1× Handover veraltet`), noch
> bevor sie sich selbst im Handover eintragen konnte (die eigene
> Einführungs-PR kann sich nicht im selben PR referenzieren). Die Zahlen
> oben wurden aus der fehlenden Zeile und den frischen Live-Zahlen
> nachgezogen. Abschnitte **2b, 3 und 4** wurden dabei bewusst **nicht**
> angefasst (das wäre Bewertung/Interpretation, nicht Bestandsaufnahme) —
> sie können weitere Nachträge brauchen. Die rote Testsuite (s. o.) ist
> ebenfalls **nicht** Teil dieses Fixes — reine Bestandsaufnahme, kein
> Code-/Logik-Eingriff.

> **Offizielle n≥100-Auswertung (#121, n=101, 06.09.2026): NICHT BESTANDEN.**
> `data/evaluation/ergebnis.json`: `urteil.belegt = false` — Trefferquote
> 44,55 % gegen Zufalls-Mittel 42,98 % (p=0,38, **nicht signifikant**); die
> Score-Trennschärfe (AUC 0,647, p=0,0059, signifikant) reicht laut Registry-
> Regel allein nicht, beide Primär-Kriterien sind nötig. Die rote Linie aus
> Abschnitt 1 („heuristisch · unvalidiert" bis Registry-Beweis vorliegt)
> bleibt damit unverändert in Kraft. Details: Abschnitt 2b.

> **BRANCH-BASIS:** je Task ein neuer Branch, frisch von `origin/main`
> aufgesetzt (aktuell enthält `main` bis #153). Nach jedem Merge neu von
> `origin/main` aufsetzen — **nie** auf gemergter Historie stapeln.


> **PFLEGE-REGEL (nicht verhandelbar):** Dieses Dokument wird bei **JEDEM Merge im
> selben PR** aktualisiert — mindestens Abschnitte **2 (PR-Index)**, **3 (Offene
> Punkte)** und **4 (Warteschlange/Roadmap)**. Ein PR ohne Handover-Update ist
> **unvollständig**; der Guardian prüft das mit.
>
> **ARCHIV-REGEL (seit 08.08.2026, damit dieses Dokument nicht wieder
> zuwächst):** Wird ein Strang **abgeschlossen**, wandert seine **Belegkette im
> SELBEN PR** nach `SESSION_ARCHIVE.md` — Lauf-IDs, Commit-Hashes,
> Mutationsproben, Live-Verifikationen, Guardian-Urteile, Revert-Wege. Im
> Handover bleibt **eine Zeile mit Datum und Verweis**.
> **Anlass:** vor der Teilung (#85) trug dieses Dokument 1808 Zeilen / 253 KB,
> davon allein 663 Zeilen erledigte Bau-Blöcke in der Roadmap — nichts davon war
> falsch, es blieb nur nie jemand fürs Umräumen zuständig. Genau deshalb konnte
> „Warteschlange leer" monatelang **über** einer aktiven Warteschlange stehen.
> Die Regel dreht die bestehende Mechanik nur um eine Richtung: Erledigtes
> **verlässt** das Handover zum selben Zeitpunkt, zu dem es erledigt wird.

---

## 1. PROJEKT-KERN

**Was:** Tägliches **Top-5-Elliott-Wellen-Screening je Markt** (🇺🇸 USA + 🇩🇪
Deutschland) als dunkle GitHub-Pages-**PWA**. Rein regelbasierte Wellen-
Auszählung aus Kursdaten → je Markt die 5 höchstbewerteten **Long**-Setups als
Karten, plus persönliche Watchlist.

**Nordstern:** ein **selbstüberwachendes System** — es sammelt seine eigenen
Vorhersagen forward-only ein, misst sich an einer vorab festgeschriebenen
Erfolgs-Definition und legt seinen Status transparent offen (Methodik /
Validierung / Lauf-Status im Menü).

**Auffanglinie (die rote Linie):** Der Score ist **`heuristisch · unvalidiert`**
bis ein Registry-Beweis vorliegt (Abschnitt 6). Das Tool ist ein
**Attention-Router** (wohin lohnt der Blick), **kein Alpha-Generator**. **Keine
Wahrscheinlichkeits-/Erfolgs-Sprache** irgendwo — nicht im JSON, nicht im UI.

---


---

## 2. PR-INDEX #1–#153

Nur Nummer, Feature-Hash auf `main` und Kern in einer Zeile. **Die vollen
Zeilen mit Belegketten, Mutationsproben, Guardian-Urteilen und Revert-Wegen
stehen im Archiv** (`SESSION_ARCHIVE.md`, Abschnitt „PR-Historie") — dort
nachschlagen, wenn ein einzelner PR im Detail interessiert.

Merge-Klassen, Guardian-Urteile und Screenshot-Freigaben: ebenfalls im Archiv.

| PR | Hash | Kern |
|----|------|------|
| #1 | `f4a8bc6` | Grundgerüst |
| #2 | `6be7e9f` | Diag |
| #3 | `fecb148` | fix |
| #4 | `202c30e` | Long-only |
| #5 | `906770e` | CI (ci.yml, pytest je PR) + Reload-Button |
| #6 | `c4ee0d6` | Guardian-Zweitblick-Subagent (.claude/agents/guardian.md) + CI/Guardian-Doku |
| #7 | `2272d0c` | Karten-Redesign im Squeeze-Stil + dunkelgrüne Sparkline |
| #8 | `670ddc1` | additive Extension-Zielzone target_zone_extended (score-neutral) |
| #9 | `c5ba450` | Karten-Header Squeeze (Rang, Name, Sektor, Chart-Link, Kurs+Δ) |
| #10 | `bd33edf` | Live-Quote-Polling im Karten-Header (Cloudflare-Worker, 15 s) |
| #11 | `c3eeeba` | Score als Donut in der Kartenmitte + Sparkline mit Pivot-Punkten |
| #12 | `1c0d555` | großer Wellengrad (Wochen-Count higher_degree) + Wellen-Ziffern + Flaggen-Head |
| #13 | `bec83fa` | Forward-Sammlung (präregistriert, separat, fail-soft) + validation_registry.md |
| #14 | `7f67a6f` | Backtesting-Ansicht hinterm Hamburger (Episoden reviewen, eingefrorene Pivots |
| #15 | `69abd91` | Recalculate-Button (workflow_dispatch, Master-PW-AES-GCM-Token) |
| #16 | `f029f73` | Menü-Ausbau |
| #17 | `f65f2f8` | persönliche Watchlist (Contents-API-Sync, report["watchlist"]) |
| #18 | `f89e4c7` | N×-Zähler (appearance_count, Episoden nicht Tage) |
| #19 | `f5e3dac` | Universum 99→361 (statisch) + Listen-Hygiene-Diag (dead_tickers) |
| #20 | `d40a1d6` | docs |
| #21 | `cf2bd9f` | fix |
| #22 | `efb57a1` | Push-Paket Stufe 1 (ntfy, fast stumm) |
| #23 | `664952f` | Mini-Sammler |
| #24 | `d217d61` | Score-Alert >90 (Flanke, nicht Zustand) |
| #25 | `408abe4` | Watchlist-Sofortkarte (Frontend) |
| #26 | `5fb1188` | Multi-Timeframe-Analyse Watchlist (PR B) |
| #27 | `a2d23bb` | Token-Session-Remember (Frontend) |
| #28 | `2bed684` | Validierungs-Integrität (PRU-Guard) |
| #29 | `3e59b4e` | Filter target_exceeded (Produkt) |
| #30 | `e9727d6` | Konfluenz-Marker (Lit-Check a) |
| #31 | `3ad9473` | W5→A-Nachprüfung (Lit-Check b) |
| #32 | `8d2ac29` | ☰-Menü an Squeeze angeglichen |
| #33 | `d6bfa1f` | Watchlist-Kompakt-Grid |
| #34 | `d543303` | Recalculate-Status mit Zeitzähler (Squeeze-Muster) |
| #35 | `ff411c7` | Watchlist-Mehrwert |
| #36 | `a06f200` | Struktur-Marke präzisiert + A-Orientierung (Read-only-Diagnose PANW) |
| #37 | `b891efa` | Watchlist-Auto-Sync |
| #38 | `e5b04c1` | 3D-Karten-Look + blaue Watchlist-Tönung (Squeeze „Variante 1B" portiert) |
| #39 | `7946dad` | Header-Layout |
| #40 | `c5b14ca` | „Ziel erreicht/überschritten" je Zeitebenen-Zeile |
| #41 | `2320157` | P1-Audit |
| #42 | `e9101d3` | P2-Audit |
| #43 | `c41658f` | P3-Audit |
| #44 | `efa3f87` | Textgrößen-Steuerung (Squeeze-Vorbild app.html:3511) |
| #45 | `6f6d98c` | P4a-Audit |
| #46 | `29d1e1e` | P4b-Audit |
| #47 | `0ac6d92` | P4c-Audit |
| #48 | `90577a7` | Elliott-Wellen-Banner + Chip-Zeile entfernt |
| #49 | `48665a4` | Agent-Kommentar v1 (KI-Entscheidung Easy 26.07.) |
| #50 | `4c7b7d4` | KI-Kommentar standardmäßig eingeklappt |
| #51 | `85589a5` | Health-Check Stufe 2 |
| #52 | `79375fb` | NTFY_TOPIC-Verdrahtung |
| #53 | `87ed590` | Nicht-finit-Härtung (Ursachen-Fix zu #51) |
| #54 | `7393971` | Heartbeat-Push |
| #55 | `ba457cd` | Validierungs-Seite in Klartext |
| #56 | `5cd59f7` | Methodik |
| #57 | `89c5602` | Zählweise vereinheitlicht + Klartext auf der Methodik-Seite |
| #58 | `89c5602` | Auswertungs-Programm v1 (scripts/evaluate.py) |
| #59 | `3112f42` | Code-Hygiene |
| #60 | `5c6feae` | Abruf-Robustheit + Ehrlichkeit der Ausgabe (Folge des Trockenlaufs an der echt |
| #61 | `16a4c90` | Trade-Journal |
| #62 | `24cd0f9` | Drei Kleinigkeiten |
| #63 | `8380f88` | Abruf-Endlichkeit + last_bar_date + Registry-Notiz zum Ein-Tag-Versatz (Folge |
| #64 | `e0feedd` | Kursspalten im Abruf absichern (der offene Nit aus #63, erledigt) |
| #65 | `1c9c3fe` | Trade-Journal mit Lebenszyklus |
| #66 | `8846717` | Score-Alarm typ-relativ |
| #67 | `7cb8c1b` | Dispatch-Kollision im Tageslauf (Vorfall 31.07., Lauf 30626433741) |
| #68 | `ff07e78` | Episoden-Anschluss zählt KALENDERTAGE statt Läufe (mein Befund (b) aus dem Che |
| #69 | `bbca810` | notify-Skriptstart + Score-Dezimale |
| #70 | `b127d22` | Zonen-Abstand in Prozent (Easy-Wunsch, reines Frontend) |
| #71 | `43d1afc` | Kurs-Stand-Wächter |
| #72 | `3a8ae52` | Sammlungs-Schutz bei veraltetem Kurs-Stand |
| #73 | `bedde10` | Watchlist-Sync repariert |
| #74 | `38aa0ca` | Reihen-Diagnose + Veraltungs-Hinweis auf der Karte (Punkte 1 und 2 aus dem TKA |
| #75 | `ba01875` | Sitzungs-Ende als Erwartungs-Anker |
| #77 | `df68c9d` | Wegwerf-Mess-Workflow |
| #(dieser, nach #77) | `(offen)` | Umgebungsleck im Test |
| #78 | `3da447e` | Umgebungsleck im Test — die CI auf `main` war dauerrot, und niemand sah es |
| #79 | `9a2206a` | Ready-Meldung braucht Lauf-ID, Head-SHA und Zweigkopf-Abgleich |
| #81 | `97060d8` | In-Session-Marker in_session_creation (Beschluss Easy 07.08., nach read-only-D |
| #82 | `f8fd324` | Beweissicherung nachgezogen + Live-Verifikation von #81 |
| #83 | `f8219b1` | Marker-Entscheidung aufgelöst |
| #84 | `53b46af` | Nachtrag zur Auswertungsregel |
| #85 | `71a6522` | Handover geteilt — Arbeits-Handover + Beweis-Archiv |
| #86 | `f6fcb79` | Archiv-Regel in die Pflege-Regel, README-Verweis korrigiert |
| #87 | `e18eb4a` | README-Regel-Kopie durch Verweis ersetzt — EIN Ort für die Regel |
| #88 | `0d080af` | EIN Pfad-Baustein (`scripts/repo_path.py`) + laute statt stille Rückfälle in `health_check`/`notify` |
| #89 | `3ea7424` | `timeout-minutes: 20` für `eval_prices.yml` — der letzte Workflow ohne Deckel |
| #90 | `41a8c1b` | `requests` deklariert — die Sendeschicht aller Pushes hing an einer fremden Abhängigkeit |
| #91 | `d6bd442` | Selbstwartung Stufe 2: Wartungs-Cron + 8. Health-Regel `maintenance_stale` |
| #92 | `bc16222` | Wiedervorlage „Selbstwartung Stufe 3“ mit Fälligkeit nach dem 21.08. |
| #93 | `0830f96` | Preisfelder auf der Karte bekommen ihr Währungssymbol (€/$) |
| #94 | `db5834b` | Gepinnte 34er-Konstante in `test_in_session_creation.py` gegen den Backfill-Anker hergeleitet |
| #95 | `(offen, dieser)` | episode_id-Kollisionsschutz für neue Episoden (Backlog-Punkt, Belegkette #68) |
| #96 | `d544338` | Fibonacci-Zonen: „Zielzone"/„Kursziel" → „Beobachtungszone" + Beleg-Hinweis |
| #97 | `3851db6` | source_timing_probe: OFFLINE-Test kalenderunabhängig gemacht (Fenster planmäßig abgelaufen) |
| #98 | `fce0942` | daily.yml: Cron 21:45 → 22:45 UTC (DE-Rückzugsfenster) |
| #99 | `75c8698` | validation_registry.md: Cron-Verschiebung 21:45→22:45 UTC dokumentiert (PR #98) |
| #100 | `3688487` | Extension-Zone visuell abgeschwächt (dünnere Beleglage als Beobachtungszone) |
| #101 | `95eeb9a` | Fibonacci-Zonen: ATR(14)-Band statt scharfer Linie |
| #102 | `81d7ad5` | ATR-Band auch für No-Setup-Watchlist-Titel (Guardian-Nit aus #101) |
| #103 | `6d87106` | Löschweg der abgelaufenen Quellen-Zeitmessung (source_timing_probe) |
| #104 | `095c129` | Chart-Vorschau: Kursverlauf + Zonen auf Haupt-Card und Großer-Grad-Block |
| #105 | `56be3f9` | Chart-Vorschau: Legenden-Symbol „Beobachtungszone" an echte Fläche angeglichen |
| #106 | `eeced10` | Episode-Detail-Chart: Beobachtungszone-Legende an echte Fläche angeglichen (wie #105) |
| #107 | `0ccfc05` | Validierung: Status-Verteilung sichtbar + „Details für Nerds" stark gekürzt |
| #108 | `f7fbf4c` | Validierung: rohen Registry-Volltext aus „Details für Nerds" entfernt |
| #109 | `0421010` | Episode-Detail-Chart: fehlenden „Extension (spekulativ)"-Legenden-Eintrag ergänzt |
| #110 | `f195f21` | Kursverlauf+Zonen-Chart: Pivot-Nummerierung wie im Pivot-Verlauf-Chart ergänzt |
| #111 | `94522a6` | Selbstwartung Stufe 3 — automatischer Retry bei Tageslauf-Fehlschlag (s. 2b) |
| #112 | `dc0ed9d` | Vor-Aufnahme-Filter prüft jetzt auch die Extension-Zone |
| #113 | `8f42f9d` | Zeichenreihenfolge in Kursverlauf+Zonen-Chart — Beobachtungszone zuerst |
| #114 | `af60706` | Extension-Rand verstärkt — echter Pixel-Beweis statt Screenshot-Vermutung |
| #115 | `8d4aa2a` | hartkodierten Ticker „MA"-Lookup durch dynamische Auswahl ersetzt |
| #116 | `b493aef` | sitzungsbewusster Rückstand für den Karten-Hinweis (additiv) |
| #117 | `b55efb5` | Referenz-Kandidaten-Auswahl direkt an Plausibilitäts-Prüfung gekoppelt |
| #118 | `8332bee` | unübersehbare Live-Überholt-Kennzeichnung für Top-5-Karten (s. 2b) |
| #119 | `dd79b31` | Vorbereitung Sensitivitäts-Sammlung + frische Kursbasis |
| #120 | `6ab9408` | drei vom erreichten n≥100-Meilenstein überholte Testannahmen |
| #121 | `8e65a10` | offizielles Ergebnis der präregistrierten Auswertung (n=101) — **NICHT BESTANDEN** (s. 2b) |
| #122 | `3577313` | R-Multiple-Erfassung additiv: risiko_abstand, chance_abstand, crv, r_erreicht (s. 2b) |
| #123 | `1f5f110` | R-Werte-Anzeige im Validierung-Bereich (additiv, aus #122) (s. 2b) |
| #124 | `4e491d7` | Report-Only-Modus + separater Mittags-Workflow (s. 2b) |
| #125 | `9a43436` | Sitzungs-Gate für manuelle Dispatches während der Sitzung (s. 2b) |
| #126 | `250d0e1` | Validierung-Panel unterscheidet Zwischenstand von echtem Fehler (s. 2b) |
| #127 | `b80b52c` | Recalculate-Button prüft Sitzungs-Fenster vor Dispatch (s. 2b) |
| #128 | `e3ba9f1` | SESSION_HANDOVER.md auf Stand #127 aktualisiert |
| #129 | `4728a43` | Kurs-Stand-Gate von warn (>=1) auf crit (>=2) angehoben |
| #130 | `4a68cb6` | Sitzungs-Gate schließt die Vormittags-Lücke |
| #131 | `ac2a149` | Gate auf bar_lag_session_days umgestellt |
| #132 | `942f36a` | Wegwerf-Workflow für Stooq-vs.-yfinance-Vergleich (diag) |
| #133 | `3f096e5` | Wegwerf-Workflow für Twelve-Data-vs.-yfinance-Vergleich (diag) |
| #134 | `c5215a2` | Twelve-Data-Notfall-Fallback für einzelne US-Ticker |
| #135 | `5c07dc0` | Wegwerf-Workflow für Alpha-Vantage-vs.-yfinance-Vergleich, DE (diag) |
| #136 | `c0d70e5` | Alpha-Vantage-Notfall-Fallback für einzelne DE-Ticker |
| #137 | `430ceb2` | Twelve-Data-API-Key auch im status==error-Zweig redigiert |
| #138 | `5b3f5f4` | Proaktiver Fehler-Wächter, Selbstwartung Stufe 4 Phase 1 |
| #139 | `1cda6d4` | Proaktiver Fehler-Wächter Phase 2 — Fixen, immer Draft-PR (kein Self-Merge) |
| #140 | `3d1df92` | Key-Exposure-Kalibrierung, Klassifikations-Korrektur, 2 Nachträge |
| #141 | `4fbb800` | AOF.DE-Testfix, Listen-Vergleich-Drift-Muster, Phase-2-Push-Dedupe |
| #142 | `44ec7b8` | Mittagslauf-Cron von 17:00 auf 12:00 UTC verschoben |
| #143 | `ede34fe` | R-Werte-Vorzeichen-Rundungsfehler in `_fmt_r()` behoben |
| #144 | `3cbe44c` | Ersatzbank/Nachrücker-Funktion (Top-8-Speicherung, Live-Vorschau) |
| #145 | `dfda7ad` | NEM (US) als neuen Stale-Market-Replay-Treffer ergänzt |
| #146 | `0b40e47` | Alltagssprachliche Push-Kurzform für Watcher/Fixer |
| #147 | `09d41bd` | Sieben neue Stale-Market-Replay-Treffer ergänzt |
| #148 | `8d583dc` | Score↔R-Multiple-Korrelation als Vormerkung ergänzt (s. 2b, Score-Review 07.12.) |
| #149 | `0eba400` | Handover-Realitätscheck — Stand von #127 auf #148 nachgezogen |
| #150 | `6d5a241` | Intraday-MFE/MAE (`mfe_high_10d`/`mae_low_10d`), additiv, kein Backfill |
| #151 | `a7a771a` | Proaktiver Wächter: 6. Fehlerklasse `fremde_datenquelle` (Beobachtungs-Meldung) |
| #152 | `87b9081` | Handover-Realitätscheck — Stand von #148 auf #151 nachgezogen |
| #153 | `e4fc288` | Proaktiver Wächter: 7. Fehlerklasse `handover_luecke` (Beobachtungs-Meldung) |

<sub>**Hash-Spalte #96–#127:** Merge-Commit-Hash auf `main` (`git log --merges`,
„Merge pull request #N …") — im Unterschied zu #1–#95, wo der
Feature-Commit-Hash steht; mehrere dieser PRs teilten sich denselben,
wiederholt aufgesetzten Arbeitszweig (`claude/fibonacci-labels-update-1abdof`),
ein einzelner Feature-Commit wäre dort nicht eindeutig einem PR zuzuordnen
gewesen.</sub>

<sub>**#85–#87 sind hier nachgetragen** (08.08., in #88): die drei Doku-PRs
aktualisierten das Handover, trugen sich aber nicht selbst in diesen Index ein —
die Pflege-Regel verlangt beides. Volle Belegketten haben sie nicht im Archiv;
ihre Commit-Nachrichten sind die Quelle.</sub>

<sub>**#76** fehlt bewusst: geschlossen, **nicht gemergt** (Wiederhol-Abruf; im Archiv begründet, der Zweig `claude/wiederhol-abruf` liegt noch auf dem Remote). **#80** war ein reiner Daten-/Doku-PR ohne eigene Historien-Zeile. Bei **#79** und **#81** nennt die Archiv-Zeile noch `(offen, dieser)` — hier steht der erste Feature-Commit (`9a2206a` bzw. `97060d8`), gemergt als `1acfe96` bzw. `eb0cd43`.</sub>

### AUTO-PR-INDEX (ab #154, Handover-Sync-Bot, Weg B — 10.10.2026)

Eigener, markierter Block — **getrennt** von der Tabelle oben, die seit
#153 nicht mehr gepflegt wird. Einziger Konsument: `erkenne_handover_luecke`
(`scripts/proactive_watcher.py`, Klasse 7), die jede `#N`-Erwähnung
irgendwo im Handover als „nachgezogen" zählt. Zeilen hier werden
AUSSCHLIESSLICH vom Handover-Sync-Bot (`scripts/handover_sync.py`,
PR-Titelpräfix `chore(handover-sync):`) ergänzt — nie von Hand, nie von
anderen PRs.

<!-- AUTO-PR-INDEX-ANFANG -->
- #174 — Merge pull request #174 from easywebb911/claude/elliott-report-gate-diagnosis-sjs33w
- #201 — Merge pull request #201 from easywebb911/claude/elliott-report-testdaten-drift-fix
- #213 — Merge pull request #213 from easywebb911/claude/handover-pr211-212-befund-03-11
- #227 — docs(handover): Kriterium 1 der Auswertung 07.12. nachgerechnet — nicht signifikant (#227)
- #228 — docs(handover): Termine Score-Review + Gesamtdurchgang geschlossen, Befund Lauf-Verzug (#228)
- #229 — data(marker): prevclose_entry_suspect scharf geschaltet (98 Records) + Registry-Hinweis + Handover (#229)
- #230 — docs(handover): Diagnose Lauf-Verzug, Marker-Teil (b) gestrichen (#230)
- #231 — docs(handover): Abend-Anstoß — Hand-Start 16.12. und Probebetrieb (#231)
- #232 — docs(handover): Merge-Regel 17.12., Lauf #199, #218 geschlossen (#232)
- #233 — fix(waechter): Fehlalarme testdaten_drift abgestellt (9 Funde → 1) (#233)
- #234 — fix(marker): prevclose-Skript robust + Handover: geplante Aufträge (#234)
- #236 — docs(handover): Befund Doppel-Episoden, PR-Index #227–#234 (#236)
- #237 — fix(daily): geplanter Lauf steht zurück, wenn der Abend-Start den Handelstag schon verarbeitet hat (#237)
- #238 — docs(handover): Abhilfe Doppel-Episoden gemergt (#237) (#238)
- #239 — docs(handover): Reise-Betrieb ab 21.12., Termine verschoben (#239)
- #240 — docs(handover): Wiedervorlage Lauf-Verzug erledigt, 8 fehlerhafte Records 17.–21.12. (#240)
- #242 — docs(handover): Lit-Check-Protokoll 20./27.12., zwei Kandidaten vorgemerkt, PR-Index #240 (#242)
<!-- AUTO-PR-INDEX-ENDE -->

---

## 2b. WICHTIGSTE STRUKTURELLE EREIGNISSE SEIT #94 (grober Überblick, kein Vollprotokoll)

Volle Belegketten: PR-Text auf GitHub (Nummer siehe Tabelle oben) bzw.
`SESSION_ARCHIVE.md`, sofern der Strang dort bereits nachgetragen ist.

- **#111 (Selbstwartung Stufe 3 — automatischer Retry):** erste produktive
  Selbst-Handlung des Repos. `.github/workflows/daily_retry_watcher.yml`
  reagiert auf `workflow_run`-Fehlschläge von „Daily Elliott Report" und
  dispatcht automatisch neu — hart auf **max. 3 Retries/Kalendertag**
  begrenzt (`scripts/auto_retry_watcher.py`, `MAX_RETRIES_PRO_TAG`, nicht
  konfigurierbar). Reagiert ausschließlich auf den Gesamtlauf-Fehlschlag,
  nicht auf `health_check`-Warnungen. Stufe 1/2 (nur melden, nie handeln)
  bleiben durch einen eigenen statischen Test unangetastet getrennt.
- **#118 (Live-Überholt-Kennzeichnung):** unübersehbarer Hinweis auf der
  Karte, wenn der angezeigte Live-Kurs den letzten Lauf-Stand überholt hat
  — rein client-seitig, nie persistiert (ephemerer Zustand, nachträglich
  nicht rekonstruierbar).
- **#121 (offizielle n≥100-Auswertung, 06.09.2026) — NICHT BESTANDEN.**
  Präregistrierte Hauptauswertung bei n=101: Trefferquote 44,55 % gegen
  Zufalls-Mittel 42,98 % (p=0,38, **nicht signifikant**); Score-Trennschärfe
  AUC 0,647 (p=0,0059, signifikant) — reicht laut Registry-Regel („beide
  Primär-Kriterien nötig") allein nicht. `data/evaluation/ergebnis.json`:
  `urteil.belegt = false`. Die rote Linie (Abschnitt 1: „heuristisch ·
  unvalidiert" bis Registry-Beweis vorliegt) bleibt damit unverändert gültig.
- **#122/#123 (R-Multiple-Erfassung):** additive Forward-Sammlung-Felder
  `risiko_abstand`, `chance_abstand`, `crv`, `r_erreicht` (#122) + eigene
  R-Werte-Anzeige im Validierung-Bereich des Frontends (#123). Rein additiv,
  kein Einfluss auf Score/Ranking/bestehende Felder.
- **#124/#125 (Mittagslauf + Sitzungs-Gate):** #124 führt einen separaten
  Mittags-Workflow (`midday_report_refresh.yml`, Report-Only-Modus — kein
  neuer Forward-Sammlung-Eintrag) ein. #125 blockiert `workflow_dispatch`
  von `daily.yml` serverseitig, wenn **irgendein** Markt (US ODER DE) gerade
  in Sitzung ist (`scripts/in_session.py::im_sitzungsfenster`, exklusive
  Grenzen, bewusst ohne Handelstag-Check) — Schutz gegen
  Populations-Verwässerung durch In-Session-Dispatches (vgl. den
  #94-Widerspruchsbefund zur Betriebsregel oben in Abschnitt 3).
- **#126/#127 (Anzeige-/UX-Fixes rund um das Sitzungs-Gate):** #126
  unterscheidet im Validierung-Panel einen echten Fehler von einem bloßen
  Zwischenstand. #127 spiegelt die Sitzungsfenster-Logik von #125 1:1 im
  Frontend (`imSitzungsfenster()`/`_sitzungBlockierteMaerkte()` in
  `docs/index.html`) — der Recalculate-Button löst bei laufender Sitzung
  keinen `workflow_dispatch` mehr aus, sondern zeigt einen ruhigen Hinweis
  auf den nächsten automatischen Lauf. Verteidigung in der Tiefe: das
  Backend-Gate (#125) bleibt die bindende Absicherung, das Frontend ist eine
  zusätzliche, rein informative Vorab-Prüfung.

---

## 3. OFFENE PUNKTE (nicht schönreden — bleiben OFFEN bis belegt)

### WIEDERVORLAGEN (maschinenlesbar, Easy-Entscheid 25.10.2026, Auftrag 2 von 6, PR #198)

Eigener, markierter Block — **getrennt** vom AUTO-PR-INDEX-Block (eigene
Marker, keine Kollision). Einziger Konsument: `health_check.check_
wiedervorlagen` (`scripts/wiedervorlagen.py`), meldet im Digest
(`report["health"]["findings"]`) heute fällige (📅, INFO) bzw. überfällige
(⏰, WARN) Termine. **Jede neue Wiedervorlage im Fließtext wird im selben PR
hier eingetragen** (Arbeitsregel, s. Abschnitt 8); erledigte bekommen
`status: erledigt` und das Erledigungsdatum. Format: eine Zeile je Termin,
`faellig_am` als ISO-Datum (`YYYY-MM-DD`), Felder durch ` | ` getrennt.

**24.11.2026 — Gesamtdurchgang aller Wiedervorlagen** (Easy-Entscheid
25.10.2026, Nachschärfung zu PR #198): ein bewusster Termin, um die
GEPARKT-Liste, den Hygiene-Backlog (Abschnitt 4) und alle offenen
Entscheidungen in einem Zug durchzugehen — kein Einzelpunkt, sondern ein
Sammel-Check, zwischen dem 06.11.- und dem 07.12.-Termin platziert.

<!-- WIEDERVORLAGEN-START -->
- faellig_am: 2026-11-04 | status: erledigt | erledigt_am: 2026-11-11 | titel: Rohwert-Log (Close der verworfenen letzten Zeile) nach dem naechsten Tageslauf pruefen — Ursache NaN/None/String? | ref: #211
- faellig_am: 2027-01-25 | status: offen | verschoben_von: 2026-11-06 | verschoben_am: 2026-12-20 | reise: Easy ab 21.12.2026 rund 4 Wochen unterwegs, Entscheidung nach Rückkehr (vorher 2027-01-04) | grund: Baseline liegt vor (data/source_coverage.json, 69 Einträge 26.10.–12.12.2026), die Prüfung auf Fehlalarm oder verpassten Ausfall ist aber nicht erfolgt; zusammen mit Registry-Eintrag SOURCE_COVERAGE_* und Wächter-Fehlalarm-Quote | titel: Daten-Abdeckungs-Wächter — Fenster-Schwellen nach Baseline feinjustieren | ref: #196
- faellig_am: 2026-11-06 | status: erledigt | erledigt_am: 2026-11-14 | grund: ENTFALLEN, Easy-Entscheid 14.11. (Ruleset bleibt aus) | titel: Ruleset Main am Laptop einschalten (Bedingung für Agent mit Selbstmerge) | ref: #209
- faellig_am: 2026-11-06 | status: erledigt | erledigt_am: 2026-11-14 | grund: ENTFALLEN, Easy-Entscheid 14.11. (Ruleset bleibt aus) | titel: Nach Ruleset-Einschalten zweistufig prüfen: (1) harmloser Doku-PR muss per Squash durchgehen, (2) Easy tippt den daily-Lauf von Hand an, er muss grün enden und sein Commit muss auf main landen — erst danach Auftrag 5 neu starten | ref: #210
- faellig_am: 2027-01-25 | status: offen | verschoben_von: 2026-11-13 | verschoben_am: 2026-12-20 | reise: Easy ab 21.12.2026 rund 4 Wochen unterwegs, Entscheidung nach Rückkehr (vorher 2027-01-04) | grund: Easy 14.12. — Anfang Januar 2027 neu bewerten, mit sauberer Fehlalarm-Quote des Wächters | titel: Auftrag 5: Wächter-Agent neu angehen (Zugangsweg klären, dann Beobachtungsmodus) | ref: #209
- faellig_am: 2026-11-24 | status: erledigt | erledigt_am: 2026-12-14 | grund: ÜBERHOLT, Easy-Entscheid 14.12. — sollte das Review 07.12. vorbereiten, das ist vorbei; offene Punkte stehen im Hygiene-Backlog | titel: Gesamtdurchgang aller Wiedervorlagen (GEPARKT-Liste, Hygiene-Backlog, offene Entscheidungen) | ref: #198
- faellig_am: 2026-12-07 | status: erledigt | erledigt_am: 2026-12-14 | grund: Easy-Entscheid 14.12. — Auswertung 07./08.12. fertig inkl. Kriterium 1, alle Teilpunkte entschieden (Abschnitt 8); nächstes Urteil über H-EDGE-1/-2 bis 30.06.2027 | titel: Score-Review (Schatten-Score-Auswertung per scripts/auswertung_stichtage.py --zaehlung bzw. --auswerten, Regime-/Economic-Edge-Analysen, Stale-Markierungs-Entscheid u. a. GEPARKT-Punkte) | ref: #194, #190, #158, #160, #162, #199
- faellig_am: 2026-12-21 | status: erledigt | erledigt_am: 2026-12-16 | entscheid: (b) GESTRICHEN, Easy 16.12. — Registry 08.08. erlaubt keine weitere Variante | verschoben_von: 2026-12-07 | verschoben_am: 2026-12-15 | grund: (a) und (c) am 15.12. umgesetzt (98 Records markiert, Registry-Hinweis); offen nur noch (b) — Claude rät ab (Registry 08.08. verbietet weitere Varianten nach Sicht der Ergebnisse), Easy-Entscheid steht aus | titel: prevclose_entry_suspect-Marker — drei offene Easy-Entscheidungen, nichts umgesetzt: (a) Marker mit --live fahren (Vorschlag: Probelauf + --live kurz vor 07.12.), (b) Marker in MARKERS von filter_sensitivity_sammlung.py aufnehmen, (c) Hinweis in docs/validation_registry.md | ref: #212
- faellig_am: 2027-01-15 | status: offen | titel: H-EDGE-1 monatlich nur zählen: rechenbare Fälle ab 15.12.2026 per scripts/edge_r_zufall.py --abdeckung --ab-datum 2026-12-15 (KEINE Ergebnis-Kennzahlen); danach monatlich neues Datum setzen | ref: H-EDGE-1
- faellig_am: 2027-06-30 | status: offen | titel: H-EDGE-1 auswerten bei n≥150 rechenbaren Fällen, spätestens 30.06.2027 (Kursbasis nach dem Auswertungstag neu holen, dann einmalig --auswerten); bis dahin monatlich nur zählen | ref: H-EDGE-1
- faellig_am: 2027-01-15 | status: offen | titel: H-EDGE-2 monatlich nur zählen: Signaltage und rechenbare Fälle ab 16.12.2026 per scripts/edge_r_zufall.py --abdeckung --quelle h_edge_2 --ab-datum 2026-12-16 (KEINE Ergebnis-Kennzahlen); danach monatlich neues Datum setzen | ref: H-EDGE-2
- faellig_am: 2027-06-30 | status: offen | titel: H-EDGE-2 am selben Tag wie H-EDGE-1 auswerten (bei dessen n≥150, spätestens 30.06.2027), Mindest-n 150, Kursbasis nach dem Auswertungstag neu holen; dazu beschreibender Vergleich H-EDGE-1 gegen H-EDGE-2 nur ab 16.12.2026 | ref: H-EDGE-2
- faellig_am: 2026-12-14 | status: erledigt | erledigt_am: 2026-12-14 | grund: gerechnet, NICHT signifikant (p=0,334), s. Abschnitt 8 Eintrag 14.12.2026 Kriterium 1 | titel: Kriterium 1 (Trefferquote gegen Zufall, Holm) der Auswertung 07.12. nachrechnen — Kursbasis eval_prices Lauf #4 (run 49124899058), Artefakt eval-prices-snapshot verfällt 12.01.2027 | ref: run 49124899058
- faellig_am: 2026-12-23 | status: erledigt | erledigt_am: 2026-12-22 | ergebnis: s. Abschnitt 8, Eintrag 22.12.2026 | verschoben_von: 2026-12-21 | verschoben_am: 2026-12-20 | grund: erst die erste echte Nacht mit der neuen Nachtlauf-Regel (#237, Nacht 21./22.12.) abwarten, Claude erledigt es am 22.12. | titel: Lauf-Verzug: nach einer Woche mit Sitzungs-Sperre (#221) zählen, wie viele geplante daily-Läufe nur Bericht waren (keine Records), und Fallzahl-Hochrechnung für H-EDGE-1 erneuern; Gegenmittel entscheidet Easy | ref: #221, H-EDGE-1
- faellig_am: 2027-01-25 | status: offen | titel: H-EDGE-1 — Easy-Entscheid zu 8 betriebsbedingt fehlerhaften Records vom 17.–21.12.2026 (3 auf Vortageskurs, 2 Doppel, 3 zerschnitten); Claude rät: Stichtag per datiertem Registry-Nachtrag auf 22.12.2026 legen, solange kein Ergebnis angesehen wurde | ref: H-EDGE-1, #237
<!-- WIEDERVORLAGEN-ENDE -->

**Bewusst NICHT eingetragen:** die alte, vage Wiedervorlage „Selbstwartung
Stufe 3" (Fälligkeit „nach dem 21.08.2026", seit 09.08.2026 GEPARKT, s. #92 /
Abschnitt 4) — kein ISO-Tag ableitbar, und der Termin ist längst verstrichen;
ein Eintrag würde ab sofort dauerhaft „überfällig seit ~65 Tagen" zeigen,
obwohl Easy ihn bewusst zurückgestellt hat. Erst mit einem neuen, echten
Datum nachtragen, falls Easy Stufe 3 reaktiviert.

- **ERLEDIGT, WIEDERVORLAGE-HINWEIS (25.10.2026, PR #197) — Beweis-Tests
  pinnen keine Gesamtzahlen der wachsenden Sammlung mehr.** Anlass: `tests/test_score_shadow_inval_cap20.py` pinnte
  `fc.eval_counts(fc.load_collection())` gegen `(223, 186, 180)` bzw.
  `len(coll["records"]) == 223` — gegen die LIVE-Datei, die täglich per Cron
  wächst (223 -> 226 am 24.10.2026, dadurch CI auf PR #196 fälschlich rot,
  obwohl #196 die Sammlung nicht berührt). Reparatur: beide Tests lesen jetzt
  einen UNVERÄNDERLICHEN Git-Snapshot (`git show
  0c6c229bcb9ea248cc292a565ecbf03c2cc6c59d:data/forward_collection.json` —
  der Branch-Basis-Commit von PR #194, 23.10.2026, an dem die damals belegten
  Zahlen tatsächlich entstanden sind) statt der Live-Datei, zusätzlich
  Mengen-/Teilmengenvergleich und Untergrenze gegen die Live-Sammlung (nichts
  aus dem Bestand verschwunden, sie wächst nur). Backfill-Erkennung bleibt
  erhalten und ist jetzt per eigenem Mutationsprobe-Test
  (`test_mutationsprobe_erkennt_backfill_an_bestandsrecord`) belegt. **Regel
  für künftige Beweis-Tests dieser Art:** niemals eine exakte Zahl gegen
  `fc.load_collection()` (die Live-Datei) pinnen — stattdessen gegen einen
  eingefrorenen Git-Snapshot oder mit Untergrenze/Teilmenge arbeiten (Muster
  wie hier und bei #185/#189).

- **OFFEN, WIEDERVORLAGE 06.11.2026 — Daten-Abdeckungs-Wächter: Fenster-Schwellen
  nach ~10 Handelstagen Baseline feinjustieren (PR #196).**
  `scripts/source_coverage.py`/`config.SOURCE_COVERAGE_WINDOW_*`
  (Easy-Entscheid 24.10.2026, Auftrag 1 von 6): 24 h für `kurse_us`/`kurse_de`,
  7 Tage für `ki_kommentare` sind **geschätzte** Default-Werte, noch ohne echte
  Baseline aus `data/source_coverage.json`. Prüfen: Ist in den ersten ~10
  Handelstagen (ab 26.10., Mo–Fr, landet auf **Fr. 06.11.2026**) je eine
  Falschmeldung (zu empfindlich) oder ein verpasster Ausfall (zu großzügig)
  aufgetreten? Falls ja: Konstanten anpassen. Falls nein: Zeitraum verlängern
  und erneut vorlegen. Nicht Teil dieses PRs — bewusst spätere Entscheidung.
  **NACHTRAG 14.12.2026 — neu vorgelegt auf 04.01.2027 (nicht erledigt).**
  Beleg: Die Baseline existiert (`data/source_coverage.json`, 69 Einträge
  vom 26.10. bis 12.12.2026), aber im Handover steht keine Auswertung, ob
  eine Falschmeldung oder ein verpasster Ausfall auftrat; `config.py`
  (Zeilen 289–294) trägt weiter die Start-Werte 24 h / 24 h / 7 Tage. Darum
  **nicht** auf erledigt gesetzt. Gleicher Termin wie Auftrag 5, weil beide
  an derselben Frage hängen (saubere Fehlalarm-Quote), und weil der
  Registry-Eintrag für die drei `SOURCE_COVERAGE_*`-Werte laut Eintrag
  11.11.2026 am besten zusammen mit dem Schwellen-Entscheid kommt.
  **Zusätzlich offen aus demselben Auftrag:** `ki_kommentare`-Zahlen setzen
  `beantwortet == erwartet` (keine eigene „beantwortet, aber leer"-Unterscheidung
  für die KI-Stufe — `agent_comment.annotate_agent_comments` kennt diesen
  Zustand heute nicht, Exception und echte Leere kollabieren beide auf
  `comment=None`); eine zweite Fallback-Quelle für reine Anzeigedaten (Schritt
  1.4 des Auftrags) ist bewusst nur VORSCHLAG, nicht gebaut — nie für Daten,
  die in Score/Ranking/Tests/Sammlung einfließen.
  **Guardian-Nit (PR #196):** `docs/index.html` (~Zeile 5075) kennt nur die
  Severities `crit`/`warn` und mappt jede andere (also auch `info`) optisch
  auf "Warnung" — aktuell folgenlos, weil `KNOWN_DEAD_SOURCES` leer ist (kein
  `info`-Befund kann heute entstehen), aber sichtbar falsch, sobald die erste
  Quelle dort eintragen wird. Bewusst NICHT in diesem PR angefasst (kein
  Zwang, solange `info` nirgends erzeugt wird) — beim Eintragen der ersten
  bekannt toten Quelle mitbeheben.

Aus der Sandbox **nicht** verifizierbar (kein Yahoo/EDGAR/externer Host, CORS):
was hier steht, braucht einen echten Lauf oder Easys Gerät.

**Erledigte Verifikationen sind ins Archiv gewandert** — unter anderem
#21 (Sammlung persistiert), #66 (Score-Alarm feuert), #67 (Zweig-Checkout),
#68 (Episoden-Anschluss), #78 (CI auf `main`), #81 (In-Session-Marker live),
#94 (gepinnte 34er-Testkonstante gegen den Backfill-Anker hergeleitet),
#95 (episode_id-Kollisionsschutz für neue Episoden),
der Mitternachts-Lauf vom 07.08. 01:04 (beide Befunde am selben Tag von selbst
aufgelöst), das erstmalige Greifen des #72-Gates und `last_fresh_run_date` im
echten Lauf. Wer die Belegketten braucht: Archiv.

- **OFFEN, NEU (10.08., CI-Nebenbefund) — die 34er-Zahl aus #81 ist auf
  `main` überholt, vier Tests der In-Session-Reihe sind deshalb dauerhaft ROT.**
  `data/forward_collection.json` trägt inzwischen **36** `in_session_creation`-
  Marker (82 Records, gewachsen durch die täglichen Cron-Läufe seit #81) —
  `tests/test_in_session_creation.py` pinnt aber weiterhin die Zahl **34** vom
  Anlage-Tag. Betroffen: `test_das_kriterium_liefert_genau_die_34`,
  `test_die_ausgelieferte_sammlung_traegt_genau_diese_34_marker`,
  `test_marker_datum_ist_gesetzt_und_einheitlich`,
  `test_ruckweg_entfernt_beide_felder_restlos` — alle vier **unabhängig von
  jedem Code-Diff**, reproduzierbar auf `origin/main` ohne eigene Änderung
  (per `git stash` gegengeprüft). **Kein neuer Defekt** — der Marker selbst
  arbeitet korrekt (#81: „markieren, nie heilen", additiv, count-neutral);
  betroffen ist nur die **Momentaufnahme-Zahl**, die vier Tests als Konstante
  eingefroren haben, statt sie herzuleiten. **Nicht behoben** — außerhalb des
  Auftrags-Rahmens jeder Session seit #81, die diese Datei berührt hätte;
  gehört als eigener, read-only geprüfter Bau-Auftrag entschieden (Konstante
  aktualisieren vs. gegen `len([r for r in records if r["in_session_creation"]
  is True])` herleiten).

- **OFFEN (Beobachtung, 07.08. 22:16) — der DE-Abendrückzug ist wieder da, und
  das Gate hat gegriffen.** Der Abend-Cron meldet DE `last_bar_date 2026-08-06`
  bei erwartetem `2026-08-07`, `dropped_bars 116` von 117 Tickern — dieselbe
  Form wie am 03.08. Folge: `bar_freshness:DE` **warn** und
  `new_episodes_gated: True` für DE, während US frisch blieb und normal
  sammelte. **Wächter (#71/#75) und Sammlungs-Schutz (#72) haben genau so
  gearbeitet, wie sie gebaut sind** — der Befund ist die dokumentierte
  Quellen-Unruhe, kein neuer Defekt. **Nebenwirkung, die man kennen muss:** DE-
  Records eines Tages sind dadurch schwer belegbar, weil kein späterer Lauf
  desselben Tages eine DE-Bar dieses Datums zeigt (siehe DUE.DE/TKA.DE unten).

- **OFFEN, STRUKTURELL UNBEANTWORTBAR (ab #81) — kippt bei den In-Session-Records
  ein Treffer-Verdikt?** Von den 34 markierten Records sind **16 belegbar**
  (Median 0,36 %, Maximum 1,58 % Abweichung des eingefrorenen `entry_close` vom
  echten Schluss) — aber **alle 16 sind ungereift**, tragen also noch kein
  Verdikt. Umgekehrt sind **alle 9 gereiften** markierten Records **nicht
  belegbar**: `diag.last_bar_date` gibt es erst ab #63 (30.07.), und für die
  Bars vom 23./24.07. existiert kein späterer Lauf, der den Ticker noch in den
  Top-5 führt. Betroffen namentlich: **WAC.DE, TKA.DE, G1A.DE, HAG.DE, PBB.DE,
  RTX** (Bar 23.07.) sowie **XEL, NVDA, SPG** (Bar 24.07.) — darunter **zwei
  `target_hit=1`** (HAG.DE, SPG) und **ein `invalidated=1`** (NVDA). **Es gibt
  in dieser Datenlage keinen einzigen Record, an dem die Frage überhaupt
  gestellt werden kann.** Das ist eine Lücke, keine Entwarnung.
  **Der einzige Weg, sie zu schließen**, wäre ein späterer Abruf der amtlichen
  Tagesschlüsse jener Tage — ein festgestellter Tagesschluss ändert sich nicht
  rückwirkend, wäre also ein gültiger Referenzwert (nur für die *echte* Seite,
  nie für den eingefrorenen Zwischenstand). **Easys Entscheidung**, ausdrücklich
  offen gelassen; die Sandbox erreicht die Quelle ohnehin nicht.
- **OFFEN (laufend, ab #81) — das Beweisfenster schließt sich täglich.** Ein
  In-Session-Record ist nur belegbar, solange die committete Report-Historie
  einen späteren Lauf mit derselben Bar enthält, der den Ticker **noch in den
  Top-5 führt**. **Sechs** der 18 heutigen Lücken sind genau so entstanden. Die
  drei Records vom 07.08. 14:46 (DUE.DE, SYK, TKA.DE) sind heute noch nicht
  belegt, weil zum Bau-Zeitpunkt kein späterer Lauf mit Bar `2026-08-07`
  vorlag; `scripts/collect_in_session_evidence.py` ist **append-only** und holt
  sie beim nächsten Lauf nach, wenn sie dann noch in den Top-5 stehen.
  **Praktisch:** das Skript nach dem Abend-Cron noch einmal fahren.
  **NACHTRAG 07.08. 22:16 (erledigt, siehe #82):** genau das gemacht — **SYK ist
  jetzt belegt** (eingefroren 339,47 gegen echten Schluss 339,03, **+0,1298 %**,
  Quelle Lauf `2026-08-07T22:16:41Z`, Commit `bfdbfd1`). Damit **17 von 34**
  belegbar. **DUE.DE und TKA.DE bleiben offen** — und zwar aus einem
  strukturellen Grund, nicht aus Zufall: der Abend-Cron zeigt DE auf
  `last_bar_date 2026-08-06` (der dokumentierte DE-Abendrückzug, 116 von 117
  Tickern verlieren die Freitags-Zeile), es gibt also **keinen** späteren Lauf
  mit DE-Bar `2026-08-07`. Solange DE abends zurückfällt, sind DE-Records vom
  selben Tag grundsätzlich schwer belegbar — der Beweis hängt an einem Markt,
  der genau dann unzuverlässig liefert.
- **BETRIEBSREGEL ab 07.08.2026 (Easy) — keine Hand-Dispatches während der
  Sitzungen.** US 09:30–16:00 New York, DE 09:00–17:30 Berlin. **Alle 34**
  In-Session-Records stammen aus `workflow_dispatch`; der geplante Abend-Cron
  (`45 21 * * 1-5`) hat **nie** einen erzeugt. Damit ist das Problem für
  künftige Records ohne Code-Änderung, ohne Gate und ohne Populations-Beweis
  beseitigt. Der Marker läuft trotzdem weiter — als Nachweis, nicht als Ersatz
  für die Regel.
  **WIDERSPRUCH GEFUNDEN (15.08., #94-Nebenbefund) — die Regel hat NICHT
  gehalten.** Zwei weitere In-Session-Records sind seit dieser Notiz
  entstanden: `APD` und `LULU @ 2026-08-12T16:47:59Z`. Der committete Commit
  (`c66342a`, 16:51 UTC) liegt mitten in der NYSE-Sitzung (13:30–20:00 UTC) und
  ist **kein** Lauf des geplanten Abend-Crons (der steht auf 21:45 UTC) — nur
  `daily.yml` schreibt `forward_collection.json`, und dessen einzige zwei
  Auslöser sind eben dieser Cron und `workflow_dispatch`. Es war also wieder
  ein Hand-Dispatch während einer Sitzung, die Regel selbst wurde also
  **gebrochen**, nicht der Mechanismus widerlegt — der Marker hat genau
  richtig reagiert (#94 zeigt: additiv, korrekt, kein Ausschluss). **Nicht
  weiter untersucht** (außerhalb der GRENZEN von #94, das nur die gepinnte
  Test-Konstante repariert) — wer dispatchte und warum, ist Easys Sache zu
  klären, nicht rekonstruierbar aus der Sandbox.

- **BEFUND 06./07.08. — der Verzögerungs-Ausreißer, der die Messung begrenzt:**
  GitHub startet den geplanten Tageslauf (Soll 21:45 UTC) sonst nach
  **51:48 · 52:51 · 55:18 · 55:40 · 55:53 · 56:59 · 59:37** — der Lauf vom
  06.08. startete aber erst um **01:04**, also **3 h 19 min** zu spät. Das
  Cron-Raster der Sonde bleibt bei 55 min, weil es den Normalfall trifft.
  **Gegen drei Stunden Verzug hilft kein Raster:** fünf um denselben Betrag
  verschobene Einträge landen geschlossen mitten in der Nacht. Ein solcher Tag
  liefert **keine falschen** Daten (protokolliert wird der ECHTE
  Abrufzeitpunkt), sondern **keinen Ertrag** — er wird verworfen, die Messung
  braucht einen Tag länger. Steht so auch im Kopf der Workflow-Datei.
- **OFFEN (Backlog, kein Auftrag) — Rückfallwerte in `notify.py` können still divergieren:** `REPORT_PATH`, `CARD_STATUS` und `EVAL_MIN_N` haben `getattr(config, …, <Literal>)`-Rückfälle, deren Literale **zufällig** mit den echten Werten übereinstimmen. Genau deshalb blieb der Import-Ausfall unsichtbar — nur die zwei Werte ohne passenden Rückfall fielen auf. Die Pfad-Hygiene aus der Inventur (ein gemeinsamer `sys.path`-Baustein statt drei Fassungen) bleibt vorgemerkt.
- **OFFEN — Kurs-Abruf mit Löchern (Rot-Fall):** zweimal dispatcht (29.07. `bd2f63a`, 30.07. `c37a5dc`), **beide Male 33/33 Ticker ohne Lücken** → zu Recht grün, Artefakt hochgeladen, „Arbeitsbaum sauber". Der ROT-Fall ist damit live **noch nicht gesehen**, nur offline nachgestellt; er bleibt offen, bis ein echter Abruf einen Ticker in `ticker_mit_luecken` schreibt.
- **BEFUND 30.07. (Registry-Notiz bestätigt, mit einer Präzisierung) — der Ein-Tag-Versatz hat ZWEI Wege:** der Dispatch um 07:04 UTC zeigte alle 17 US-Ticker auf `2026-07-29`, alle 16 `.DE`-Ticker auf `2026-07-28`. Dabei wurde **keine** Zeile verworfen — die 29.07.-Zeile für `.DE` war **gar nicht vorhanden**. Der Versatz entsteht also (a) über eine noch nicht endliche Tages-Zeile, die die Härtung verwirft (so am 29.07. um 03:55), **und** (b) über eine Zeile, die die Quelle für `.DE` später liefert. Die Registry-Notiz vom 30.07. beschreibt Wirkung und Folgen korrekt, ihr Ursachen-Satz nennt aber nur (a) — Ergänzung ist Easys Entscheidung, nicht still nachgetragen.
- **OFFEN (laufend) — `last_bar_date` je Markt:** Stand 31.07. (Lauf 22:40Z): **DE `2026-07-30`**, **US `2026-07-31`** — der Ein-Tag-Versatz ist wieder da, in der Form aus der Registry-Notiz vom 30.07.: die letzte Zeile war für **alle 116** DE-Ticker nicht-finit (`dropped_bars: 116`, `dropped_bar_dates: {'2026-07-31': 116}`, je Ticker `(-1/0)` = letzte Zeile verworfen, keine mitten in der Reihe). US `dropped_bars: 0`. Bleibt in Beobachtung.
- **OFFEN (Beobachtung) — beide Märkte hingen am 04.08. auf dem 31.07.:** der Lauf vom 04.08. (04:46 UTC) meldet `last_bar_date` **DE und US je `2026-07-31`**, bei `dropped_bars` **116 (DE)** und **236 (US)** — erstmals auch US vollständig. Der Handelstag Montag 03.08. fehlt damit in beiden Märkten. Ob das der bekannte Ein-Tag-Versatz in größerer Form ist oder etwas Neues, ist **weiterhin nicht geklärt** — Easys Entscheidung, ob das eine eigene Untersuchung wert ist. **Die URSACHE bleibt offen; nur die FOLGEN sind seither eingedämmt:** #71 macht den Zustand laut (Health-Regel + Hinweis im Lauf-Status), dieser PR hindert einen solchen Lauf daran, neue Episoden anzulegen. Ein Lauf auf veralteten Kursen ist damit sichtbar und für die Sammlung folgenlos — er passiert aber unverändert.
- **OFFEN — `.DE`-Chart-Link:** `stockanalysis.com/quote/etr/{SYMBOL ohne .DE}/`
  ist **Best-Guess** (`docs/index.html` `chartUrl`), nie live geöffnet. US-Muster
  `/stocks/{lower}/`.
- **OFFEN — `.DE`-Live-Quote:** der Worker `quote-proxy.easywebb.workers.dev`
  erlaubt nur Origin `easywebb911.github.io`; ein echter `SAP.DE`-Quote-Check steht
  aus (localhost trifft nur den Fail-soft-Pfad = grauer Punkt).
- **OFFEN — Recalculate-Live-Test (inkl. Status-Banner dieser PR):** Token hinterlegen
  (Fine-grained, **Actions: write**) → Recalculate → in *Actions* muss ein Lauf
  erscheinen, UND das neue **Status-Banner** „Neuberechnung läuft … N s" muss laufen,
  bei fertigem Lauf automatisch die frischen Daten rendern (grünes „fertig" + Toast,
  kein manueller Reload). Real-POST + Report-Stand-Polling in der Sandbox CORS-/Netz-
  geblockt; **offline voll durchgespielt** (Playwright: läuft/fertig/Timeout/Feiertag,
  Mock-Report altert → Poll erkennt). **Endbeweis = echter Recalculate durch Easy.**
- **OFFEN — Token-Session am echten iPhone (#26/dieser PR):** einmal Master-PW →
  danach Recalculate/Watchlist-Speichern **ohne** erneutes PW (28 Tage) → „Sperren"
  fragt sofort wieder. Offline vollständig durchgespielt (Playwright 14/15, secure
  context http://localhost); die **iOS-ITP-Realität** (räumt Safari nach ~7 Tagen
  Inaktivität die Website-Daten, ist die Session früher weg → PW-Dialog) ist nur
  am echten Gerät beobachtbar.
- **OFFEN — Watchlist-Live-Test:** Ticker add/remove → **Auto-Sync** (seit diesem PR,
  Token zusätzlich **Contents: write**) → nach ~3 s Debounce PUT auf
  `watchlist_personal.json` (Toast „✓ Watchlist gesynct") → nach Lauf erscheint die
  **volle** (analysierte) Karte. Live zu prüfen: echter PUT am Gerät, gesperrte-Session-
  Dialog, „noch nicht gesynct"-Chip bei Offline. **Teil-Entschärft (dieser PR,
  „Sofort-Karte"):** ein neu hinzugefügter Ticker zeigt ab sofort eine Karte mit
  **Live-Kurs** (client-seitig, Quote-Worker) statt leer/nur Chip — die
  Elliott-Analyse (Setup/Score/Wellen) folgt weiterhin erst aus dem Lauf. Die
  Server-Runde (Token + Lauf) bleibt unverändert live zu prüfen.
- **OFFEN — Multi-Timeframe-Panel live (#PR-B):** greift erst mit echten
  Watchlist-Tickern (`watchlist_personal.json` aktuell `[]`) nach einem Lauf mit
  echten Monatsdaten. Offline/synthetisch belegt (Node-Harness + pytest): Panel
  rendert drei Zeilen Tag/Woche/Monat, null → „kein valider Long-Count". **Live zu
  prüfen:** echte yfinance-`1mo`-Daten je `.DE`/US-Titel (Datenlage ≥ 60 Monate),
  Panel-Optik am realen Ticker, `.DE`-Monatshistorie-Verfügbarkeit.
- **OFFEN — Score-Alert >90 live beobachten (dieser PR):** greift erst, wenn ein
  Kandidat real **>90** erreicht. **Frequenz-Messung über die GESAMTE committete
  Report-Historie (Universum 361): 0 Kandidaten je >90**, Höchststand **89,84**
  (PANW, aktueller Lauf) — also **de facto stumm** (aligned mit „bewusst fast
  stumm", KEIN Mini-Stopp nötig). Scharfschalten = dasselbe Secret **`NTFY_TOPIC`**
  wie #22. Zustellung aus der Sandbox nicht testbar (Netz).
- **TEILWEISE — Lauf-Status-Ansicht:** der #19-Dispatch-Lauf (`8a7d390`) hat
  `report.json` **mit** `diag` committet → die Ansicht sollte jetzt echte Zahlen
  zeigen (im UI noch gegenzuprüfen).
- **OFFEN — Health-Check Stufe 2 im echten Lauf (dieser PR):** nach dem Merge
  `daily.yml` dispatchen und nachtragen: **welche Regeln real feuerten (Soll:
  keine)**, **Laufzeit-Delta** (erwartet ~0 — die Prüfung ist ein Baum-Durchlauf
  über ~80 KB, plus EIN zusätzlicher `write_report`) und ein **Beweis-Lauf mit
  künstlich injiziertem NaN**, dass die Prüfung `crit` meldet. Offline
  vorbereitet: die Regeln wurden über die **letzten 15 committeten Reports
  zurückgespielt → 0 Fehlalarme**, der synthetische Voll-Lauf meldet `ok`, und
  der UI-Block ist headless in allen Zuständen (ok/warn/crit/gated/legacy)
  belegt. **Push-Zustellung** braucht wie #22/#24 das Secret **`NTFY_TOPIC`** —
  ohne Topic ist der Health-Check **still**, aber der `health`-Block im
  Lauf-Status zeigt den Zustand trotzdem (bewusst: Sichtbarkeit hängt nicht am
  Push).

---

## 4. WARTESCHLANGE / ROADMAP (Stand 08.08.2026 — P0-Satz zu #95 korrigiert 11.10.2026)

**P0 — liegt bei Easy, nichts zu bauen:** *leer.* **KORREKTUR 11.10.2026:**
dieser Satz beschrieb **#95** (episode_id-Kollisionsschutz) fälschlich noch
als offen zur Manual-Merge-Entscheidung — **#95 ist längst gemergt**
(Merge-Commit `b2b7615`, Feature-Commit `199e66b`; s. auch Abschnitt 3, wo
#95 bereits korrekt unter den Erledigten steht). Alle PRs bis **#180** sind
gemergt, P0 bleibt *leer*.

**P1 — messen, nicht bauen (läuft von allein, braucht nur einen Zuruf):**

1. **Auswertung des Mess-Workflows**, sobald zwei bis drei **ertragreiche**
   Handelstage vorliegen. Die Sonde schreibt seit **07.08. 19:57 UTC**
   (`data/source_timing_probe.jsonl`); der erste Messtag zeigte für beide
   Märkte `last_bar_date 2026-08-07` bei `tickers_at_last_bar 10/10` — für eine
   Cron-Entscheidung ist das **ein** Tag, also zu früh. Ergebnis ist die
   Entscheidungsgrundlage für eine Verschiebung der Tageslauf-Cron; **erst
   danach** darf jemand an `45 21 * * 1-5` rühren, und *das* gehört dann in die
   Registry, nicht die Messung selbst.
2. **Aufräumen nach der Messung:** `.github/workflows/source_timing_probe.yml`,
   `scripts/source_timing_probe.py`, `tests/test_source_timing_probe.py` und
   `data/source_timing_probe.jsonl` löschen. Schaltet sich am **21.08.2026**
   ohnehin selbst ab (no-op + Logzeile mit dem Löschweg) — der Löschweg ist
   trotzdem zu gehen, sonst bleibt toter Code liegen.

3. **WIEDERVORLAGE „Selbstwartung Stufe 3" — fällig NACH dem 21.08.2026**,
   zusammen mit Punkt 1 und 2 (Mess-Auswertung + Cron-Entscheidung). Entschieden
   von Easy am 09.08.2026: **Stufe 3 ist GEPARKT, nicht beerdigt.** Stufe 2 läuft
   (#91), und die Grenze *melden, nie handeln* ist **statisch per Test**
   festgenagelt — sie fällt nicht nebenbei.

   - **Auto-Re-Dispatch — vorgemerkt.** **VOR jedem Bau zu klären, per
     Wegwerf-Experiment und nicht per Annahme:** löst ein Dispatch mit dem
     `GITHUB_TOKEN` überhaupt einen Folge-Lauf aus, oder braucht es ein
     **PAT-Secret**? (Indiz gegen den Token: das Frontend dispatcht `daily.yml`
     mit einem persönlichen Token, `docs/index.html:3342 ff.` — ein zusätzliches
     Secret mit Schreibrecht ist keine Kleinigkeit und gehört vorher
     entschieden.) **Grund der Parkung:** Gewinn = **ein gesparter Fingertipp**
     (der Staleness-Wächter meldet den ausgefallenen Lauf ohnehin um 06:00),
     Risiko = ein Lauf **innerhalb der Sitzung** und damit
     **Populations-Verwässerung**. Bei n<100 ist das ein schlechter Tausch.
     **Diese Rechnung ändert sich**, falls die Cron-Entscheidung nach dem 21.08.
     **mehrere Startzeiten** bringt — dann neu bewerten, nicht die alte
     Ablehnung übernehmen.
   - **Auto-Evidence — abgelehnt, hart blockiert.** `daily.yml` klont **flach**;
     die Beweis-Sammlung liest die **volle** Report-Historie und bräche mit ihrer
     eigenen Wache ab. Reparatur wären **drei Eingriffe in `daily.yml`** für eine
     Datei, die **keine gemessene Zahl** beeinflusst. Evidence bleibt **manuell
     nach Bedarf** (`scripts/collect_in_session_evidence.py --live`, erprobt in
     #82).

   Belegketten zu beidem — gemessene Sitzungsfenster in UTC für Sommer, Winter
   und **beide** DST-Zwischenwochen, die drei Schleifen-Bremsen, der
   Klontiefen-Blocker — stehen im Archiv unter *„Selbstwartung Stufe 3 —
   Bewertung 08./09.08.2026, GEPARKT"*.

**P2 — der letzte offene Fahrplan-Punkt:**

4. **Invalidierungs-Abstand** — gleiches Muster wie der Zonen-Abstand (#70),
   dieselbe **neutrale** Farbe (kein Grün/Rot beim Risiko-Wert). Nichts
   begonnen.

**P3 — Hygiene-Backlog, vorgemerkt ohne Auftrag:**

4. ~~**Rückfallwerte in `notify.py` können still divergieren**~~ — **erledigt in
   #88** (08.08.): `scripts/repo_path.py` ist der eine Pfad-Baustein,
   `health_check` und `notify` melden jeden Rückfall jetzt **laut**, und
   `SCORE_REVIEW_BY` unterscheidet „nicht auffindbar" (Fehler) von „bewusst
   `None`" (Abschaltung). Belegkette im Archiv.

   **NACHFOLGER, neu und ehrlich gezählt:** der `sys.path`-Block stand
   **neunmal** in `scripts/`; #88 hat **zwei** davon abgelöst, **sieben**
   Eigenkopien stehen noch (`elliott_pipeline` · `evaluate` · `in_session` ·
   `mark_in_session_creation` · `collect_in_session_evidence` ·
   `mark_stale_market_records` · `source_timing_probe`). Sie sind **schon
   auseinandergelaufen**: `source_timing_probe` ohne Dubletten-Schutz,
   `mark_stale_market_records` nur `scripts/` statt beider Verzeichnisse (heute
   unschädlich — es importiert `config` nicht). Der Umbau ist **ein Einzeiler je
   Datei**, gehört aber in einen eigenen Auftrag, weil `elliott_pipeline.py` im
   **Messlauf-Pfad** liegt. `repo_path.py` führt die sieben namentlich, und ein
   Test hält die Liste an der Wirklichkeit fest.

4b. ~~**`eval_prices.yml` ohne `timeout-minutes`**~~ (Inventur-Fund C4) —
   **erledigt in #89** (08.08.): der einzige Workflow ohne Job-Deckel lief sonst
   im Hängefall bis zum GitHub-Default von **6 Stunden**. Wert **20 min**, aus
   echten Laufzeiten hergeleitet (Belegkette im Archiv). Damit haben **alle
   fünf** Workflows einen Deckel: ci 10 · staleness 5 · probe 10 · eval_prices
   20 · daily 30.

4c. ~~**`requests` nur transitiv über yfinance**~~ (Fund 1 der Selbstwartungs-
   Diagnose 08.08.) — **erledigt in #90**: die Sendeschicht **aller** ntfy-Pushes
   (`notify._post`) war in `requirements.txt` **nicht deklariert** und kam nur
   über yfinance mit, dessen Abhängigkeiten sich innerhalb `<0.3` bewegen dürfen
   (0.2.66 nutzt bereits `curl_cffi`). Wäre `requests` je herausgefallen, hätte
   **jeder** Push still sterben können — und die Meldung darüber hätte durch
   dieselbe kaputte Schicht gemusst. Jetzt `requests>=2.31,<3`; Auflösung
   nachweislich unverändert. Belegkette im Archiv.

5. **`forward_collection.market_regimes` baut die MultiIndex-Reduktion inline
   nach** (offener Nit aus #64), statt `_normalize_columns` zu importieren.
   Vorbestehend; liegt im **Sammlungs**-Pfad, Aufräumen dort braucht den Beweis,
   dass sich die Population nicht verschiebt.
6. **Namens-Überlappung `series_summary` / `_count_from_series`** (kosmetischer
   Nit aus #74, bewusst nicht umbenannt — Test-Churn in einem sonst additiven
   PR).

**P3-Nachtrag 14.12.2026 (neu, je mit Beleg, ohne Auftrag):**

7. **`market_calendar.sitzung_beendet` kennt kein Wochenende**
   (`scripts/market_calendar.py` Zeilen 171–190): vergleicht nur die
   Uhrzeit mit dem Sitzungsschluss, auch an Samstag/Sonntag. Gemeldet in
   #221, dort bewusst nicht angefasst.
8. **Eingabe `jahre` in `eval_prices.yml` wird nicht weitergereicht**
   (`.github/workflows/eval_prices.yml` Zeilen 22–25 definieren sie; der
   Aufruf `evaluate.py --kurse-holen` nutzt sie nicht). Wer beim Start eine
   andere Zahl eintippt, bekommt still trotzdem den Standard.
9. **Kalender kennt nur gemeinsame NYSE/Xetra-Schließtage**
   (`market_calendar.is_trading_day`, Zeilen 60–62: „kein gemeinsamer
   Voll-Schließtag"). Beispiel aus #221: US-Thanksgiving gilt als
   US-Handelstag. Die Edge-Messung (#222) umgeht das über fehlende Kurstage.
10. **Registry fehlen `SOURCE_COVERAGE_RING_MAX`, `_WINDOW_HOURS`,
    `_WINDOW_DAYS`** (`config.py` 289–294; in `docs/validation_registry.md`
    kein Treffer). Der Wächter meldet nur `SOURCE_COVERAGE_RING_MAX` (Fund
    „fehlende_registry"), die anderen beiden nicht. Registry = geschützte
    Zone, Easy mergt. Termin: Wiedervorlage Fenster-Schwellen 04.01.2027.
11. **`auswertung_stichtage.py --out` schützt das Repo-Wurzelverzeichnis
    nicht** (`_pfad_verboten`, ~Zeile 424: verboten sind nur `data/` und
    `docs/`; ein Pfad direkt im Repo-Wurzelverzeichnis wird erlaubt).
12. **`tests/test_chart_vorschau.py` überspringt das ganze Modul, wenn kein
    US-Kandidat mit vollständigen Chart-Feldern vorhanden ist**
    (~Zeilen 425–436, `pytest.skip(..., allow_module_level=True)`). Folge:
    an solchen Tagen prüft dieser Test still nichts.
13. **Alte Branches:** am 14.12.2026 liegen **62 Branches** auf dem Remote
    (inkl. `main`, per GitHub-API gezählt) — der alte Satz unten („rund
    zwanzig") ist damit überholt. Ein Aufräum-Lauf ist möglich; Löschen
    bleibt Easys Entscheidung.
14. **Wächter-Fehlalarme:** 8 der Funde sind „Testdaten veraltet"-
    Fehlalarme (Befund 11.11.2026, Lauf #40; lokal am 14.12. weiter 8
    `testdaten_drift`-Funde). Fixer-PR B (Fehlalarme abstellen) ist
    **geparkt**. **→ ERLEDIGT 17.12.2026** (Eintrag „Wächter-Fehlalarme
    abgestellt", Abschnitt 8): 9 Funde → 1.
15. **Review-Wecker-Test wird bei verstrichenem Termin still rot**
    (`test_der_review_wecker_kennt_sein_datum_wieder`, Befund #224): er
    nutzt die echte Uhr und wird ab Montag 05.07.2027 wieder rot.
    Vorschlag aus #224 (nicht gebaut): bei überschrittenem Termin nur
    warnen statt rot.
16. **`mark_prevclose_entry_records.py` mit anderem `--date`** (Befund
    16.12.2026): mit `--date 2026-12-15` meldet der Probelauf richtig
    „0 neu markiert", mit `--date 2026-12-16` dagegen „85 neu markiert" —
    schon markierte Records würden mit neuem Datum erneut beschrieben.
    Ursache nicht untersucht. Bis dahin: den Befehl nur mit dem
    ursprünglichen Datum 2026-12-15 aufrufen.
    **→ KORRIGIERT UND BEHOBEN 17.12.2026:** Die Zahl 85 war ein Artefakt
    — Claudes Klon war in dem Moment nur 50 Commits tief, der Replay sah
    nur einen Teil der Historie. Auf voller Historie hätte ein anderes
    Datum **alle** Marker umgeschrieben (101). Beide Ursachen sind
    behoben, s. Abschnitt 8, Eintrag „Marker-Skript robust".

**Aufräum-Schuld, klein aber real:** auf dem Remote liegen rund **zwanzig alte
Feature-Zweige** aus längst gemergten PRs (darunter `claude/wiederhol-abruf` zum
**geschlossenen** PR #76). **Der Git-Proxy dieser Umgebung weist Lösch-Pushes
mit HTTP 403 ab** — mehrfach erprobt, zuletzt am 08.08.; am iPhone ist es je ein
Fingertipp. Nichts hängt daran.

**Push-Paket spätere Stufen (geparkt):** die **Invalidierungs-Riss-Pushes** bleiben
bewusst **weg** (Rauschen); erst wieder aufgreifen, wenn Easy es ausdrücklich will.

**GEPARKT (mit Datum):**

> **Lit-Check-Liste damit LEER.** Beide aus dem Literatur-Abgleich geparkten Punkte
> sind gebaut: **Punkt a (Konfluenz-Marker)** = #30, **Punkt b (W5→A-Nachprüfung)** =
> dieser PR. Kein offener Lit-Check-Punkt mehr.

- **KI-Agent** — Easy 23.07.: **weglassen**. Zuschnitts-Optionen für später
  notieren: (a) reiner Kommentator je Karte, (b) Research-Digest-Lauf, (c)
  Chat-Q&A über den Report. Keine Score-Beeinflussung.
- **Universum-Option B (Screener)** — nur mit **`source`-Markierung** UND
  **Populations-Ausschluss** (wie Watchlist: Screener-Ticker dürfen nie in die
  n ≥ 100-Population).
- **Score v1** — echte Kalibrierung, **erst nach** Validierungsbefund.
- **Robustere W5-Ext-Formel** — 2 bekannte Degenerierer (kurze Netto-Strecke
  P0→P3 drückt die Ext unter die Basis; Frontend blendet sie dann ehrlich aus,
  siehe `test_schema` W4-Kommentar).
- **Score-Smoothing** — erst nach Validierungsbefund.
- **29.09.2026 — Explorative Verlängerungs-Auswertung der 53 „gereift ·
  neutral"-Fälle** (20/30 statt 10 Handelstage, #156; Wiedervorlage-Satz
  ergänzt in #157) — **GEPARKT (Easy-Entscheid)**. Diagnose (read-only)
  ergab: (1) technisch machbar, alle 53
  innerhalb des 2-Jahres-Fensters (`first_seen` 22.07.–09.09.2026); (2)
  Abdeckung partiell — 7/53 haben noch keine 20, 17/53 noch keine 30
  Handelstage seit Entry (jüngster Fall S92.DE erst 14); (3) Aufwand
  **MITTEL**, weil ein neuer, begrenzter Live-Fetch nötig wäre — die
  Backfill-Vorbilder (`backfill_r_multiple.py`, #150) rechnen beide rein
  offline mit dem bereits eingefrorenen 10-Bar-`price_path`, keines von
  beiden holt neue Kurse nach; (4) **Selektionsverzerrung**: die 53 sind
  bereits durch Nichttreffen vorselektiert (keine Bewegung in 10 Tagen) —
  ein Ergebnis wäre keine allgemeine Fensterlängen-Aussage, sondern nur
  eine Aussage über das Schicksal bereits „stehengebliebener" Fälle; müsste
  bei Umsetzung explizit als „Exploration einer vorselektierten Teilgruppe"
  gekennzeichnet werden, nie mit einer echten Sensitivitätsprüfung (auf
  allen 169 Fällen) verwechselt werden. Empfohlene, aber NICHT gebaute
  Ausgabe: separate Datei (nicht `forward_collection.json`), expliziter
  `explorativ`-Marker, kein Eintrag in `FROZEN_FIELDS`/`validation_
  registry.md` selbst — höchstens ein Verweis dorthin. **Wiedervorlage:**
  zusammen mit dem Score-Review am **07.12.2026** erneut aufgreifen, falls
  dann gewünscht — kein eigenes, separates Datum.
- **29.09.2026 — Economic-Edge-Report** (score-neutrale, rein explorative
  Auswertung, #158) — **GEPARKT**. Idee: R-/MFE-/MAE-Kennzahlen aufgeschlüsselt
  nach Score-Quintil, Setup (W2/W4), CRV-Klasse (`<0`, `0–1`, `1–2`, `>2`),
  Ambiguität (1 Count / ≥2 Counts) und Marktregime — je Gruppe
  Trefferquote, mittleres und Median-R, Profit Factor, MFE, MAE, Anteil
  ≥+1R und ≥+2R. Fließt **nichts** in den Score. Begründung fürs Parken:
  bei aktuell ~133 auswertbaren Fällen werden die Untergruppen zu klein —
  Präzedenz `volumen_w3_zu_w1` (`data/evaluation/ergebnis.json`): die
  beiden Gruppen `< 1`/`≥ 1` haben 15 bzw. 17 Fälle, beide unter der
  eigenen Schwelle `SECONDARY_MIN_N = 30` (`scripts/evaluate.py`) und
  entsprechend mit `"zu wenige Fälle"` markiert statt einer Quote — bei
  noch feinerer Aufschlüsselung (5 Dimensionen gleichzeitig) wäre das
  Muster nur verschärft. **WIEDERVORLAGE:** Score-Review 07.12.2026, dann
  mit größerer Fallzahl neu bewerten.
  **08.10.2026 — Auswertungsrahmen (VORSCHLAG, Easy-Entscheid steht
  aus)** (#169)**:** falls/wenn dieser Report bei größerer Fallzahl umgesetzt wird,
  Vorschlag für den methodischen Rahmen, bevor Ergebnisse angesehen
  werden:
  1. **Raster der Aufteilungen vorab ausschreiben**, bevor irgendein
     Ergebnis angesehen wird (Score-Quintil, Setup W2/W4, CRV-Klasse,
     Ambiguität, Marktregime — exakt wie oben benannt, keine Dimension
     nachträglich hinzufügen oder weglassen, nachdem erste Zahlen
     bekannt sind).
  2. **Anzahl der tatsächlich gerechneten Auswertungen mitzählen und im
     Bericht nennen** (z. B. „5 Dimensionen × X Gruppen = Y Zellen").
  3. **Korrektur der Familie über False Discovery Rate
     (Benjamini-Hochberg)** für diese explorativen Zellen — die
     **Primärkriterien (Trefferquote/AUC) bleiben unverändert bei Holm**
     (s. „Wann Erfolg als BELEGT gilt" oben); FDR gilt ausschließlich für
     diesen sekundären, explorativen Rahmen, keine Vermischung der
     beiden Korrekturverfahren.
  4. **Zellen unter `SECONDARY_MIN_N = 30` nicht interpretieren** —
     weiterhin nur `"zu wenige Fälle"` ausweisen, wie bisher.
  5. **Alles als explorativ markieren**, keine Bestätigungs-Sprache.
  6. **Eine Bestätigung gilt nur über eine neue, VORAB festgelegte
     Hypothese auf ausschließlich künftigen Daten** — nie auf denselben
     Fällen, die den Rahmen inspiriert haben.
  **Ergänzung 08.10.2026:** Setup-Typ (W2/W4) wird als
  **Pflicht-Stratifizierung** behandelt, nicht nur als eine von fünf
  gleichrangigen Dimensionen — weil die Typ-Decken den Score-Vergleich
  dominieren (s. explorative Score-Beobachtungen unten).
  Nichts davon ist bereits entschieden oder umgesetzt — reiner
  Methodik-Vorschlag für die spätere Easy-Entscheidung, keine
  Registry-Änderung.
- **29.09.2026 — Regime-Analyse** (R-Werte nach Marktregime `risk_on` /
  `risk_off` / `neutral`, #158) — **GEPARKT**. Gleiche Begründung wie beim
  Economic-Edge-Report: bei ~133 auswertbaren Fällen sind die
  Regime-Untergruppen zu klein für eine belastbare Aufschlüsselung
  (dieselbe `SECONDARY_MIN_N = 30`-Schwelle, dasselbe
  `volumen_w3_zu_w1`-Präzedenzmuster). **WIEDERVORLAGE:** Score-Review
  07.12.2026, dann mit größerer Fallzahl neu bewerten.
- **03.10.2026 — Datenquellen-Konsistenzprüfung (OHLC→Pivot→Ranking)**
  (#160) — **GEPARKT**. Zurückgestellt, weil Fallback-Daten (Twelve-Data/
  Alpha-Vantage) bisher nie in einen tatsächlichen Kandidaten eingeflossen
  sind (Diagnose 26.09.2026, Wächter-Klasse `fremde_datenquelle`, #151).
  **WIEDERVORLAGE:** sobald der Wächter `fremde_datenquelle` erstmals
  anschlägt, spätestens Score-Review 07.12.2026.
  **26.10.2026 — Auslöser erfüllt seit 22.10.2026** (`fremde_datenquelle`
  hat seitdem mehrfach angeschlagen); gleichzeitig legt PR
  #202 das Provenienz-Feld `data_source` in neuen
  `forward_collection`-Records an (s. `docs/validation_registry.md`,
  26.10.2026) — die hier GEPARKTE Konsistenzprüfung kann die Auswertung
  damit künftig Fallback-sourced von yfinance-Records trennen, sobald sie
  gebaut wird. Bleibt GEPARKT bis zum Score-Review.
- **03.10.2026 — Kein Backfill für `mfe_high_10d`/`mae_low_10d`** (Feature
  #150, dieser GEPARKT-Eintrag #160) — **GEPARKT**. Bewusst nicht gebaut, jederzeit nachholbar, weil das
  2-Jahres-Datenfenster die Tages-High/Low weiterhin liefert.
  **WIEDERVORLAGE:** 07.12.2026.
- **03.10.2026 — GEPARKT, Easy-Entscheid: Stale-Markierung auf
  Sitzungs-Basis** (#162). Befund:
  `mark_stale_market_records.py`/`rueckstaende_je_lauf` bleibt BEWUSST
  beim Kalendertag-Anker (historische Markierung, darf sich nicht
  rückwirkend ändern; Quellen: `tests/test_sammlungs_schutz.py`
  Kommentarblock vom 17.09.2026, `validation_registry.md` Zeilen um 1555).
  Diagnose: von 24 Replay-Treffern haben 8 sitzungsbewusst Lag 0
  (Fehlalarme: INTC, MO, PM am 29.09.; MSFT 30.09.; VLO, MPC, IT 01.10.;
  DELL 02.10. — DELL kommt auch am 25.09. vor, dieser bleibt; Identifikation
  immer nach Ticker UND Anlegedatum), 16 bleiben markiert, darunter alle 9
  DE-Fälle. Auswirkung: erst relevant, wenn ein `--live`-Lauf die
  Markierung setzt; die 20 unmarkierten Fälle sind noch nicht gereift,
  (a) und (b) heute nicht betroffen. **HARTE SPERRE:** kein `--live`-Lauf
  und keine offizielle Auswertung, bevor entschieden ist, was die
  Markierung künftig bedeuten soll. Optionen: (1) parallele
  sitzungsbewusste Funktion mit eigener Liste, alte Regel unangetastet,
  (2) alte Regel bewusst aufheben, (3) unverändert lassen. Nicht empfohlen:
  Schwelle auf 2 anheben (würde echte DE-Rückstände verwerfen) und
  automatisches Nachziehen der Testliste. **WIEDERVORLAGE:** vor dem
  nächsten `--live`-Lauf, spätestens Score-Review 07.12.2026.
  **Aufgelöst 07.12.2026, siehe Eintrag „07.12.2026 — Easy-Entscheid:
  Stale-Sperre aufgelöst (#162, #212)" in Abschnitt 8.**
- **03.10.2026 — Synthetische Fixture-Tests für `finde_stale_records()`
  ergänzt** (#161, `tests/test_sammlungs_schutz.py`). Vier neue Tests mit
  handgebauter Mini-Historie (echter Treffer, Nicht-Treffer, Grenzfall
  Anfangsbestand, leere Eingabe) — die Funktion hatte bis dahin keine
  eigene Unit-Test-Abdeckung, nur den Replay gegen die echte Historie.
  Zwei Mutationsproben bestätigt. Reine Testdatei-Änderung, keine
  Produktionslogik, `ERWARTETE_REPLAY_TREFFER` unangetastet.
- **03.10.2026 — Replay-Test `test_der_replay_findet_die_bekannten_faelle`
  am Stichtag `2026-10-03T00:00:00Z` eingefroren** (`tests/
  test_sammlungs_schutz.py::REPLAY_STICHTAG_UTC`, #163).
  `ERWARTETE_REPLAY_TREFFER` musste bisher 5× von Hand nachgezogen werden
  (#141/#145/#147/#155/#159) — strukturell garantiert (Ein-Tage-Versatz ×
  `ab_lag=1`, s. Diagnose 03.10.2026), nicht durch Bugs. Treffer vor dem
  Stichtag bleiben strikt geschützt (Gleichheit), Treffer danach lassen CI
  nicht mehr rot werden, bleiben aber über eine `warnings.warn`-Meldung
  sichtbar. Reine Test-Änderung; `rueckstaende_je_lauf()`, `finde_stale_
  records()`, `mark_stale_market_records.py`, `ERWARTETE_MARKIERUNGEN` und
  die Kalendertag-Anker-Regel vom 17.09. unangetastet. Hängt am geparkten
  Stale-Markierungs-Entscheid direkt oberhalb (HARTE SPERRE) — derselbe
  Easy-Entscheid (Optionen 1–3) klärt auch, ob/wie dieser Stichtag künftig
  fortgeschrieben wird. **WIEDERVORLAGE:** zusammen mit dem Stale-
  Markierungs-Entscheid, spätestens Score-Review 07.12.2026.
- **03.10.2026 — Robustheits-Hinweis, explorativ, keine Änderung der
  Primärauswertung** (#164). ANLASS: die präregistrierte
  n=101-Auswertung (#121, 06.09.2026, `data/evaluation/ergebnis.json`,
  AUC 0,647, CI [0,5138; 0,7685]) behandelt Episoden als unabhängig.
  Diagnose (zwei read-only-Stränge, 03.10.2026):

  **Resampling-Einheit in `evaluate.py` ist durchgängig der Einzelfall**
  (ein Record/eine Episode, `_Case`, `build_population()` Zeilen 120–151):
  Bootstrap-AUC-CI zieht einzelne Fälle (`auc_test` Zeile 359:
  `idx = [rng.randrange(n) for _ in range(n)]`, `n = len(cases)`), der
  Permutations-p-Wert mischt Labels global über alle Fälle (Zeilen
  368–375), und `benchmark_test` zieht pro Fall unabhängig einen
  zufälligen Einstiegstag (Zeilen 290–294). Holm (Zeilen 393–430, Aufruf
  Zeile 623) ist selbst kein Resampling, sondern passt nur die zwei
  p-Werte der Primär-Familie (`PRIMARY_KEYS`, Zeile 88) an — die
  Unabhängigkeits-Annahme liegt vollständig in den beiden Schritten davor.

  **Überlappungs-Kennzahlen** (n=101, rekonstruiert aus Commit `dd79b31`,
  `eval_counts()` bestätigt exakt `(133, 107, 101)`): bis zu 52 gleichzeitig
  aktive Episoden an einem Tag (US+DE gepoolt), 21 von 71 Tickern mit ≥2
  Episoden (51 von 101 Fällen betroffen), bis zu 10 von 10 Handelstagen
  Fensterüberlappung bei mehrfachen Episoden desselben Tickers (z. B.
  ADS.DE, EVK.DE, KKR, MTX.DE). Heute (a, n=133): 31 von 87 Tickern mit ≥2
  Episoden (77 von 133 Fällen), gleiches Maximum 52.

  **Σu_i (Mittelwert von 1/c_t über das 10-Tage-Fenster) ist AUSDRÜCKLICH
  ein grobes Worst-Case-Maß, NICHT eine effektive Stichprobengröße im
  strengen Sinn** — es zählt gleichzeitig aktive Fälle verschiedener
  Ticker als vollständig redundant, was die Fensterüberlappung allein
  nicht rechtfertigt. Werte: n=101 → Σu_i 3,2 (gepoolt US+DE) / 6,4 (nur
  selber Markt); heute n=133 → 4,5 / 9,0.

  **Tag-Block-Bootstrap** (Block = Entry-Kalendertag, 23 Blöcke, 10.000
  Ziehungen, 5 Seeds, CI-Niveau 0,975): Untergrenze stabil **0,5192–0,5216**
  — leicht ÜBER der primären Untergrenze 0,5138, nicht darunter (Punkt-
  schätzung unverändert 0,6470).

  **Ticker-Block-Bootstrap** (Block = Ticker, 71 Cluster bei n=101, 10.000
  Ziehungen, 5 Seeds, CI-Niveau 0,975): Untergrenze **fällt in ALLEN 5
  Seeds unter 0,5** (Bereich 0,4928–0,4964; Beispiel Seed 20260728:
  CI [0,4963; 0,7860]). Bei der heutigen Population (a, n=133, 87
  Ticker-Cluster, nur als Zusatzinfo) ebenfalls in allen 5 Seeds unter 0,5
  (Bereich 0,4879–0,4917). Unter dieser (konservativeren) Clusterbildung
  wäre die AUC-Signifikanz NICHT mehr gegeben — klar hervorgehoben, nicht
  geglättet.

  **Grenzen dieser explorativen Diagnose:** nur 23 Tag-Blöcke bzw. 71
  Ticker-Cluster — Block-Bootstrap-CIs sind bei so wenigen Clustern selbst
  unzuverlässig; die Trefferquote-Benchmark (`benchmark_test`) wurde NICHT
  blockweise getestet, nur die AUC; Fenster über die marktunabhängige
  `market_calendar.is_trading_day`-Kalenderfunktion angenähert, nicht über
  die ticker-genaue Preisreihen-Logik aus `_eligible_starts`.

  **Primärverdikt unverändert: NICHT BESTANDEN** (wegen Trefferquote,
  p=0,38 — die AUC allein reicht laut Registry-Regel nicht). Diese
  Diagnose ändert daran nichts; `evaluate.py`, `FROZEN_FIELDS` und
  `validation_registry.md` bleiben unangetastet. Eine Methodik-Änderung
  an `evaluate.py` (z. B. Block-Resampling als neue Primär-Methode) nur
  per eigener, datierter Entscheidung — nie rückwirkend auf #121.
  **WIEDERVORLAGE:** Score-Review 07.12.2026.
- **08.10.2026 — Cluster-Sensitivität der AUC als neue Registry-Regel**
  (`docs/validation_registry.md`, Abschnitt „Regeln (nicht verhandelbar)",
  #166). Ab der nächsten offiziellen Auswertung nach
  #121 wird die AUC-Bootstrap-CI für Population (a) zusätzlich zur
  Primärrechnung per Tag-Block- UND Ticker-Block-Bootstrap berechnet
  (NUR (a), nicht (b); 10.000 Ziehungen, CI-Niveau 0,975, Seeds
  20260728/1/42/7/999), genau vier Untergrenzen einzeln berichtet:
  primär (a), Tag-Block (a), Ticker-Block (a), primär (b).
  Erfolgsdefinition und Verdikt vom 06.09.2026 unverändert — reine
  Doku-Zusage, noch kein Code (Population auf (a) präzisiert,
  Transparenz-Hinweis ergänzt — die Regel wurde in Kenntnis der
  #121-Ergebnisse aufgestellt und kann die nächste Auswertung nur
  erschweren, nie erleichtern). **WIEDERVORLAGE:** Skript
  (nicht `evaluate.py`) + festnagelnder Test als eigener Folgeauftrag,
  muss **vor** der nächsten offiziellen Auswertung fertig sein,
  spätestens Score-Review 07.12.2026 — der Auswertungsbericht des
  Skripts weist die Cluster-Anzahl direkt neben jeder Untergrenze aus und
  trennt AUC-Zahlen deutlich von den Trefferquote-Zahlen.
- **08.10.2026 — Skript für die Cluster-Sensitivität vorhanden**
  (`scripts/evaluate_cluster_sensitivity.py`, #167) —
  **WIEDERVORLAGE oben damit erfüllt.** Nur lesend (importiert `evaluate.
  build_population`/`auc`/`_quantil` und `filter_sensitivity_sammlung.
  filtere()`, keine eigene Neu-Implementierung dieser Logik), läuft nie im
  Tageslauf, schreibt nie in Sammlung/Report/Registry/`evaluate.py`
  (Ausgabe nur Konsole, optional `--out` mit Schutz gegen geschützte
  Projektpfade), verweigert unter `EVAL_MIN_N` wie `evaluate.py::run()`.
  Manuell auf der historischen n=101-Population (Commit `dd79b31`)
  ausgeführt: reproduziert die #164-Zahlen bei Seed 20260728 EXAKT
  (Tag-Block (a) [0,5216; 0,7576], Ticker-Block (a) [0,4963; 0,7860]) —
  keine Abweichung. Zusätzlich auf der heutigen Population (a, n=154)
  als Information gelaufen (nicht offiziell, nur zur Kenntnis). Zwei
  Mutationsproben bestätigt (Block=Ticker durch Block=Einzelfall ersetzt;
  Seed-Liste verändert — beide machen je einen Test rot), Datei danach
  byte-identisch wiederhergestellt. 17 neue Tests, volle Suite danach
  grün. **WIEDERVORLAGE:** keine mehr — Folgeauftrag erledigt.
  **08.10.2026 — Begriffsklärung für den Bericht der nächsten
  offiziellen Auswertung** (#168)**:** der OFFIZIELLE primäre Wert ist die eine
  Zahl aus `evaluate.py`. Die „primär"-Zeilen je Seed im Skript
  `scripts/evaluate_cluster_sensitivity.py` sind ein Methodenvergleich
  auf derselben Population und KEIN zweiter offizieller Wert — dieser
  Hinweis steht bereits im Ausgabetext des Skripts selbst
  (`scripts/evaluate_cluster_sensitivity.py`, Funktion `bericht()`,
  Zeilen 200–205: „die 'primär (a)'/'primär (b)'-Zeilen hier sind eine
  Vergleichsrechnung … NICHT die offizielle Primärauswertung"), Skript
  dafür NICHT geändert. Im Auswertungsbericht beide getrennt benennen
  und nie als „primär" ohne diese Unterscheidung zitieren.
- **08.10.2026 — Explorative Score-Beobachtungen für das Score-Review
  (keine Änderung der Primärauswertung)** (#170)**.** Population n=101 (Commit
  `dd79b31`, wie #164), heutige Population (a, n=154) als Zusatzinfo.
  "Treffer" = `target_hit` (`scripts/evaluate.py:141`/`:148`), identisch
  zur Primärauswertung.

  **Terzile (n=101):**

  | Terzil | Score-Bereich | n | Treffer | Quote |
  |---|---|---|---|---|
  | 1 | 63,9–75,7 | 34 | 12 | 0,353 |
  | 2 | 75,7–77,5 | 33 | 12 | 0,364 |
  | 3 | 77,5–89,8 | 34 | 21 | 0,618 |

  Monoton steigend (gepoolt), aber getragen vom Sprung in Terzil 3.

  **Nach Setup-Typ getrennt (n=101):** Ende W4 (n=37) Terzile 0,333 /
  0,769 / 0,667 — **NICHT monoton** (Mitte am höchsten). Ende W2 (n=64)
  Terzile 0,238 / 0,318 / 0,524 — monoton. Heute (Zusatzinfo, n=154):
  Ende W4 (n=63) ebenfalls nicht monoton (0,476 / 0,333 / 0,667), Ende
  W2 (n=91) monoton (0,233 / 0,290 / 0,400).

  **Brier-Skill gegen konstante Basisquote (n=101):** Basisquote 0,4455.
  Isotone Regression: Brier=0,2036, Skill=0,176. Logistik: Brier=0,2314,
  Skill=0,063. **Die isotone Zahl ist IN-SAMPLE angepasst** (PAVA passt
  sich beliebig flexibel an dieselben Daten an, die sie bewertet) — kein
  Beleg für echte, out-of-sample Vorhersagekraft. CI per
  Ticker-Block-Bootstrap (71 Cluster, Methodik/Seeds wie #167): Seed
  20260728 [0,058; 0,401], übrige vier Seeds im selben Bereich
  (0,056–0,058 Untergrenze, 0,395–0,403 Obergrenze) — Untergrenze bleibt
  knapp über 0 in allen 5 Seeds, aber mit demselben In-Sample-Vorbehalt.

  **Wie viel der AUC kommt vom Setup-Typ (n=101)?** AUC voller Score
  0,6470 (Referenz). AUC NUR Setup-Typ als Wert: **0,6105** — der
  größte Teil der AUC stammt aus dem Typ-Unterschied allein, nicht aus
  einer Rang-Information innerhalb eines Typs. AUC innerhalb Ende W2
  (n=64): 0,5838, CI Seed 20260728 [0,386; 0,762] — breit, schließt 0,5
  nicht aus. AUC innerhalb Ende W4 (n=37): 0,6439 (fast identisch zur
  vollen AUC), CI Seed 20260728 [0,330; 0,890] — bei n=37 extrem breit,
  ebenfalls nicht von 0,5 zu unterscheiden. Heute (Zusatzinfo, n=154):
  AUC voller Score 0,6258, NUR Setup-Typ 0,5943, innerhalb Ende W2
  (n=91) 0,5984, innerhalb Ende W4 (n=63) 0,5842 — gleiches Muster,
  etwas schwächer.

  **Einschätzung:** der Score trägt innerhalb eines Typs möglicherweise
  etwas bei (Punktschätzer > 0,5 in beiden Untergruppen, beiden
  Zeitpunkten), aber bei n=37–91 je Gruppe sind die Konfidenzintervalle
  so breit, dass das NICHT von reinem Zufall zu unterscheiden ist —
  reine Beobachtung, keine Bestätigung. Risiko: kleine Gruppen
  (**n=37 für Ende W4** ist die fragilste Zahl in dieser Diagnose).
  Empfehlung für das Score-Review 07.12.2026: den Score primär als
  groben, richtungsgebenden Hinweis behandeln, NICHT als kalibrierte
  Wahrscheinlichkeit — vor allem nicht innerhalb Ende W4, wo die
  Terzil-Reihenfolge nicht monoton ist und die AUC-Untergrenze breit um
  0,5 streut.

  Rein explorativ, nichts gespeichert, nichts in die Primärauswertung
  übernommen; `evaluate.py`/`FROZEN_FIELDS`/Sammlung unangetastet.
  **WIEDERVORLAGE:** Score-Review 07.12.2026.
- **09.10.2026 — Easy-Entscheid (Weg B): Bot legt den Handover-Sync-PR
  an, der AUSSCHLIESSLICH neue Zeilen im Auto-PR-Index von
  `SESSION_HANDOVER.md` hinzufügt; Easy gibt den CI-Lauf per Tap frei und
  mergt selbst** (#171, Korrektur 10.10.2026 nach Experiment-Ergebnis)**.**
  **KEIN Auto-Merge, KEIN PAT, KEINE GitHub-App.** (Ursprüngliche
  Formulierung dieses Eintrags sprach noch von „Auto-Merge ausnahmsweise
  für Bot-PRs" — das war der zuerst angedachte Weg A, inzwischen durch
  Weg B ersetzt, s. Experiment-Ergebnis unten.) Alle übrigen
  Auto-Merge-Vorschläge bleiben abgelehnt — die archivierte Ablehnung
  „Auto-Merge grüner PRs — die Merge-Policy ist bewusst manuell; das ist
  keine Wartung, sondern Kontrollabgabe" (`SESSION_ARCHIVE.md:300-301`)
  bleibt unverändert gültig. `SESSION_ARCHIVE.md` selbst bleibt
  unangetastet.

  **Drei Entwurfsentscheidungen für den Bau:**
  1. Ein **eigener, markierter Block** trägt die Auto-PR-Index-Zeilen
     (Marker ANFANG/ENDE des AUTO-PR-INDEX-Blocks, s. Abschnitt
     „AUTO-PR-INDEX" oben). Die seit #153 nicht mehr geführte alte
     PR-Tabelle (Abschnitt „## 2. PR-INDEX #1–#153") und der restliche
     Fließtext bleiben **unberührt** — keine Reaktivierung, keine
     Vermischung mit Urteils-/Erzähltext.
  2. Der Wächter `erkenne_handover_luecke`
     (`scripts/proactive_watcher.py`) zählt diesen neuen Block als
     Abdeckung — eine dort per Bot-PR ergänzte Nummer gilt als
     „erwähnt", genau wie jede `#N`-Erwähnung irgendwo im Fließtext zählt
     (`_HANDOVER_PR_ERWAEHNUNG = re.compile(r"#(\d+)")`).
  3. Bot-PRs tragen das Titelpräfix `chore(handover-sync):` und werden
     vom Wächter **ausgenommen** (Autor-/Titel-Erkennung in
     `_main_pr_titel`, Begründung: s. Diagnose vom 08.10.2026 zur
     Schleifen-Frage — ohne Ausnahme würde der eigene Merge-Commit des
     Bot-PRs vom bestehenden Regex genauso erfasst wie jeder menschliche
     PR und am Folgetag fälschlich als Lücke gemeldet). Sie **werden von
     Easy per Squash gemergt, nach manueller CI-Freigabe** — kein
     Self-Merge durch den Bot, an keiner Stelle im Code.

     **WICHTIG FÜR EASY, belegt (Test
     `test_handover_sync_bot_pr_braucht_squash_sonst_fehlalarm`,
     `tests/test_proactive_watcher.py`):** „Squash" ist hier keine
     Stilfrage, sondern Voraussetzung. Der Ausschluss prüft den
     Commit-Subject-Text auf das Präfix `chore(handover-sync):` — das
     steht nur im **Squash**-Commit (Subject = PR-Titel). Ein **normaler
     Merge-Commit** heißt stattdessen `"Merge pull request #N from
     .../handover-sync/auto-pr-index"`, trägt das Präfix NICHT und wird
     NICHT ausgenommen. Folge, falls versehentlich normal statt Squash
     gemergt wird: der Wächter meldet die eigene Bot-PR-Nummer am
     nächsten Lauf als neue Lücke, der Handover-Sync-Bot legt dafür einen
     neuen PR an, dessen Merge (wieder nur bei Squash) die Lücke schließt
     — bei wiederholt normalem Merge entsteht so ein sich **nie von
     selbst beendendes** Ein-Zeilen-Nachziehen, keine echte Endlosschleife
     (die Suite wächst nicht unkontrolliert), aber dauerhafter, unnötiger
     Bot-Verkehr. **Bitte beim Mergen eines `chore(handover-sync):`-PRs
     immer „Squash and merge" wählen, nie „Create a merge commit".**

  **EXPERIMENT-ERGEBNIS (Wegwerf-Workflow
  `.github/workflows/diagnose_bot_pr_ci.yml`, PR #171, CI-Läufe #446 auf
  PR #172 und #447 auf PR #173):** Ein mit dem Standard-`GITHUB_TOKEN`
  angelegter PR bekommt den Pflicht-Check `CI / test` zwar angelegt, der
  Lauf wartet aber auf manuelle Freigabe — Annotation wörtlich: *"This
  workflow run required approval but was not approved before it
  expired."* Eine Lockerung der Fork-Freigabe-Regel half nicht (#447) und
  wurde zurückgenommen. **Das ist die Freigabe-Pflicht, nicht eine
  Rekursionssperre des `GITHUB_TOKEN`** — Weg A (natives Auto-Merge) war
  damit nicht gangbar, ohne diese Repo-Einstellung dauerhaft zu lockern
  (abgelehnt); Weg B umgeht das Problem, indem ohnehin kein Auto-Merge
  gebraucht wird.

  **RULESET „Main" (ID 19583923, Diagnose 10.10.2026):** `test` ist dort
  als `required_status_checks`-Kontext konfiguriert, aber
  `enforcement: "disabled"` — der Check ist aktuell **nicht erzwungen**.
  Eine klassische Branch-Protection-Regel zusätzlich zum Ruleset ist mit
  diesem Token nicht einsehbar (`403`) — hier nicht geraten. **Folge:**
  Die Mergbarkeit hängt aktuell nicht am CI-Lauf; Easy wartet trotzdem
  bewusst auf Grün, bevor gemergt wird. Das **Einschalten** dieses
  Rulesets ist **nicht** Teil dieses Baus (eigene Diagnose später, wegen
  Wirkung auf Codes Self-Merges). *(überholt: Ruleset bleibt aus — Entscheid 14.11.2026, Abschnitt 8)*
- **10./11.10.2026 — Sekundäre Erfolgsregel „nicht invalidiert" (Easy-
  Entscheid, Variante B, #176).** Zusätzlich zur Primärwertung (UNANGETASTET):
  Zone erreicht, Extension erreicht und gereift-neutral zählen positiv;
  nur invalidiert zählt negativ. Volle Begründung, Transparenz-Klausel
  und erste Zahlen in `docs/validation_registry.md`, Abschnitt „Regeln
  (nicht verhandelbar)" (neuer Eintrag direkt unter der
  Cluster-Sensitivitäts-Regel #166).

  **Skript:** `scripts/evaluate_nicht_invalidiert.py` — rein lesend,
  schreibt nie ins Repo, läuft NUR auf Anfrage (nie automatisch, analog
  #167), kein Eintrag in `.github/workflows/`. Start:
  `python scripts/evaluate_nicht_invalidiert.py` (optional `--kurse
  data/eval_prices.json` für den Zufalls-Baseline-Vergleich — ohne diese
  Datei, z. B. vor einem `eval_prices.yml`-Lauf, meldet das Skript die
  Baseline als „nicht durchführbar" und zeigt trotzdem die rohen Quoten).

  **HARTE SPERRE aus PR #162 unberührt:** kein `--live`-Lauf von
  `mark_stale_market_records.py`, keine offizielle Auswertung unter
  dessen Markierung — dieses Skript liest nur, die 8/24-Fehlalarm-Frage
  (#162) ist für diese Zahl ohnehin folgenlos (kein Record trägt aktuell
  `stale_market_suspect` aus diesem Kandidatenkreis, HARTE SPERRE
  verhindert das genau). **Aufgelöst 07.12.2026, siehe Eintrag
  „07.12.2026 — Easy-Entscheid: Stale-Sperre aufgelöst (#162, #212)" in
  Abschnitt 8.**

- **11.10.2026 — Verlustbild ergänzt (Easy-Entscheid, Variante A, #177).**
  Dasselbe Skript (`scripts/evaluate_nicht_invalidiert.py`) zeigt jetzt
  zusätzlich die Kehrseite der 79,0-%-Quote: Gesamt-Verlustbild
  (invalidiert ODER neutral-im-Minus), Verlustbild der 63 neutralen
  Fälle (nach `r_erreicht_basis`, Setup-Typ-Stratifizierung), eine
  Close-basierte Gap-Messung bei den 33 Invalidierten, und die
  Stopp-gerissen-Quote als reines Baseline-Komplement (keine neue
  Simulation). Volle Zahlen + die Korrektur der 06.09.2026-vs-heute-
  Vergleichsformulierung in `docs/validation_registry.md`.

  **KORREKTUR gefunden (nicht übersehen):** `data/eval_prices.json` war
  entgegen einer früheren Aussage **nicht** per `.gitignore` geschützt —
  nachgezogen (`eval_prices_snapshot.json` ebenfalls).

  **Teil-0-Diagnose:** `evaluate.py --kurse-holen` holt NUR Kurse und
  endet sofort danach (erreicht `run()`/`--out` nie) — bestätigt harmlos.
  Ein Versuch in dieser Sitzung scheiterte (0 von 132 Tickern, Proxy
  blockiert Yahoo Finance mit `403`) — kein Retry, wie vorgegeben; die
  leere Datei wurde verworfen, nicht committet.

  **WIEDERVORLAGE:** Score-Review 07.12.2026 (unverändert, kein neues
  Datum).
- **11.10.2026 — Zufalls-Baseline im Runner (Easy-Entscheid, Variante A,
  #178).** Neuer, rein manueller Workflow
  `.github/workflows/eval_nicht_invalidiert.yml`: holt die Kursbasis
  UND lässt `scripts/evaluate_nicht_invalidiert.py` im selben
  GitHub-Runner-Lauf laufen (der Runner erreicht Yahoo Finance direkt,
  anders als diese Code-Sitzung). Ergebnis **ausschließlich** im
  Job-Summary — kein Commit, kein Artefakt-Umweg, kein Merge-/PR-Aufruf.
  **Start:** Actions → „Zufalls-Baseline für 'nicht invalidiert'
  (manuell)" → Run workflow.

  **Diagnose vorab (Details im PR-Text #178):** `--kurse-holen` bestätigt
  harmlos; `.gitignore`-Ergänzung aus #177 schwächt die
  Selbstprüfung NICHT ab (ignorierte Dateien fehlen in
  `git status --porcelain` ohnehin standardmäßig); Kursdatei-Pfad
  (`data/eval_prices.json`, Default beider Skripte) passt zusammen,
  kein Widerspruch. **Korrektur gefunden:** PR #177 hatte „38 Tests (23
  neu)" geschrieben — richtig ist **15 neu** (23 waren der Stand VOR
  #177, aus #176); 38 gesamt und die Suiten-Summe (1738→1753) stimmen,
  nur die „neu"-Zahl war falsch benannt.

  **Fragile Annahme, offen bis zum ersten echten Lauf:** ob der
  GitHub-Runner Yahoo Finance tatsächlich erreicht, ist ungeprüft —
  bei Fehlschlag bleibt der Lauf grün mit einer klaren
  „Kursbasis fehlt"-Zeile, kein zweiter Versuch.

  **WIEDERVORLAGE:** Score-Review 07.12.2026 (unverändert).

- **11.10.2026 — Cluster-Sensitivität für die sekundäre Erfolgsregel
  (Easy-Entscheid, Variante A, #180).** Anlass: Stopp-gerissen-Quote 21,0 %
  gegen Zufalls-Mittel 15,2 % (Lauf 38149306463); 24/33 Invalidierungen
  teilen sich einen Kalendertag, 32/33 eine ISO-Woche, 38/103 Tickern
  haben mehrere Kandidaten — die Fälle sind NICHT unabhängig.
  `scripts/evaluate_nicht_invalidiert.py` bekommt eine zweite Sicht auf
  dieselbe Differenz (beobachtet minus Zufall): Block-Bootstrap nach
  Tag und nach Ticker, analog Registry-Regel #166/#167
  (`evaluate_cluster_sensitivity._bloecke` WIEDERVERWENDET für die
  Blockbildung, Bootstrap-Statistik NEU — eine AUC auf Scores lässt
  sich nicht direkt auf eine Quoten-Differenz übertragen). NUR Zelle
  "gesamt", dieselben 5 Seeds/10.000 Ziehungen/0,975-Niveau wie
  #166/#167. Ausgabe zeigt je Blockart und Seed das Konfidenzintervall
  und "Intervall schließt 0 ein: ja/nein" — **kein Verdikt, keine
  Entscheidung.** `scripts/evaluate.py` UNANGETASTET (SHA-gepinnt),
  keine Workflow-Änderung nötig: Laufzeit-Messung dieses PRs (n=157,
  2 Blockarten × 5 Seeds × 10.000 Ziehungen) ca. 13 s, weit innerhalb
  der 25-Minuten-Grenze von `eval_nicht_invalidiert.yml`. 11 neue Tests
  (2 davon Mutationsproben: Blockbildung entfernt, Seed ignoriert),
  SHA256-Pin und "kein Schreiben nach `data/`" erneut geprüft.

  **Registry-Eintrag:** eigener datierter Abschnitt mit
  Transparenz-Klausel direkt nach dem #176/#177-Eintrag in
  `docs/validation_registry.md`.

  **Merge-Hinweis:** Registry-Regel = MANUAL (ändert eine bestehende
  Bewertungsregel, kein reiner Workflow-Zusatz wie #178) — bewusst KEIN
  Self-Merge, Draft-PR wartet auf Easy.

  **KORREKTUR 11.10.2026 (zur eigenen früheren Meldung hier):** Die
  vorige Zeile nannte dies eine Pflegelücke — das war ungenau. **#179**
  ist die Self-Merge-Ausnahme für Workflow-PRs (Easy-Entscheid
  11.10.2026), inhaltlich belegt im Abschnitt „Merge-Policy & QS-Kette"
  (dort stand bisher nur das Datum, nicht die Nummer) — hiermit
  nachgetragen, keine offene Lücke.

  **WIEDERVORLAGE:** 07.12.2026 (zusammen mit dem Score-Review oben).

- **11.10.2026 — Erste echte Zahlen nach #180 + Score-Terzil-Diagnose
  (NACHTRÄGLICH DEFINIERT, explorativ, kein Verdikt).** Reine
  Ergebnis-Nachträge, kein Code-/Logik-Eingriff; Zahlen aus den
  genannten Läufen, nicht aus dem Gedächtnis.

  **a) Zufalls-Baseline (Workflow-Lauf `38149306463`, nach dem Merge von
  #179, 132 von 132 Tickern mit Kursen):** Stopp-gerissen-Quote
  beobachtet 21,0 % gegen Zufalls-Mittel 15,2 % (5.–95. Perzentil
  12,1–18,5 %); „nicht invalidiert" 79,0 % gegen Zufalls-Mittel 84,8 %;
  Ende W2 80,6 % gegen 88,7 %, Ende W4 76,6 % gegen 79,1 %.

  **b) Cluster-Sensitivität nach #180 (Workflow-Lauf `38160404856`, nach
  dem Merge von #180, Head-Commit `50bf39c`, ebenfalls 132 von 132
  Tickern):** Differenz (beobachtete Stopp-gerissen-Quote minus
  Zufalls-Quote) 5,8 Prozentpunkte. Tag-Blöcke (37 Cluster) und
  Ticker-Blöcke (103 Cluster), je 5 Seeds: **„Intervall schließt 0 ein:
  ja" in allen 20 Zeilen** (Tag-Blöcke CI ca. −1,3 bis +13,4
  Prozentpunkte über die Seeds, Ticker-Blöcke ca. −1,9 bis +13,2
  Prozentpunkte) — unter der Cluster-Annahme ist die Differenz nicht
  von Zufall zu unterscheiden. **Kein Verdikt.**

  **c) Verlustbild (unverändert, aus dem #177-Eintrag/Registry
  übernommen, kein neuer Lauf):** 67 von 157 (42,7 %) invalidiert ODER
  neutral im Minus am Tag 10; 13 von 61 echten Beobachtungszonen-
  Treffern liegen am Tag 10 trotzdem unter dem Einstieg; Gap-Messung bei
  den 33 Invalidierten (Close-basiert) Median −1,77 %, größter
  Durchrutsch −48,98 %.

  **d) Score-Terzile und Verlustquote (Diagnose 11.10.2026, reine
  Lesung, kein PR, nichts im Repo gespeichert):** Population n=157
  (`evaluate.build_population`, Score-Feld `score_heuristic`). Oberstes
  Terzil gesamt (n=52): Gesamt-Verlustquote 36,5 % gegen unterstes
  Terzil (n=53) 52,8 %; Trefferquote 44,2 % gegen 28,3 %. Ende W2:
  22,6 % gegen 53,1 % — **nicht monoton** über die drei Terzile (Sprung
  erst zwischen Mitte und Oben). Ende W4: alle drei Zellen unter
  `SECONDARY_MIN_N=30` — nicht interpretiert. Tag-Block-Bootstrap (Seed
  20260728, 10.000 Ziehungen) der Verlustquoten-Differenz oberstes minus
  unterstes Terzil (gesamt): CI [−38,6; +3,6] Prozentpunkte — **schließt
  0 ein**. Filter „nur oberstes Terzil" ließe 52 von 157 Kandidaten
  übrig. **Korrektur zu einer älteren Zahl (#170, 08.10.2026):** die
  dort für Terzil 3 berichtete Trefferquote **0,618 (62 %) galt für
  n=101** (Sept.-Population, Commit `dd79b31`) — mit der heutigen,
  gewachsenen Population (n=157) sind es für das oberste Terzil **44 %**
  (Trefferquote, s. Absatz oben). Keine neue Aussage über den Score, nur dieselbe Zahl auf
  zwei verschiedenen Fallbasen — Verwechslungsgefahr, deshalb hier
  ausdrücklich gegenübergestellt.

  **e) Einordnung in einem Satz:** über alle vier Blöcke (a–d) ist die
  Richtung durchgehend konsistent (hoher Score/Kandidat schneidet besser
  ab), aber unter der jeweils geprüften Cluster-Annahme ist keine der
  Differenzen von Zufall zu unterscheiden — **kein Verdikt, Easy
  entscheidet.**

  **WIEDERVORLAGE:** 07.12.2026 (zusammen mit dem Score-Review oben).

- **12.10.2026 — Verlustbild im Validierung-Panel (Easy-Entscheid, Variante
  A, #182 — nach #181, reiner Handover-Nachzug).** Easys Sicht im Frontend
  (`docs/index.html`, `openValidierung()`) sichtbar gemacht: NUR
  „invalidiert" ist für ihn ein Verlust — Zone/Extension erreicht UND
  gereift-neutral zählen positiv. NACHTRÄGLICH definiert, erklärend,
  **kein Beleg**.

  **Diagnose vorab (Mini-Stopp, s. PR-Text #182):** der Auftragssatz „Die
  Primärzeile bleibt unverändert sichtbar" traf nicht zu — diese Zeile
  existierte im Frontend bisher **gar nicht** (nur in
  `data/evaluation/ergebnis.json`, die das Frontend nie lädt). Easy-
  Entscheid (Option A): `primaerzeileHtml()` neu ergänzt — fester Text
  „Offizielle Auswertung vom 06.09.2026 (eingefroren): 44,6 % bei n=101 —
  Erfolgs-Kriterien nicht erfüllt", unabhängig von `records`/`_val` immer
  angehängt (`primaerzeileHtml() + head + nerds`), **keine neue Datei, kein
  Fetch**.

  **Bau:** `verlustbildPopulation()` (dieselbe Regel wie
  `evaluate.build_population`: gereift, nicht per PRU-Guard ausgeschlossen,
  Score UND `target_hit` vorhanden) + `verlustbildEimer()` + 3-Eimer-Balken
  (`verlustbildHtml()`) zwischen R-Werten und den drei Kennzahlen-Kacheln.
  Vierter Fund (Diagnose 12.10.2026, selbst entdeckt, nicht versteckt):
  `episodeStatus()` zählt `ext_hit===1` ODER `target_hit===1` als Zone —
  ein realer Fall (MA, 2026-08-19, `ext_hit=1`/`target_hit=0`, keine
  Guard-Beteiligung) hätte dadurch 62 statt 61 Zone-Treffer ergeben, anders
  als `scripts/evaluate_nicht_invalidiert.py`s `hit`-Feld (= `target_hit`
  allein). Easy verlangt Übereinstimmung mit dem Skript — `verlustbildEimer`
  nutzt deshalb bewusst `target_hit` allein, nicht `episodeStatus()`.
  Schraffur des Minus-Anteils rein per CSS
  (`repeating-linear-gradient`), kein neues Bild/Icon. Kein Zufallsvergleich
  (braucht die Kursdatei, nicht im Repo). `n < 30`-Hinweis
  (`VERLUSTBILD_MIN_N`, = `SECONDARY_MIN_N` aus `evaluate_nicht_invalidiert.
  py`) für künftige, kleinere Teilmengen vorgesehen — bei n=157 aktuell ohne
  Wirkung.

  **Verbotene Wörter:** „Trefferquote"/„Erfolgsquote"/„bestanden"/
  „signifikant"/„Signifikanz" bleiben in `verlustbildHtml`/
  `verlustbildEimer`/`verlustbildPopulation` verboten (bestehende Tests aus
  #107/#123 nicht gelockert). Einzige, von Easy ausdrücklich genannte
  Ausnahme: „Erfolgs-Kriterien nicht erfüllt" in `primaerzeileHtml()` —
  Easys eigenes Beispiel, dort bewusst zugelassen.

  **Zahlen (heutiger Stand, n=157):** Zone/Extension 61, abgelaufen 63
  (davon 34 im Minus am Tag 10), invalidiert 33 — live gegen
  `scripts/evaluate_nicht_invalidiert.py` (`evaluate.build_population` +
  `neutrale_faelle`) gegengeprüft, nicht hartkodiert (dieselbe Lehre wie
  #107: die Sammlung wächst täglich weiter).

  **Tests:** 25 neue (`tests/test_verlustbild_anzeige.py`), davon 2
  Mutationsproben (invalidiert fälschlich als Zone gezählt — einmal als
  reiner Vergleich, einmal echt in Node gegen `verlustbildEimer()`
  ausgeführt). `tests/test_validierung_report_only_hinweis.py`: Stub für
  `verlustbildHtml` ergänzt (Konsumenten-Fund).

  **WIEDERVORLAGE:** 07.12.2026 (zusammen mit dem Score-Review oben).

  **NACHTRAG 12.10.2026 (Easy-Fund, Screenshot, iPhone, #183):**
  Legenden-Zeilen im Verlustbild liefen bei 360/390 px horizontal über
  (`.vbild` nutzte `.vsdist-rows`, deren 2-Spalten-Grid + `nowrap` für
  #107/#123s kürzere Texte passt, für #182s längere nicht) — eigene Klasse
  `.vbild-rows` (1-Spalte, Umbruch erlaubt) ergänzt, `.vsdist-rows` für
  #107/#123 unverändert; mit echtem Headless-Chromium bei 320/360/390/430 px
  nachgewiesen (`tests/test_verlustbild_viewport.py`), 10 neue Tests.

  **NACHTRAG 12.10.2026 (Easy-Fund, drei Punkte, #184):** "nachträglich"
  stand doppelt (Chip + Pflichttext) — jetzt genau einmal im Chip,
  Pflichttext gekürzt; Bucket "Zone/Extension erreicht" → "Ziel-Zone
  erreicht" umbenannt (zählt nur `target_hit`, nicht `ext_hit` — belegt:
  `episodeStatus()`s Regel ergäbe auf denselben 157 Fällen 62 statt 61,
  einziger Unterschied MA/2026-08-19) mit sichtbarer Abweichungs-Zeile zur
  Status-Verteilung; Fortschrittsbalken zeigt ab `evaluable >= eval_min_n`
  nur noch Text statt vollem Balken ("Schwelle von 100 … erreicht (157)").
  10 neue/angepasste Tests.

- **14.10.2026 — Marker „invertiertes Risiko bei Anlage" (Easy-Entscheid,
  Variante A, Diagnose-Folgeauftrag vom selben Tag).** Diagnose fand 11 von
  202 Records mit `entry_close <= invalidation_price` bei Anlage (8 davon in
  der Auswertungs-Population, 8 von 35 Invalidierten). Neues additives Feld
  `invertiertes_risiko_bei_anlage` (`scripts/invertiertes_risiko_anlage.py`,
  Backfill `scripts/mark_invertiertes_risiko_anlage.py --live`, bereits
  gelaufen auf genau die 11), zusätzliche „ohne markierte Fälle"-Zeile in
  `scripts/evaluate_nicht_invalidiert.py` (Stopp-Quote, Verlustbild,
  Cluster-Sensitivität — Kandidaten- und Zufallsseite auf derselben
  gefilterten Fallmenge). Registry-Eintrag mit Transparenzklausel
  (`docs/validation_registry.md`, 14.10.2026). Score, Ranking,
  Kandidaten-Auswahl, Primärwertung, `evaluate.py` (SHA256-Pin) und die
  Auswertungs-Population UNANGETASTET — additiv, zählungsneutral wie
  `in_session_creation`.

  **OFFENE PUNKTE aus diesem Auftrag (bewusst NICHT in diesem Schritt
  gelöst):**
  1. **Zählregel-Befund (Teil 0a der Diagnose):** eine vom Marker
     unabhängige Prüfung fand geometrisch unmögliche Zählungen (Pivot-Kind-
     Reihenfolge verkehrt bzw. W2 retraciert nicht statt die Bewegung
     fortzusetzen) bei BAC (aktueller Report, Top-5 Platz 1) sowie bei
     HD/QIA.DE/MNST/BAC (weitere Fälle in der Sammlung). **Reparatur der
     Zählregel selbst ist NICHT Teil dieses Auftrags** und eine eigene,
     separate Easy-Entscheidung.
  2. **Sensitivitätsregel 08.08.2026 gilt NICHT automatisch** für den neuen
     Marker — `filter_sensitivity_sammlung.MARKERS` ist ein hart codiertes
     Tupel, bewusst NICHT um diesen Marker ergänzt (hätte Rückwirkung auf
     die bestehende (b)-Sensitivitätsrechnung ohne eigene Entscheidung
     dazu). Die neue Zeile in `evaluate_nicht_invalidiert.py` hängt NICHT
     an diesem Mechanismus.
  3. **Tageslauf bewusst nicht berührt:** keine laufende Markierung neuer
     Records (analog `in_session.markiere_neue_records`) — jeder künftige
     Zuwachs an invertierten Fällen braucht bis auf Weiteres einen
     erneuten (idempotenten) Backfill-Lauf.

  **NACHTRAG 17.10.2026 (CI-Diagnose-Folgeauftrag, #188-Grün-Machen):**
  Punkt 3 ist eingetreten — zwei neue Treffer, `FME.DE@2026-10-15` und
  `JUN3.DE@2026-10-16`, sind seither im Tageslauf entstanden (beide DE,
  `entry_close <= invalidation_price` bei Anlage) und blieben bis heute
  unmarkiert. Zweiter Backfill gelaufen
  (`scripts/mark_invertiertes_risiko_anlage.py --live --marked-utc
  2026-10-17T00:00:00Z`, eigener Stempel, die 11 ursprünglichen NICHT
  umdatiert): **13 von 215** Records markiert. Population/`eval_counts`
  vor und nach dem Backfill **byte-identisch** (215/174/168) — belegt per
  `evaluate.build_population`-Diff. **Punkt 3 oben bleibt unverändert
  offen:** der Tageslauf markiert weiterhin nicht laufend — PR 2 der
  Zählregel-Sequenz (Filter `close <= invalidation_price` VOR der
  Aufnahme) wird die Zufuhr stoppen; bis dahin braucht jeder weitere
  Zuwachs einen erneuten, idempotenten Backfill-Lauf wie diesen.

  **WIEDERVORLAGE:** 07.12.2026, zusammen mit dem Score-Review (alle drei
  Punkte oben).

- **14.10.2026 — Zählregel: zwei neue K.o.-Regeln gegen geometrisch
  unmögliche Zählungen (Easy-Entscheid, PR 1 von 4, Diagnose-Folgeauftrag).**
  `scripts/rules.py`: `RULE_TREND_ORIGIN_KIND` (`kind(P0)` muss zur Richtung
  passen) + `RULE_W2_COUNTERTREND` (`P2 < P1` streng, normalisiert) — EINE
  Stelle (`_trend_consistency_violations`/`check_trend_consistency`),
  einheitlich in `validate_impulse`, `validate_partial_to_w4` und dem
  3-Punkte-Ende-W2-Pfad (`elliott_pipeline._eval_end_of_w2`). Wirkt dadurch
  automatisch auch im Wochen-/Monatsgrad (`_count_from_series`, dieselbe
  Funktion) und im Ambiguitäts-Ausweis v1/v2 — bewusst NICHT in der
  Watchlist-Strukturerkennung (`_classify_structure`/`_detect_correction`,
  kein Pivot-Kind-Zugriff, s. unten). Kein neuer Skip-Grund nötig:
  `classify_setup` liefert bei Verletzung bereits `None`, fällt auf den
  bestehenden `no_valid_count` zurück. Score/Ranking/`evaluate.py`
  (SHA256-Pin)/Auswertungs-Population UNANGETASTET. Registry-Eintrag mit
  Transparenzklausel (`docs/validation_registry.md`, 14.10.2026).

  **Befund/Zahlen:** BAC (Top-5 Platz 1) + 4 weitere Fälle der Sammlung —
  genau **5 von 202** Records verworfen (`HD@2026-07-28`,
  `QIA.DE@2026-07-28`, `MNST@2026-08-10`, `BAC@2026-09-18`,
  `BAC@2026-10-06`), **197 gültig**, 0 False Positives auf dem heutigen
  Bestand (fragile Annahme, ausgewiesen: keine Garantie für künftige,
  noch nicht beobachtete Muster).

  **Mini-Stopp-Befund (gemeldet, nicht gebaut):** die Watchlist-
  Strukturerkennung bleibt bewusst unverändert — ob die neue Regel dort
  auch greifen soll, ist eine eigene Entscheidung. Beide neuen Regeln
  hängen deshalb an derselben Opt-in-Bedingung (`kinds` übergeben), nicht
  nur die kind-abhängige.

  **STICHTAG — NACHTRAG 17.10.2026 (belegt):** Merge-Commit
  `59b6a6e340a675737e3ed6394649212f0df362de` (2026-10-14, 21:04:18+02:00 =
  19:04:18 UTC). Erster `daily.yml`-Lauf danach: **Run #153**
  (`id 38662394291`, `event: schedule`, `conclusion: success`), gestartet
  2026-10-15T00:51:26Z, erzeugte Commit `70b4412` (2026-10-15T00:53:58Z,
  `run_timestamp_utc 2026-10-15T00:51:53Z`) — das ist der Stichtag (voller
  Beleg inkl. BAC-Befund über 5 Reports: `docs/validation_registry.md`,
  14.10.2026-Eintrag, Nachtrag 17.10.).

  **BAC-Befund (belegt, nicht angenommen):** BAC steht seit `70b4412` in
  KEINEM der 5 geprüften Reports mehr in den US-Top-5/Ersatzbank (vorher,
  Lauf `29f1e79`, `run_timestamp_utc` 2026-10-14T01:23:21Z, noch
  vorhanden auf Platz 1, Score 88,17). Alle 3 geplanten
  `daily.yml`-Läufe seit dem Merge (`#153`/`#154`/`#155`) liefen grün,
  keine Warnungen, Kandidatenzahl je Markt konstant bei 8.

  **Folge-PRs (Sequenz-Regel, eigene Aufträge):** PR 2 — Filter
  `close <= invalidation_price` vor Aufnahme; PR 3 — Schatten-Score
  (additives Feld, nicht im Ranking); PR 4 — Sensitivitäts-/Stichtag-Skript
  für die Auswertung am 07.12.

  **WIEDERVORLAGE:** 07.12.2026 (zusammen mit dem Score-Review und den
  beiden offenen Punkten oben).

- **17.10.2026 — Filter `invalidated_at_creation` aktiv (Easy-Entscheid,
  PR 2 von 4, Diagnose-Folgeauftrag).** `scripts/elliott_pipeline.py::
  build_candidate`: neuer Skip-Grund `invalidated_at_creation` (Bedingung
  `close <= invalidation_price`, derselbe Operator wie der Marker aus PR
  #185) direkt nach dem `target_exceeded`/`target_ext_exceeded`-Block, NUR
  Markt-Pipeline (`exclude_invalidated_at_creation`, Default Markt an,
  Watchlist aus — dieselbe Parameter-Mechanik wie `exclude_target_reached`).
  Rang 6+/Ersatzbank rücken automatisch nach (kein Extra-Code nötig, die
  Sortierung läuft über dieselbe `candidates`-Liste). Fail-soft bei
  fehlendem/nicht-endlichem `close`/`invalidation_price` (Kandidat bleibt
  wie bisher) — über den echten `classify_setup`-Pfad nach Code-Lektüre
  nicht erreichbar, kein Mini-Stopp nötig. `docs/index.html`-RLABEL um
  `invalidated_at_creation: 'Invalidierung erreicht'` ergänzt (Lauf-Status-
  Chips sind generisch über `Object.keys(RLABEL)`, keine weitere Stelle
  nötig). Registry-Eintrag mit Transparenzklausel
  (`docs/validation_registry.md`, 17.10.2026, getrennt vom
  Zählregel-Stichtag/#186).

  **NACHTRAG 20.10.2026 (belegt, PR #190/#193, s. auch
  `docs/validation_registry.md`):** Merge-Commit `b5f13cf`
  (2026-10-18T15:29:50+02:00 = 13:29:50 UTC). Erster `daily.yml`-Lauf
  danach: **Run #156** (`id 39352453044`, `conclusion: success`),
  gestartet 2026-10-20T01:15:49Z, Commit `2a0f1a8`, `run_timestamp_utc`
  `2026-10-20T01:16:14Z`. **Das ist der Stichtag.** Kein Lauf zwischen
  #190s Merge (Sa) und diesem Di — `daily.yml` läuft nur an Handelstagen.
  Befund: `invalidated_at_creation` US **0**, DE **2**; DE-Ersatzbank
  Platz 8 `JUN3.DE` (58,46) durch `SIE.DE` (55,33) ersetzt — direkter
  Nachrücker-Beleg; `FME.DE`/`PBB.DE` in keinem der Läufe #155/#156 in
  Top-5/Ersatzbank. Beide Märkte 8/8 Kandidaten (≥ `min_candidates=3`),
  `health.status: warn` (Kursverzug, unabhängig vom Filter), Lauf grün.
  Genau 1 neuer Record seit dem Stichtag (`IT@US`, nicht invalidiert) —
  **keine** neue `entry_close <= invalidation_price`-Erscheinung;
  Marker-Stand unverändert bei 13.

  **Was Easy nach dem ersten Lauf in der App sieht:** die Lauf-Status-
  Ansicht zeigt einen neuen Chip „Invalidierung erreicht: N" je Markt
  (N=0 im Normalfall, solange kein frisch gescanntes Setup bereits
  invalidiert ankommt); Top-5/Ersatzbank können sich gegenüber dem
  Vorlauf verschieben, wenn ein zuvor gezählter Platz-6+-Kandidat jetzt
  herausfällt.

  **Score, Ranking, `SETUP_BASE_POINTS`, Zählregel (#186), Auswertung,
  `scripts/evaluate.py` (SHA256-Pin), eingefrorene Felder, Sammlung
  UNANGETASTET** — belegt per Test
  (`test_score_of_valid_candidate_unaffected_by_filter`) und voller Suite
  (1890 passed). Bestehende Records in `data/forward_collection.json`
  bleiben unverändert; die 13 bereits markierten
  `invertiertes_risiko_bei_anlage`-Records (PR #185/#189) erfüllen,
  einzeln geprüft, exakt das neue Kriterium (Gegentest, s. Registry).

  **Fragile Annahme (im PR-Text ausgewiesen):** wer bei einem künftigen
  Tageslauf auf Rang 6+ nachrückt, ist aus den gespeicherten Daten NICHT
  ableitbar (Rang 9+ wird nicht persistiert) — zeigt erst der nächste
  echte Lauf.

  **Offene Punkte (unverändert, NICHT Teil dieses PRs):** PR 3 — Schatten-
  Score (additives Feld, EINE Variante: Kappe des Invalidierungs-Bonus von
  10 % auf 20 %, NICHT im Ranking); PR 4 — Sensitivitäts-/Stichtag-Skript
  für die Auswertung am 07.12.

  **WIEDERVORLAGE:** 07.12.2026 (zusammen mit dem Score-Review und den
  übrigen offenen Punkten oben).

- **19.10.2026 — Karenzzeit für den Handover-Wächter/-Bot (Easy-Entscheid,
  Folgeauftrag zu #187/#190, PR #191).** `scripts/proactive_watcher.py`: neue Konstante
  `KARENZ_TAGE = 3` + geteilte Funktion `_main_pr_luecken` (injizierbares
  `jetzt`, Default echte UTC-Zeit) — eine main-PR-Nummer gilt nur als
  Lücke, wenn ihr Merge-Commit **älter als** `KARENZ_TAGE` ist (strikter
  Vergleich, Grenzfall GENAU 3 Tage bleibt geschützt). `erkenne_handover_
  luecke` (Wächter) UND `scripts/handover_sync.py::fehlende_pr_zeilen`
  (Bot) rufen jetzt DIESELBE Funktion auf (vorher zwei parallele Inline-
  Berechnungen über dieselbe `_main_pr_titel`-Quelle) — EXZELLENZ-
  Anforderung, dass beide exakt dieselbe Lücken-Menge sehen.

  **Begründung (Zusammenspiel mit der Arbeitsregel):** ein PR kann seine
  eigene Nummer erst NACH dem Anlegen im Handover nennen (nachgetragen im
  selben PR, wie hier) — ohne Karenz meldet sich dadurch praktisch jeder
  frisch gemergte PR selbst als Lücke und löst einen Bot-PR aus, den Easy
  wegklicken muss (Muster #187, #190). Die Karenzzeit gibt genug Zeit für
  den normalen Nachtrag, ist aber KEIN Dauer-Freifahrtschein: ein nach 3
  Tagen immer noch nicht erwähnter PR wird weiterhin gemeldet.

  **Bot-Workflow/Rechte UNANGETASTET** (keine `.yml`-Datei geändern, laut
  Auftrag) — `handover_sync.yml` ruft weiterhin nur `python scripts/
  handover_sync.py`. **Widerspruch gemeldet, NICHT behoben:** die engere
  Testauswahl in `handover_sync.yml` (`pytest tests/test_handover_sync.py
  tests/test_proactive_watcher.py`) nennt die neue Testdatei `tests/
  test_handover_karenzzeit.py` nicht namentlich — sie läuft aber in der
  vollen Suite (`ci.yml`/`maintenance.yml`, `pytest -q`) ohnehin mit; keine
  Lücke in der Abdeckung, nur keine explizite Nennung in diesem einen
  Workflow. Nicht behoben, da jede `.yml`-Änderung laut Auftrag außerhalb
  der Grenzen liegt.

  **Zahlen (echter Wächter-Lauf gegen `origin/main`, Stand 19.10.2026,
  ~19 Stunden nach Merge von #190):** vorher (ohne Karenz) meldet die
  Lücken-Erkennung `#190` als fehlend; nachher (mit Karenz) **kein Fund**
  — `#190` ist mit ca. 1 Tag 7 Std. Alter innerhalb der 3-Tage-Karenz
  geschützt. Score, Ranking, `scripts/evaluate.py` (SHA256-Pin), die
  Sammlung: unangetastet (dieser PR ändert nur `scripts/proactive_
  watcher.py`, `scripts/handover_sync.py`, Tests und dieses Handover).
  **Rückweg:** rein additiv und isoliert — ein kompletter PR-Revert genügt,
  keine Datenmigration nötig.

  **WIEDERVORLAGE:** 07.12.2026 — prüfen, ob 3 Tage Karenz in der Praxis
  reichen (zu kurz: weiterhin störende Bot-PRs; zu lang: echte Lücken
  bleiben zu lange unbemerkt).

- **23.10.2026 — Schatten-Score `score_shadow_inval_cap20` (Easy-Entscheid,
  PR 3 von 4, Diagnose-Folgeauftrag, PR #194).** Neues additives Feld auf künftigen Forward-Sammlung-
  Records (`scripts/forward_collection.py::_new_record`): derselbe
  Invalidierungs-Bonus-Deckel-Mechanismus wie der Live-Score, nur 10 % ->
  20 % Abstand verdoppelt, GLEICHE STEIGUNG (Höchstbonus 15 -> 30,
  `config.INVALIDATION_DISTANCE_SHADOW_CAP`/`_MAX_BONUS`). GENAU EINE
  Variante, NICHT im Ranking. Berechnet als reine Differenzrechnung
  (`score_heuristic` + Differenz des Invalidierungs-Bonus-Anteils) —
  `scripts/elliott_pipeline.py` hat KEINEN Diff, Live-Score/Ranking/
  `SETUP_BASE_POINTS`/Gewichte UNANGETASTET. Bei Anlage EINGEFROREN (wie
  `r_multiple`), kein Backfill, bestehende 223 Records byte-identisch.
  `scripts/evaluate.py` unverändert (SHA256 identisch zum Beleg bei #190).
  Registry-Eintrag mit Transparenzklausel + VORAB-FESTLEGUNG der
  Auswertung (`docs/validation_registry.md`, 23.10.2026) — Stichtag als
  Platzhalter, nach dem ersten Lauf NACH dem Merge belegt nachzutragen.

  **Was Easy nach dem ersten Lauf in der App sieht:** nichts Neues — das
  Feld ist rein intern auf der Sammlung, kein Chip, kein Frontend-Element,
  kein Pflichtfeld in `report.json`.

  **Zahlen:** 100 von 223 Bestandsrecords hätten rechnerisch einen anderen
  Schatten- als Live-Score (reine Zählung, nichts gespeichert) — konsistent
  mit dem Befund „~47 % am Deckel" aus dem Auftrag.

  **Offene Punkte (unverändert, NICHT Teil dieses PRs):** PR 4 —
  Sensitivitäts-/Auswertungsskript, wertet Live- UND Schatten-Score aus
  (AUC-Vergleich, Block-Bootstrap, Verdikt-Regel s. Registry).

  **WIEDERVORLAGE:** 07.12.2026 (Auswertung Live vs. Schatten, zusammen mit
  dem Score-Review und den übrigen offenen Punkten oben).

  **NACHTRAG (derselbe PR):** `#192` war die PR, die die Arbeitsregel
  „eigene PR-Nummer nachtragen" (Abschnitt 8) selbst eingeführt hat — hier
  jetzt genannt, damit der Handover-Wächter sie nicht mehr als Lücke
  meldet.

- **24.10.2026 — Auswertungsskript für den 07.12.2026 (Easy-Entscheid, PR 4
  von 4, Diagnose-Folgeauftrag, PR #199).** Neues
  Skript `scripts/auswertung_stichtage.py` (reine Leseoperation, importiert
  `evaluate.py`/`evaluate_cluster_sensitivity.py`/`forward_collection.py`,
  KEINE Änderung an diesen Dateien — `evaluate.py`-SHA256 identisch zum
  Beleg bei #190/#194). Acht benannte Kohorten (ALLE, ab Zählregel-Stichtag
  #186, ab Filter-Stichtag #190, ab Schatten #194 — je mit/ohne die
  `invertiertes_risiko_bei_anlage`-Markierung). **Grenze (belegt, nicht
  angenommen):** Stichtag-Kohorte = `created_utc >= run_timestamp_utc` des
  Stichtag-Laufs (Lauf selbst gehört dazu) — auf echten Daten geprüft für
  Lauf #153 (#186, Commit `70b4412`) und Lauf #156 (#190, Commit
  `2a0f1a8`): `created_utc` der dort neu angelegten Records ist in beiden
  Fällen exakt gleich dem `run_timestamp_utc`, nie davor. Schatten-Kohorte
  über das Feld (`score_shadow_inval_cap20 is not None`), NICHT über einen
  Zeitstempel — der Schatten-Stichtag selbst ist weiterhin NICHT belegt
  (kein `daily.yml`-Lauf seit dem Merge von #194), Konstante bleibt `None`.
  Schatten-Vergleich (nur Schatten-Kohorte): AUC Live gegen AUC Schatten,
  gepaarter Block-Bootstrap (dieselben Ziehungen für beide Scores),
  Verdikt WÖRTLICH nach der Registry-Regel (#194) — „Schatten besser" NUR
  bei Differenz > 0 UND Intervall schließt 0 aus, sonst „nicht
  entscheidbar", nie ein dritter Stempel. **Schutz vor vorzeitigem Blick:**
  zwei Modi `--zaehlung` (nur Fallzahlen) und `--auswerten` (volle
  Rechnung, vor 2026-12-07 Europe/Berlin verweigert, außer mit
  `--vorzeitig` + Zusatz „EXPLORATIV, nicht präregistriert" auf jeder
  Zeile); schreibt nie nach `data/`/`docs/` (nur stdout, optional `--out`
  außerhalb davon), kein Netzzugriff, läuft in keinem Workflow, keinem
  Agenten, keiner Schutz-Sperre. 30 neue Tests (synthetische Sammlungen,
  Mutationsproben), bestehende 2001 Tests weiterhin grün. **Wirkung auf
  die Population: keine** — Score/Ranking/Filter/Zählregel/Schatten-
  Berechnung UNANGETASTET.

  **Probelauf auf echten Daten:** NUR mit `--zaehlung` (reine Fallzahlen,
  keine Trefferquote/AUC/Verdikt — Easy-Regel, s. PR-Text).

  **WIEDERVORLAGE:** 07.12.2026 — Aufruf `python scripts/
  auswertung_stichtage.py --zaehlung` bzw. `--auswerten`. **Arbeitsregel:**
  Ergebnis erst am 07.12.2026, danach Entscheidung durch Easy (kein
  automatischer Score-Wechsel).

---

## 5. ARCHITEKTUR-ANKER

> **DIE WÄCHTER-KETTE (seit #91, 09.08.2026) — drei Ebenen, keine ohne Aufsicht:**
> **Staleness-Cron** (täglich 06:00 UTC) bewacht den **Tageslauf** · der
> **Tageslauf** (21:45 UTC, Regel `maintenance_stale`) bewacht den
> **Wartungs-Cron** · der **Wartungs-Cron** (Mo 06:30 UTC) bewacht die
> **Struktur** (Suite, Termine, Konstanten-Drift, Spiegel, Workflows).
> Kein vierter Wächter nötig — die Kette schließt sich, weil jede Ebene die
> nächste beobachtet. **Betriebsdaten** prüft `health_check` täglich,
> **Struktur** prüft `maintenance_check` wöchentlich; die Trennung ist Absicht
> und darf nicht verwischen.


### Pipeline (`scripts/elliott_pipeline.py`, `scripts/zigzag.py`, `scripts/rules.py`, `config.py`)
- **ZigZag:** `ZIGZAG_WINDOW = 5` (symmetrisches Fenster, alternierende Pivots).
  Wochen-Grad separat: `DATA_PERIOD_WEEKLY = "10y"`, `DATA_INTERVAL_WEEKLY = "1wk"`.
  Tagesdaten `DATA_PERIOD = "2y"` / `"1d"`, `MIN_BARS = 60`. **Monatsgrad (NUR
  Watchlist, #PR-B):** `DATA_PERIOD_MONTHLY = "max"`, `DATA_INTERVAL_MONTHLY = "1mo"`,
  `MIN_BARS_MONTHLY = 60` (5 Jahre — darunter kein Monats-Count, fail-soft null).
  `parse_download_df(df, min_bars=None)` teilt die Schwelle (Default = `MIN_BARS`).
- **3 harte Regeln (K.o., `rules.py`):** W2-Retracement ≤ 100 % · W3 nie die
  kürzeste von 1/3/5 · W4 überlappt W1 nicht.
- **Setups:** `end_of_w2` (letzte 3 Pivots P0–P2) und `end_of_w4` (letzte 5 Pivots
  P0–P4). Priorität W4 > W2. `end_of_c` existiert in config, wird aber nicht
  erzeugt.
- **Score** (`score_setup`, Gewichte `SCORE_WEIGHTS` je **1,0**, Summe):
  Basispunkte (`SETUP_BASE_POINTS`: **w2=45, w4=55**) + Fibonacci-Nähe (max
  **20**, Toleranz **±0,15**; Ziele w2 0,5/0,618 · w4 0,382/0,5) + Invalidierungs-
  Abstand (max **15**, linear bis Cap **10 %**). Max ≈ **90**. **Keine**
  Wahrscheinlichkeit.
- **Zielzonen (`TARGET_EXTENSIONS`, `_target_zone`):** W3 = P2 + [1,0–1,618]×W1 ·
  W5 = P4 + [0,618–1,0]×W1. **Extension (Variante b, additiv, nur Anzeige):**
  W3-Ext = P2 + [1,618–2,618]×W1 · W5-Ext = P4 + [0,382–0,618]×|P3−P0|.
- **Invalidierung:** W2-Setup → P0; W4-Setup → P1.
- **Long-only:** Short-Setups (direction < 0) VOR dem Ranking verworfen.
- **`target_exceeded`-Filter (#28-Folge, dieser PR):** in `build_candidate`
  (Param `exclude_target_reached`, Default True für Markt-Top-5, False für
  Watchlist) verwirft Setups mit `close ≥ target_zone.low` VOR dem Ranking —
  Skip-Grund `target_exceeded` (in `SKIP_REASONS`, Diag-Zähler + Lauf-Status-Chip
  „Zielzone erreicht"). Rang 6+ rückt nach. Schwelle = Guard-/Entry-Regel-Schwelle.
- **Universum (`config.py`, statisch):** **US 236** (S&P-Breite) · **DE 117**
  (DAX/MDAX/SDAX, `.DE`) = **353** (Stand 25.07., nach Hygiene-PR: 8 tote `empty_data`-
  Symbole entfernt, vorher 361). Dual-Class nur einmal (GOOGL/FOXA/NWSA,
  BRK-B). Ticker-Meta `data/ticker_meta.json` (Name+Sektor, 353/353 = 100 %,
  fail-soft).
- **Ranking:** `sort key = (-score_heuristic, ticker)`, dann `[:TOP_N]` (`TOP_N=5`).
- **Report-Felder:** `schema_version` (**=1**, additiv), `run_timestamp_utc`,
  `generated_in_seconds` (nur `main`), `markets[US|DE]` (`candidates` + `diag`
  {reason_counts, higher_degree_count, top_count, **dead_tickers**}),
  **`watchlist`** {entries, diag}. Kandidat trägt u. a. `count_label`,
  `invalidation_price`, `target_zone(_extended)`, `score_heuristic`,
  `chart_points`, `count_wave_labels`, `higher_degree`, `appearance_count`
  (in `main` gesetzt), **`confluence`**{target,invalidation}, `status="heuristisch
  · unvalidiert"`.
- **Konfluenz (Markt + Watchlist, dieser PR):** `compute_confluence(closes,
  target_zone, invalidation)` in `build_candidate` (NACH dem Score) — Crowd-Marken
  `52w_high`/`200d`/`round` vs. Zielzone/Invalidierung innerhalb
  `CONFLUENCE_TOLERANCE_PCT=1 %`. 52w/200d = Band-Mitgliedschaft; `round` nur an
  den Kanten (dicht), Stufen `CONFLUENCE_ROUND_STEPS`. Aus den geladenen `closes`
  (keine neuen Fetches). **Kein Score/Ranking** (nach `score_setup`). In der
  Sammlung point-in-time eingefroren (`_new_record` → `confluence`); reines
  Mess-Feld (Registry 23.07.).
- **W5→A-Nachprüfung (NUR Forward-Sammlung, dieser PR):** `observe_a_correction(rec,
  dates, closes, now_iso)` in `forward_collection.py`, aufgerufen im **separaten 3.
  Durchgang** von `update_forward_collection` (nach der Reifungs-Schleife, damit die
  Reifung byte-identisch bleibt). Misst NUR für gereifte, nicht `is_excluded`-
  end_of_w4-`target_hit`-Records: Episoden-Hoch = `max` der Reifungs-10 (`fwd`);
  W5-Strecke = Hoch − `_p4_price` (chart_point mit `count_wave_labels.wave==4`);
  A-Fenster = die `A_OBSERVE_DAYS=10` Schlusskurse NACH dem Hoch; `a_correction_
  observed=true`, sobald `min(A-Fenster) ≤ Hoch − A_RETRACE_MIN·W5-Strecke`
  (`A_RETRACE_MIN=0.382`), `false` bei vollem Fenster ohne Trigger, `null` = offen.
  Schreibt **ausschließlich** `a_correction_observed`/`a_retrace_pct`/`a_observe_until`
  (Test `test_only_a_fields_touched`), deterministisch/idempotent. Braucht Kurse
  ÜBER `HORIZON_DAYS` hinaus, die über die Läufe akkumulieren (`price_sink` hält alle
  Universum-Closes). **Nie in `build_report`** → report.json/Score/Ranking unberührt.
- **Multi-Timeframe (NUR Watchlist-Einträge, #PR-B):** additives Feld
  `timeframes`{`day`,`week`,`month`}, jede Ebene `null` **oder** {`count_label`,
  `invalidation_price`, `target_zone`, `target_zone_extended`}. Aufbau in
  `build_watchlist_entry` über die geteilten Helfer `_count_from_series` (Tag,
  reust die geladene Tagesreihe — kein Extra-Fetch) / `_count_from_fetch` (Woche
  via `get_weekly_fetcher`, Monat via `get_monthly_fetcher` — je +1 Fetch).
  `higher_degree` == `timeframes.week` (Wochen-Count EINMAL geholt, kein Doppel-
  Fetch). `build_report(..., monthly_fetcher=None, price_sink=None)` reicht den
  Monats-Fetcher **nur** an `build_watchlist` weiter — `build_market` bekommt ihn
  NICHT (Top-5 bleiben Tag+Woche, `timeframes` fehlt dort bewusst). Frontend
  `tfPanel()` rendert das Panel NUR bei vorhandenem `c.timeframes` (Markt-Karten
  behalten den reinen Wochen-`hd-block`).
- **„Ziel erreicht/überschritten" je Zeitebene (dieser PR, reines Frontend):**
  jede Zeitebenen-Zeile mit `target_zone` trägt einen kompakten `.tf-hint`-Chip
  (`data-tf-hint`, `data-zl`/`data-zh`). Schwellen **identisch** zum #28-Zonen-Badge
  (`_setZoneBadge`): Bezugskurs ≥ `ziel.low` → „Ziel erreicht", ≥ `ziel.high` →
  „Ziel überschritten", sonst `hidden`. `tfPanel(tf, structure, cardClose)` bekommt
  den Karten-Kurs als 3. Arg (Anfangszustand = Lauf-Schlusskurs `c.close`); `quotePatch`
  aktualisiert live via `card.querySelectorAll('[data-tf-hint]')` → `_setTfHint`
  (Zwilling von `_setZoneBadge`). EXT braucht **keinen** eigenen Chip: `ext.high ≥
  ziel.high`, ein Kurs ≥ `ext.high` zeigt also ohnehin „Ziel überschritten". Motiv:
  Pivot-Bestätigungs-Trägheit (Monatskerzen ±5 Balken) → alte Zählung zeigt „W3
  erwartet", obwohl der Kurs die Projektion längst durchlaufen hat (Live-Fall AMAT
  25.07.: Monat Ziel 296–391 bei Kurs 536). Methodik-Legende um genau diese
  Erklärung ergänzt. Revert = `.tf-hint`-CSS + Chip-Zweig in `tfPanel` + `_setTfHint`
  + die eine `quotePatch`-Zeile raus, `cardClose`-Arg entfällt.
- **Struktur-Befund (NUR Watchlist, #35):** additives Feld `structure`
  {`day`,`week`,`month`}, je Ebene `null` **oder** {`state`,`label`,
  `invalidation_price`,`mark_label`,`orientation_price`,`direction`}.
  `_classify_structure(prices, close)` (reine Logik, direkt testbar) → 5 `state`:
  `long_setup` / `impulse_running` / `impulse_complete` / `short_structure` /
  `no_structure`. Priorität kompletter Impuls (letzte 6 Pivots, `validate_impulse`)
  → Teil-Impuls bis W4 (5, `validate_partial_to_w4`) → Ende W2 (3). `_analyze_from_fetch`
  holt je Ebene EINEN Fetch und liefert (Long-Count, Struktur) — **kein** Doppelabruf.
  Gesetzt **nur** in `build_watchlist_entry` (+ Default in `_wl_base_entry`) →
  `build_market`/Score/Ranking/Sammlung unberührt (Tests). Frontend:
  `tfPanel(tf, structure)` zeigt bei null-Count den Struktur-Befund statt „kein Count".
- **Marke präzisiert + A-Orientierung (dieser PR):** `invalidation_price` = struktureller
  **Zählungs-Ungültigkeitspunkt**; `mark_label` sagt WELCHER Pivot das ist
  (`Impuls-Start` = P0 bei complete, `W1-Hoch` = P1 bei W4, `W1-Start` = P0 bei W2)
  — die nackte Zahl allein (z. B. PANW 155,73, > 50 % unter Kurs) wirkte sonst wie eine
  nahe Orientierung. Bei **`impulse_complete`** zusätzlich `orientation_price` = **W4-
  Extrem** (P4) als nahe **A-Ziel-Region** (typisches erstes Ziel der erwarteten
  Korrektur A; für PANW 320,59 — Kurs stand schon dort). Frontend `tfPanel` zeigt
  `mark_label`+Wert (statt nacktem „Marke") und, wenn vorhanden, „A-Ziel-Region ~<W4>".
  Ehrlichkeits-Sprache, **keine Wahrscheinlichkeit**.
- **Workflow:** `.github/workflows/daily.yml` — Cron **`45 21 * * 1-5`** (Werktage,
  #23) + `workflow_dispatch: {}`, `timeout-minutes: 30`, `concurrency:
  daily-elliott`, committet **report + collection** (#21) sowie den einmaligen
  `data/validation_milestone_fired.flag`.
- **Handelskalender (#23, `scripts/market_calendar.py`):** EINE Quelle für Gate +
  Staleness. `FULL_CLOSURE` = gemeinsame NYSE∩Xetra-Voll-Schließtage (Neujahr,
  Karfreitag, 1. Weihnachtstag) 2026–2027; `HOLIDAY_LIST_EXPIRES = 2027-12-01`
  (Ablauf-Warnung). Feiertags-Gate sitzt in `elliott_pipeline.main()` (nur echter
  Modus): an Voll-Schließtagen → log + `return 0`, nichts geschrieben.
  `last_expected_run(now)`/`is_stale(...)` überspringen Wochenende + Voll-
  Schließtage → **kein Staleness-Fehlalarm**. Einzelmarkt-Feiertage laufen normal.
- **CI:** `.github/workflows/ci.yml`, Check **`test`**, Offline-`pytest` je PR.
- **Push / Selbstüberwachung (#22, `scripts/notify.py`):** ntfy, `POST
  https://ntfy.sh/{NTFY_TOPIC}` + Title/Priority/Tags, fail-soft (`main()` immer
  exit 0). Topic aus **Secret `NTFY_TOPIC`** (leer → still). Modi: `--mode daily`
  (Meilenstein + Review-Wecker, in daily.yml VOR dem Commit) und `--mode staleness`
  (`.github/workflows/staleness_check.yml`, Cron **06:00 UTC**). Lauf-Fehlschlag =
  inline `if: failure()`-`curl`-Step in daily.yml. Config: `SCORE_REVIEW_BY`
  (menschlich, **30.06.2027** seit Easy-Entscheid 14.12.2026; vorher 07.12.2026), `STATUS_REVIEW_WEEKDAY=0`, `EVAL_MIN_N=100`,
  `STALENESS_HOURS=30`.
  **VORMERKUNG für die Score-Überprüfung am 07.12.2026** (Befund 31.07.2026,
  read-only erhoben, nichts davon geändert): der **Invalidierungs-Bonus steht
  bei 55,4 % aller Kandidaten am Anschlag**, bei den Spitzenkandidaten
  praktisch immer — zwei der drei Score-Komponenten sind dort also konstant,
  und die **gesamte Streuung an der Spitze kommt allein aus dem
  Fibonacci-Bonus**. Der Score diskriminiert oben deutlich schwächer, als drei
  Komponenten vermuten lassen. Dazu: `end_of_c` steht in
  `SETUP_BASE_POINTS`, wird von `classify_setup` aber **nie erzeugt**.
  **26.09.2026 — Score↔R-Multiple-Korrelation (Wegwerf-Diagnose, nichts
  committet/geändert):** Primär (a) n=128 Spearman ρ=0,154 (p≈0,08),
  Sensitivität (b) n=68 ρ=0,182 (p≈0,13), beide Basiszone; Extension-Zone
  schwächer (ρ=0,104 / 0,111). Richtung durchgehend leicht positiv, aber
  kein Wert p<0,05 — bei diesem n eher Rauschen. Markt-Split (a,
  Basiszone): US n=67 ρ≈−0,004, DE n=61 ρ≈0,188 — bestätigt den bekannten
  Typ-Mix-Vorbehalt, kein neuer Befund. Zwei dämpfende Effekte
  identifiziert (Invalidierungs-Bonus-Deckelung 55,4 % + `r_erreicht_basis`
  selbst bei Zielzonen-Treffer gedeckelt) → wahrer Zusammenhang eher unter-
  als überschätzt. Verdikt: informativ fürs Dezember-Dossier, kein festes
  Feld, kein neuer Maßstab; erst bei wachsendem n erneut prüfen.
- **Score-Alert typ-relativ (#24, berichtigt 31.07.2026):** IM Daily-Lauf, in `elliott_pipeline.main()`
  **nach** `update_forward_collection` (Episoden existieren) und **vor**
  `write_collection` (Flag persistiert). `fc.score_alert_edges(coll, report, run_date)`
  findet Kandidaten, die in ihrer Episode **neu** an der Schwelle IHRES
  Setup-Typs sind (`>=`, berechnet aus `config.score_alert_threshold(typ)`) (Record mit `last_seen == run_date`, Flag
  `score_alert_fired` noch None → feuern + Flag setzen), gebündelt →
  `notify.send_score_alert(NTFY_TOPIC, edges)` = **1 Push/Lauf**. Flanke,
  nicht Zustand (Bleiben/Dip-Recross derselben Episode = stumm; neue Episode feuert
  erneut). Watchlist ausgenommen (nur `markets[].candidates`). Push **nach** dem
  Persistieren → Einmaligkeit vor Zustellgarantie (wie Meilenstein-Marker).

### Frontend (`docs/index.html`, Vanilla-JS, kein Framework, **kein** Service Worker)
- **Daten:** liest `data/report.json` (Fallback `../data/report.json`);
  `forward_collection.json` analog. Pages aus `/docs` → Report wird nach
  `docs/data/` gespiegelt.
- **Live-Quote-Anker:** `data-quote="price|dot|time"` (NICHT über CSS-Klassen
  ankern — Squeeze-Lesson). Worker **`https://quote-proxy.easywebb.workers.dev`**,
  Poll **15 s** (`QUOTE_POLL_MS`), `visibilitychange` pausiert.
- **Token-Krypto (aus Aktien-Update portiert):** PBKDF2-SHA256 **600000** Iter →
  **AES-GCM-256**, Salt **16 B**, IV **12 B**. `localStorage['elliott_gh_token_enc']`
  = nur verschlüsselter Blob `{v,salt,iv,ct}`; Master-PW nie persistiert.
  `GH_OWNER/REPO='easywebb911'/'Elliott-Report'`, `GH_WORKFLOW='daily.yml'`.
- **Token-Session-Remember (#26/dieser PR, `_ensureToken`-Layer):** nach EINEM
  Master-PW-Unlock bleibt die Token-Nutzung `TOKEN_SESSION_DAYS = 28` Tage still.
  Der Klartext-Token wird mit einem frisch generierten **non-extractable**
  AES-GCM-Key verschlüsselt und `{v, key(CryptoKey), iv, ct, expires_at_ms}` in
  **IndexedDB** (`elliott_session`/`session_wrap`/`tok`) via structured-clone
  abgelegt (`_persistSession`). `_ensureToken` probiert erst `_trySessionUnlock`
  (kein PW) — greift für **Recalculate UND Watchlist-Speichern** (kein Doppel-
  Dialog); Ablauf/Fehler → still Passwort-Dialog (fail-soft). **Feste Frist ab
  Unlock** (kein Rolling; Nutzung schreibt frischen Wrap mit SELBER Frist → nur
  ITP-Timer-Reset). „Sperren" (`mi-lock`) löscht den Record sofort. `_clearToken`
  löscht ihn mit (kein Geist-Session). **Klartext-Token NIE persistiert** —
  localStorage nur PW-Blob, IndexedDB nur ct + non-extractable Key. **Abweichung
  vom Squeeze-Vorbild** (dort rohe Key-Bytes b64 + 7-Tage-Rolling): non-extractable
  Key (sicherer) + feste 28-Tage-Frist (Easy-Vorgabe). iOS: Safari-Data-Clear →
  Session weg → normaler PW-Dialog.
- **Watchlist:** `localStorage['elliott_watchlist']`; Repo-Datei
  `watchlist_personal.json` via Contents-API (GET sha → PUT base64+sha, 409-Retry);
  Token zusätzlich **Contents: write**.
- **Watchlist-Auto-Sync (dieser PR, ersetzt den #17-Button):** add/remove → lokal +
  `_wlScheduleSync` (Debounce `WL_SYNC_DEBOUNCE_MS=3000` → EIN Commit). `_wlSyncNow`
  ist **idempotent** (`JSON.stringify(_wlArr) === _wlSyncedJson` → kein PUT) und ruft
  `_ensureToken(_wlDoPut)`; gesperrte Session → Passwort-/Setup-Dialog (wie Recalculate),
  Änderung bleibt lokal + `#wl-sync`-Chip „noch nicht gesynct", synct beim nächsten
  Gelingen. `_wlDoPut` snapshot-basiert (PUT genau die erfasste Liste; 409/422 → sha
  frisch + **1× Retry**), setzt `_wlSyncedJson` erst bei `r.ok`; Erfolg = kurzer Toast
  „✓ Watchlist gesynct", Fehler → Chip bleibt, kein Retry-Sturm, kein Datenverlust.
  Baseline `_wlSyncedJson` = letzter Lauf (kein Auto-PUT beim Laden). Kein Button,
  kein Erklär-Absatz mehr (Hinweise situativ; Sofortkarte erklärt „nächster Lauf").
- **Watchlist-Kompakt-Grid (Squeeze-Vorbild, seit dieser PR):** `#wl-cards` ist ein
  `.wl-grid` aus `.wl-tile`-Kacheln (`wlTile`). Jede Kachel: `.wl-thead` (Mini-Donut
  `wlMiniDonut`/„—", Ticker, Trend-Punkt) + `.wl-tbody` mit der **vollen** Karte
  (`watchlistCard`/`_wlInstantCard`, unverändert). **Default eingeklappt**; Aufklappen
  setzt `[data-open]` (Kachel spannt die Reihe, kompakter Kopf ausgeblendet, „▴
  Einklappen"-Leiste). Zustand in `localStorage['elliott_wl_expanded']` (Ticker-Set);
  `_wlToggle` schaltet den DOM direkt (kein Re-Render) und ruft beim Öffnen
  `drawAllSparklines`. **Poll-Einheit bleibt `.card[data-ticker]`** (im Body) — der
  Tile-Wrapper trägt nur `data-tile`, also kein Doppel-Poll; der Trend-Punkt im Kopf
  ist statisch (nicht live). Neuer Ticker startet aufgeklappt (Sofortkarte #25).
  Kein-valider-Count → Kopf zeigt „—" (kein Fake-Score). Toggle/Remove via Delegation
  auf `#wl-cards` (`data-wl-toggle`/`data-wl-remove`).
- **Top-5-Historie in der Kachel (dieser PR):** `.wl-hist[data-hist]`-Platzhalter im
  Tile-Body; nach Collection-Load werden die Records in `_wlColl` gecacht und via
  `_wlInjectHistory` gefüllt (`_wlEpisodesFor` → neueste zuerst, max 3, `_wlHistRow`
  mit `episodeStatus`-Symbolen). Klick (`data-ep-i`) → `openEpisodeFromWatchlist` →
  bestehende `showEpisodeDetail`; „…N weitere" → `openBacktesting`. Kein Karten-Re-
  Render (Quotes/Expand bleiben); fail-soft ohne Episoden. `tfPanel(tf, structure)`
  zeigt bei null-Count den Struktur-Befund (Part B) statt „kein valider Long-Count".
- **Menü (☰, 7 Punkte, Squeeze-analog):** `☰`-Button sitzt **oben rechts**
  (Squeeze-Position) neben Titel/Stand-Zeile (`.head-row` flex), das `.menu-panel`
  öffnet **rechtsbündig** (`position:fixed; top:64px; right:12px`). Reihenfolge
  `mi-reload` (**NEU**, primär hervorgehoben) · `mi-recalc` · `mi-backtesting` ·
  `mi-methodik` · `mi-validierung` · `mi-laufstatus` · Trenner · `mi-lock`
  („Sperren", abgesetzt am Fuß). Jeder Eintrag = abgerundete **Icon-Kachel** (`.mi-tile`, Sparkline-Grün
  `--grn`) + `.mi-label`; Icons als **inline-SVG** (lucide-Vorbild, keine externe
  Lib). **`mi-reload`** ruft `refresh({announce:true})` (Cache-Buster/no-store) —
  der frühere Header-Button „↻ Neu laden" ist **entfallen** (`refresh` hält den
  optionalen `#reload`-Button-Block fail-soft). `_setRecalcBtn` ändert nur noch das
  `.mi-label` (Kachel bleibt). Escape-Priorität: Token-Modal > Menü > Info-Overlay
  > Backtesting.
- **Recalculate-Status-Banner (`#recalc-banner`, seit dieser PR):** nach 204 startet
  `_startRecalcWatch` einen **eigenen** Poll-/Tick-Timer (`_rcPollTimer`/`_rcTick`,
  getrennt von `quotePollers`). Fertig-Erkennung über den **Report-Stand**
  (`run_timestamp_utc` ≠ Baseline `_lastReportTs`), nicht die Actions-API (tokenlos).
  Konstanten `RECALC_POLL_MS=10000` / `RECALC_TIMEOUT_MS=600000`. Erfolg →
  `_renderReport(r)` (dieselbe In-place-Render-Funktion wie `refresh()`, gesetzt auch
  `_lastReportTs`). Feiertags-Kurzschluss über `MARKET_FULL_CLOSURE`;
  visibilitychange-Pause; alles fail-soft.
- **Konstanten:** `EVAL_MIN_N = 100`, `COLLECTION_START = '22.07.2026'` (N×-Tooltip,
  an die Präregistrierung gebunden), `STALENESS_HOURS`-Banner bei > 30 h.
- **Disclaimer (seit dieser PR):** kein Banner oben mehr — **statischer Footer-Text
  am Seitenende** (`<footer>`, gedämpft, zentriert): Informationszwecke · keine
  Anlageberatung · Scores heuristisch·unvalidiert. Kein Einklapp-Mechanismus,
  `elliott_disc_collapsed`/`.disclaimer`/`.disc-*` + JS entfallen. (Vorher #23:
  einklappbarer Kopf-Banner.)
- **Chart-Link:** `chartUrl` — US `/stocks/{lower}/`, DE `/quote/etr/{ohne .DE}/`
  (Best-Guess, unverifiziert).

### Merge-Policy & QS-Kette
- **Draft-PR → Guardian-Zweitblick (bei Workflow/Schema/Score/Filter/Pipeline) →
  Manual-Merge durch Easy → Live-Verify.** **Keine Vorschau-Screenshots zur
  Optik-Freigabe mehr** (Easy-Regel 25.07., s. Abschnitt 8) — Optik am Live-Deploy.
  Reine Doku-/Daten-PRs: kein Guardian; Doku-only darf bei grünem CI self-merge.
- **11.10.2026 — Easy-Entscheid: Self-Merge-Ausnahme für PRs mit NEUER
  Workflow-Datei, eng begrenzt.** Bisher galt jede neue Workflow-Datei als
  MANUAL (Easy mergt selbst). Ab jetzt darf Code einen solchen PR selbst
  mergen, wenn **alle drei** Bedingungen erfüllt sind: (1) Guardian-Urteil
  OK (Nits behoben, kein Blocker), (2) CI grün auf dem aktuellen Head,
  (3) der Workflow hat **ausschließlich** den Auslöser `workflow_dispatch`
  und **ausschließlich** `permissions: contents: read` — kein Zeitplan,
  kein Push-Trigger, keine `workflow_run`-Kette —, UND ein Test belegt
  das (wird sonst rot). **Fehlt dieser Test, gilt die Ausnahme nicht** —
  dann bleibt es bei MANUAL. Beispiel: PR #178
  (`.github/workflows/eval_nicht_invalidiert.yml`,
  `tests/test_evaluate_nicht_invalidiert.py::
  test_eval_nicht_invalidiert_workflow_nur_dispatch_und_nur_contents_read`).
  **Weiterhin MANUAL, unverändert:** Zeitplan oder Schreibrechte in einem
  Workflow, Score-/Filter-/Alarm-Logik, Registry-Regeln, Änderungen an der
  Primärwertung oder an eingefrorenen Feldern. **Im Zweifel mergt Easy.**
  **Diese Ausnahme hebt die archivierte Ablehnung „Auto-Merge grüner PRs —
  die Merge-Policy ist bewusst manuell; das ist keine Wartung, sondern
  Kontrollabgabe" NICHT auf** (`SESSION_ARCHIVE.md`, Zeile ~300,
  Abschnitt „Ausdrücklich abgelehnte Selbst-Handlungen"). Jene Ablehnung
  war allgemein formuliert — **diese Regel hier ist eine einzelne,
  eng begrenzte, von Easy ausdrücklich und datiert freigegebene Ausnahme
  davon** (genau drei Bedingungen, nur neue Workflow-Dateien), keine
  generelle Aufhebung und kein Freifahrtschein für weitere Fälle.
  `SESSION_ARCHIVE.md` selbst bleibt unangetastet. **Rückweg:** Easy kann
  diese Ausnahme jederzeit widerrufen — ein einzelner Satz im Handover
  genügt, kein Code-Revert nötig (die Regel lebt nur hier, nicht im Code).
- Guardian = **Zweitblick, kein Gatekeeper** (Urteil OK / Nits / Blocker).
- **QS-Kette:** CI (`test`, required empfohlen) + Guardian + Easy.
- **Grün ist erst grün, wenn Lauf-ID und Head-SHA genannt sind und der SHA der
  aktuelle Zweigkopf ist** — ein PR kann **ungeprüft-leer** dastehen statt
  ungeprüft-rot (Easy-Regel 07.08., s. Abschnitte 7 und 8).
- Modell-ID `claude-opus-4-8` **nie** in Commits/PRs/Artefakten.

---

## 6. VALIDIERUNG (`docs/validation_registry.md`)

**Präregistriert 22.07.2026 — VOR der ersten Zahl.** Erfolgs-Definition **wörtlich**:
Erfolg gilt **NUR** als belegt, wenn **BEIDES** zutrifft — (1) die **Trefferquote**
schlägt einen **Zufalls-Benchmark** (gleiche Aktien, zufällige Einstiegstage,
gleiche relative Ziel-/Stop-Distanzen) **Holm-korrigiert signifikant**, UND (2) die
**Bootstrap-CI-Untergrenze der AUC** (Score vs. `target_hit`) liegt **> 0,5**.

**Regeln (nicht verhandelbar):**
- Auswertung **erst ab n ≥ 100 AUSWERTBAREN** Setups (`EVAL_MIN_N`, `eval_counts`):
  gereift **und nicht** vom PRU-Guard ausgeschlossen.
- **Entry-Regel (PRU-Guard, 23.07.):** ein Record zählt in Trefferquote/AUC nur,
  wenn `entry_close < target_zone.low` (Ziel erst NACH Anlage); analog `ext_hit`
  mit `extension.low`. `pre_reached_*` / `pre_guard_contaminated` → ausgeschlossen
  (nie gelöscht). Invalidierung/Kennzahlen bleiben gültig.
- Marktregime je Record (SPY/DAX über/unter 200-Tage-Linie).
- Forward-Daten **nie** mit Backfill gepoolt.
- **Populations-Regel „veralteter Kurs-Stand" (05.08.2026, Registry-Eintrag):**
  hängt ein Markt hinter dem letzten erwarteten Handelstag zurück, legt der Lauf
  für **diesen Markt** keine neuen Episoden an — ein Setup, das es bei aktuellen
  Kursen nicht gäbe, gehört nicht in die Population. Bestehende Episoden laufen
  über den Tag hinweg **durch** (markt-bewusste Anker), die Reifung bleibt
  bewusst **ungegated** (idempotent, korrigiert sich am Folgetag selbst).
- **✅ AUFGELÖST am 08.08.2026 — die Marker-Entscheidung ist gefallen
  (Registry-Eintrag 08.08.).** Bis dahin galt hier: „zwei Marker warten auf EINE
  Entscheidung, vor der ersten Auswertung" (`episode_split_suspect` #68 und
  `stale_market_suspect` 05.08.; ab 07.08. kam `in_session_creation` als dritter
  dazu). **Neu und verbindlich: der Stichtag berichtet ZWEI Rechnungen** —
  **(a)** Primärauswertung über **alle** auswertbaren Records und **(b)**
  Sensitivitätsauswertung über dieselben Records **ohne jeden**, der
  mindestens **einen** Marker trägt. Beide **nebeneinander**; eine Abweichung im
  Verdikt wird ausgewiesen und **nicht** nachträglich zugunsten einer Seite
  entschieden. **Keine weiteren Varianten post hoc.** Entschieden bei **15 von
  100** auswertbaren Records, **vor** Sichtbarkeit jeder Ergebniszahl — damit
  die Regel nicht in Sichtweite der Ergebnisse zurechtgelegt werden kann
  (Vorbild: Sensitivitätsanalysen in klinischen Studien werden vorab
  festgeschrieben). **Künftige Marker fallen automatisch unter dieselbe Regel**,
  ohne neue Wiedervorlage. Kein Record wird entfernt oder verändert; alle Marker
  bleiben zählungs-neutral, `evaluate.py` ist als v1 eingefroren.
- **Populations-Schutz (baulich):** **Watchlist**-, per-`appearance_count`-,
  **Score-Alert**- UND **Multi-Timeframe**-Logik berühren die Population nicht;
  alle lesen/schreiben **nur** außerhalb von `markets[].candidates` bzw. rein
  additiv. Watchlist (inkl. `timeframes`/Monatsgrad) lebt in `report["watchlist"]`
  und wird nie gesammelt/alarmiert; der Monats-Fetcher erreicht `build_market`
  nicht. Der Score-Alert setzt nur ein additives, anzeige-/push-neutrales Flag
  (`score_alert_fired`) — Score/Ranking/Reifung unberührt. Ein Punktschätzer
  allein ist nie Bestätigung.
- **Daten je forward-Kandidat (10 Handelstage):** `target_hit`, `ext_hit`,
  `invalidated` (binär), `max_gain_10d`, `max_drawdown_10d`, `r_multiple`.

**AUSWERTUNGS-PROGRAMM (v1, 28.07.2026, blind gebaut):** `scripts/evaluate.py`
setzt genau dieses Register um. Aufruf:

```bash
python3 scripts/evaluate.py                 # offiziell — verweigert unter n<100
python3 scripts/evaluate.py --vorschau      # Zwischenstand, ausdrücklich NICHT gültig
python3 scripts/evaluate.py --kurse-holen   # NUR die Kursbasis des Benchmarks holen
```

Standardpfade: Sammlung `data/forward_collection.json`, Kursbasis
`data/eval_prices.json`, Ergebnis `data/evaluation/ergebnis.json`. Es läuft
**nie** im Tageslauf, sendet **keinen** Push und schreibt weder Sammlung noch
Report. Ohne Kursbasis meldet der Zufalls-Vergleich „nicht durchführbar“ —
und ohne ihn kann ein Ergebnis nie „belegt“ lauten. Seed `20260728` fest,
zwei Läufe ergeben dieselbe Datei. Details + die zwei bewusst getroffenen
Operationalisierungen (Kursbasis, Holm auf ein Intervall-Kriterium) stehen im
Registry-Eintrag vom 28.07.

**Datumsanker:** Sammlungs-Beginn/`COLLECTION_START` **22.07.2026**; **Universums-
Wechsel 23.07.2026** (99→361, Zählweise unverändert, im Register geloggt).

**Aktueller Zählerstand:** committete `forward_collection.json` = **0 Records** bis
zum ersten Lauf nach dem Persistenz-Fix (#21). Ab #21 akkumuliert die Sammlung —
der erste echte Lauf schreibt ~10 Records, danach wächst n Lauf für Lauf. (Live-
Beleg = Abschnitt 3.)

---

## 7. LESSONS (teuer gelernt)

- **CSS-Klassennamen kollidieren still** (28.07., Validierungs-Seite):
  Eine neue Regel `.val-note` traf zusätzlich ein **bestehendes** Element
  im Validierungs-Panel der Hauptseite (`<span class="val-note">`) — die
  alte Regel war `.validation .val-note` gescopet, die neue nicht. Im
  Headless-Test fiel es auf, weil der Selektor den falschen Text zurückgab.
  Konsequenz wie bei den SVG-ids in #48: **neue Klassen bekommen ein
  eigenes Präfix** (hier `vsum-`), statt sich auf ein freies Wort zu
  verlassen. Vor jeder neuen Klasse einmal greppen.

- **Look-ahead in der Reifung (PRU, 23.07., → PR-Guard):** ein Setup, dessen Kurs
  schon BEI ANLAGE über der Zielzone stand, zählte als `target_hit` an Tag 1 — ein
  Look-ahead-Artefakt, das die Validierungs-Trefferquote aufbläht. Regel: Hits nur
  zählen, wenn das Ziel NACH der Anlage erreicht wird (`entry_close < Zonen-Low`),
  und schon-erreichte Fälle aus der Population ausschließen (nie löschen —
  ausweisen). Der Score „belohnt" das Davonlaufen zusätzlich (inval_bonus wächst
  mit dem Abstand zum K.o. bis zum Cap) — dort wurde bewusst NICHT eingegriffen.
- **yfinance-MultiIndex:** `download` liefert MultiIndex-Spalten; Test-Mocks
  müssen diese Form spiegeln (`get_level_values(0)`), sonst grüne Tests + 99/99-Skip
  live (PR #3). Guardian prüft: „Spiegeln die Mocks die echte Form?"
- **Sandbox-Stale-Base:** die Sandbox startet auf altem Stand → **immer zuerst
  `origin/main` fetchen und davon branchen** (steht in jedem Aufgaben-Prompt).
- **FLACHER KLON IN DER SANDBOX (07.08.2026) — `git fetch --unshallow` VOR
  jeder Historien-Analyse.** Die Sandbox klont mit `--depth 1`. `git log -- data/report.json`
  zeigt dann **22 statt 70** Ständen, `data/forward_collection.json` **24 statt
  64** — und zwar **ohne Fehler, ohne Warnung, ohne Lücke im Ergebnis**. Jede
  Replay-Rechnung läuft still auf einem Drittel der Daten und liefert eine
  plausible, falsche Zahl. Das ist **exakt die #68-Falle**, nur eine Ebene
  weiter: dort klonte `actions/checkout` flach und der Split-Replay fand einen
  Stand statt 44; behoben wurde damals `ci.yml` (`fetch-depth: 0`) — die
  **Sandbox** blieb flach und hat es beim In-Session-Befund prompt wieder
  getan. Prüfen mit `git rev-parse --is-shallow-repository`. Wer eine
  Historien-Zahl nennt, nennt auch die Zahl der gesehenen Stände. Die beiden
  Skripte `mark_in_session_creation.py --verify-history` und
  `collect_in_session_evidence.py` brechen unter 40 sichtbaren Ständen mit
  Grund ab, statt zu rechnen; die zugehörigen Tests **überspringen mit Grund**
  statt still leer grün zu sein (`braucht_historie`).
- **MUTATIONSPROBEN: `__pycache__` VOR JEDEM LAUF WEG (07.08.2026).** Eine
  Probe meldete **17 von 17 rot** — falsch. Die Mutation
  `"close": (16, 0)` → `(20, 0)` ist **längengleich**, und das Zurückspielen
  der Sicherungskopie ergab dieselbe mtime-Sekunde: Python hielt den
  **mutierten Bytecode** für gültig und lud ihn weiter, obwohl die Quelle
  längst wieder korrekt war. Sichtbar wurde es erst, weil danach 20 fremde
  Tests umfielen, während `git diff` auf `scripts/` **leer** war — Quelle
  `(16, 0)`, Laufzeit `(20, 0)`. Wäre es umgekehrt gelaufen, hätte eine
  überlebende Mutation als „rot" gegolten und eine echte Testlücke verdeckt.
  **Regel:** vor jeder Mutationsreihe
  `find . -name __pycache__ -type d -not -path './.git/*' -exec rm -rf {} +`
  und die Reihe mit **`PYTHONDONTWRITEBYTECODE=1`** fahren. Der Neulauf ergab
  dann das ehrliche Bild (17 rot, 2 äquivalent, 1 selbst falsch gebaut).
  **Verallgemeinert:** eine Mess-Vorrichtung, die ihr eigenes Ergebnis
  verfälschen kann, gehört genauso geprüft wie das Gemessene.
- **EINE ÜBERLEBENDE MUTATION KANN VON EINER ZWEITEN LAUTEN STELLE VERDECKT
  WERDEN (08.08.2026, #88).** Die Probe „`warne_bei_import_fehler()` aus
  `notify.main()` entfernt" blieb **grün**, obwohl der Ende-zu-Ende-Test genau
  diese Meldung prüft — weil `review_due` bei fehlendem `SCORE_REVIEW_BY`
  **seinerseits** warnt und dieselben Wörter (`WARNUNG`, der Grund, der
  Feldname) schon lieferte. Der Test prüfte also „irgendwer meldet es", nicht
  „**diese** Stelle meldet es". **Regel:** Wenn zwei Stellen dasselbe melden
  können, muss die Zusicherung an einer **Zeichenfolge hängen, die nur die
  geprüfte Stelle erzeugen kann** — hier der Sammel-Bericht über
  `forward_collection` und die Ersatzwert-Liste. Nachgezogen, Probe danach rot.
  **Verallgemeinert:** Redundante Sicherungen sind gut fürs System und
  gefährlich für den Test — sie machen Zusicherungen unschärfer, ohne dass es
  auffällt.
- **EINE AUFZÄHLUNG IM KOMMENTAR ALTERT LAUTLOS (08.08.2026, #88).** Mein
  erster Entwurf von `repo_path.py` schrieb „drei Kopien" — nachgezählt waren es
  **neun**. Wer die Zahl nicht nachzählt, schreibt eine falsche Zusage ins Repo,
  und die nächste Session glaubt sie. Konsequenz: die Liste steht jetzt in einem
  maschinenlesbaren Block (`EIGENKOPIEN-ANFANG`/`-ENDE`), und ein Test
  vergleicht sie mit den tatsächlichen Dateien. **Regel:** Jede Zahl oder Liste
  in einer Dokumentation, die aus dem Code ableitbar ist, wird entweder aus dem
  Code abgeleitet oder von einem Test festgehalten — sonst gehört sie nicht hin.
- **EINE ZUSICHERUNG DARF NICHT AN ETWAS HÄNGEN, DAS EIN KOMMENTAR ERFÜLLT
  (09.08.2026, #91).** Ein Test prüfte `"if: failure()" in workflow_text` — und
  blieb grün, als die Mutationsprobe den echten Step löschte: dieselbe
  Zeichenfolge stand in einem **erklärenden Kommentar** derselben Datei.
  Dasselbe galt für `curl`. **Regel:** Quelltext-Zusicherungen laufen über den
  Text **ohne Kommentarzeilen**; die Zeichenfolge muss etwas sein, das **nur
  die geprüfte Stelle** erzeugen kann. Das ist die direkte Fortsetzung der
  #88-Lesson (dort verdeckte eine zweite laute Stelle die Probe, hier ein
  Kommentar) — die Klasse heißt: *die Zusicherung ist unschärfer, als sie
  aussieht.*
- **EINE MUTATION, DIE NICHTS ÄNDERT, IST KEIN BESTANDENER TEST (09.08.2026,
  #91).** Eine Probe ersetzte `return [_finding(…)]` durch
  `return [] or [_finding(…)]` — und blieb grün, weil eine leere Liste **falsy**
  ist und der Ausdruck unverändert denselben Befund liefert. Die Probe war
  fehlerhaft, nicht der Test. **Regel:** Überlebt eine Mutation, ist die erste
  Frage nicht „welche Testlücke?", sondern „**war das überhaupt eine
  Mutation?**" — erst prüfen, ob sich das Verhalten wirklich ändert. (Dritter
  Fall dieser Art nach #81 und #88; er tritt zuverlässig auf, wenn man Proben
  als Textersetzung baut.)
- **Proxy-Rechte:** `workflow_dispatch` geht; Branch-Delete / Branch-Protection-
  Änderungen → **403**. Nicht dagegen anrennen.
- **Sandbox erreicht kein Yahoo/EDGAR/externe Hosts** → alles Externe bleibt
  **Live-Verify durch Easy** (Abschnitt 3); Playwright-Tests mocken die GitHub-API.
- **iOS-Cache:** Design-Änderungen greifen sofort, **Daten** hängen im Safari-Cache
  → `cache:'no-store'` + Cache-Buster; **kein Service Worker**. `localStorage`
  räumt iOS-WebKit nach **~7 Tagen** Inaktivität (Token/Watchlist ggf. neu setzen).
- **Sequenz-Regel:** pro Runde **ein** Anzeige-/Optik-PR (Review-Last klein halten).
- **Keine Vorschau-Screenshots mehr (Easy-Regel 25.07.):** Es werden **keine**
  Vorschau-Screenshots/Renderings zur Optik-**Freigabe** mehr erzeugt und an Easy
  geschickt — die Optik wird am **Live-Deploy** beurteilt. Verifikations-Renders
  (Playwright) für die **eigenen** Checks bleiben erlaubt, wandern aber **nicht** in
  den Chat. Optik-PRs laufen als Draft → Manual-Merge durch Easy → Live-Verify.
  (Ersetzt die frühere „Draft-Bild-Freigabe"-Runde.)
- **Alert-Flanke statt Zustand (Schwester-Repo PR #471, 23.07.):** Cooldowns/
  Schwellen ohne **Flanken-Logik** re-alarmieren, solange der Zustand anhält →
  Push-Flut. Regel: edge-triggered (einmal je Episode, Flag), NICHT
  level-triggered. Beim Score-Alert an die vorhandene Episoden-Erkennung koppeln,
  **kein** zweites State-System.
- **Determinismus:** `report.json` byte-identisch belassen (Realdaten macht nur CI);
  nicht-deterministische Felder (`generated_in_seconds`, `appearance_count`) nur in
  `main` setzen, nicht in `build_report` (Tests bleiben deterministisch).
- **Ein Test, dessen Ergebnis davon abhängt, WO er läuft, ist kein Test**
  (06./07.08.2026). Die CI auf `main` war wochenlang dauerrot, ohne dass es
  auffiel — der grüne Haken hängt am PR, und niemand sieht sich die Push-Läufe
  an. Ursache war kein Produktionsfehler, sondern ein **Umgebungsleck im Test**
  (`GITHUB_REF` → Herzschlag feuerte mitten im Unit-Test). Merksätze: (1)
  Umgebungsvariablen des Produktionscodes gehören **zentral** neutralisiert
  (autouse-Fixture in `conftest.py`), nicht je Testdatei; (2) ein Wächter gegen
  die Wiederholung muss die **Sprache** kennen (AST), nicht nur ein Muster; (3)
  wo eine statische Prüfung nicht hinreicht, muss sie **laut** werden statt
  still Vollständigkeit zu behaupten; (4) der Regressionstest muss die echte
  Bedingung tragen — hier ein **Kindprozess** mit gesetzter Variable.
  <sub>Volle Herleitung samt Zahlen und Mutationsproben: Archiv.</sub>
- **Ein leeres CI-Feld heißt nicht „läuft noch"** (07.08.2026). Zwei Draft-PRs
  standen 16 bzw. 8 Stunden ohne einen einzigen Lauf da. Meine beiden
  Ursachen-Erklärungen waren **falsch** und wurden binnen Minuten widerlegt.
  Belegt ist nur die Beobachtung, nicht die Ursache. Die Falle liegt im
  **Ablesen**: `get_status` liest die *Commit-Status*-API, `ci.yml` erzeugt aber
  *Check-Runs* — `total_count: 0` heißt dort „falsche Frage gestellt", und
  `mergeable_state: unstable` sieht aus wie „Checks laufen noch", heißt aber „es
  gibt keine". Verlässlich sind die nach `branch` gefilterte Lauf-Liste und
  `git ls-remote`. Steht ein PR ohne Lauf da: Push auf den Zweig **oder**
  Schließen + sofortiges Wiederöffnen erzeugt ihn.
  <sub>Volle Zeitleiste: Archiv.</sub>

---

## 8. ARBEITSWEISE

- **Drei-Rollen-Disziplin:** **Claude** (in Easys Slack/Chat) formuliert Prompts &
  berät; **die Code-Session** (dieses Repo) baut; **Easy** entscheidet & merged.
  Kein Selbst-Merge außer reiner Doku bei grünem CI.
- **Exzellenz-Selbstprüfung** je Aufgabe: Ziel-Mechanik statt „nichts kaputt";
  Fakten/Hashes belegen statt behaupten; Unverifiziertes bleibt **OFFEN** markiert.
- **Rate-Limit:** **kein Retry-Sturm** — bei Limit/Fehler **melden**, nicht blind
  wiederholen. Netz-Push mit Backoff (2/4/8/16 s), max 4 Versuche.
- **Mini-Stopp** bei fragilen Annahmen (z. B. Laufzeit-Hochrechnung > 25 min,
  nicht identifizierbarer toter Ticker, mehrdeutiger Review-Kommentar): kurz
  innehalten + Rückfrage statt bauen.
- **Guardian vor Manual-Merge** laufen lassen (Diff-Review), Urteil in den PR-Text.
- **Rebase vor Ready-for-Review (stehende Regel):** Vor jedem Ready-for-Review
  `origin/main` fetchen und **rebasen, wenn `main` sich seit Branch-Erstellung
  bewegt hat** — Handover-Konflikte **proaktiv auflösen** statt sie im PR-UI
  auflaufen zu lassen. Der Guardian prüft das künftig mit.
- **Realdaten-Review nach Strukturänderung (stehende Regel):** Nach jedem Eingriff,
  der **Population oder Datenlage** ändert (Universum, neue Wellengrade, neue
  Sammel-/Anzeige-Felder), folgt **binnen eines Laufs** ein bewusster Diagnose-Blick
  auf **ECHTE** Ergebnisse mit der Leitfrage **„Was ist hier absurd?"** —
  konstruierte Testfälle genügen NICHT. **Lesson:** der PRU-/`target_exceeded`-Fall
  blieb in allen Mocks unsichtbar, weil niemand den Fall konstruiert hatte; erst
  der Blick auf den echten Lauf (Kurs über Zielzone) deckte ihn auf.
- **Ready-Meldung nur mit Lauf-ID, Head-SHA und Zweigkopf-Abgleich (Easy-Regel
  07.08., stehend):** Wer einen PR als geprüft meldet, nennt **die Lauf-ID**, **den
  Head-SHA, gegen den die CI gelaufen ist**, und **bestätigt, dass dieser SHA der
  aktuelle Zweigkopf ist** (`git ls-remote origin refs/heads/<zweig>`). Ohne alle
  drei Angaben ist es keine Ready-Meldung.
  **Grund (am 07.08. teuer gelernt, s. Abschnitt 7):** ein PR kann **ungeprüft-leer**
  dastehen statt ungeprüft-rot — am 06.08. abends über Stunden, aus einer Ursache,
  die von hier aus nicht feststellbar ist. `mergeable_state: unstable` und ein leeres
  Ampelfeld sehen dabei aus wie „Checks laufen noch", heißen aber „es gibt keine".
  Ein grüner Lauf gegen einen **überholten** SHA ist derselbe Trugschluss in der
  zweiten Form. Die Regel greift, **ohne** dass man die Ursache kennen muss.
- **Handover-Eintrag nennt die eigene PR-Nummer (Easy-Regel 19.10.2026,
  stehend, s. PR #191):** ein PR kann seine eigene Nummer erst NACH dem
  Anlegen kennen — der Handover-Eintrag nennt sie trotzdem, als Platzhalter
  beim Anlegen (z. B. „NACH DEM ANLEGEN NACHZUTRAGEN"), **nachgetragen im
  selben PR** per Zusatz-Commit, sobald GitHub die Nummer vergeben hat.
  **Grund:** der Handover-Wächter/-Bot (`erkenne_handover_luecke`/
  `handover_sync.py`, Klasse 7) erkennt einen PR nur über seine Nummer im
  Handover-Text als abgedeckt — eine Karenzzeit (`KARENZ_TAGE = 3`, PR
  #191) schützt zusätzlich vor dem Zeitfenster zwischen Merge und
  Nachtrag, ersetzt den Nachtrag selbst aber NICHT.
- **Wiedervorlagen im Block nachtragen (Easy-Regel 25.10.2026, stehend,
  Auftrag 2 von 6):** jede neue Wiedervorlage, die im Fließtext entsteht
  (ein Datum, zu dem Easy etwas wieder vorlegen will), wird **im selben
  PR** auch in den maschinenlesbaren Block `<!-- WIEDERVORLAGEN-START -->`
  … `<!-- WIEDERVORLAGEN-ENDE -->` (Abschnitt 3) eingetragen — sonst sieht
  `health_check.check_wiedervorlagen` sie nie. Erledigte Termine bekommen
  `status: erledigt` **plus Erledigungsdatum**, werden aber nicht gelöscht
  (Nachvollziehbarkeit). **Grund:** der Block ist die einzige Quelle, die
  der Digest tatsächlich liest — ein Termin nur im Fließtext bleibt für
  immer unsichtbar für die Automatisierung.
- **Absolute Vorsicht, kein Risiko:** additiv, fail-soft, `report.json`/Score/
  Ranking/Population unberührt, Revert-Weg im PR-Text.
- **Technische Schutz-Sperre (Auftrag 3 von 6, Easy-Entscheid 24./25.10.2026,
  PR #200), OPTION 4 — OHNE Freigabe-Label:**
  Zonen-PRs (Zonen-Liste: `scripts/schutz_zonen.py`) sind **immer rot**,
  unabhängig von Titel oder Label — es gibt technisch KEINEN Weg zur
  Grünfärbung (`.github/workflows/schutz_sperre.yml`,
  `scripts/schutz_sperre.py`). **Agenten mergen nie bei roter Prüfung —
  Easy mergt Zonen-PRs selbst, trotz roter Sperre, wenn die Änderung
  gewollt ist.** Grund für OPTION 4 statt Freigabe-Label: Easy und Code/ein
  Agent sind für GitHub **dasselbe Konto** (belegt an PR #199:
  `ready_for_review`/`merged` durch Easy und die PR-Erstellung durch Code
  zeigen denselben `actor.login`, beide `performed_via_github_app: null`)
  — ein Label, das „nur Easy" setzen soll, wäre technisch nicht von einem
  Agenten-Label zu unterscheiden. **Die Sperre schützt vor dem FEHLER
  eines Agenten (versehentliche Änderung einer geschützten Zone), NICHT
  vor einem ABSICHTLICHEN Regelbruch über dasselbe Konto** — das ist eine
  bewusst akzeptierte, dokumentierte Grenze. Ruleset "Main" auf main muss
  Easy selbst aktivieren (NICHT automatisch eingestellt) — Pflichtprüfung
  dort ist weiterhin NUR `test` (ci.yml), NICHT `schutz-sperre`, sonst
  könnte Easy einen Zonen-PR gar nicht mehr selbst mergen.
  *(überholt: Ruleset bleibt aus — Entscheid 14.11.2026, Abschnitt 8)*
- **Wartung 26.10.2026 rot = bekannter Chromium/dbus-Flake, kein Defekt
  (Lauf https://github.com/easywebb911/Elliott-Report/actions/runs/40330424836):**
  `test_verlustbild_viewport.py::test_kein_horizontales_ueberlaufen_bei_360_und_390px`
  (Timeout, dbus-Verbindung) — derselbe `ci.yml`-Lauf auf demselben Commit
  (`ac5690d`) war grün, Runner weiterhin Ubuntu 24.04 (kein Wechsel auf 26).
  „Struktur-Pruefungen liefen nicht mehr" war Folge, nicht Ursache: der
  Schritt danach hat kein `if: always()` und wird bei JEDEM Testfehler
  übersprungen. Zusätzlich behoben (Testdaten-Drift, Muster #197):
  `tests/test_episoden_split_marker.py`/`tests/test_sammlungs_schutz.py`
  prüfen die exakten historischen Listen jetzt gegen einen unveränderlichen
  Git-Snapshot (`43b4376`) statt die weiterwachsende Live-Sammlung, plus
  Teilmengen-Prüfung gegen die Live-Datei (nichts darf verschwinden).
- **26.10.2026 — Chromium/dbus-Flake behoben (PR #203), Ursache
  und Gegenmittel für den obigen Eintrag:** vier belegte CI-Läufe
  (39326459878 19.10., 40115695470 24.10., 40330424836 26.10. [Wartung,
  s. oben], 40378253593 26.10.) mit identischem Muster — `_miss_overflow()`
  in `tests/test_verlustbild_viewport.py` liefert NIE stdout und wird nach
  GENAU 30 s per SIGKILL beendet (returncode -9), stderr jedes Mal exakt
  eine Zeile `dbus/bus.cc: Failed to connect to the bus`. `ubuntu-latest`
  hat keine D-Bus-Session; Chromiums GLib-Autolaunch wartet dort bis zum
  vollen Timeout. Fix: `DBUS_SESSION_BUS_ADDRESS=/dev/null` im Testprozess
  (Parse schlägt sofort fehl, kein Autolaunch-Warten) + begrenzter
  Wiederholversuch (höchstens 2, NUR für `ChromiumInfraFehler`, eine echte
  Layout-Abweichung wird nie wiederholt, kein skip/xfail). Nur Testcode
  geändert. 20x lokal hintereinander grün (kein Retry nötig, ~1,6 s/Lauf).
- **30.10.2026 — Stichtage belegt (PR #205):** vier offene/Platzhalter-
  Stichtage aus #194, #196, #198, #202 per Git-Historie/Workflow-Läufen
  belegt (s. docs/validation_registry.md, Eintrag "30.10.2026 — Stichtage
  belegt", volle Merge-Hashes/UTC und Lauf-Belege dort). Kurz: #194
  (Schatten-Score) und #202 (`data_source`) teilen sich denselben
  Stichtag-Lauf — `daily.yml` Lauf #161, 2026-10-27T01:37:06Z —, weil
  `daily.yml` zwischen dem #194-Merge (24.10.) und diesem Lauf (27.10.)
  drei Tage lang nicht lief (Lücke 25./26.10., per Lauf-Nummern 160→161
  ohne Zwischenlauf belegt); #196 (Daten-Abdeckungs-Wächter) und #198
  (Wiedervorlagen) teilen sich den Midday-Lauf #33 (26.10. 18:09 UTC,
  Commit `43b4376`) als ersten SCHREIBENDEN Lauf danach. `scripts/
  auswertung_stichtage.py`s `SCHATTEN_STICHTAG_UTC` ist jetzt gesetzt
  (war `None`). PR-Nummern dieser Sequenz: #194, #196, #198, #199, #200,
  #201, #202, #203.
  **Nebenbefund, seit PR #206 behoben (s. u.):** `tests/
  test_status_verteilung.py` hatte zwei rote Tests durch die JS/Python-
  Rundungs-Diskrepanz bei einem exakten `.25`-Fall, seit die Live-
  Sammlung auf n=240 gewachsen ist — vorbestehend auf `main`, von diesem
  PR nicht verursacht, s. Registry-Eintrag für Details.
- **30.10.2026 — JS/Python-Rundungs-Diskrepanz behoben (PR #206), blockierte
  #203/#204/#205:** `tests/test_status_verteilung.py`/`tests/
  test_verlustbild_anzeige.py` rechneten Prozentwerte mit Pythons `round()`
  (Bankers-Rundung) nach, die App rundet mit `Math.round()` (immer halb
  nach oben). Bei einem exakten `.5`-Promille-Grenzfall mit GERADEM
  unterem Nachbarn (realer Auslöser: 51/240*1000 = 212,5 exakt) rundet
  `round()` ab (212 -> 21,2 %), `Math.round()` auf (213 -> 21,3 %) — zwei
  verschiedene Regeln für denselben Rechenweg. **Erster Lösungsversuch
  vom Guardian widerlegt:** `_pct_wie_js()` rundete zunächst auf dem
  EXAKTEN Dezimalbruch (`Decimal`/`ROUND_HALF_UP`) — das ist NICHT
  allgemeingültig äquivalent zu `Math.round`, weil JS `n/total*1000` als
  IEEE754-Double berechnet, BEVOR gerundet wird, und dieser Double bei
  Nennern wie 400/800/1200/2000 knapp UNTER dem exakten `.5` liegt
  (`201/400*1000` = `502,49999999999994` in JS UND Python-`float`,
  bitidentisch — `Math.round` rundet dort ab, eine Decimal-exakte Rundung
  hätte fälschlich aufgerundet, per echtem `node`-Lauf verifiziert).
  Endgültiger Fix: `n/total*1000` als Python-`float` (bitidentisch zu JS),
  danach `math.floor(x + 0.5)` — `Math.round`s eigener Algorithmus auf
  demselben Float-Wert. NUR Testcode geändert, App (`Math.round`)
  unangetastet. 21 Tests (6 synthetische Randfälle + 4 Guardian-
  Gegenbeispiele bei Nennern 400/2000 je Datei + 3 Mutationsproben, die
  sowohl `round()` als auch die verworfene Decimal-Fassung als rot
  belegen). Gegrept, keine weiteren gleichartigen Fälle gefunden (`tests/
  test_schema.py` rundet nur gegen Pythons eigenen Produktionscode, kein
  JS-Vergleich).
- **30.10.2026 — #204 = Bot-PR (handover-sync), am 30.10.2026 per
  Merge-Commit statt Squash gemergt; harmlos, Nummer hier genannt.**
  (Dieser Nachtrag: PR #207.)
- **30.10.2026 — ntfy-Weiterleitung (Auftrag 4 von 6, Easy-Entscheid,
  PR #208):** Neuer, kleiner Workflow
  `.github/workflows/ntfy_weiterleitung.yml` (NUR `workflow_dispatch`,
  `permissions: {}`), den geplante Agenten starten können, um Easy per
  ntfy zu benachrichtigen, OHNE `NTFY_TOPIC` zu kennen — dasselbe Secret
  wie `scripts/notify.py`, kein neues. Baut über `scripts/ntfy_payload.py`
  (abhängigkeitsfrei) ein sicheres JSON-Payload (ntfys JSON-Publish-API,
  `POST https://ntfy.sh/`, NICHT der Header-Modus-Pfad `/{topic}`, den
  `notify.py` weiter nutzt) und sendet es per `curl --data-binary`.
  **Regel: Agenten benachrichtigen Easy NUR über
  `ntfy_weiterleitung.yml`; Meldungstexte kurz und ohne
  Zugangsdaten/Kontodaten (Repo öffentlich, Lauf-Inputs und Logs sind
  lesbar).** Kein Eingabewert steht je direkt als `${{ inputs.* }}`/
  `${{ github.event.* }}` in einem `run:`-Block (strukturell per Test
  erzwungen) — nur über `env:` ins Skript. `.github/workflows/` ist
  bereits als Verzeichnis-Präfix geschützt (`schutz_zonen.py`), kein
  neuer Zonen-Eintrag nötig; `schutz-sperre` ist für diesen PR
  erwartungsgemäß rot. `scripts/notify.py`/`health_check.py` unangetastet
  (GRENZEN, nicht Teil dieses Auftrags: Agenten-Mechanik, Auto-Merge).
- **Auftrag 5 (Wächter-Agent) ruht seit 30.10.2026:** geplante Sitzungen
  über das Trigger-Werkzeug haben keinen Repo-/GitHub-Zugang (belegt am
  Sofort-Test, Aufgabe deaktiviert, ID `trig_01KveCoSKHa57F5bn3on73Rc`);
  Start erst nach Ruleset (Laptop) und aus einer Sitzung mit angehängtem
  Repo. (Dieser Nachtrag: PR #209.) *(überholt: Ruleset bleibt aus — Entscheid 14.11.2026, Abschnitt 8)* — neue
  Wiedervorlage Auftrag 5: 04.01.2027.
- **31.10.2026 — Token-Prüfung der Push-Workflows (read-only):** `daily.yml`,
  `maintenance.yml`, `midday_report_refresh.yml` und `daily_retry_watcher.yml`
  pushen alle mit dem Standard-GITHUB_TOKEN als `github-actions[bot]`. Kein
  PAT, kein Deploy-Key. Ergebnis: Das Ruleset „Main" (Bypass nur GitHub
  Actions, Pflichtprüfung nur „test") blockiert sie laut Dateilage nicht. Ein
  echter Push unter dem Ruleset ist noch nicht bewiesen. **Hinweis:** Der
  Bypass „GitHub Actions" ist pauschal. Neue Workflow-Dateien mit
  `contents: write` werden weiter nur von Easy gemerged. (Dieser Nachtrag:
  PR #210.) *(überholt: Ruleset bleibt aus — Entscheid 14.11.2026, Abschnitt 8)*
- **03.11.2026 — PR #211: Close-Rohwert der verworfenen letzten Zeile ins
  Log (nur Logging).** Teil 1 des Auftrags (`mark_stale_market_records.py`
  auf die sitzungsbewusste Regel umstellen) bewusst **nicht** umgesetzt:
  harte Grenze in `tests/test_sammlungs_schutz.py` (Zeilen 543–545,
  989–996).
- **03.11.2026 — PR #212: neues Skript `scripts/mark_prevclose_entry_
  records.py`, Marker `prevclose_entry_suspect` (sitzungsbewusste Regel,
  getrennt von `stale_market_suspect`).** Dry-Run: 23 Records an 10 Tagen
  seit 20.10. Noch **kein** `--live`-Lauf, `forward_collection.json`
  unverändert. Rückweg: Revert des PR, bei gelaufenem `--live` zusätzlich
  `--purge --live`.
- **Befund 03.11.2026 — DE-Kurse 1 Handelstag zurück:** 115 von 117
  DE-Tickern verwarfen die 02.11.-Zeile wegen nicht-endlichem Close.
  **Korrigierte Zählung** (nachgerechnet gegen alle committeten
  Tagesläufe 20.10.–03.11., 11 Läufe insgesamt): **10 von 11** zeigten die
  `bar_freshness`-Warnung, nur 30.10. blieb still — **nicht** „7 von 9" wie
  in einem früheren Bericht dieser Sitzung behauptet (der hatte 23.10. und
  24.10. übersehen, beide ebenfalls mit Warnung). Ursache weiterhin
  **offen**; der Rohwert des Close steht ab dem nächsten Tageslauf im Log
  (PR #211). Die Sammlung friert bei Lag 1 den Vortageskurs ein (heute:
  NDX1.DE, DEQ.DE, AOF.DE).
- **11.11.2026 — Wiedervorlage 04.11. (Rohwert-Log) ERLEDIGT:** In allen 6
  Tagesläufen 04.11. bis 11.11. war der Rohwert der verworfenen Zeile
  ausschließlich `nan`, immer die letzte Zeile. DE: jeden Tag dieselben 115
  Ticker. US: am 07.11. und 11.11. je 22 Ticker. Ursache, warum Yahoo die
  letzte Xetra-Zeile leer liefert, bleibt **OFFEN**.
- **11.11.2026 — Wächter-Befund (Lauf #40,
  https://github.com/easywebb911/Elliott-Report/actions/runs/42945033172):**
  10 Funde. 8× „Testdaten veraltet" sind Fehlalarme (eingefrorener Snapshot
  `43b4376`, Stichtag-Fenster, Wächter-Eigenbeispiele). Fund „Handover
  veraltet" (#213 fehlt) durch #214 behoben. Fund „Dokumentation fehlt"
  (`config.py` `SOURCE_COVERAGE_RING_MAX`) ist inhaltlich schwach; die
  eigentliche Lücke: `SOURCE_COVERAGE_RING_MAX`,
  `SOURCE_COVERAGE_WINDOW_HOURS` und `SOURCE_COVERAGE_WINDOW_DAYS` fehlen in
  `docs/validation_registry.md`.
- **11.11.2026 — Ruleset „Main" (id 19583923), Stand 11.11.:** Enforcement
  DISABLED, kein Ziel, Bypass-Liste leer. Die Einrichtung vom 06.11. ist
  **NICHT** erfolgt. Wiedervorlage 06.11. bleibt offen. *(überholt: Ruleset bleibt aus — Entscheid 14.11.2026, Abschnitt 8)*
  **Bot-PRs, Stand
  korrigiert (14.11.2026, ersetzt den Hinweis vom 11.11.):** Der Lauf für
  „test" wird auf Bot-PRs angelegt, wartet aber auf Freigabe
  (`action_required`). Belege: #175 grün nach Freigabe, #187 rot nach
  Freigabe, #195/#204/#214 ohne Freigabe „failure mit 0 Jobs". #204 und
  #214 wurden ohne laufende Tests gemergt (Doku-PRs, kein Schaden). Seit
  #216 startet der Handover-Bot `ci.yml` selbst per `workflow_dispatch`.
  **BEWEIS OFFEN:** Der nächste Bot-PR muss „CI / test" ohne Freigabe-Tap
  zeigen.
- **11.11.2026 — Offen, Easys Entscheidung:** (a) Registry-Eintrag für die
  drei Werte (geschützte Zone, Easy mergt, am besten zusammen mit der
  Entscheidung zu den Schwellen), (b) Wächter von Fehlalarmen befreien.
- **14.11.2026 — ENTSCHEIDUNG Easy: Ruleset „Main" (id 19583923) bleibt
  dauerhaft AUS (Disabled).** Grund: In der Bypass-Liste am iPhone war
  „GitHub Actions" nicht auffindbar (nur Apps wie Claude, Copilot; ob weiter
  unten doch vorhanden, ungeprüft). Ein aktives Ruleset mit Pflichtprüfung
  „test" könnte die täglichen Daten-Commits der Workflows blockieren.
  Schutz bleibt: `schutz-sperre`, Guardian, Easy mergt Zonen-PRs. Leichte
  Variante (nur Force-Push und Löschen sperren, ohne Pflichtprüfung) bleibt
  als Option, **nicht beschlossen**.
- **14.11.2026 — Folgen daraus:** Die Wiedervorlagen „Ruleset Main am Laptop
  einschalten" und „Nach Ruleset-Einschalten zweistufig prüfen (Doku-PR,
  daily-Lauf)" sind **ENTFALLEN** (geschlossen mit Verweis auf die
  Entscheidung oben). Klasse-A-Selbstmerge des Agenten war an das Ruleset
  gebunden und entfällt; Auftrag 5 startet im Beobachtungsmodus (Entscheid
  30.10.), mergt nichts selbst. Die Wiedervorlage zu Auftrag 5 (Zugangsweg
  klären) bleibt **OFFEN**. Die Wiedervorlage „Fenster-Schwellen nach
  Baseline feinjustieren" bleibt ebenfalls **offen**.
- **14.11.2026 — Edge-Lit-Check: NULLBEFUND.** Kein neuer Beleg für einen
  Vorsprung. Fibonacci-Level: kein Sonderstatus belegt (zu den
  Extension-Zonen nichts Belastbares gefunden). Chance-Risiko: ändert die
  Trefferquote, nicht den Erwartungswert bei Zufallskursen; zählt für
  Positionsgröße, nicht als Edge-Beleg.
- **14.11.2026 — Vormerkungen für 07.12. (VORSCHLAG Claude, Entscheidung bei
  Easy, nichts umgesetzt):** (a) mittlerer R-Wert (`r_multiple`) gegen
  Zufalls-R, (b) Transaktionskosten abziehen, besonders bei
  DE-Nebenwerten, (c) Trennt der Fib-Bonus? Nur explorative Zusatzfrage,
  Hauptwertung unberührt, keine Post-hoc-Variante.
- **07.12.2026 — Easy-Entscheid: Stale-Sperre aufgelöst (#162, #212).**
  (1) **Option 1 aus #162 gilt:** Der sitzungsbewusste Marker
  `prevclose_entry_suspect` (`scripts/mark_prevclose_entry_records.py`,
  #212) ist die parallele Funktion mit eigener Liste. Die alte Regel
  (`mark_stale_market_records.py`, `stale_market_suspect`) bleibt
  unangetastet. Die HARTE SPERRE umfasst beide Marker und ist mit diesem
  Entscheid aufgehoben.
  (2) **Offizielle Auswertung:** Alle reifen Records zählen. Ausgeschlossen
  bleibt nur, was der Code heute schon ausschließt (PRU-Fälle,
  `invertiertes_risiko_bei_anlage`). Zusätzlich gibt es eine Zeile „ohne
  Vortageskurs" (Treffer laut Dry-Run des Markers), ausdrücklich
  **EXPLORATIV** beschriftet.
  (3) **Transparenz:** Die Zahlen beider Varianten waren vor dem Entscheid
  bekannt (Diagnose 07.12., Dry-Run 97 Treffer, Schatten-Kohorte 37 von
  78 reifen Fällen betroffen; Quelle: `python scripts/mark_prevclose_entry_
  records.py --date 2026-12-07` ohne `--live`, Kohorten wie in
  `scripts/auswertung_stichtage.py`). Gewählt wurde die vorab festgelegte Regel,
  nicht die günstigere Zahl.
  (4) **Weiter offen, NICHT mitentschieden:** `--live` des Markers,
  Aufnahme in `MARKERS` (`scripts/filter_sensitivity_sammlung.py`),
  Hinweis in `docs/validation_registry.md`. Die Wiedervorlage dazu im
  Block WIEDERVORLAGEN bleibt deshalb **offen**.
  (5) Beide Fassungen der Sperre (Abschnitt 4, Eintrag 03.10.2026 #162,
  und der Eintrag zu `evaluate_nicht_invalidiert.py`) verweisen hierher;
  ihr Text bleibt stehen.
- **07./08.12.2026 — Score-Auswertung (offiziell): NICHT BESTANDEN.**
  Quelle der Zahlen: Code-Berichte der Sitzung 07./08.12.2026 (nur lesend
  gerechnet, nicht committet; `scripts/auswertung_stichtage.py`). Im Repo
  selbst liegt keine Ergebnis-Datei dazu.
  (1) **Ergebnis:** AUC **0,5707**, Untergrenze **0,4955** (< 0,5),
  **n = 297** reife Fälle. Die Registry verlangt beide Primär-Kriterien;
  weil die AUC-Untergrenze unter 0,5 liegt, steht das Gesamturteil fest.
  **Kriterium 1 (Trefferquote gegen Zufall) ist noch nicht gerechnet** —
  die Kursbasis fehlte (`data/eval_prices.json`). Nachholen: Wiedervorlage
  14.12.2026 (Lauf #4, run 49124899058). **→ Nachgerechnet 14.12.2026:
  nicht signifikant (p = 0,334), s. Eintrag „14.12.2026 — Kriterium 1“.**
  Sensitivität ohne Marker: gleiches
  Bild. Cluster-Rechnung: nur der Tag-Block liegt über 0,5.
  Zum Vergleich: 06.09.2026 (n = 101) lag die AUC bei 0,647.
  (2) **Explorativ „ohne Vortageskurs":** gleiches Bild, keine Untergrenze
  über 0,5. **Nie als Beleg zitieren.**
  (3) **Schatten-Score `score_shadow_inval_cap20` VERWORFEN:** in allen
  Varianten schlechter als der Live-Score (Differenz −0,117, Intervall ganz
  unter 0). Die Registry-Regel (#194) kennt nur „besser" oder „nicht
  entscheidbar" — formal also „nicht entscheidbar", in der Sache
  **schlechter**.
  (4) **Easy-Entscheide:** Score **unangetastet**; ein hoher Score ist
  **kein Kaufsignal**. Frontend-Hinweis dazu **abgelehnt** (Anzeige bleibt).
  Regime-Analyse **GESTRICHEN** (293 risk_on gegen 4 risk_off — daraus
  folgt nichts). 53-Fälle-Verlängerung **GESTRICHEN** (Fälle durch
  Nichttreffer vorselektiert). Economic-Edge-Report bleibt **geparkt**.
  Setup-Typ-Befund (Trefferquote W4 0,58 gegen W2 0,34; AUC innerhalb
  eines Typs ~0,49) **nur beschreibend**, kein Score-Umbau.
  (5) **Leitlinie ab 08.12.2026: Alles ordnet sich dem Thema Edge unter.**
  Andere Arbeit nur, wenn sie der Edge-Messung dient oder deren Daten
  sauber hält.
  (6) Die Wiedervorlage „Score-Review" (07.12.) steht im Block weiter
  **offen** — ihr Abschluss ist nicht Teil dieses Nachtrags (Easy).
- **13.12.2026 — Easy-Entscheid: Präregistrierung H-EDGE-1 (Edge in R gegen
  Zufalls-Einstieg).** Wortlaut und alle Regeln in `docs/validation_registry.md`,
  Abschnitt „13.12.2026 — Präregistrierung H-EDGE-1"; Skript
  `scripts/edge_r_zufall.py` (#222), Prüfsumme und Konstanten per
  `tests/test_h_edge_1_praereg.py` festgenagelt. Kern: Fälle ab
  2026-12-15T00:00Z; bestanden nur bei Mittel(Setup-R − Zufall-R) ≥ 0,3 R UND
  t > 3 UND Ticker-Block-Untergrenze > 0; einmalig bei n = 150 rechenbaren
  Fällen, spätestens 30.06.2027, sonst „nicht entscheidbar". **Keine
  Zwischenblicke** — bis dahin nur zählen (`--abdeckung`); `--auswerten`
  verweigert Altfälle und gibt vor n = 150 nur die Anzahl aus. Lauf #1 der
  Kursbasis (run 49124851723): 352/353 Ticker mit Kursen (HAB.DE fehlt),
  0 fehlende Eröffnungskurse, 306 von 354 Altfällen technisch rechenbar
  (nur Technikprobe, keine Ergebnisse angesehen); die 18 „unlogischen"
  Fälle sind alle Signal-Fehler (13× Stopp ≥ Signalkurs, 5× Ziel ≤
  Signalkurs). **Offen, Easy-Entscheid:** Status `open_fehlt` und
  `zufall_nicht_rechenbar` (je 0 in Lauf #1) als Ausschluss zulassen?
  Zweite Hypothese (Vergleichsregel) folgt mit eigenem Stichtag.

- **14.12.2026 — Easy-Entscheid: `SCORE_REVIEW_BY` = 2027-06-30** (= spätester
  Auswertungstag H-EDGE-1; vorher 2026-12-07). Nachgezogen: `config.py`,
  menschliche Kopie in `docs/validation_registry.md` („Score-Status &
  Review-Wecker"), Test `tests/test_notify_skriptstart.py`. Anlass: der Test
  `test_der_review_wecker_kennt_sein_datum_wieder` wurde am Montag nach dem
  verstrichenen Termin rot (der Wecker schlägt dann an und schreibt die
  erwartete Log-Zeile nicht) — auch auf `main`. Der erste Wecker-Push nach
  dem neuen Termin käme am Montag, 05.07.2027.

- **14.12.2026 — Easy-Entscheid: Präregistrierung H-EDGE-2 (Vergleichsregel
  „starke Aktie + kurzer Rücksetzer", ohne Elliott).** Wortlaut in
  `docs/validation_registry.md`, Abschnitt „14.12.2026 — Präregistrierung
  H-EDGE-2"; Regel als zweite Fall-Quelle `h_edge_2` in
  `scripts/edge_r_zufall.py`, eingefrorenes Universum
  `scripts/h_edge_2_universum.json` (US 236, DE 117), beides per
  `tests/test_h_edge_2_praereg.py` gepinnt. Kern: Signaltage ab 16.12.2026;
  6-Monats-Rendite im oberen Drittel, Schluss 3–8 % unter dem 20-Tage-Hoch,
  je Markt und Tag die 5 stärksten, je Ticker ein offener Fall; Stopp =
  Schluss − 2 × ATR(14), Ziel = 20-Tage-Hoch; Einstieg Eröffnung am Folgetag.
  Ausstieg, Kosten, Zufall, Bestehen und Ausschlüsse wie H-EDGE-1.
  **Ausgewertet am selben Tag wie H-EDGE-1** (Option 1, wegen bis zu 10
  Fällen pro Tag wäre n = 150 sonst schon nach wenigen Wochen erreicht),
  Mindest-n 150. Beschreibender Vergleich H-EDGE-1 gegen H-EDGE-2 nur ab
  16.12.2026. `kurse_holen` ruft jetzt config UND die eingefrorene Liste ab.
  Die Prüfsumme des Edge-Skripts im H-EDGE-1-Abschnitt wurde deshalb neu
  gesetzt; H-EDGE-1-Verhalten unverändert (alle H-EDGE-1-Tests unverändert
  grün). Echte Abdeckung konnte in der Sitzung nicht gezählt werden
  (Artefakt-Download vom Proxy gesperrt; vor dem 16.12. gäbe es ohnehin
  keine Signaltage).

- **08.–14.12.2026 — Edge-Programm (Überblick).** PRs: **#221**
  (geplante `daily`-Läufe, die in eine Sitzung fallen → `REPORT_ONLY`,
  keine Records), **#222** (`scripts/edge_r_zufall.py` +
  `.github/workflows/edge_r_kurse.yml`, Edge in R gegen Zufalls-Einstieg),
  **#223** (Präregistrierung H-EDGE-1), **#224** (`SCORE_REVIEW_BY` =
  2027-06-30), **#225** (Präregistrierung H-EDGE-2). Details je PR in den
  Einträgen oben und in `docs/validation_registry.md`.
  **Kernbefunde:** (a) Der DE-Vortageskurs entsteht bei geplanten Läufen,
  die erst ab 00 UTC starten (GitHub-Verzögerung 3,5–23 h, laut PR-Text #221);
  betroffen 81 von 82 Nacht-DE-Records (Quelle: Code-Bericht, im Repo nicht
  abgelegt). Für die Edge-Messung gelöst: Einstieg = nächste Eröffnung
  (#222). Die **Altsammlung bleibt betroffen**. (b) R-Streuung 0,681,
  Fallrate ~65 pro Monat (Quelle: Code-Diagnose 08.12., im Repo nicht
  abgelegt). (c) Kosten-Annahme US 0,10 % / DE 0,30 % je Hin- und
  Rückweg (`KOSTEN_PROZENT` in `scripts/edge_r_zufall.py`, #222); Easys
  echte Kosten sind noch nicht genannt.
  **Arbeitsregel (Easy, 14.12.2026):** Claude startet Läufe, die nur lesen,
  selbst. **Mergen bleibt bei Easy.** *(ergänzt 17.12.2026: grüne PRs
  mergt Claude selbst — s. Eintrag „17.12.2026 — MERGE-REGEL")*
- **14.12.2026 — Nachtrag PR-Verweise** (der Wächter meldete sie als
  fehlend im Handover; Titel laut GitHub): **#215** (11.11., Handover:
  Rohwert-Wiedervorlage erledigt, Wächter-Befund 11.11., Ruleset-Stand),
  **#217** (14.11., Handover: Ruleset bleibt aus, Bot-PR-Stand korrigiert,
  Edge-Lit-Check), **#219** (30.11., Test chart-vorschau: Pixel-Reihenfolge
  der Zonen aus den Preisen), **#220** (07.12., Handover: Stale-Sperre
  aufgelöst). Inhalte stehen bereits in den Einträgen oben.
- **14.12.2026 — Stale-Sperre im Block WIEDERVORLAGEN:** Es gibt dort
  **keinen** eigenen Eintrag nur für die Sperre (so schon in #220
  gemeldet). Darum nichts auf erledigt gesetzt. Die Sperre selbst ist seit
  07.12.2026 aufgehoben (Eintrag oben); offen bleibt nur der
  prevclose-Marker (`--live`, `MARKERS`, Registry-Hinweis).
- **14.12.2026 — Kriterium 1 der Auswertung 07.12. nachgerechnet: NICHT
  signifikant. Gesamturteil „NICHT BESTANDEN" damit vollständig belegt.**
  Gerechnet nur lesend, nichts committet außer diesem Eintrag:
  `python scripts/evaluate.py --sammlung <Datei> --kurse <Datei> --out
  /tmp/…` (Ausgabe außerhalb des Repos; `data/forward_collection.json` und
  `data/evaluation/ergebnis.json` per MD5 vorher = nachher geprüft).
  **Population:** `data/forward_collection.json` aus Commit `d426248`
  (05.12.2026, letzter Daten-Commit vor der Auswertung am 07.12.) — ergibt
  genau **297** auswertbare Fälle (gesammelt 342, gereift 303,
  PRU-Ausschluss 6), dieselbe AUC **0,5707** wie offiziell.
  **Kursbasis:** Artefakt `eval-prices-snapshot` aus Lauf #4 (run
  49124899058, 13.12.2026), Datei `eval_prices_snapshot.json`.
  **Ergebnis:** 127 von 297 Treffern = **42,76 %**; Zufall im Mittel
  **41,65 %** (5–95 %: 38,05–45,45 %), **p = 0,334** bei 10.000 Ziehungen,
  Seed 20260728; nach Holm unverändert nicht signifikant. Die AUC bleibt
  nach Holm signifikant (p korrigiert 0,037), reicht laut Registry allein
  aber nicht. Zeitraum der Fälle 22.07.–20.11.2026.
  **Abweichung, gemeldet statt geglättet:** In diesem Lauf liegt die
  AUC-Untergrenze bei **0,4935**, im Eintrag 07./08.12. steht **0,4955**.
  Beide liegen unter 0,5, das Urteil ändert sich nicht. Vermutete Ursache
  (unbelegt): Mit Kursbasis zieht `evaluate.run` zuerst die Zufallstage,
  dadurch läuft der Bootstrap auf einem anderen Stand des Zufallsgenerators.
  **In Alltagssprache:** Die Setups treffen kaum öfter als zufällige Tage.
  Der Score ist kein Kaufsignal; die Edge-Frage beantworten H-EDGE-1/-2.
- **14.12.2026 — Easy-Entscheid: Wiedervorlagen „Score-Review" (07.12.) und
  „Gesamtdurchgang" (24.11.) geschlossen.** Score-Review: Auswertung fertig
  (Einträge 07./08.12. und Kriterium 1), alle Teilpunkte entschieden —
  Schatten-Score verworfen, Regime-Analyse gestrichen, Economic-Edge-Report
  geparkt, Stale-Sperre aufgelöst. Gesamtdurchgang: überholt, er sollte
  dieses Review vorbereiten. **Weiter offen** bleibt die Wiedervorlage zum
  `prevclose_entry_suspect`-Marker (eigener PR).
- **14.12.2026 — BEFUND Lauf-Verzug: GitHub startet den geplanten
  Tageslauf immer später; Risiko für die Fallzahl von H-EDGE-1.** Nur
  gelesen (GitHub-API, Workflow `daily.yml`, Ereignis `schedule`; Cron
  `45 22 * * 1-5` UTC). Startstunden (UTC) der geplanten Läufe:
  Oktober 0–3 Uhr (23 Läufe), November 2–6 Uhr (20 Läufe), Dezember bis
  12.12. 3–21 Uhr (10 Läufe, davon 4 um 11 Uhr). **In eine laufende
  Sitzung fielen: Oktober 0, November 0, Dezember 5 von 10** — Läufe #186
  (01.12., 11:11, DE), #187 (02.12., 17:49, US), #189 (04.12., 11:15, DE),
  #193 (10.12., 10:48, DE), #194 (11.12., 11:46, DE); geprüft mit
  `in_session.im_sitzungsfenster` + `market_calendar.is_trading_day`, wie
  der Schritt aus #221. **Folge:** Seit #221 legt ein solcher Lauf keine
  Records an (beide Märkte). Seit dem Merge von #221 (13.12.) lief noch
  kein geplanter Lauf — die Wirkung ist also noch nicht real gesehen.
  **Überschlag, keine Messung:** 128 Handelstage vom 15.12.2026 bis
  15.06.2027 × ~3,5 neue Records je Lauf (Oktober 3,5 · November 3,9) ×
  ~86 % rechenbar (306 von 354, Lauf #1) ≈ 385 Fälle ohne Ausfall; fällt
  die Hälfte der Läufe aus ≈ 190; bei 60 % Ausfall ≈ 155 — knapp an der
  Mindestzahl 150. **H-EDGE-2 ist nicht betroffen** (wird aus der
  Kursbasis nachgerechnet, nicht aus der Sammlung). **Offen, Easys
  Entscheid, nichts gebaut:** Gegenmittel (z. B. andere Startzeit oder
  ein zweiter Versuch nach Sitzungsschluss) — ungeprüft, braucht eine
  eigene Diagnose, Workflow = Schutz-Zone. Wiedervorlage 21.12.2026.
  **NACHTRAG 15.12.2026 — erster geplanter Lauf seit #221 bestätigt den
  Befund:** Lauf #196 startete am 15.12. um 16:13 UTC (Cron vom 14.12.,
  rund 17 Stunden zu spät, US-Sitzung offen). Die Sperre griff (Schritte
  „Sitzungs-Prüfung" und „Verifiziere Sammlung unverändert" grün): nur
  Bericht, **keine neuen Records**. Sammlung weiter 354, letzter Record
  vom 12.12.2026.
- **15.12.2026 — `prevclose_entry_suspect` scharf geschaltet (Easy-Entscheid
  14.12.2026, Teile a und c).** (a) `mark_prevclose_entry_records.py
  --live --date 2026-12-15`: **98 Records** markiert (96 gereift, 2 offen),
  in `data/` und `docs/data/`; sonst kein Feld geändert. (c) Hinweis in
  `docs/validation_registry.md` (Eintrag 15.12.2026). **(b) NICHT
  umgesetzt:** Aufnahme in `filter_sensitivity_sammlung.MARKERS` — Claude
  hatte das am 14.12. zuerst empfohlen und nach Lektüre der Registry
  zurückgenommen: der Eintrag 08.08.2026 legt die Sensitivitätsauswertung
  auf drei Marker fest und verbietet weitere Varianten nach Sicht der
  Ergebnisse. Easys Entscheid zu (b) steht aus (Wiedervorlage 21.12.2026).
  Rückweg: `--purge --live` (Byte-Identität geprüft) oder Revert.
  **NACHTRAG 16.12.2026 — (b) GESTRICHEN (Easy-Entscheid).** Der Marker
  kommt nicht in `filter_sensitivity_sammlung.MARKERS`. Wiedervorlage
  erledigt.
- **16.12.2026 — DIAGNOSE Lauf-Verzug (nur gelesen, nichts gebaut).**
  (1) **Der Verzug betrifft alle geplanten Workflows, nicht nur `daily`:**
  `midday_report_refresh` (Cron 12:00 UTC) startete am 15.12. um 09:23 UTC
  des Folgetags, `staleness_check` (06:00) um 23:41, `maintenance`
  (Mo 06:30) am 15.12. um 02:25. Ursache liegt also bei GitHubs Zeitplan,
  nicht im Repo. (2) **Verlauf `daily`, Median des Verzugs je Halbmonat:**
  September 1,9–2,1 h · Oktober 3,1 / 2,4 h · November 4,0 / 5,5 h ·
  Dezember (bis 15.) **12,5 h** (min 5,1, max 23,0). Bisher fiel kein Lauf
  ganz aus. (3) **Sicheres Fenster:** weder US- noch DE-Sitzung offen,
  grob 21:00–08:00 UTC; mit Cron 22:45 UTC reicht das nur bis ~9 h Verzug.
  (4) **Web-Check:** GitHub nennt Verzug bei geplanten Läufen selbst als
  möglich; als verlässlichster Weg gilt in Community-Berichten ein Anstoß
  von außen über `workflow_dispatch` (Quelle u. a.
  github.com/orgs/community/discussions/201738 — dort 8–14 h Verzug).
  (5) **Geprüft für einen Anstoß per Dispatch:** `daily.yml` hat
  `workflow_dispatch`; das Sitzungs-Gate (Zeile 132 ff.) bricht ab, wenn
  eine Sitzung läuft; die Registry zu H-EDGE-1 schränkt die Art des
  Auslösers nicht ein. **Ungeprüft:** ob ein zweiter Lauf am selben
  Kalendertag (Dispatch + verspäteter Cron) immer sauber bleibt
  (`forward_collection.py` ~Zeile 1159 behandelt den Fall; die Marker-
  Geschichte `episode_split_suspect` mahnt zur Vorsicht).
  (6) **Gegenmittel, Easys Entscheid, nichts gebaut:** A) Anstoß von
  außen zu fester Zeit (Uhr außerhalb von GitHub oder ein geplanter
  Claude-Auftrag) — am verlässlichsten, braucht einen Zugang von außen;
  B) mehrere Cron-Zeiten über den Tag — bleibt im Repo, aber Glückssache
  bei wanderndem Verzug, mehr Push-Meldungen, Workflow = Schutz-Zone;
  C) nichts tun und am 21.12. zählen.
  (7) **Nebenbefund, bestätigt Eintrag 08.–14.12.:** Seit September
  tragen DE-Records aus Nachtläufen fast alle den Vortageskurs
  (22–01 UTC: 34 von 34; 02–08 UTC: 48 von 49) — auch ein pünktlicher
  Lauf heilt das nicht. Für H-EDGE-1 unerheblich (Einstieg = nächste
  Eröffnung).
- **16.12.2026 — ABEND-ANSTOSS: Tageslauf von Hand gestartet, Probebetrieb
  beschlossen (Easy-Entscheid, Gegenmittel A).**
  (1) **Lauf-Verzug hielt an:** Plan-Lauf #197 startete am 16.12. um
  09:57 UTC (DE-Sitzung offen) → nur Bericht. Damit drei Handelstage ohne
  neue Records (14., 15., 16.12. bis zum Abend).
  (2) **Hand-Start:** Lauf #198, `workflow_dispatch`, 16.12.2026 21:40 UTC
  (run 49911651739), grün, Sitzungs-Gate grün. Ergebnis gegen den Stand
  davor verglichen: **8 neue Records** (AMT, MU, TJX, CCI, HOT.DE,
  SMHN.DE, S92.DE, EOAN.DE), Sammlung 354 → **362**; kein neuer Record
  mit Marker; 47 alte Records fortgeschrieben (normales Tagesgeschäft —
  die Läufe vom 10.–12.12. zeigen 37–41); 98 `prevclose_entry_suspect`
  unverändert. Daten-Commit `5310ff11`.
  (3) **KORREKTUR zur Diagnose vom 16.12. oben, Punkt (3):** Das Fenster
  21:00–08:00 UTC gilt nur für **geplante** Läufe. Für **Hand-Starts**
  sperrt das Sitzungs-Gate (`daily.yml` Zeile 132 ff., Bedingung
  `sitzung_beendet`) von Mitternacht Ortszeit bis Sitzungsende. Offen ist
  ein Hand-Start damit nur zwischen US-Schluss und Mitternacht Berlin:
  im Winter 21:00–23:00 UTC, im Sommer 20:00–22:00 UTC. Ein Versuch am
  16.12. um 05:35 UTC wurde deshalb gar nicht erst gestartet.
  (4) **Probebetrieb:** geplanter Claude-Auftrag „Elliott-Report
  Abend-Anstoß Tageslauf" (Kennung `trig_013pXptRhzCJDTXN2Bec5jct`),
  werktags **21:37 UTC**, startet `daily.yml` einmal, prüft das Ergebnis
  und meldet nur bei Auffälligkeit über `ntfy_weiterleitung.yml`. Er
  ändert nichts am Repo. Erster Lauf: 17.12.2026. **Ausschalten:** Easy
  sagt es Claude (Auftrag löschen) — oder hier vermerken „Abend-Anstoß
  beendet"; der Auftrag liest diesen Satz und startet dann nicht mehr.
  (5) **Offen/ungeprüft:** ob der Auftrag jeden Abend ohne Rückfrage
  durchläuft; was passiert, wenn der verspätete Plan-Lauf am selben Abend
  ebenfalls ins Fenster fällt (zweiter Lauf am selben Kalendertag).
  Bewertung am 21.12.2026 (bestehende Wiedervorlage Lauf-Verzug).
  **NACHTRAG 17.12.2026:** (a) Der verspätete Plan-Lauf #199 kam am 17.12.
  um 02:48 UTC (nur 4 h Verzug, keine Sitzung offen) und legte **3 weitere
  Records** an (DB1.DE, BFSA.DE, AT1.DE; Sammlung 362 → **365**). Gegen den
  Stand nach #198 verglichen: kein doppelter Ticker, kein neuer Marker,
  `episode_split_suspect` unverändert 10, `prevclose_entry_suspect`
  unverändert 98. Damit lief „Hand-Start abends + Plan-Lauf nachts für
  denselben Handelstag" **einmal** sauber — ein Beleg, kein Beweis.
  (b) **Fehler im Abend-Auftrag behoben, bevor er erstmals lief:** Seine
  Stopp-Prüfung fragte „hat heute schon ein Lauf Records angelegt?" über
  `last_run_date`; der Nachtlauf von 02:48 UTC trägt aber schon das neue
  UTC-Datum und hätte den Abend-Start fälschlich verhindert. Jetzt zählen
  nur Läufe desselben Abends (ab 20:00 UTC); zusätzlich prüft der Auftrag
  nach dem Start auf doppelte Ticker und neue Marker.
- **17.12.2026 — MERGE-REGEL (Easy-Entscheid): Grüne PRs mergt Claude
  selbst.** Anlass: Easy will mehr Zeit für die Edge-Suche; in drei Tagen
  fielen sechs Merges an, fünf davon nur Handover.
  **Regel:** Sind auf dem PR **beide** Prüfungen grün — `test` **und**
  `schutz-sperre` — und gibt es keinen Konflikt, mergt Claude selbst und
  meldet es in einem Satz. Ist `schutz-sperre` rot (Score, Filter,
  Registry, Sammlung, Workflows, Schutz-Zonen laut
  `scripts/schutz_zonen.py`), mergt **nur Easy** — unverändert. Die
  Sperre wird nie umgangen. Rate-Limit oder gesperrter Merge-Weg: kein
  Retry, melden. Rückweg je PR: Revert.
  **Ungetestet bei Eintrag:** ob Claudes Umgebung Merges überhaupt
  zulässt (Branch-Löschen ist dort gesperrt). Der PR mit diesem Eintrag
  ist der erste Versuch.
  **Dazu:** (a) Bot-PR **#218** (handover-sync, offen seit 17.11.)
  geschlossen — seine vier Zeilen (#215/#217/#219/#220) stehen seit #226
  im Handover; der Bot legt nur bei neuer Lücke wieder einen PR an.
  (b) Repo-Einstellung „Automatically delete head branches" ist **an**
  (per API gelesen) — Branches verschwinden nach dem Merge von selbst.
  (c) **Nächste Schritte laut Easy-Entscheid:** Wächter-Fehlalarme
  abstellen (8 von 9 Funden, Hygiene-Punkt 14); ein Morgen-Check als
  Ergänzung zum Abend-Anstoß erst nach einigen sauberen Abenden — damit
  wird die Neubewertung von Auftrag 5 (Wiedervorlage 04.01.2027)
  teilweise vorgezogen. **Nicht automatisiert, bewusst:** jede
  Auswertung von H-EDGE-1/-2 (nur zählen) und alle Edge-Entscheidungen.
  **Erster Selbst-Merge:** PR #232 (dieser Eintrag), Squash-Merge
  `049fea4c` — der Merge-Weg funktioniert aus Claudes Umgebung.
- **17.12.2026 — Wächter-Fehlalarme abgestellt (Easy-Entscheid 17.12.,
  Hygiene-Punkt 14).** Vorher 9 Funde, davon 8 `testdaten_drift`; nachher
  **1 Fund** — der echte: `SOURCE_COVERAGE_RING_MAX` fehlt in der Registry
  (Hygiene-Punkt 10, Easys Zone, Wiedervorlage 04.01.2027).
  **Alle 8 einzeln geprüft, keiner war echt:** 5 lagen in
  `tests/test_proactive_watcher.py` — das sind die Beispiel-Texte, mit
  denen der Wächter sich selbst testet. 3 waren Listen-Vergleiche
  (`ERWARTETE_FAELLE`, `ERWARTETE_PREVCLOSE_TREFFER_SEIT_2026_10_20`,
  `ERWARTETE_MARKIERUNGEN`), die seit der Reparatur vom 26.10.2026 bzw.
  per Stichtags-Fenster gegen einen **eingefrorenen** Stand prüfen und
  nicht mehr mit der Sammlung altern.
  **Änderung (`scripts/proactive_watcher.py`, keine Schutz-Zone):** zwei
  ausdrückliche Ausnahmen statt einer stillen Heuristik — (1) Kommentar
  `# waechter: eingefroren (<Grund>)` auf der geprüften Zeile oder direkt
  darüber; ohne Grund in der Klammer zählt er nicht. (2) Die eigene
  Testdatei des Wächters wird für diese Klasse übersprungen. Der Detektor
  selbst ist unverändert scharf (Tests: Marker ohne Grund, leere Klammer
  und Marker zwei Zeilen entfernt melden weiter).
  **Künftig:** Wer einen Test bewusst gegen einen festen Stand pinnt,
  setzt den Marker mit Grund — im Diff sichtbar, im Review prüfbar.
  **Neues CI-Tor:** `test_echter_repo_stand_hat_keinen_drift_fund_mehr`
  wird rot, sobald ein PR einen neuen Drift-Fund einführt — gewollt. Dann
  den Test reparieren oder, wenn bewusst gepinnt, den Marker setzen.
  Guardian 17.12.: keine Blocker; bekannte Grenzen des Markers: er wirkt
  auch aus einem String heraus und für die Zeile direkt darunter.
  Rückweg: Revert.
- **17.12.2026 — WEITERE AUTOMATISIERUNG (Easy-Entscheid „bitte
  optimieren").** Ziel: Easy hat Zeit für die Edge-Suche; Wartung läuft
  ohne ihn. Drei geplante Claude-Aufträge, alle ohne Schreibrecht am Repo
  (keine Commits, PRs, Merges), Meldung nur über `ntfy_weiterleitung.yml`:
  (1) **Abend-Anstoß** (seit 16.12., `trig_013pXptRhzCJDTXN2Bec5jct`),
  werktags 21:37 UTC — startet `daily.yml` einmal.
  (2) **Morgen-Check** (neu, `trig_01EZHzrLL37E1BnAcnXjP4gH`), werktags
  07:23 Berliner Zeit, rein lesend: Kam der Abend-Lauf? Sammlung
  unversehrt? Wächter/Wartung/CI rot? Wiedervorlage fällig? PR wartet auf
  Easy? Meldet **nur** bei echtem Befund oder nötiger Entscheidung;
  montags immer ein kurzes „alles gesund" als Lebenszeichen.
  (3) **Edge-Lit-Check** (neu, `trig_01SWchqvY2VkvWrox1A9skAH`), sonntags
  09:41 Berliner Zeit: 1–2 neue Stoßrichtungen für die Edge-Suche mit
  Umsetzbarkeits-Urteil; keine Vorschläge zu Score, Registry oder den
  laufenden Hypothesen, keine Zwischenblicke.
  **Enger als angekündigt:** Der Morgen-Check legt KEINE PRs an und
  erledigt keine Zähl-Termine — ein unbeaufsichtigter Auftrag mit
  Merge-Recht wäre ein unnötiges Risiko. Zähl-Termine (21.12., 15.01.)
  und Handover-Nachträge macht Claude im Projekt-Chat.
  **Ausschalten:** Easy sagt es Claude; jeder Auftrag wird dann gelöscht.
  **Hygiene-Backlog:** Punkte außerhalb der Schutz-Zonen arbeitet Claude
  selbst ab (ein PR je Punkt, Tests, Merge nach Merge-Regel); geschützte
  Punkte bereitet Claude als fertigen PR vor, Easy mergt.
- **17.12.2026 — Marker-Skript robust (`mark_prevclose_entry_records.py`,
  keine Schutz-Zone; Hygiene-Punkt 16).** Zwei Fehler, beide von Claude
  beim Nachsehen gefunden: (a) Auf einem **flachen Klon** fand der Replay
  still nur einen Teil der Treffer (8 statt 101 bei 50 Commits Tiefe) —
  jetzt bricht das Skript laut ab (Rückgabe 2), bevor es etwas liest
  oder schreibt. (b) Ein Lauf mit **anderem `--date`** schrieb alle
  bestehenden Marker um — jetzt bleibt ein Marker, der sich nur im Datum
  unterscheidet, unverändert; inhaltlich falsche Marker werden weiter
  ersetzt. 4 neue Tests.
  **BEFUND dabei (nur gelesen):** Die drei Records des verspäteten
  Plan-Laufs #199 (17.12., 02:48 UTC: DB1.DE, BFSA.DE, AT1.DE) entstanden
  auf dem **Kurs-Stand vom Vortag** (15.12. statt 16.12.). Die vier
  DE-Records des Abend-Starts #198 (16.12., 21:40 UTC) dagegen **nicht**.
  Erster Hinweis, dass der Abend-Start auch die besseren DE-Daten liefert
  — ein Abend, kein Beweis. Die drei Records tragen noch **keinen**
  Marker (98 gesetzt, 101 Treffer); das Nachmarkieren ändert die Sammlung
  (Schutz-Zone) und kommt als eigener PR für Easy. Frage für den 21.12.:
  Soll der Nacht-Plan-Lauf weiter Records anlegen, wenn der Abend-Start
  zuverlässig läuft?
- **20.12.2026 — BEFUND (echt, von Claude verursachte Nebenwirkung):
  Abend-Start + Nacht-Plan-Lauf erzeugen DOPPELTE Episoden.**
  Nur gelesen. Die geplanten Aufträge liefen sauber: Abend-Anstoß am
  17.12. (#200, 21:38 UTC) und 18.12. (#202, 21:38 UTC), Morgen-Check am
  18.12., Edge-Lit-Check am 20.12. Sammlung 365 → **374**.
  **Aber:** Der Plan-Lauf #201 (18.12., 01:45 UTC) legte **zwei
  Doppel-Episoden** an: `S92.DE@2026-12-16#2` und `EOAN.DE@2026-12-16#2`
  — gleicher Ticker, gleicher Kurstag (16.12.), gleicher Einstiegskurs
  (51,50 / 18,80) wie die Episoden vom Abend-Start #198 (16.12.).
  **Mechanik:** Der Abend-Start sieht für DE den frischen Tagesschluss,
  der Nacht-Plan-Lauf (00–03 UTC) sieht für DE noch den Kurs vom Vortag.
  Am 17.12. abends waren S92/EOAN mit frischem Kurs aus den Top-5
  gefallen (Episode beendet); nachts tauchten sie mit dem alten Kurs
  wieder auf → neue Episode `#2`. Die Prüfung des Abend-Auftrags fing das
  nicht (sie sucht Doppel nur am selben UTC-Tag).
  **Tragweite:** 2 Doppel-Fälle in der Zählmenge von H-EDGE-1 (ab
  15.12.); dazu 5 Nacht-Records auf Vortageskurs ohne Marker (DB1.DE,
  BFSA.DE, AT1.DE vom 17.12.; die beiden Doppel vom 18.12.). Ein dritter
  Nachtlauf (#203, 19.12., 01:40 UTC) legte nichts an.
  **Korrektur zum Nachtrag 17.12. (a):** „lief einmal sauber" stimmte nur
  für jene Nacht; schon die nächste zeigte den Fehler.
  **Abhilfe (eigener PR, Workflow = Schutz-Zone, Easy mergt):** Ein
  geplanter Lauf schaltet auf `REPORT_ONLY`, wenn die Sammlung seit dem
  letzten Sitzungsende beider Märkte schon fortgeschrieben wurde — dann
  hat der Abend-Start den Handelstag bereits erledigt. Fällt der
  Abend-Start aus, legt der Plan-Lauf wie bisher an (Rückfall bleibt).
  **Offen für Easy:** (1) die zwei Doppel-Episoden — markieren oder
  belassen, und wie H-EDGE-1 sie zählt (Registry = Schutz-Zone; nichts
  entschieden, nichts geändert); (2) die 5 Records nachmarkieren
  (`prevclose_entry_suspect`).
  **Nebenbei:** Der Wächter meldete die PRs #227–#231 als fehlend im
  PR-Index; die Zeilen #227–#234 sind jetzt nachgetragen, Bot-PR #235
  (dieselben Zeilen, unvollständig) damit überholt.
  **ABHILFE GEMERGT 20.12.2026 (PR #237, Easy):** Schritt
  „Sitzungs-Prüfung (nur geplanter Lauf)" in `daily.yml` ruft
  `scripts/abend_lauf_erledigt.py`: Wurde die Sammlung seit dem letzten
  Sitzungsende beider Märkte fortgeschrieben UND waren dabei beide Märkte
  frisch (`last_fresh_run_date`), läuft der geplante Lauf nur als
  `REPORT_ONLY` — ohne Alarm-Push, Ausgang `erledigt=1`. Gegen die echte
  Historie geprüft (Nachtläufe 17./18./19.12. wären zurückgestanden).
  Rückfall bleibt (Abend-Start fällt aus, ein Markt übersprungen, Stempel
  unklar → voller Lauf). **Grenzen:** Lückenhafte Abend-Daten ohne
  übersprungenen Markt holt der Nachtlauf nicht nach; der Nachtlauf
  schreibt weiter den Tagesbericht neu (DE-Kurs vom Vortag). **Erste
  echte Probe:** Nachtlauf nach dem Abend-Start vom 21.12.2026 — im Log
  muss „Geplanter Lauf steht zurück" stehen. Bot-PR #235 geschlossen.
  Weiter offen für Easy: die zwei Doppel-Episoden und die 5 Records ohne
  Marker (Wiedervorlage 21.12.2026).
- **20.12.2026 — REISE-BETRIEB (Easy-Entscheid): Easy ist ab 21.12.2026
  rund vier Wochen unterwegs, mit iPhone, ohne PC. Er meldet sich bei
  Rückkehr; ein Datum ist nicht genannt.**
  **So läuft es in dieser Zeit:** (1) Abend-Anstoß (werktags 21:37 UTC)
  und Morgen-Check (werktags 07:23 Berlin, rein lesend) laufen
  unverändert; der Edge-Lit-Check sonntags ebenso. (2) Meldet der
  Morgen-Check per ntfy einen echten Befund, schreibt Easy eine Zeile in
  den Projekt-Chat; Claude prüft und repariert. Grüne Reparatur → Claude
  mergt (Merge-Regel 17.12.). Geschützter Bereich → fertiger PR mit Link,
  Easy tippt am iPhone auf Merge. (3) Montags kommt das Lebenszeichen
  „alles gesund"; bleibt es aus, hängt der Morgen-Check.
  **Bewusst NICHT eingerichtet:** ein Auftrag mit eigenem Reparatur- und
  Merge-Recht. Er war nur für den Fall „ganz ohne iPhone" vorgeschlagen;
  mit iPhone ist Easys Tipp das bessere Sicherheitsnetz.
  **Termine:** Wiedervorlagen 04.01.2027 (Fenster-Schwellen, Auftrag 5)
  → 25.01.2027. Lauf-Verzug 21.12. → 23.12. (Claude erledigt am 22.12.,
  nach der ersten Nacht mit #237). Zählung H-EDGE-1/-2 am 15.01.2027
  macht Claude allein. **Liegen bis zur Rückkehr, verfallen nicht:** die
  zwei Doppel-Episoden (S92.DE, EOAN.DE `#2`) — markieren/Zählweise für
  H-EDGE-1; die 5 Nacht-Records ohne `prevclose_entry_suspect`; der
  Registry-Eintrag `SOURCE_COVERAGE_*`.
  **Grenze, offen benannt:** Claude wird nur wach, wenn Easy schreibt
  oder ein eigener Termin fällig ist. Ein gemeldeter Befund, den Easy
  tagelang nicht liest, bleibt so lange liegen; der Tageslauf hängt
  daran nicht (Rückfall: Plan-Lauf von GitHub).
- **22.12.2026 — WIEDERVORLAGE LAUF-VERZUG ERLEDIGT (nur gelesen und
  gezählt, keine Ergebnisse angesehen).**
  (1) **Nachtlauf-Regel #237 hat ihre erste echte Probe bestanden:**
  Abend-Start #204 (21.12., 21:38 UTC) legte 4 Records an; Plan-Lauf #205
  (22.12., 03:29 UTC) stand zurück — Schritt „Verifiziere Sammlung
  unverändert (nur Report-Only)" lief und war grün, `updated_utc` der
  Sammlung blieb 21.12. 21:38 UTC, kein neuer Daten-Commit der Sammlung.
  (2) **Geplante Läufe seit 14.12.:** 6 — zwei in einer Sitzung, nur
  Bericht (#196, #197); drei volle Nachtläufe vor #237 (#199, #201,
  #203); einer zurückgestanden (#205). **Abend-Start:** 4 von 4 sauber
  (16., 17., 18., 21.12.). Morgen-Check lief am 18. und 21.12.,
  Edge-Lit-Check am 20.12. Sammlung: **378** Records.
  (3) **Schaden der drei Nachtläufe VOR #237 — 8 fehlerhafte Records
  unter den 24 seit 16.12. angelegten:**
  (a) 3 auf Vortageskurs, neu angelegt (#199): `DB1.DE@2026-12-15`,
  `BFSA.DE@2026-12-15`, `AT1.DE@2026-12-15`.
  (b) 2 Doppel (#201): `S92.DE@2026-12-16#2`, `EOAN.DE@2026-12-16#2`.
  (c) **NEU erkannt — 3 zerschnittene Episoden (#203):** `MU@2026-12-21`,
  `ENR.DE@2026-12-21`, `EVT.DE@2026-12-21`. Diese Ticker standen am
  18.12. abends in den Top-5 (Episoden `MU@2026-12-16`,
  `ENR.DE@2026-12-18`, `EVT.DE@2026-12-18`, `last_seen_top5_date`
  18.12.). Der Nachtlauf #203 (19.12., 01:40 UTC) führte sie nicht und
  schob das Anschluss-Datum auf den 19.12.; am 21.12. abends fand der
  Lauf keinen Anschluss mehr und legte NEUE Episoden an (gleiche
  Ziel-Zone). **Korrektur zum Eintrag 20.12.:** „#203 legte nichts an"
  stimmte, aber er zerschnitt drei Episoden.
  Die Vortageskurs-Prüfung (Probelauf, volle Historie) schlägt bei den
  5 Nacht-Records aus (a)+(b) an, bei keinem der 16 Abend-Records.
  (4) **Seit #237 kann das nicht mehr entstehen**, solange der
  Abend-Start läuft: der Nachtlauf schreibt die Sammlung nicht mehr und
  verschiebt damit auch kein Anschluss-Datum.
  (5) **Hochrechnung H-EDGE-1 (Überschlag):** 16 Abend-Records an 4
  Abenden, der erste mit Nachholbedarf — grob 3–4 je Abend × 123
  Handelstage bis 15.06.2027 × ~86 % rechenbar ≈ 320–420, deutlich über
  150.
  (6) **Rat an Easy (Entscheidung nach Rückkehr, Wiedervorlage
  25.01.2027):** Den Probebetrieb Abend-Start zur Dauerlösung machen.
  Für H-EDGE-1 den Stichtag per datiertem Registry-Nachtrag vom
  15.12. auf den **22.12.2026** legen (erster Tag mit sauberem Betrieb)
  — begründet mit diesem Betriebsfehler, NICHT mit Ergebnissen: bis
  heute wurde kein R-Wert und kein Ausgang dieser Fälle angesehen.
  Alternative: Stichtag lassen und die 8 Records per Marker kennzeichnen.
  Beides ist Registry/Sammlung = Schutz-Zone und Easys Entscheid; nichts
  davon geändert. H-EDGE-2 ist nicht betroffen (rechnet aus der
  Kursbasis). Die 5 Vortageskurs-Marker (`prevclose_entry_suspect`)
  kommen im selben Zug.
- **27.12.2026 — LIT-CHECK-PROTOKOLL (Edge-Lit-Check, sonntags).**
  Zweck dieses Eintrags: Der Lit-Check kann nichts ins Repo schreiben;
  ohne Protokoll wiederholt er sich. **Genau das ist passiert:** der
  Check vom 27.12. brachte im Kern dieselben Quellen wie der vom 20.12.
  (er hat es selbst vermutet). Ab jetzt trägt Claude jeden Lit-Check
  hier nach (Text aus dem Log des Laufs `ntfy_weiterleitung.yml`
  lesbar). Nichts davon ändert Score, Registry oder H-EDGE-1/-2; keine
  Ergebnisse angesehen.
  **Lit-Check 20.12.2026** (Lauf 50603354098): (a) Kurzfrist-Umkehr mit
  und ohne Nachricht — Jegadeesh/Luo/Subrahmanyam/Titman (RFS, nur
  Uni-Zusammenfassung gelesen); Baldi-Lanfranchi/Collin-Dufresne/Daniel,
  „Asymmetric Reversals", NBER 2026 (nur Abstract). (b) Stopps —
  CFA-Institute-Blog 21.01.2026 (Simulation nur auf dem S&P-500-Index)
  und ein Meinungs-Blog 08.09.2026; Urteil: nur Wissen. (c)
  Daten-Hinweis: yfinance „price repair" und Gow 2025 (Yahoos
  bereinigter Kurs wird unüblich gerechnet, Abweichung klein, nur 1
  Aktie geprüft). Nicht gefunden: neuer belastbarer Test von
  Elliott-Wellen bei Einzelaktien; Neues zu Kosten deutscher Nebenwerte.
  **Lit-Check 27.12.2026** (Lauf 52083124425): (a) Stopps, neu dabei
  Kaminski/Lo 2014 (zu ~60 % im Original gelesen; Index-Futures, nicht
  Einzelaktien; Kosten = 0): ein Stopp bringt bei Zufallskursen keinen
  Mehr-Ertrag, hilft nur bei Trend-Fortsetzung, schadet bei Umkehr; auf
  Tages-/Wochenbasis meist Nachteil. Arratia/Dorador 2019 (nur
  Abstract): Kurslücken über Nacht gehören in die Rechnung. (b) Umkehr
  mit/ohne Nachricht — dieselben zwei Quellen wie am 20.12.
  **VORGEMERKT als Kandidaten für NEUE, vorab festgelegte Hypothesen,
  frühestens nach dem 30.06.2027 — nichts entschieden, nichts gebaut:**
  **K1 „Zeit-Stopp gegen Kurs-Stopp":** gleicher Einstieg, Ausstieg nur
  nach 10 Tagen gegen Ausstieg mit Stopp an der Invalidierung. Daten
  vorhanden, Aufwand klein bis mittel. Berührt die Ausstiegs-Regel
  (Schutz-Zone) → nur mit Easy-Entscheid und eigener Vorab-Festlegung.
  Claudes Einschätzung: der wertvollere der beiden, weil er direkt die
  Frage trifft, ob der Elliott-Stopp nützt oder kostet.
  **K2 „Rücksetzer ohne Quartalszahlen":** schneidet ein Rücksetzer
  besser ab, wenn in den Tagen davor keine Quartalszahlen kamen?
  Braucht Termine der Quartalszahlen; kostenlos nur über yfinance,
  Zuverlässigkeit für DE-Nebenwerte ungeprüft → erst ein Daten-Check.
  Aufwand mittel. Unsicher: die Paper messen Monate und Long/Short, das
  Tool 10 Tage long-only.
  **Betrieb 22.–26.12.2026 (nebenbei geprüft):** Abend-Start am 22.,
  23. und 24.12. sauber; Nachtläufe danach ohne Schreibzugriff auf die
  Sammlung; keine neue Doppel-Episode; Sammlung **387** Records.

---

*Pflege: bei jedem Merge Abschnitte 2–4 (mind.) aktualisieren. Siehe README.*
