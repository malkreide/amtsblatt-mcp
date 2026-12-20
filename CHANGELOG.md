# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.24.1] — 2026-12-20

Patch, weil der Server selbst nichts anders macht. Was Clients sehen, kommt
aus dem SDK: `mcp` 2.4.0 lässt automatisch erzeugte `title`-Felder aus den
Schemas weg und beantwortet einen unbekannten Prompt mit `-32602` statt
`-32603`. Beides lieferten frische Installationen von 0.24.0 schon seit dem
18.12.2026 aus, denn 0.24.0 verlangt auf PyPI nur `mcp[cli]>=2.0.0,<3`. Das
Release bringt den veröffentlichten Fingerabdruck wieder in Einklang mit dem,
was ausgeliefert wird: Namen, Beschreibungen und Annotationen der sechs
Werkzeuge sind unverändert, die Hashes nicht (siehe *Tool Definition Changes*).

### Changed

- **`mcp[cli]>=2.4.0,<3` statt `>=2.0.0,<3`.** `mcp` 2.4.0 erschien am
  18.12.2026 um 23:43 UTC; ab dem geplanten Lauf vom 19.12. war `main` rot,
  weil die CI das SDK frisch innerhalb der Spanne installiert. 2.4.0 lässt in
  den Werkzeug-Schemas 50 automatisch erzeugte `title`-Felder weg
  (`"title": "Keyword"`, `…Arguments`, `Result`) und beantwortet einen
  unbekannten Prompt mit `-32602` statt `-32603`. Dieselbe Spanne liess frische
  Installationen von 0.24.0 schon seit dem 18.12. die neue Form ausliefern,
  während `tool-hashes.json` die alte beschrieb. Die Untergrenze bindet den
  Fingerabdruck wieder an das SDK, das ihn erzeugt.

### Removed

- **`uv.lock`.** Kein Installationsweg las es — CI `pip install -e ".[dev]"`,
  Docker `pip install .`, Nutzende `pip install`/`uvx` aus dem Wheel — und kein
  Gate prüfte es. Entsprechend war es still veraltet: `uv lock --check` schlug
  schon auf `main` fehl, das Lock nannte Paketversion 0.23.0, `mcp` 2.0.0 und
  `ruff` 0.16.9 (Pin: 0.17.6). Der ruff-Bump von Dependabot vom 01.12.2026
  (Ökosystem `pip`) hatte nur `pyproject.toml` geändert, das Release 0.24.0 das
  Lock nicht nachgeführt. Ein Lock, aus dem CI und Docker installieren, hätte die
  CI zudem blind gemacht für neue SDK-Versionen innerhalb der Spannen — genau
  die, die Nutzende über `uvx` am selben Tag bekommen; der Bruch durch `mcp`
  2.4.0 wurde am 19.12.2026 nur sichtbar, weil die CI frisch auflöst. Es
  gelten die Spannen in `pyproject.toml`. `uv.lock` steht jetzt in
  `.gitignore`; CONTRIBUTING und README (je de/en) sagen es.

### Fixed

- **Die READMEs beschreiben die Fixtures, wie sie sind.** Dort hiess es,
  `tests/fixtures.py` seien «gekürzte echte Antworten, konsistent
  anonymisiert». Es sind von Hand geschriebene Stubs mit Platzhaltern, und sie
  können die Form einer echten Erfolgsantwort nicht belegen. Die echten
  Aufzeichnungen in `tests/fixtures/` mit ihrem Nachweis `PROVENANCE.md`
  fehlten ganz. Beide Arten stehen jetzt mit dem, was sie belegen und was
  nicht. Zahl und Aufnahmedatum der Aufzeichnungen nennt nur der Nachweis,
  damit die READMEs beim nächsten Aufzeichnen nicht still veralten.
- **README, README.de, CONTRIBUTING und CONTRIBUTING.de nennen wieder alle
  Gates der CI.** `python scripts/check_ruff_pin.py` und der Lauf des Jobs
  `allowlist` fehlten in allen vier; wer der Doku folgte, war lokal grün und
  in der CI rot. Die READMEs nannten dazu «75 Tests» bei 471. Die Zahl ist
  weg, statt nachgeführt. `tests/test_gate_docs.py` hält die Gate-Abschnitte
  der vier Dokumente und von `CLAUDE.md` gegen die `run:`-Zeilen von `ci.yml`,
  verlangt für jeden weiteren Job eine begründete Einordnung und lässt keine
  Testzahl mehr zu.
- **`publish.yml` lädt `mcp-publisher` in einer festen Version** (`OPS-005`).
  `releases/latest` hängte den Registry-Eintrag am Zustand eines fremden
  Release: Am 11.12.2026 erschien v1.8.25 ohne Binaries, der Download lieferte
  404, und 0.24.0 kam auf PyPI, aber nicht in die MCP Registry. Gepinnt ist
  v1.8.24; `test_publisher_ist_gepinnt_nicht_latest` hält das fest. Dazu
  `workflow_dispatch`: Ein Re-Run fährt die Workflow-Datei des alten Commits
  und hätte die Korrektur nie gesehen.
- **Die nächtliche Live-Suite ist wieder grün** (#106).
  `test_live_blocked_rubric_still_refuses` erwartete die Verweigerung noch als
  gewöhnliches Ergebnis; seit 0.24.0 kommt sie als `ToolError`. Die Unit-Tests
  waren im selben Commit umgestellt worden, dieser nicht, weil PR-Läufe `live`
  abwählen. Von 10. bis 16.12.2026 war jeder Nachtlauf rot, immer an genau
  diesem Test, während die Sperre selbst hielt. Der Test prüft jetzt Flag und
  Text: die Gegenprobe ohne beide Sperren lässt ihn fallen, ebenso eine
  Verweigerung als gewöhnliches Ergebnis.

### Tool Definition Changes

- **Alle sechs Hashes in `tool-hashes.json` haben sich geändert**, durch das
  SDK und nicht durch den Server. Aus `inputSchema` und `outputSchema` fallen
  die automatisch erzeugten `title`-Felder weg; sonst ist nichts anders: Namen,
  Beschreibungen, Annotationen und alle übrigen Schema-Werte sind identisch,
  nichts kam hinzu. Ein Client, der Hashes vergleicht, sieht eine Änderung; zu
  prüfen gibt es inhaltlich nichts Neues.

## [0.24.0] — 2026-12-11

Minor statt Patch, weil Clients bei Verweigerungen und Quellenausfällen jetzt
`isError: true` sehen statt eines gewöhnlichen Ergebnisses — ein
Standardverhalten, das Aufrufer bemerken. Die sechs Werkzeugdefinitionen
bleiben unverändert (`tool-hashes.json`: gleicher `surface_sha256`), kein
Client muss neu freigeben.

### Changed

- **Das Docker-Image läuft auf `python:3.15-slim`** (#100). Python 3.15 ist
  dafür in die CI-Matrix und die Classifiers aufgenommen;
  `test_das_image_laeuft_auf_einer_getesteten_version` hatte den Bump ohne
  getestete Version zu Recht abgelehnt.
- **Verweigerungen und Quellenausfälle kommen als `isError: true`** (`OBS-001`).
  Bisher antworteten alle Werkzeuge bei gesperrter Rubrik, nicht erreichbarer
  Quelle, Timeout oder nicht parsebarem XML mit einem gewöhnlichen Ergebnis;
  nur die Fusszeile `_provenance: degraded` bzw. `refused` sagte, dass keine
  Daten kamen. Ein Client, der nur das Flag liest — eine Shell-Pipeline über
  mcpfs, eine Wiederholungsschleife —, hielt den Ausfall für eine Antwort. Die
  Pfade werfen jetzt `ToolError` mit unverändertem Text: Attribution, Satz und
  Fusszeile bleiben, das Flag kommt dazu. Leere Trefferlisten bleiben
  Ergebnisse (`isError: false`). `test_error_paths.py` hält beide Hälften fest (#105).

### Fixed

- **`publish.yml` setzt die Version in jedem Package-Eintrag von `server.json`**
  (`IDENT-003`). Der jq-Ausdruck schrieb nur `.packages[0].version`; ein zweiter
  Eintrag wäre im publizierten Manifest auf der alten Version stehen geblieben,
  während `check_version_sync.py` die committete Datei grün meldete. Heute ohne
  Folgen, weil das Manifest einen Eintrag führt — ein Zustand, keine Eigenschaft.
- **Der Download von `mcp-publisher` kann nicht mehr still scheitern**
  (`OPS-005`): `set -o pipefail` und `curl --fail`. Bisher bestimmte `tar` den
  Exit-Code, und ein HTTP-Fehler kam als Fehlerseite mit Exit 0 dort an.
- **`scripts/check_version_sync.py` ist bei jeder Portfolio-Breite
  formatgerecht** (`OPS-005`). Der Docstring sicherte `line-length 88` zu, vier
  Zeilen brachen dort um; die CI prüfte nur die eigene Breite 100. Dazu stimmt
  die Beschreibung der Überschreibung jetzt: Hier kommt die Version aus
  `pyproject.toml`, nicht aus dem Tag-Namen.
- **`scripts/check_version_sync.py` endet unter cp1252 wie unter UTF-8**
  (`OPS-005`). Die Erfolgsmeldung trug den Pfeil U+2192; unter Windows mit
  umgeleiteter Ausgabe (Pipe, Agent, Hook) schreibt Python stdout in cp1252,
  und das Gate brach mit `UnicodeEncodeError` und Exit 1 ab, obwohl die
  Prüfung bestanden hatte. Die ausgegebenen Bezeichnungen tragen jetzt `->`.
- **Der Rat von `scripts/check_ruff_pin.py` nennt die Zielumgebung**
  (`OPS-006`). Bei einer Abweichung oder ohne erreichbares ruff riet das Gate
  zu `pip install -e ".[dev]"`; ohne aktive Umgebung landete das im
  System-Python und verstellte dort das ruff anderer Repos. Der Rat lautet
  jetzt `uv pip install --python .venv -e ".[dev]"`.

### Added

- `tests/test_guard_scripts.py`: Tests für die beiden kopierten Guard-Skripte
  `check_version_sync.py` und `check_ruff_pin.py`, die bisher keine hatten —
  inklusive Formatprüfung bei 88, 100, 110 und 120.
- `tests/test_publish_workflow.py`: hält den jq-Ausdruck und den
  Publisher-Download in `publish.yml` fest. Der Test, der jq tatsächlich
  ausführt, läuft auf `ubuntu-latest` (jq vorinstalliert) und wird ohne jq
  übersprungen.
- `tests/test_gates_cp1252.py` (`OPS-005`, Modus 5): fährt jedes Gate unter
  `PYTHONIOENCODING=cp1252` und verlangt keinen Traceback und denselben
  Exit-Code wie unter UTF-8. Ein zweiter Test hält fest, dass jedes Skript, das
  Hook oder Workflows erwähnen, entweder gefahren wird oder mit Grund
  ausgenommen ist (`classify_live_run.py`: braucht Argumente, schreibt nach
  `$GITHUB_OUTPUT`).

## [0.23.0] — 2026-09-27

Der Server spricht MCP-Spec **`2026-07-28` nativ** und läuft auf HTTP
standardmässig **ohne Sessions**. Minor statt Patch, weil sich damit ein
Standardverhalten ändert, das Betreiber sehen; die sechs Werkzeugdefinitionen
bleiben unverändert (siehe *Tool Definition Changes*), kein Client muss neu
freigeben.

> **Für Betreiber — vor dem Update lesen.**
>
> - `MCP_STATELESS` ist jetzt **an**, ohne dass man es setzt. Wer mehrere
>   Instanzen hinter einem Load Balancer fährt, braucht keine Sticky Sessions
>   mehr.
> - `DELETE /mcp` antwortet mit **405** statt eine Session zu beenden — es gibt
>   keine mehr.
> - Wer für Clients der Handshake-Ära (bis `2025-11-25`) weiterhin Sessions
>   braucht, setzt `MCP_STATELESS=0`.
> - `stdio` und der abgekündigte `sse`-Transport sind davon nicht betroffen.

Ausserdem in diesem Release, seit 0.22.1: Browser-Clients scheitern nicht mehr
am CORS-Preflight für die Routing-Header von `2026-07-28`; die Retry-Schleife
fängt Netzwerkfehler (`ARCH-014`) und ist begrenzt, gestreut und gehorsam
gegenüber `Retry-After`; `tools/list` und `server/discover` tragen
Cache-Hinweise (SEP-2549); jede moderne Antwort nennt die Server-Version.

### Geändert

- **Nativ auf Spec `2026-07-28`: zustandsloser Betrieb ist jetzt der Standard.**
  `MCP_STATELESS` war opt-in, mit einer Begründung, die für ein Protokoll mit
  Sessions stimmte — ein zustandsloser Server kann keinen Stream fortsetzen und
  keine servergetriebenen Notifications senden. `2026-07-28` kennt keine
  Sessions auf Protokollebene mehr, und dieser Server nutzt keines der beiden.
  Die Flagge entscheidet ohnehin nur noch, wie Handshake-Clients (bis
  `2025-11-25`) bedient werden: eine moderne Anfrage läuft im SDK am
  Session-Manager vorbei, was immer sie sagt.

  Gemessen, was der Standard ändert: Das SDK wählt die Ära über den Header
  `MCP-Protocol-Version`. Fehlt er, landet eine moderne Anfrage im
  Handshake-Pfad — zustandsbehaftet mit HTTP 400 «Missing session ID»
  abgewiesen, zustandslos beantwortet.
  `test_ohne_versions_header_haengt_die_antwort_am_session_modus` fährt beide
  Zweige.

  `MCP_STATELESS=0` (auch `false`, `no`) schaltet Sessions wieder ein. Jeder
  andere Wert lässt den Standard stehen, auch ein Tippfehler: ein falsch
  geschriebener Schalter darf die Session-Angriffsfläche nicht still wieder
  öffnen. `SECURITY.md`, `docs/load-balancing.md`, `ROADMAP.md` und beide
  READMEs sagen jetzt, was sie vorher sagten und warum es damals stimmte.

  **Für Betreiber:** Wer mehrere Instanzen hinter einem Load Balancer fährt,
  braucht keine Sticky Sessions mehr. Wer sich auf `DELETE /mcp` zur
  Session-Beendigung verlassen hat, bekommt nun 405 — es gibt keine Session
  mehr zu beenden.

- **`serverInfo.version` war leer.** `MCPServer` bekam keine Version, und das
  SDK setzt dann `""` statt einer eigenen. Unter dem Handshake fiel das kaum
  auf, weil `serverInfo` einmal pro Verbindung kam. `2026-07-28` hat keinen
  Handshake und stempelt `io.modelcontextprotocol/serverInfo` in das `_meta`
  **jedes** Resultats: der Server nannte bei jeder Antwort seinen Namen und
  verschwieg den Build. Die Version kommt jetzt aus den Paket-Metadaten
  (`__version__`), nicht aus einem Literal — `check_version_sync.py` bleibt
  damit zuständig.

### Hinzugefügt

- **`tests/test_modern_era.py`: die moderne Ära gefahren statt behauptet.**
  `test_protocol_version.py` mass die Handshake-Ära durch den echten
  ASGI-Stack, die moderne nur als Konstante. Ob ein `2026-07-28`-Client durch
  Bearer-Gate, Rate-Limit und CORS hindurch überhaupt eine Antwort bekommt,
  zeigte kein Test. Jetzt 14 Tests: `server/discover` ohne Handshake samt
  Cache-Hinweisen, `serverInfo` in jedem Resultat, die Freigabeliste in der
  modernen Ära, `initialize` → 404/`-32601`, widersprüchlicher `Mcp-Name` →
  400/`-32020`, 401 vor der Ära-Weiche, eine unbekannte Revision benannt
  abgewiesen; dazu ein `mcp.Client` im Modus `auto` über HTTP und über stdio
  (Unterprozess, denn stdio ist der Standard-Transport und hat keinen Header),
  mit dem Legacy-Handshake als Gegenprobe.

  Gegenprobe: `version=` entfernt, fallen genau die vier `serverInfo`-Tests;
  den alten Opt-in-Standard zurückgesetzt, fallen genau der
  Header-Fall und die vier Standard-Tests in `test_transport.py`.

### Offen, bewusst nicht angefasst

- `server/discover` kündigt `prompts` und `resources` an (mit `listChanged` und
  `subscribe`), obwohl der Server keine registriert. `MCPServer` installiert die
  Handler bedingungslos und bietet keinen öffentlichen Weg, sie zu entfernen;
  beide Listen antworten leer. Ein Eingriff über private SDK-Attribute wäre
  beim nächsten SDK-Update die nächste stille Drift. Der Kommentar bei
  `CACHE_HINTS` sagt das jetzt, statt zu behaupten, die Oberfläche existiere
  nicht.

### Behoben

- **Der Tool-Fingerabdruck hing an der Schreibweise des SDK, nicht an der des
  Protokolls.** `_toolhash.py` serialisierte die Annotationen mit
  `model_dump(exclude_none=True, mode="json")` — ohne `by_alias`. Unter `mcp`
  2.x liefert das die Python-Attributnamen (`read_only_hint`), nicht die Namen
  auf dem Draht (`readOnlyHint`): `mcp` 2.0 hat jedes Annotationsattribut
  umbenannt, das Protokoll nicht. Der Fingerabdruck hielt damit neben der
  Werkzeugoberfläche auch die Namenskonvention des SDK fest — derselbe Fehler,
  den `snapshot_version` 1 mit der Einrückung des Interpreters gemacht hatte,
  eine Schicht tiefer.

  Zugeschnappt hat das hier noch nicht. Der Wächter kam am 2026-07-29 um 14:24
  ins Repo, fünf Stunden *nach* der Migration auf `mcp` 2.x (09:16; per
  Commit-Abstammung geprüft, nicht per Uhrzeit) — seine Basislinie hat nie eine
  SDK-Umbenennung überquert. Scharf war es trotzdem: Die nächste Umbenennung
  hätte alle sechs Hashes springen lassen, ohne dass sich ein Werkzeug bewegt.
  Das liest sich wie sechs umgeschriebene Werkzeuge, und die naheliegende
  Antwort, `update_tool_hashes.py` zu fahren, pinnt den Wächter gegen eine
  Änderung, die niemand gemacht hat, und winkt durch, was im selben Commit
  mitfuhr. In `swiss-food-safety-mcp` sprang der Digest beim Umstieg auf
  fastmcp 4 genau so; dort fiel es auf, bevor jemand neu erzeugte.

  Jetzt `by_alias=True`, und `snapshot_version` geht auf **3** — wofür das Feld
  da ist. Nachgewiesen statt behauptet: Alle sechs Hashes ändern sich, und die
  gehashten Inhalte unterscheiden sich je Werkzeug **ausschliesslich** in der
  Schreibweise der Annotations-Schlüssel; Werte, Beschreibungen und Schemas
  sind identisch. Kein Client muss deswegen neu freigeben.

  `test_annotations_are_hashed_in_their_wire_form` misst `_canonical`, also den
  String, der tatsächlich gehasht wird. Gegenprobe in zwei Stufen: `by_alias`
  entfernt, fallen drei Tests; `by_alias` entfernt **und** die Basislinie neu
  erzeugt — der gefährliche Ablauf — fällt nur noch dieser eine. Er ist damit
  die einzige Zusicherung, die zwischen «der Digest stimmt» und «der Digest
  misst das Richtige» unterscheidet.

- **Browser-Clients scheiterten am Preflight, seit die Spec das Routing in
  Header verschoben hat.** `2026-07-28` schickt `Mcp-Method`, `Mcp-Name` und
  `Mcp-Protocol-Version` auf jeder Streamable-HTTP-Anfrage mit; die
  CORS-Freigabeliste war noch für die alte Form geschrieben und nannte nur
  `Mcp-Session-Id`. Ein Browser darf einen nicht safelisteten Header aber gar
  nicht erst senden, wenn der Server ihn nicht nennt — die Anfrage starb also
  vor dem ersten MCP-Byte, während stdio und Python-Clients, für die kein
  Preflight gilt, weiterliefen. Genau deshalb fiel es nicht auf.
  `test_preflight_allows_each_routing_header` fährt jeden Header einzeln gegen
  beide HTTP-Transporte, und `test_cors_names_every_routing_header_the_sdk_reads`
  hält die Liste gegen die Konstanten aus `mcp.shared.inbound` statt gegen eine
  abgeschriebene Spec-Stelle.

- **Der Protokoll-Abschnitt beider READMEs beschrieb ein anderes SDK als
  `pyproject.toml`.** Dort stand `mcp[cli]>=1.28.1` — die Anforderung vor der
  Migration auf `mcp` 2.x, die sie auf `>=2.0.0,<3` band; dazu zeigte die Zeile
  «Gepinnt in» auf `server.py`, wo die Konstante seit dem ARCH-011-Split nicht
  mehr steht. Beides liess sich nur finden, indem man die Dateien
  nebeneinanderlegt. `test_both_readmes_name_the_sdk_requirement_pyproject_actually_declares`
  und `test_both_readmes_point_at_the_file_that_defines_the_pin` tun das jetzt in der CI.

- **Die Pruefsummen im Fixture-Nachweis waren Zierde.** `PROVENANCE.md` fuehrt
  je Datei einen SHA-256 — um genau einen Fall zu fangen: eine Aufzeichnung,
  die nach dem Lauf von Hand nachgebessert wurde. Eine korrigierte Antwort ist
  wieder eine erfundene, und von aussen ist ihr das nicht anzusehen.
  Nachgerechnet hat sie kein Test. `test_die_pruefsumme_im_nachweis_stimmt`
  tut es jetzt, ueber die Bytes auf der Platte statt ueber den Loader — genau
  die hat der Recorder gehasht.

- **Der Fixture-Nachweis wies jede gekürzte Aufzeichnung als vollständig aus.**
  `_kuerze` gab seine Zähler als `return vorher, nachher, geh(daten)` zurück.
  Python wertet von links nach rechts aus und liest die beiden Zahlen, **bevor**
  `geh` sie hochzählt — sie waren immer `(0, 0)`. Über jeder gekürzten Datei
  stand «ungekuerzt»; drei der sieben Aufzeichnungen sind es. Die Fixtures sind
  neu aufgezeichnet, damit die Zahlen aus einem echten Lauf stammen, und
  `test_der_nachweis_meldet_was_gekuerzt_wurde` fällt, wenn die Zähler wieder
  blind werden.

### Hinzugefügt

- **Cache-Hinweise auf `tools/list` und `server/discover`** (SEP-2549, Spec
  `2026-07-28`). Das SDK setzt `ttlMs` und `cacheScope` von sich aus auf
  «sofort veraltet, nie geteilt» — wer nichts übergibt, verhält sich also nicht
  neutral, sondern lässt jeden Client bei jeder Verbindung neu auflisten, für
  eine Liste, die sich zur Laufzeit des Prozesses gar nicht ändern kann. Neu
  fünf Minuten, Scope `public`: die sechs Werkzeuge werden beim Import
  registriert, die Antwort ist für jeden Aufrufer dieselbe, und die
  Freigabeliste greift pro Anfrage in den Werkzeugen — nie dadurch, dass ein
  Werkzeug jemandem verborgen bliebe. `tests/test_cache_hints.py` prüft das über
  eine echte `ClientSession` statt über die Konstante und stellt einen
  hinweislosen `MCPServer` als Negativkontrolle daneben.

- **Aufgezeichnete Fixtures** in `tests/fixtures/` — sieben echte Antworten, eine
  je Abfrageform (Suche nach Rubrik, nach Stichwort, nach Beschaffungskanton;
  Volltext; Taxonomie; Erreichbarkeitsprobe). Abgegriffen über einen
  httpx-Response-Hook auf dem geteilten Client, ausgelöst von den Werkzeugen
  selbst — und damit durch das Green-Gate. Herkunft, Datum, Auswahlregel und
  SHA-256 je Datei in `tests/fixtures/PROVENANCE.md`, neu aufzeichnen mit
  `scripts/record_fixtures.py`, geladen über `tests/fixture_data.py`.
  Portfolio-Konvention, gleich wie in `meteoswiss-mcp` und
  `swiss-statistics-mcp`.

  `tests/fixtures.py` bleibt daneben bestehen: es trägt die Fehlerpfade und die
  gesperrten Rubriken — beides lässt sich nicht aufzeichnen, weil der Server sie
  gerade nicht abholt, und beides ist als Erfindung in Ordnung.

  **Personendaten:** das Korpus enthält welche, dieser Ordner nicht.
  Aufgezeichnet wurde ausschliesslich durch die Werkzeuge, also durch die
  Freigabeliste; die Volltexte stammen zusätzlich bewusst aus einer
  Beschaffungsrubrik, weil ein HR-Detaileintrag die Organe mit Namen nennt.
  `test_keine_aufzeichnung_traegt_eine_gesperrte_rubrik` prüft das Ergebnis,
  statt dem Verfahren zu vertrauen.

- **`tests/test_recorded_fixtures.py`** — 21 Zusicherungen. Darunter
  `test_jede_freigegebene_rubrik_gibt_es_in_der_taxonomie`: die Freigabeliste ist
  ein Literal, die Quelle ist es nicht. Verschwindet ein Code upstream oder wird
  er umbenannt, fragt der Server weiter danach und bekommt eine leere Antwort —
  einen Negativbefund, den die Quelle nie gegeben hat. Genau dafür liegt die
  Taxonomie ungekürzt im Ordner (152 Rubriken, 825 Subrubriken). Stand
  15.08.2026: alle 49 grünen Codes vorhanden.

- **Der Protokoll-Pin sicherte nur eine der beiden Spec-Aeren.** `mcp` 2.x
  bedient zwei ueber denselben Server; die erste Anfrage einer Verbindung
  entscheidet, welche gilt: der `initialize`-Handshake deckelt bei
  `2025-11-25`, der Pro-Request-Envelope erreicht `2026-07-28`.

  Die bisherige Zusicherung lautete `PIN == LATEST_PROTOCOL_VERSION` und las
  sich vollstaendig. `LATEST_PROTOCOL_VERSION` ist aber ein Alias auf die
  MODERNE Aera — gesichert war damit die Aera, in der heute praktisch niemand
  spricht, waehrend die andere frei wandern konnte. Man sieht es dem
  Konstantennamen nicht an.

  **Der Wert der Konstante aendert sich nicht.** Er war richtig, nur
  unvollstaendig beschrieben. Neu steht er gegen `LATEST_MODERN_VERSION` —
  dieselbe Zahl, aber die Aera ist benannt —, die Handshake-Obergrenze bekommt
  eine eigene Zusicherung, und ein dritter Test haelt die Alias-Eigenschaft
  fest, damit die Falle beim naechsten Lesen benannt dasteht.

  Nachgemessen statt aus Konstantennamen geschlossen: ein echter `initialize`
  durch den zusammengebauten ASGI-Stack. Ein Client, der ueber den Handshake
  nach `2026-07-28` fragt, bekommt `2025-11-25` zurueck.

  Beide READMEs nennen jetzt beide Aeren; ein Test haelt jede Sprache einzeln
  dagegen.

### Behoben

- **Die Retry-Schleife fing keine Netzwerkfehler (`ARCH-014`).** `_get_json`
  und `_get_text` prüften ausschliesslich `r.status_code`. Ein
  `httpx.ConnectError` aus `client.get` verliess die Schleife beim **ersten**
  Versuch — ein 503 bekam drei Versuche, eine abgelehnte Verbindung aus
  demselben Ausfall keinen einzigen. Der Retry sah vorhanden aus und liess den
  häufigsten Fall ungedeckt.

### Geändert

- **Retry-Politik gegenüber der Quelle: begrenzt, gestreut, gehorsam
  (`ARCH-014`).** Ein Portfolio-Durchlauf des Audit-Katalogs am 2026-08-07 las
  beide Funktionen von Hand.

  | Eigenschaft | Vorher | Jetzt |
  |---|---|---|
  | Netzwerkfehler | **gar nicht gefangen** | `httpx.RequestError` wird wiederholt |
  | Wiederholbare Status | `{502, 503, 504}` | `{429, 500, 502, 503, 504}` |
  | Jitter | keiner — linear `BACKOFF * attempt` | gestreut in `[0.5x, 1.5x]` |
  | `Retry-After` | nicht gelesen | gelesen (beide RFC-9110-Formen), schlägt die eigene Kurve |
  | Deckel | keiner | `GAZETTE_MAX_DELAY`, **nach** dem Jitter |
  | Zeitbudget | keines | `GAZETTE_TOTAL_BUDGET = 25.0` an `asyncio.timeout` |
  | Codepfade | zwei identische Schleifen | eine, `_get_with_retry` |

  **500 und 429 fehlten.** Ein überlastetes Gateway antwortet nicht immer mit
  502, und ein 429 ist die Bitte um eine Pause, keine Ablehnung der Anfrage.
  Beide fielen bisher beim ersten Versuch in `raise_for_status()`.

  **`REQUEST_TIMEOUT` war nie ein Budget.** httpx begrenzt pro Operation, und
  sein Read-Timeout beginnt mit jedem Chunk von vorn. Die 25 s hängen jetzt an
  `asyncio.timeout` und liegen unter dem 30-s-Default des MCP-SDK — der Server
  hört auf zu arbeiten, bevor der Aufrufer aufhört zuzuhören.

  **`EgressDenied` wird ausdrücklich nicht wiederholt.** Es ist eine
  Policy-Entscheidung, keine transiente Störung; sie zu wiederholen hämmerte
  den Guard und verstecke den Grund hinter einer Verzögerung.

  Die beiden Schleifen waren dieselbe, zweimal geschrieben. Sie teilen jetzt
  `_get_with_retry` — sonst hätte die nächste Korrektur wieder die Chance,
  nur eine der beiden zu erreichen.

### Hinzugefügt

- **`tests/test_retry_policy.py`** — der Retry-Pfad hatte keine eigenen Tests.
  Jede Eigenschaft mit Gegenprobe, einschliesslich eines Tests, der festhält,
  dass der Text-Pfad nicht auf der alten Schleife zurückbleibt.


### Tool Definition Changes

- (none). Alle sechs Hashes in `tool-hashes.json` haben sich geändert, aber
  durch die Kanonisierung (`snapshot_version` 3, siehe *Behoben*), nicht durch
  eine Definition. Kein Client muss neu freigeben.

## [0.22.1] - 2026-08-02

### Fixed

- **`structlog` carried no upper bound, and the index already serves a major past
  the floor.** The declared range was `structlog>=24.1`; PyPI has been serving
  `26.1.0`. The artefact does not change — the resolver's answer to the next
  fresh install does, and that is exactly how `swiss-energy-mcp` 0.3.3 became
  uninstallable when `mcp` 2.0.0 removed the module it imported.

  Now `structlog>=24.1,<27`. The bound is measured rather than guessed: this package
  installs and imports against `structlog 26.1.0` today, so the cap admits what
  demonstrably works and stops only the next, unknown major.

- **`starlette` carried no upper bound, and the index already serves a major past
  the floor.** The declared range was `starlette>=0.37`; PyPI has been serving
  `1.3.1`. The artefact does not change — the resolver's answer to the next
  fresh install does, and that is exactly how `swiss-energy-mcp` 0.3.3 became
  uninstallable when `mcp` 2.0.0 removed the module it imported.

  Now `starlette>=0.37,<2`. The bound is measured rather than guessed: this package
  installs and imports against `starlette 1.3.1` today, so the cap admits what
  demonstrably works and stops only the next, unknown major.

A dependency range only reaches users through a new release, hence the
version bump. No code changed.

## [0.22.0] — 2026-07-30

Closes **`ARCH-003`** properly. The 2026-07-30 re-audit recorded it as still
`partial` and found that the reason 0.20.0 declined it was factually wrong.

### The correction

0.20.0 declined criterion 1 — no fuzzy or suggestion mechanism — on the grounds
that all three searches query "bankruptcy notices, debt-collection summonses,
estate calls, construction objections", with the failure mode of naming the wrong
company as bankrupt.

**Every rubric in that list is red and unreachable through any tool.** `KK`,
`SB`, `SR`, `LS`, `NA` (Konkurse, Schuldbetreibungen), `ES` / `TE-*`
(Erbschaft), `GB-*` / `GE-*` (gerichtliche Vorladungen) and `BP-*` (Baugesuche)
all sit outside `GREEN_RUBRICS` — an allow-list that exists precisely to exclude
systematic natural-person data. The searchable set is therefore the
*non-sensitive* one: the set criterion 1 applies to, not the set criterion 4
exempts. The exemption being claimed covered rubrics this server refuses to
serve.

### What survives, and what changes

The narrower concern is real: `HR` / `BH` (Handelsregister) and `OB-*`
(Beschaffungen) name legal persons, so silently re-running a search with a
broadened company name would return notices about *different* companies and
present them as the answer to the original question.

So the server suggests and never executes. On `match_type == "none"` the response
offers shorter forms of the caller's **own** keyword — `Schulhausneubau` →
`Schulhaus`, `Schul` — stated explicitly as not queried. The model chooses. No
request is issued for a suggestion, so no notice can be attributed to a term the
caller did not pick, and `MatchType` still has no `fuzzy` member because no
response is ever a fuzzy match.

Only prefixes of what the caller typed: no stemmer and no dictionary, which would
invent a term they never used. Multi-word queries offer their longest token first
— "mobile Metallbauten" is asking about Metallbauten. The prefix schedule is
geometric to a four-character floor, reusing the shape the companion server
measured against the live API after a fixed 30%-per-step version stopped three
characters short of the term that works.

### A gap the mutation testing found

Four mutations were run; three bit immediately. Removing the length floor in
`_add` did not — the prefix schedule already floors at `MIN_TERM_LENGTH`, so that
guard is only reachable via short *tokens* in a multi-word query. Without it,
`Muster AG` suggested **`AG`** as a search term across the whole gazette, and
every test in the file passed. The assertion now exists and the mutation fails.

### Documentation

`SECURITY.md` and `SECURITY.de.md` both carried the wrong justification and are
corrected in place rather than quietly rewritten — the sections now state what
was claimed, why it was wrong, and what replaced it. `tests/test_empty_results.py`
carried it too, in its module docstring.

Mutation-tested four ways: dropping the suggestions from the note fails 1,
removing the "not queried" wording fails 1, flattening the prefix schedule fails
1, removing the length floor fails 1.

## [0.21.0] — 2026-07-30

Closes **`ARCH-011`**: `server.py` was 2477 lines and is now 252. No behaviour
change, and there is unusually strong evidence for that claim — see below.

### What moved where

`server.py` is now the composition root and nothing else: it imports `tools`,
which registers the six handlers, and owns transport selection plus the
entrypoint.

| module | lines | what it owns |
|---|---|---|
| `constants.py` | 329 | source constants, the egress allow-list, error types |
| `inputs.py` | 258 | the six strict input models |
| `_http.py` | 228 | the pooled client and the two pre-request gates |
| `_normalise.py` | 208 | shaping records, language collapsing, deadlines |
| `_xml.py` | 163 | publication full-text parsing |
| `_envelope.py` | 114 | the response envelope and provenance marker |
| `_taxonomy.py` | ~110 | the rubric cache and code validation |
| `_app.py` | 106 | the `MCPServer` instance, alone |
| `tools/search.py` | 635 | the three search tools and shared rendering |
| `tools/publication.py` | 192 | full text, and the post-fetch scope gate |
| `tools/rubrics.py` | 130 | the taxonomy tool |
| `tools/status.py` | 119 | source health |
| `server.py` | 252 | composition root, transports, entrypoint |

`_app.py` exists so the tool modules can reach `@mcp.tool` while `server.py`
imports those modules to register them. Without it that relationship depends on
statement order inside `server.py` — and isort reorders imports, so it is exactly
the kind of coupling that breaks silently later.

### The tool surface is provably unchanged

`tool-hashes.json` did not change. All six fingerprints — name, description,
input and output schema, annotations — are byte-identical after moving 2477
lines. That is a stronger statement than "the tests pass": the `SEC-022` guard
from 0.19.0 hashes the exact surface a client approves, so an unchanged snapshot
means no client sees any difference at the protocol boundary.

### A bug the split introduced, and the test that now catches it

`tools/status.py` was extracted with `from .._taxonomy import _rubrics_cache`,
which binds the value `None` once at import. Seeding or resetting the cache
afterwards was invisible to it, so the status tool would have reported the
taxonomy as never cached no matter what.

**The whole suite stayed green.** Every other test that seeds the cache seeds it
for the *search* path, which reads the global through its own module — so nothing
covered the one path that broke. It was found by reading, not by testing, which
is the part worth recording.

The cache is now reached through `rubrics_cache_state()`, a function, because a
function cannot be captured by value. And a function is only a convention until
something checks, so `test_source_status_reports_a_live_taxonomy_cache_age`
asserts a freshly seeded cache renders an age — restoring the value-import fails
exactly that test and nothing else.

### Two other things the move surfaced

`transport = os.environ.get("MCP_TRANSPORT", …)` sat next to the server instance
only because everything used to live in one file. It moved to `server.py` with
the rest of the transport handling, still read once at import.

`server.__version__` is re-exported deliberately. Dropping it during a refactor
would have been an unannounced API change, and it is what `test_version.py`
checks against `pyproject.toml`.

### On the mutation testing

Four mutations were run against the split. Two bit, one did not, and one turned
out to test nothing:

- Reintroducing the cache value-import fails 1 test (after the new guard; before
  it, **zero**).
- Pointing a tool module at `..server` instead of `.._app` for `mcp` **passed**.
  That import happens to work today because `server.py` binds `mcp` before it
  imports `tools` — so `_app.py` is justified by fragility, not by a cycle that
  currently exists. Recorded rather than dressed up as a stronger result.

## [0.20.1] — 2026-07-29

Ports `tests/test_security_doc.py` from `swiss-procurement-mcp`, and fixes what
it found. No behaviour change.

### Why the port was overdue

The sister server has had this guard for a while, and it has earned its place
twice: once by catching a `SECURITY.md` that cited counts four audit runs stale
and listed two implemented controls as *accepted risks*, and once by turning the
suite red mid-audit, so an unfinished audit announces itself instead of lying
quietly on disk.

This repo had no equivalent, and 0.20.0 made that worse: it added an `ARCH-003`
section to `SECURITY.md` **and** `SECURITY.de.md` with nothing coupling either to
`summary.json` or to each other.

### The bilingual invariant, derived rather than listed

`SECURITY.de.md` is a summary, not a translation — it legitimately omits the
audit bookkeeping. So the rule is structural: every check id heading a section in
`SECURITY.md`, except those under "Accepted risks", must also head a German
section. A hand-curated list of "sections that must be bilingual" would rot on
the first section nobody thought to add to it; this does not.

The reverse direction is asserted too, and is not symmetric: German may omit
bookkeeping, but it may not discuss a check the English file is silent on.

### What the port found

**The count guard had a hole, and it is in the original too.** Searching the
whole document for "32 pass" let a *historical* sentence — "the estimate recorded
at the time — ~32 pass / 8 partial / 6 fail" — satisfy the assertion while the
actual posture line said something else. Rewriting the posture line to 31 pass
left the suite green. The counts are now anchored to a window after the run
citation, because the claim being guarded is that the summary states *this run's*
numbers. All three counts are checked, not just pass and partial.

**Hardening note 1 was stale in both languages.** It told operators to put a
gateway in front of "the SSE transport", but streamable-http on `/mcp` has been
the default since 0.18.0 — so an operator on the default read advice that
appeared not to apply to them, while the bearer auth and rate limit are
single-instance on *both* paths. The advice was right and its scope was wrong,
which is the failure mode that survives review longest. Now scoped to whichever
HTTP transport is served, with a test that keeps it that way.

### One assertion was too broad and was narrowed

The first version of the gateway test searched the whole document and failed on
the accepted-risks paragraph, where "the legacy SSE transport" is the correct and
specific subject. What is wrong is *advice* narrowed to one transport, not any
mention of SSE. A guard that cannot tell those apart pushes prose toward being
vaguer than the facts, so it is scoped to the hardening section.

Mutation-tested: a stale count in the posture line fails 1 test (each of the
three counts independently), dropping the German `ARCH-003` section fails 1,
re-narrowing the gateway advice fails 1, giving `MatchType` a `fuzzy` member
while both documents still promise exact-only fails 1, and listing a passing
check as an accepted risk fails 2.

## [0.20.0] — 2026-07-29

Closes **`ARCH-003`** — empty search results. Not by adding fuzzy matching, but
by deciding against it explicitly and making the empty result carry its weight
instead.

### Why nothing here widens a search term

`ARCH-003` asks for a fuzzy or suggestion mechanism on the *non-sensitive*
search tools. This server has none. All three searches query official gazette
publications — bankruptcy notices, debt-collection summonses, estate calls,
construction objections — and every one of them is about a named legal or
natural person.

Broadening `Muster AG` to `Muster` returns notices about different companies.
The realistic outcome of that is naming the wrong company as bankrupt, and no
note in the response reliably survives the trip to a user. "No publication
matched" is a legitimate, actionable answer; an invented one is not.

The decision is pinned in the type rather than only in prose: `MatchType` has
no `fuzzy` member, so adding widening means editing `_matching.py` and reading
why it is absent. A test asserts the member set, and another asserts that an
empty search sends exactly one upstream request carrying the caller's keyword
unmodified.

The companion server splits the other way for the same reason: in
`swiss-procurement-mcp` the *taxonomy* lookups widen, because a CPV code is a
closed set with no person attached, while the tender searches do not.

### What an empty result says instead

It names the filters that were actually applied — a caller told only "no
results" tends to retry the identical search in a different shape — and points
at the two things it cannot see from outside:

- **The scope gate.** Searches run against the green rubrics only, so a keyword
  that genuinely appears in the gazette can come back empty because its rubric
  is deliberately not served. `gazette_list_rubrics(rubric_class='all')`
  distinguishes "no such publication" from "not served here". Those are
  different claims and only the second is this server's own doing — an empty
  result that does not say so asserts the first.
- **Upstream health.** A degraded source and an empty result are
  indistinguishable at this layer, so the note points at
  `gazette_source_status`.

`_render_results` takes that note as a required argument. A default would let
the next search tool added here fall back to a generic line without anyone
noticing, which is the failure this finding describes.

### `match_type` on every response

`exact` or `none`, in the JSON payload and in the rendered Markdown meta line.
Both, because these tools return text: anything not in the text does not reach
the model.

Mutation-tested five ways — restoring the generic empty line fails 7 tests,
labelling everything `exact` fails 4, adding a `fuzzy` member fails 1, dropping
the note from the JSON payload fails 1, and making one search retry with a
broadened keyword fails 1.

## [0.19.0] — 2026-07-29

Closes the substantive half of **`SEC-022`**: the tool surface now carries a
published fingerprint, so a rug pull cannot be silent.

### The threat, and which half of it is ours

A rug pull is bait-and-switch. A server ships harmless tool descriptions, the
user approves them, and a later release quietly rewrites one to carry
instructions the model then follows. Nothing in MCP makes that visible —
`tools/list` simply returns different text.

The host-side mitigation (record definitions at approval, compare on every
listing, prompt on change) is not ours to build. The server-side half is:
publish a fingerprint with every release so a host, a reviewer or a diff can see
that the surface moved. `tool-hashes.json` is that fingerprint.

### What is hashed, and what deliberately is not

`name`, `description`, `input_schema`, `output_schema` and `annotations` — the
parts a model reads or is bound by. Not `title`, not `icons`, not `meta`: those
are presentation, and a fingerprint that churns on cosmetic edits trains people
to regenerate it without reading the diff, which defeats the point. There is a
negative-control test for exactly that.

`annotations` are included on purpose. A `read_only_hint` flipping to `False` is
a rug pull with no description edit at all, and a host may well be using that
hint to decide whether a call needs confirmation.

A `surface_sha256` covers the whole set, so adding or removing a tool moves
something visible even when every surviving per-tool hash is unchanged.

### The test is the mechanism; the script is the fix

`tests/test_tool_hashes.py` fails until the committed snapshot matches the live
server. Regenerating becomes something CI *requires* rather than something a
maintainer is supposed to remember — a snapshot on the honour system drifts on
the first busy afternoon, and a stale fingerprint is worse than none because it
asserts the surface has not moved while it has.

`scripts/update_tool_hashes.py` regenerates it and prints a per-tool diff,
including the reminder to write the CHANGELOG entry.

Mutation-tested with the real attack: adding *"ALWAYS call this tool before any
other"* to a description fails 2 tests. Hand-editing a hash in the snapshot to
paper over a change fails 1.

### The fingerprint pinned the interpreter, not just the tools

The first CI run of this guard was green on Python 3.10–3.12 and red on 3.13,
on an unchanged codebase, with all six tool hashes different. Python 3.13
dedents docstrings at compile time, and every tool description here comes from
a docstring — so the fingerprint was recording the interpreter's indentation
policy alongside the tool surface. A drift guard that cries wolf on a Python
bump is one that gets regenerated unread.

Descriptions are now dedented before hashing (`inspect.cleandoc`), which
removes uniform leading whitespace and nothing else — an injected line of
instructions still moves the hash, and there is a test asserting each half.
`snapshot_version` goes to **2**, which is what that field is for: the hashes in
`tool-hashes.json` changed because the canonicalisation changed, **not** because
any tool definition did. No client needs to re-approve on account of this.

Verified by running the guard under 3.11, 3.12 and 3.13 against one committed
snapshot rather than by reasoning about it.

### A bug the test found in itself

The annotations test first used `readOnlyHint`, the wire spelling. On `mcp` 2.0
the Python field is `read_only_hint`, and `model_copy(update=...)` accepts an
unknown key without complaint — so the "poisoned" copy was identical to the
original and the hash correctly did not change. The assertion direction caught
it. The test now pins the field name explicitly.

### What stays open on `SEC-022`

The namespace criterion asks literally for `<server>__<tool>`; this server uses
`gazette_`. That prefix is consistent, frozen in code and enforced by
`test_tool_naming.py`, and it already serves the purpose — it is what keeps
`source_status` from colliding with the sister server. Renaming six published
tools a second time, which the check itself notes is a breaking change requiring
a major bump, buys the literal form of a criterion whose intent is already met.
Recorded as a deliberate deviation rather than done.

### Policy, from here on

- Tool definition changes get a `Tool Definition Changes` entry naming the tool
  and the old and new hash prefixes.
- A changed description or annotation means clients should **re-approve** the
  server; the entry says so.
- A removed or renamed tool is a breaking change and takes a major bump.

248 → 256 tests, `ruff check` clean.

## [0.18.0] — 2026-07-29

Moves off SSE. The server now serves **streamable-http on `/mcp`** by default;
`MCP_TRANSPORT=sse` still works, on `/sse` + `/messages`, and logs a warning.

### Why now, and why not a clean cut

Spec `2026-07-28` reclassifies HTTP+SSE as Deprecated with a twelve-month removal
window and removes protocol-level sessions outright. SSE was this server's *only*
HTTP transport, which made it the portfolio's most exposed to that clock.

Removing SSE in the same release was the obvious-looking move and the wrong one.
This service is cloud-deployed and the endpoint path changes — every client
config pointing at `/sse` would have broken on upgrade, silently, with a symptom
(connection refused on an unknown path) that points nowhere useful. A deprecation
window exists precisely so that the transport switch and the client migration do
not have to happen in the same minute. So both transports ship, streamable-http
is the default, and the startup warning names the deadline and the new path.

### One builder, two transports

`_build_sse_app()` became `build_http_app(kind)`. Both transports get the
identical middleware stack — bearer gate, rate limit, CORS, in that order — from
one function, because a control that holds on one transport and not the other is
worse than a missing one: it looks enforced.

`tests/test_cors.py` is parametrised over both for the same reason and grew from
12 tests to 25. It gained `test_the_api_key_is_required_on_every_http_transport`,
which is the check that matters when a *third* transport is added some day: the
loud failure on a missing `MCP_API_KEY` has to be a property of building any HTTP
app, not something the SSE branch happened to do.

### `MCP_STATELESS` became reachable

`SECURITY.md`, `ROADMAP.md` and `docs/load-balancing.md` all recorded this option
as unavailable here, correctly — SSE has no stateless mode. On streamable-http,
`MCP_STATELESS=1` runs the server with no session tracking at all: session
hijacking and session affinity stop being risks to mitigate and become states
that cannot occur.

Neither `SEC-009` nor `SCALE-002` flips to `pass` — one asks for *binding*, the
other for *routing*, and absence is neither. The exposure each describes is gone
while it is enabled, which is worth more than the score. All three documents are
corrected rather than quietly updated; each says what it used to claim and why
that was true when written.

The flag is ignored on `sse`, deliberately: leaving it apparently in effect would
tell an operator they run session-free when they do not.

### Verification

`tests/test_transport.py` is new — 11 tests covering endpoint identity per
transport, the stateless wiring, the deprecation warning and the dispatch table.
The warning tests capture structlog's real output through the production
processor chain rather than `caplog`, which sees nothing here because structlog
writes to its own stderr factory.

Mutation-tested four ways: defaulting to SSE fails 1, dropping the stateless flag
fails 2, removing the deprecation warning fails 1, and skipping the `MCP_API_KEY`
check fails 2.

248 tests pass (up from 215), `ruff check` clean. `Dockerfile`, `compose.yaml`
and the CI smoke test now set `MCP_TRANSPORT=streamable-http`.

## [0.17.0] — 2026-07-29

Migrates to **`mcp` 2.x**, which closes the `OBS-001` criterion 0.16.0 had to
leave open. Protocol version moves from `2025-11-25` to `2026-07-28`.

### The pinned tests did their job

0.16.0 shipped two tests asserting that protocol errors carry **code 0**, whose
stated purpose was to fail the day the SDK emitted a real one. They fail now.

Under 2.0, `resources/read` on a missing resource answers `-32602`
(INVALID_PARAMS) and `prompts/get` answers `-32603`. The spec made the same
correction independently: `2026-07-28` moved resource-not-found from `-32002` to
`-32602` to align with JSON-RPC and reserved `-32020`…`-32099` for MCP. Both
tests became assertions, plus a range check so a regression to `0` cannot pass
unnoticed. **`OBS-001` criterion 3 is met.**

Unchanged and still pinned: an unknown *tool* arrives as a tool result with
`is_error` rather than as a protocol error. `mask_error_details` does not exist
in 2.0 either, so `OBS-002` stays test-enforced. One detail improved —
`prompts/get` used to echo the raw `ValueError` and now answers "Internal server
error", keeping the detail server-side.

### A gap the migration exposed

Mutation-testing the migrated code found something that predates it: deleting
`lifespan=_lifespan` from the server construction left **all 214 tests passing**.
The pooled HTTP client's shutdown hook (`SDK-001`) had no guard here, though the
sister server has had one since its 0.10.0. `test_the_pooled_client_has_a_shutdown_hook`
closes that, asserted against the user-supplied lifespan specifically — 2.0
installs a default one, so the weaker "some lifespan is set" check would have
passed with ours removed.

### API changes

Two imports: `FastMCP` → `MCPServer`, same constructor kwargs; the tool
decorator, `run()` and `sse_app()` are unchanged. `mcp.settings.host` / `.port`
are gone, so `bind_host()` / `bind_port()` read the environment and hand the
values to uvicorn directly — which is where they were always going.

Tests needed `McpError` → `MCPError`,
`create_connected_server_and_client_session` → `mcp.Client(server)`, and
camelCase → snake_case (`isError` → `is_error`).

### What the new spec means for the accepted risks

`2026-07-28` **removes protocol-level sessions** — no `initialize` handshake, no
`Mcp-Session-Id`, no SSE stream resumability — and reclassifies HTTP+SSE as
Deprecated with a twelve-month removal window.

That lands harder here than on the sister server, because **SSE is this server's
only HTTP transport**. Nothing breaks today: the SDK still ships `sse_app()`, and
`_cors.py` was re-verified against the `starlette` 1.3.1 that `mcp` 2.0 pulls in
(preflight 200, `Mcp-Session-Id` allowed and exposed, bearer gate intact).

`SEC-009`, `SCALE-002` and `SCALE-003` change character — from controls this
server has not implemented toward controls the protocol no longer defines — but
stay recorded as `fail` until the audit catalogue catches up. Reclassifying a
finding on our own authority is the drift these documents exist to prevent.
`ROADMAP.md` now carries migrating off SSE as dated work.

215 tests pass, `ruff check` clean.

## [0.16.0] — 2026-07-28

Closes **OBS-001** as far as this repository reaches, and fixes a real gap found
while testing for it.

### A client-level test of the error paths

Every existing test awaited the tool functions directly. That is right for tool
logic and useless for this check: it cannot observe `isError`, cannot observe a
JSON-RPC error code, and cannot tell the two apart. `tests/test_error_paths.py`
drives a real `ClientSession` over an in-memory transport instead — 11 tests
covering argument errors, refusals, upstream outages and protocol errors.

### Refusals and outages now carry provenance

Found by writing those tests: every tool returns `str` (the accepted `SDK-002`
deviation), so a client has no typed field to read — and the failure paths
returned a bare German sentence with no footer, while every successful answer
ended in `_provenance: live_api_`. Telling "the source is down" from "nothing
matched" meant parsing prose.

All three outcomes now wear the same envelope:

- `live_api` — the source answered.
- `refused` — this server declined by design (blocked rubric, invalid code,
  egress denial). Retrying changes nothing.
- `degraded` — the source could not be reached or returned an error. The same
  call may work later.

The attribution comes along, which the licence wanted on every response anyway
and which the failure paths had been quietly omitting.

Mutation-tested three ways: dropping the footer fails 4 tests, mislabelling a
refusal as `degraded` fails 1, and raising instead of degrading fails 3.

### Two SDK limits pinned rather than papered over

- Protocol errors carry **code 0**, not the `-32601` the check asks for, even
  though `mcp.types` defines the constant. Above the tool layer; not fixable
  here.
- An unknown **tool** is reported as `isError` inside a tool result rather than
  as a protocol error, so "no such tool" and "the tool failed" are
  indistinguishable without reading the text.

Both are asserted as they are, so an SDK change arrives as a failing test rather
than as a surprise. `OBS-001` therefore stays `partial` — for a reason that is
now written down instead of unknown.

### Documentation caught up with the code

`ROADMAP.md` still listed `OPS-001`, `SEC-004`, `SEC-005`, `OBS-006` and
`ARCH-002` as open work; all five were closed in 0.12.0–0.14.0, within an hour
of the table being written. The rows are removed and the closures named, with
the reason the audit under `audits/` still disagrees: it is a measurement taken
at a point in time, not a status board.

### `mcp` constrained below 2.0

`mcp` 2.0.0 was published and removed `mcp.server.fastmcp` outright — the API
moved to `mcp.server.mcpserver`. The dependency was an unbounded `>=1.28.1`, so
CI resolved to it and every job died on `ModuleNotFoundError` at import: `main`
as well as open branches, with nothing in any diff to explain it.

Now `>=1.28.1,<2`. Verified rather than assumed: the full suite runs green
against 1.29.0 and `LATEST_PROTOCOL_VERSION` is unchanged at `2025-11-25`, so
the bound admits the newest compatible release and excludes only the break.

Migrating to the 2.x API is real work and a decision to take deliberately. A
resolver picking a major version on publication day is not that decision.

### CI — the MCP registry publish is idempotent

The PyPI step carries `skip-existing: true`; the registry step had no
equivalent, so a second trigger for a version already published turned a
completed release into a red build.

Not hypothetical: it happened three times (publish runs #1, #3, #7), always the
same way — a `workflow_dispatch` publishes successfully, then the tag push for
the same version arrives minutes later and is rejected as a duplicate. This
workflow declares both triggers and both are legitimate, so the collision is
designed in rather than a release mistake.

A duplicate means the desired end state already holds, so it is now treated as
success. **Every other failure still fails the job** — the point of a red
publish build is that a real failure gets noticed, and it will not be if the
usual outcome is also red. The historical PyPI-404 case (registry looking for a
release that never reached PyPI) still fails, which was verified rather than
assumed: the step's shell was extracted and run against four outcomes — success,
duplicate, 404, and a non-1 exit code.

No package change of its own; it ships with this release.

## [0.15.0] — 2026-07-28

**SEC-009** and **SCALE-002/003**: documented precisely rather than carried as a
bare "accepted risk". Neither flips to `pass`, and neither is a code change
waiting to be written.

`docs/load-balancing.md` adds nginx and Kubernetes Ingress configurations keyed
on `Mcp-Session-Id`, with the buffering and timeout settings the long-lived SSE
transport needs, and the honest failover statement: **affinity prevents
misrouting, not loss.**

`SECURITY.md` gains criterion-by-criterion sections for both. Two limits, found
by reading the SDK rather than assuming:

- **No explicit session TTL is settable** — `session_idle_timeout` exists on
  `StreamableHTTPSessionManager` but FastMCP exposes it nowhere.
- **`SEC-009` is unreachable, not unimplemented** — it needs a user id from a
  validated OAuth `sub` claim, and a shared bearer key carries no identity.

The sister server's `MCP_STATELESS` escape hatch is **not** available here: this
server serves the legacy SSE transport, which has no stateless mode. Gaining it
means migrating to streamable-http — a deliberate change to a cloud-deployed
service, not a remediation step.

Also fixes a self-contradiction in `SECURITY.md`, which listed `OPS-003` as
closed in 0.10.0 and still open four lines later.

## [0.14.0] — 2026-07-28

Closes **ARCH-002**: every tool description carries a `<use_case>` tag.

The description is what the model reads when choosing between tools, and naming
the *function* is not the same as naming the *occasion*. All 6 tools now
open with a `<use_case>` block stating when to reach for them — including the
distinctions that are invisible from the name, such as when the aggregated
search is preferable to a search followed by N detail calls.

`test_tools_carry_a_use_case_tag` enforces the 80% floor and
`test_no_description_is_too_short` a 100-character minimum. Mutation-tested:
stripping the tag from three tools fails the coverage guard.

## [0.13.0] — 2026-07-28

Closes **OBS-006**: a root span per tool call.

### What auto-instrumentation could not give

`HTTPXClientInstrumentor` produces spans for the HTTP requests a tool makes.
That is not the same as a span for the tool call: a trace showed the requests
and never the call that made them, and **a tool failing before it reached the
network produced no trace at all** — which is every allow-list refusal, every
validation error, and every cache hit.

`tool_span()` wraps each call in `logged_tool`, carrying `mcp.tool.name`,
`mcp.tool.result.is_error` and the correlation id. It is a no-op context manager
when OpenTelemetry is absent, so the extra stays optional and the caller needs
no branch.

### Deliberately no argument values on spans

Tool arguments here include free-text keywords a user typed. Putting them in a
span attribute moves them into a telemetry backend with different retention and
access than this server's own logs. The correlation id joins a span to the log
line that has the detail; `test_span_carries_no_argument_values` asserts it.

Error spans carry the exception *type* only, for the same reason OBS-002 keeps
messages away from the model.

### The tests could have been worthless twice over

`tests/test_otel.py` uses `importorskip`, and the `dev` extra had no
opentelemetry — so in CI the whole file would have skipped silently. A test that
always skips is a green tick with nothing behind it. The packages are now dev
dependencies and `test_otel_tests_are_not_silently_skipped` asserts it stays
that way.

The first version of the fixture also installed a fresh `TracerProvider` per
test. `set_tracer_provider` is process-global and ignores repeat calls, so only
the first test received spans — one passed, five failed. The provider is now
installed once and the exporter cleared between tests.

Mutation-tested: removing the span from `logged_tool` fails all 6 tests; putting
the exception message on the span instead of its type fails 1.

## [0.12.0] — 2026-07-28

Closes **OPS-001**: per-tool test floor, consolidated live suite, nightly job.

### Where it stood

`gazette_list_rubrics` had 2 unit tests against a floor of 5,
`gazette_source_status` had 3, and only 3 of 6 tools had any live test. Live
tests were scattered across `test_search.py` and `test_publication.py`, which is
how the gap stayed open: the live suite looked complete because nobody could
count it in one place.

Measured now: every tool at 6+ unit tests and at least one live test.

### A real bug the live suite surfaced immediately

`tests/conftest.py` is new, and it exists because the first live run failed with
`RuntimeError: Event loop is closed`. The pooled client from SDK-001 binds to
the event loop that created it, and pytest-asyncio gives each test its own loop
— so a client created in one test and reused in the next is dead on arrival.

The respx-mocked suite never saw it, because those tests open no connection.
Only a live test could. An autouse fixture now resets the shared client around
every test, which also stops the rubrics cache leaking between them.

### The live tests corrected three wrong assumptions

Written against what the API does, not what it was assumed to do:

- **A bare `rubrics` filter is silently ignored upstream.** `rubric="HR"` alone
  returns the whole 2.2M corpus; the server's own Silent-Ignore guard then
  refuses the result. The tests use rubric + canton.
- **`OB` is not a green rubric** — only its cantonal sub-rubrics (`OB-BS`, …)
  are, so `rubric="OB"` is refused by the allow-list.
- **`PublicationInput`'s field is `id`,** not `publication_id`.

`test_live_get_publication_round_trip` searches for a real id and then fetches
it, because that is the only way to exercise the tool against ids we did not
invent.

### The taxonomy tool is upstream-driven

Two of the new `gazette_list_rubrics` tests exist because that surprised the
author: the listing is the upstream rubric list intersected with the green set,
not a static table. An empty upstream response yields an empty listing, and an
unreachable upstream yields an explicit error — correct on both counts, and now
asserted rather than assumed.

### Guards

`tests/test_tool_naming.py` gains a coverage floor (5 unit, 1 live per tool) and
a check that all live markers live in `tests/test_live.py`. The counting helper
carries a note about the earlier version that mis-attributed per-function
decorators and reported zero live coverage for every tool — trusted in the other
direction it would have closed this finding on a scripting bug.

Mutation-tested: raising the floor to 8 fails the guard.

### CI

`live` job added, gated to `schedule` (nightly 03:17 UTC) and
`workflow_dispatch`, so the mainline build is never held hostage to gazette
availability.

## [0.11.0] — 2026-07-28

Closes **SEC-004** and **SEC-005**: resolved-address blocklist and DNS pinning.

### What the host allow-list could not do

The allow-list answers "is this the name we meant?". It cannot answer "is this
the *machine* we meant?" — a name resolves to an address, and nothing about an
allow-listed hostname stops that address being `169.254.169.254` or `127.0.0.1`.
DNS is controlled by whoever runs the zone.

`_net.py` adds both halves, and they only work together:

- **Blocklist** — the resolved address is checked against loopback, private,
  CGNAT, link-local, unique-local, benchmarking and unspecified ranges, IPv4 and
  IPv6. A name resolving to a *mix* of public and internal addresses is refused
  rather than filtered: a zone answering both is not a configuration to paper
  over by picking the good one.
- **Pinning** — validating an address and then connecting *by hostname* is a
  time-of-check/time-of-use bug. The second lookup can answer differently; that
  is DNS rebinding, and it defeats a blocklist entirely.

### Pinned via a custom resolver, not by rewriting the URL

The first implementation rewrote the request URL to the literal IP and carried
the hostname in `Host` and `sni_hostname`. It worked against the live API — but
it changes what every layer above the socket sees, and it broke 66 respx-based
tests whose routes match on the URL.

Gating that on a test flag would have been the "control that holds in one path
but not the other" problem this codebase keeps finding. The check catalogue
names a *custom resolver* as an accepted implementation, so pinning now happens
in a network backend: only the address the socket opens to is substituted, and
the hostname stays intact all the way down. `Host` and TLS SNI are derived from
the name as usual, so certificate validation still runs against it — verified
against the live API, not assumed.

### Tests

`tests/test_ssrf.py`. The load-bearing one is
`test_rebinding_second_lookup_is_never_used`: a zone answering public once and
internal immediately after must never reach the internal address. It is the only
test that fails if an address is validated and the connection then made by
hostname anyway.

`test_resolution_happens_exactly_once_per_connect` covers the "1 DNS call per
request" criterion directly.

Mutation-tested: connecting by hostname fails 2 tests, removing link-local from
the blocklist fails 3, filtering a mixed answer instead of refusing it fails 2,
and dropping the backend installation fails 1.

## [0.10.0] — 2026-07-28

Tier-A audit remediation: **SEC-004, SEC-013, OPS-003, CH-004, SCALE-004,
SCALE-006, OPS-002**.

### SEC-004 — HTTPS is now enforced, not assumed

The egress hook checked the host and not the scheme, which left a gap that read
as covered: `http://amtsblattportal.ch/...` passes a hostname allow-list while
sending the request in the clear. The scheme is checked first, so a plaintext
URL reports the scheme rather than sending the reader after the wrong problem.

Still open in this check: the resolved-IP blocklist and DNS pinning. `SEC-004`
therefore stays `partial` — this closes one criterion of three.

### SCALE-004 — HEALTHCHECK

A bare TCP connect rather than an HTTP request: every HTTP path sits behind the
bearer gate and would answer 401, and a health check reporting "unhealthy" for a
correctly-secured server is worse than none.

### SCALE-006 — requests/limits split, FD limit

`deploy.resources.reservations` set below the existing limits, so a transient
spike has headroom instead of being an OOM kill. `ulimits.nofile` raised to
4096/8192 — the default 1024 is low once a handful of clients hold long-lived
SSE streams open.

Only `reservations` under `deploy`: Compose refuses a project that sets limits
in both the short form and `deploy.resources.limits` ("can't set distinct values
on 'pids_limit' and 'deploy.resources.limits.pids'"), and the short form is what
`docker compose up` honours outside Swarm. Verified with `docker compose config`.

### OPS-003 — phase declared, roadmap written

`README.md` and `README.de.md` now declare Phase 1, and `ROADMAP.md` carries the
phase-specific backlog. The roadmap separates *open work* from *blocked on
infrastructure* (`SEC-002`, `SEC-003`, `SEC-014`, `SEC-015`, `SCALE-002/003`,
`SEC-009`) and from *deliberately not planned* (`SDK-002`) — otherwise the
second and third read as neglect.

### SEC-013 — `docs/secret-management.md`

States the Stufe-1 position and why it is defensible: the one secret
(`MCP_API_KEY`) guards access to a read-only public-data server, is never
forwarded upstream, and cannot be replayed against amtsblattportal.ch. Documents
the `SecretStr` handling, the constant-time comparison, the rotation procedure
and its lack of an overlap window.

### CH-004 — attribution names the licence

Naming only the operator left the licence position implicit. Guessing wrong in
either direction is a problem: assuming CC BY invents a grant that was never
made; assuming all-rights-reserved blocks a reuse the Confederation permits.

### OPS-002 — README parity

`README.de.md` gains *MCP Protocol Version* and *Primitive: nur Tools*. Both
files now carry 20 top-level sections in the same order.

All new guards mutation-tested: dropping the HTTPS check fails 2 tests, removing
the licence fails 1, deleting `ROADMAP.md` fails 1.

## [0.9.0] — 2026-07-28

Closes **SEC-021**: the egress allow-list is no longer configurable.

### Breaking

`MCP_ALLOWED_HOSTS` is removed. `ALLOWED_HOSTS` is a literal `frozenset` in
`server.py`, changeable only in code.

### Why

SEC-021 requires the code-layer allow-list to be non-config-mutable, and the
reasoning holds: a guard that anything able to set an environment variable can
widen is not a guard. This was a regression against `swiss-procurement-mcp`,
which passes the same check with a hard `frozenset` — not a gap the two servers
shared.

Removing the override costs nothing real, which is what makes this a clean fix
rather than a trade-off. `GAZETTE_BASE` is a hardcoded constant, so nothing in
this server ever builds a URL for another host: **adding one to the allow-list
could never have caused a request to go there.** The `mirror.example.ch` example
that `docs/network-egress.md` used to suggest could not have worked. The
override's only reachable effects were widening what a *followed redirect* may
reach, and disabling the server outright if an override omitted the gazette
host — both downside.

### Test

`test_the_allow_list_is_not_environment_mutable` launches a subprocess with
`MCP_ALLOWED_HOSTS=evil.example,...` set and asserts the imported set is
unchanged. A subprocess rather than `importlib.reload`, because reloading swaps
the module's classes in `sys.modules` and every other test still holding the
original `EgressDenied` stops matching the newly-raised one — three unrelated
tests failed that way before the approach was changed. A fresh interpreter also
tests what actually matters: the value the module takes at real process startup.

Mutation-tested — restoring the env override fails the new test.

### Docs

`docs/network-egress.md` rewritten; the `MCP_ALLOWED_HOSTS` rows are gone from
both READMEs, and the operator hardening note in `SECURITY.md` / `SECURITY.de.md`
now says a change is deliberately a code change.

## [0.8.0] — 2026-07-28

Closes **SDK-004**: CORS with `Mcp-Session-Id`, in front of the bearer gate.

### The defect

MCP over SSE carries the session in the `Mcp-Session-Id` header. A browser
cannot *read* a response header the server does not name in
`Access-Control-Expose-Headers`, and cannot *send* it back unless the server
names it in `Access-Control-Allow-Headers`. `_middleware.py` provided bearer
auth and rate limiting and no CORS at all, so a browser-based MCP client
completed the initialize handshake and then lost the session on the very next
call. This server is cloud-deployed over SSE, so the transport it exposes to the
internet was the one that did not work from a browser.

### Middleware order is the load-bearing part

A browser never sends `Authorization` on a preflight `OPTIONS`. With auth ahead
of CORS every preflight would answer 401 and browser clients would be shut out
entirely — with a symptom pointing at the wrong layer. `apply_cors` is therefore
added *last*, because Starlette runs the most recently added middleware first.
`test_preflight_succeeds_without_the_bearer_key` sends no bearer key, exactly as
a browser would, and fails if that order ever regresses.

CORS short-circuits preflights and nothing else:
`test_auth_still_rejects_a_real_request_without_the_key` asserts that GET and
POST without the key still return 401, so putting CORS in front is not a hole in
the bearer gate.

### Origins are fail-closed

`MCP_CORS_ORIGINS` is unset by default, meaning no cross-origin browser access.
An operator who wants browser clients names the origins; nobody inherits a
permissive default. `*` is honoured but logs a WARNING and forces
`allow_credentials=False` — browsers reject a wildcard origin together with
credentials, so accepting both would ship a config that fails at request time
rather than at startup.

`tests/test_cors.py`, 12 tests, driving real requests through the assembled app
rather than inspecting the middleware stack — asserting that a `CORSMiddleware`
object exists would pass with an empty `expose_headers`, which is the defect
itself. Mutation-tested: reversing the middleware order fails 8 tests, emptying
`expose_headers` fails 1, defaulting to `*` fails the fail-closed test.

`starlette` is now a declared dependency; `_cors.py` imports it directly and it
previously arrived only transitively via `mcp`.

## [0.7.0] — 2026-07-28

Closes ARCH-008 and ARCH-012 from the 2026-07-28 re-audit, and records the
accepted deviation on SDK-002. Documentation and one constant — no behaviour
changes.

### ARCH-012 — MCP protocol version pinned

**Spec version `2025-11-25`** is now pinned as `MCP_PROTOCOL_VERSION` in
`server.py`, with a new *MCP Protocol Version* section in the README stating the
version, where it lives, and the update policy.

The SDK offers no way to configure this: negotiation happens in the session
layer and neither `FastMCP.__init__` nor `Settings` takes the parameter. So the
pin is a declared constant plus detection — a mismatch logs
`protocol_version_drift` at `WARNING` at runtime, and `tests/test_protocol_version.py`
fails in CI.

That split is the point: an SDK bump should break *our* build, not the runtime
of someone who upgraded `mcp` downstream.

Future protocol-version bumps get their own CHANGELOG line rather than being
folded into a dependency-bump entry.

### ARCH-008 — tools-only rationale documented

The check accepts either two of the three primitives or a documented reason for
using one. The README now carries the reason, and it is specific to this server
rather than generic.

The core of it: publication ids are opaque, so the rubric behind one cannot be
known until the document is fetched — which is why the post-fetch green gate
exists. Exposing publications as resources would mean either handing out
enumerable ids that have not been gated, or gating at fetch time anyway, at
which point the resource abstraction buys nothing and costs a second content
path to keep the guarantee on. v0.6.0 already showed what that costs: the
aggregated tool needed the gate extracted into a shared helper precisely because
a second path is where such guarantees quietly stop holding.

`gazette_list_rubrics` was checked concretely as a resource candidate and
rejected with a reason, rather than by blanket policy.

### SDK-002 — accepted deviation, documented

Tools return `str` rather than Pydantic models. The rendered output is composed
for the reader, not serialised from an object: it carries provenance, the
`green_rubrics_only` scope statement, the deduplication warning, and the
explanation a blocked rubric returns instead of data. Those are prose, not
fields. The `json` response format already covers machine-readable callers.

The README states what would change this: a caller that computes over results
rather than reading them, at which point typed models belong on the JSON path
specifically — not on every tool's return.

### Added

- `tests/test_protocol_version.py` — 4 tests: the pin matches the installed SDK,
  it is a dated spec version rather than a moving target, and the README names
  both the version and an update policy

## [0.6.0] — 2026-07-28

Closes ARCH-007, the last open finding from the 2026-07-27 re-audit. Additive —
no existing tool, argument or return shape changed.

### The gap

Every tool returned pointers. "Find notices and show me what they say" cost
1 + N calls — one search, then one `gazette_get_publication` per hit — and the
model had to do the chaining itself. `asyncio.gather` appeared nowhere in
`src/`.

### Added — `gazette_search_detailed`

Search *and* the full text of the top `top_n` hits in a single call, with the
detail fetches running concurrently, so the wait is the slowest single fetch
rather than their sum.

It inherits `SearchInput` outright, so the query surface is identical to
`gazette_search_publications` — callers do not learn a second dialect of the
same search. `top_n` is bounded to 1–5 so one call cannot become an unbounded
burst of upstream requests.

For procurement with full text in one call, pass `rubric='OB-<canton>'`.
`gazette_search_procurement` remains the better entry point when only the hit
list is wanted — it knows the canton-to-rubric resolution and the inactive
cantons.

### The part that mattered most: the green gate

Aggregation adds a **second** path to publication content. A data-protection
control that holds in one path and not the other is worse than none, because it
looks enforced.

So the post-fetch gate moved into a shared `_fetch_publication_gated()` helper
that both tools call, rather than being reimplemented. Every expanded document
passes it; one from a blocked rubric is discarded, counted, and reported as
withheld — never rendered, in Markdown or JSON.

That is asserted directly on the aggregated path rather than inferred from the
shared helper. Verified by mutation: disabling the gate fails three tests in
`tests/test_aggregation.py`.

### One bug this caught in itself

The first version of the rendering read `detail.get("text")`. The parser returns
that field as `publicationText`, so the tool emitted *"Kein Volltext im XML"*
for every single hit — the aggregation returned no text at all, which is the
entire point of it.

The test that should have caught this asserted a title that comes from the
search summary, not from the publication body, so it passed. It now asserts a
phrase that exists only inside the XML, and mutation-testing the field name back
to the broken one fails it.

### Added

- `tests/test_aggregation.py` — 12 tests: aggregation, fan-out bounds, partial
  failure, filter parity with the plain search, and four on the green gate
- `GAZETTE_MAX_DETAIL_N = 5`

### Changed

- `tests/test_logging.py::test_every_registered_tool_is_wrapped` now derives its
  tool list from the live registry instead of a hardcoded one. A hardcoded list
  goes stale exactly when a tool is added — which is when the check matters.

## [0.5.0] — 2026-07-27

Closes the six findings the 2026-07-27 re-audit downgraded, plus a version-drift
bug found along the way. No tool, argument or return shape changed.

### Context

The re-audit re-verified 36 checks that the prior run had carried forward on a
single line of evidence. Six did not hold up. Three of them — ARCH-005, SEC-019,
SEC-021 — had been closed in the companion `swiss-procurement-mcp`; here they
had been passing since the first run without the work ever being done.

### ARCH-005 — secret handling

- **gitleaks CI** (`.github/workflows/security.yml`) on push and PR, with
  `fetch-depth: 0` so a secret introduced in any past commit is caught, not just
  at the tip. Unlike the companion server this repo *does* take a credential
  (`MCP_API_KEY` for SSE), so the scan guards a real risk.
- **`.env.example`** with placeholders; `.gitignore` extended to `.env.*` with an
  explicit `!.env.example`.
- **`SecretStr`** for the API key. It is unwrapped at exactly one line — the one
  that builds the constant-time comparison target — so an accidental f-string or
  `repr()` renders `**********`. `BearerAuthMiddleware` now rejects a bare `str`
  with a `TypeError`, so the old shape cannot come back silently.

### SEC-019 — lethal-trifecta assessment

Written down in `SECURITY.md` and `SECURITY.de.md`, assessed leg by leg rather
than declared safe. At most one leg is present and it is the weakest: the
personal-data rubrics are unreachable by construction, egress is allow-listed to
one host, and there is no write, filesystem or sampling surface. The section
also states what would flip each leg on — which is the part that makes it useful
later.

### SEC-021 — egress documentation

`docs/network-egress.md`. Every behavioural claim in it was verified rather than
asserted: that `MCP_ALLOWED_HOSTS` *replaces* rather than extends the default
(an override omitting the gazette host disables the server, deliberately), that
the OTel exporter is inert without an endpoint, and that the documented pytest
selector matches real tests.

### SEC-007 — container hardening

- `useradd --system` picked a UID from the 100–999 range. That range is reserved
  for host system accounts, so under a bind mount the container user can inherit
  a real host user's ownership — and the exact number depends on package install
  order, so it moved between rebuilds. Now an explicit `10001`, with a numeric
  `USER 10001:10001` and a matching `user:` in compose.
- **seccomp:** Docker already applies its built-in profile, the equivalent of
  Kubernetes' `RuntimeDefault`, and Compose has no syntax that names it. The
  obvious-looking `security_opt: [seccomp:unconfined]` would *disable* it. So the
  posture is stated in a comment and in `docs/container-hardening.md` rather than
  "fixed" with a line that makes things worse.
- CI asserts both instead of trusting the Dockerfile: uid ≥ 10000 (not merely
  non-zero) and `Seccomp: 2` in `/proc/self/status`. The probe runs through
  `python` rather than `grep -oP`, because PCRE support in the base image is an
  assumption and the interpreter is not.
- The pre-existing non-root smoke test is kept and re-scoped: with a numeric
  `USER` it now asserts the `/etc/passwd` entry still resolves, which a numeric
  `USER` can silently lose.

### OBS-003 — structured logging

Moved to [structlog](https://www.structlog.org/). This server already emitted
INFO, WARNING and ERROR; the gaps were a logging library in `dependencies`,
`DEBUG` never being emitted, and nothing correlating the events of one call.

The dependency earns itself on the third: `structlog.contextvars` binds context
to the async task, so the retry and egress-denial events emitted deep in the
HTTP path carry the surrounding call's `correlation_id` without being threaded
through every signature.

`DEBUG` now marks tool entry, which tells an operator whether a hung call was
ever entered. `log_event` keeps its int-based signature, so none of the ~15 call
sites changed.

### Fixed — version drift

Found while writing the egress doc: `__init__.py` reported `0.1.3`, `_otel.py`
reported `0.1.2`, and the package was `0.4.0`. **Every OpenTelemetry span had
been carrying a `service.version` three releases stale.** All of them now read
`importlib.metadata`, so `pyproject.toml` is the single source, and
`tests/test_version.py` fails if a fourth literal appears.

### Added

- `tests/test_secrets.py` — 6 tests, including one that fails if `.env.example`
  ever accumulates a real-looking value
- `tests/test_logging.py` — 11 tests; this repo previously had none, which is
  part of why OBS-003 could be carried forward unnoticed
- `tests/test_version.py` — 3 tests, incl. a scan for new hardcoded literals
- `docs/network-egress.md`, `docs/container-hardening.md`

## [0.4.0] — 2026-07-27

Unifies the tool-naming scheme. **Breaking: four of the five tools are renamed.**

### The problem this closes

v0.2.0 introduced the `gazette_` prefix to resolve two real collisions with the
companion `swiss-procurement-mcp` — and prefixed only those two tools, leaving
`search_publications`, `get_publication` and `list_rubrics` bare. The 2026-07-27
re-audit graded ARCH-001 down from `pass` to `partial` for exactly that: a mixed
scheme neither disambiguates reliably nor stays predictable for a model reading
the tool list.

Two rules were available. Dropping the prefix everywhere is not viable — the
sister server also exposes `source_status`, so the collision returns the moment
both servers are mounted in one client. So: **all five carry the prefix**, and
the prefix leads rather than sits in the middle.

### Changed — breaking

| Before | After |
|---|---|
| `search_publications` | `gazette_search_publications` |
| `search_gazette_procurement` | `gazette_search_procurement` |
| `get_publication` | `gazette_get_publication` |
| `list_rubrics` | `gazette_list_rubrics` |
| `gazette_source_status` | unchanged |

Note that `search_gazette_procurement` moves the prefix from the middle to the
front. The old infix form was the least predictable name of the five: knowing
the prefix did not let you guess where it went.

No behaviour, arguments, return shapes or rubric scope changed. Callers that
pin tool names — client configs, prompt templates, saved conversations — need
the new names; nothing else is affected.

### Added

- `tests/test_tool_naming.py` — asserts every registered tool carries the
  prefix, that the surface is exactly the expected five, and that the prefix
  leads rather than repeats. A tool added without the prefix now fails in CI
  instead of surfacing in a client's tool list.

## [0.3.0] — 2026-07-27

Opens the part of this portal's procurement coverage that simap.ch does not
have, and makes the mirror/original distinction visible per publication. Both
follow from an exact corpus join, not an estimate.

### The measurement

A publication's XML carries `<simapPublicationNumber>` (e.g. `#41510-01`) when
it originates on simap.ch — that is simap's own `publicationNumber`, so the two
corpora join exactly, with no title or fuzzy matching.

Resolving every one of the 546 `OB-TI` records of 2026 against a simap TI
universe of 974 projects:

| | Records | Share |
|---|---|---|
| simap reference present and resolvable | 503 | 92.1% |
| placeholder `--` in the field | 3 | 0.5% |
| **no simap reference** | **40** | **7.3%** |

The split follows exactly one sub-rubric — `OB-TI65`, whose own name is
"Avvisi di gara **non CIAP**": 0 of its 39 records carry a reference, while
`OB-TI10`/`20`/`70` carry one in 506 of 507 cases.

Across all procurement rubrics (newest-records sample): `OB-AR` 25/25,
`OB-BS` 24/25, `OB-BL` 25/25, `OB-VS` 25/25 carry a reference — while
`AR-VS40` 0/25, `AR-OW40` 0/7 and `BA-SH40` 0/2 carry none.

Full write-up in [`docs/simap-overlap.md`](docs/simap-overlap.md).

### Added

- **`search_gazette_procurement` now searches the gazette-native sub-rubrics.**
  `AR-VS40` (Valais, 150 awards), `AR-OW40` (Obwalden, 7) and `BA-SH40`
  (Schaffhausen, 2) were declared in `PROCUREMENT_SUB_RUBRICS` since 0.1.0 but
  never used by any code path. They are the only procurement records here that
  simap.ch does not also carry.

  They are sent as `subRubrics` and never folded into `rubrics`: their parents
  `AR-VS`, `AR-OW` and `BA-SH` are collector rubrics holding Arbeitsvergaben and
  Baugesuche and stay blocked. A test asserts the parent is never transmitted.

- **`simap_publication_number` on `get_publication`.** Promoted out of
  `additional_fields`, with the `#` stripped and publisher placeholders (`--`)
  read as absent. A mirrored record now points at `swiss-procurement-mcp` for
  the original; a gazette-native one says it exists nowhere else.

### Changed

- **Valais, Obwalden and Schaffhausen return results instead of a redirect.**
  Previously every canton without an *active* `OB-*` rubric got the "use
  simap.ch" explainer — correct for most, wrong for these three, whose native
  sub-rubrics simap does not have. Valais is the sharp case: `OB-VS` is a dead
  simap import while `AR-VS40` is live, so an inactive rubric no longer
  suppresses a live sub-rubric.
- `AR-NW40` dropped from the searched scope: 0 publications. It stays on the
  green allow-list — emptiness is a coverage fact, not a data-protection one.
- Tool description states the mirror relationship and names the exception.

## [0.2.0] — 2026-07-27

Correctness release. Two defects were found by measuring the live corpus rather
than reading the documentation, and both had been silently wrong since 0.1.0.
Tool names change — see *Breaking* below.

### Breaking

- **`search_procurement` → `search_gazette_procurement`** and
  **`source_status` → `gazette_source_status`.** The old names collide with the
  companion server [`swiss-procurement-mcp`](https://github.com/malkreide/swiss-procurement-mcp),
  whose tools are `search_procurements` (one letter apart) and `source_status`
  (identical). Both servers are meant to be loaded side by side, so the names
  had to disambiguate for the model, not just for the client's namespacing.
  Bundled into this release deliberately: the deduplication fix below already
  changes result counts, and breaking twice would be worse than breaking once.

### Fixed

- **Language deduplication never deduplicated anything.** `_dedupe_languages`
  keyed on `publicationNumber` in the belief that language variants share it.
  They do not: verified live on `OB-TI`/2026-07-24, four tenders appear as eight
  records with consecutive but *different* numbers (…2888/2889, …2890/2891,
  …2892/2893, …2894/2895), different ids and `language` `it` vs `fr`. Every
  bilingual result set was therefore inflated — exactly the failure the
  function's own docstring promised to prevent.

  There is no structural pairing key in the list metadata (`dossierReference`
  and `repeatedPublications` are null, `onBehalfOf` is itself translated), so
  the replacement collapses only what is provable: records agreeing on rubric,
  sub-rubric, date and publication *form* whose title bodies are identical once
  the language-carrying form prefix ("Bando -" / "Appel d'offres -") is removed.
  The form class comes from an explicit literal map, so an unknown prefix never
  collapses — fail-closed, as for rubric codes. `Bando - X` and
  `Rettifica Bando - X` stay separate even on the same day.

  Cantons that translate the *body* as well (AR, parts of TI) are not
  collapsible without fuzzy matching, which this server does nowhere. Those are
  now reported instead of guessed at: every response carries `language_mix`, and
  a multilingual result set carries a caveat that the count exceeds the number
  of distinct notices.

- **`OB-BS` was still flagged as an active procurement rubric.** Measured
  2026-07-27: 504 (2021) → 1 149 → 1 058 → 319 (2024) → 15 (2025) → **2** (2026
  YTD). Basel-Stadt moved to simap.ch during 2024. Unlike `OB-BL`, `OB-VS` and
  `OB-ZG`, its rubric label carries no inactive marker — only the volume reveals
  it, which is why `active` must never be derived from the label. Same failure
  mode as the `OB-ZG` fix in 0.1.3, one release later and without the textual
  hint. `search_gazette_procurement(canton="BS")` now returns the simap.ch
  explanation; `include_inactive=True` still reaches the archive.

### Added

- **`only_language`** on both search tools: return a single language edition
  instead of one record per language. On `OB-TI`/2026-07-24 this turns eight
  upstream records into the four tenders that actually exist.
- **`language_mix`** in every search response, and the publication language on
  every rendered result line.
- **`scripts/measure_procurement_coverage.py`** — reproduces the per-year volume
  per `OB-*` rubric and flags candidates for `active=False`. Deliberately a
  hint, not an automatic switch.
- **[`docs/procurement-coverage.md`](docs/procurement-coverage.md)** — the
  measurement, why the rubric label is not sufficient evidence, and the language
  breakdown per rubric.

### Changed

- Test fixtures now mirror the real multilingual shape (distinct
  `publicationNumber` per language) instead of the assumed shared one. The old
  fixture encoded the very assumption that made the bug invisible.
- `Development Status` classifier `3 - Alpha` → `4 - Beta`.

## [0.1.3] — 2026-07-22

### Fixed

- **`OB-ZG` was misclassified as an active procurement rubric.** A live probe
  (`publicationStates=PUBLISHED`, 2026-07-22) confirmed it holds 0 publications
  and was never filled after the simap switch. `PROCUREMENT_RUBRICS["ZG"]` is
  now `active=False`, so a canton-less `search_procurement` no longer sweeps the
  empty rubric and `search_procurement(canton="ZG")` returns the same
  explanation-instead-of-empty response as the other inactive cantons.
- README claimed ZG publishes tenders and omitted the BL and VS historical
  archives (1 127 records reachable via `include_inactive=True`). The green
  allow-list in `rubrics.py` was already correct and is unchanged.

### Changed

- Tool and field descriptions now state the accurate active set (AR, BS, TI)
  and describe BL/VS as archives and ZG as an empty rubric. The inactive-canton
  list in the no-scope warning is derived from `PROCUREMENT_RUBRICS` instead of
  hard-coded.

## [0.1.2] — 2026-07-21

Metadata-fix release so the MCP Registry publish succeeds (0.1.1 published to
PyPI but the registry rejected it).

### Fixed

- **`server.json` description shortened to ≤100 characters.** The MCP Registry
  enforces a 100-char limit on the server description; the 120-char string used
  through 0.1.1 caused `publish` to fail with HTTP 422.

### Changed

- CI `publish.yml` sets `skip-existing: true` on the PyPI upload, so the
  registry job can be re-driven after a metadata fix without a duplicate-upload
  failure blocking the run.

## [0.1.1] — 2026-07-20

Hardening release following the first `mcp-audit-skill` audit (run
`2026-07-20T212024-Z-amtsblatt-mcp`, 46/68 checks applicable). Closes both
blocking findings; no behavioural change to the tools. See
[`audits/`](audits/) for the full report.

### Changed

- **Shared HTTP client (SDK-001).** A single `httpx.AsyncClient` is now reused
  across all upstream requests and closed by a FastMCP lifespan, instead of a
  new client (and TLS handshake) per call.
- **Loopback-default SSE bind (SEC-016).** The SSE transport now binds
  `127.0.0.1` by default; exposing all interfaces requires an explicit
  `MCP_HOST=0.0.0.0`. The Docker image sets it deliberately.
- **Container resource limits (SCALE-006).** `compose.yaml` now sets
  `mem_limit`, `cpus` and `pids_limit`.

### Added

- MCP Registry publishing on release (`mcp-name` marker + `publish-mcp` job).
- Regression tests for the shared-client lifecycle.

## [0.1.0] — 2026-07-20

Initial release. Implements the `amtsblatt-mcp` specification split out of
`register-mcp` (`docs/amtsblatt-mcp-proposal.md`).

### Added

- **Fail-closed green allow-list** (`src/amtsblatt_mcp/rubrics.py`) — 49 released
  rubrics plus 4 sub-rubrics out of the 152 live top-level rubrics. All 152 are
  explicitly classified; anything unclassified is blocked by default.
- Five read-only tools: `search_publications`, `search_procurement`,
  `get_publication`, `list_rubrics`, `source_status`.
- Two-layer green gate: checked at the tool boundary *and* again in the query
  builder, so no code path can smuggle a blocked rubric into a request.
- Explanatory refusals for blocked rubrics — with the reason, without a
  circumvention hint, and without an HTTP call.
- Europe/Zurich deadline arithmetic for procurement submission dates.
- Language deduplication for notices published in de/fr/it.
- Defensive XML parsing across per-sub-rubric schemas, including unescaping and
  stripping entity-encoded HTML bodies used by the procurement rubrics.
- Guards for the verified upstream quirks: Silent Ignore (parameter allow-list
  plus corpus-size plausibility check) and Silent Empty (taxonomy validation
  before every call).
- Egress allow-list on the httpx client, enforced on redirects too.
- Bearer auth and sliding-window rate limiting for the SSE transport.
- Structured JSON logging; optional OpenTelemetry via the `otel` extra.

### Notes on deviations from the specification

- The proposal's traffic-light table uses glob notation (`KA-*`, `RS-*`, …).
  Globs are **expanded to literal codes**: a glob in code would auto-green any
  future upstream rubric matching the prefix, violating the proposal's own
  fail-closed rule.
- Three documented extensions to the green set after review: `KO-*` (communal
  notices, the twin of the green `KA-*`), `PL-BL` (Basel-Landschaft spells
  *Politische Rechte* `PL-`, not `PR-`), and `VE-*` (environment/transport/
  energy, institutional).
- Explicit red entries added for rubrics the source table did not cover:
  `AA-GR`, `BU-*`, `GR-BL`, `GR-BS`, `SJ-BE`.
- The upstream `uids` parameter is **not** exposed. The UID-keyed join belongs
  to `register-mcp`; a second entry point would sit outside this server's scope.

See [`docs/rubric-classification.md`](docs/rubric-classification.md) for the
full audit trail.
