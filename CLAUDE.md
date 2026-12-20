# CLAUDE.md

## Teil 1 — Portfolio-Konventionen

### Vor der Arbeit

Klon-Aktualität prüfen — Standard-Branch ermitteln, nicht `main` annehmen:

```bash
B=$(git ls-remote --symref origin HEAD | sed -n 's|^ref: refs/heads/\([^[:space:]]*\).*|\1|p')
git fetch origin "${B:?Standard-Branch nicht ermittelbar}" &&
  git rev-list --count HEAD..FETCH_HEAD
```

Drei Server im Portfolio heissen ihren Standard-Branch `master`
(`openlex-mcp`, `swiss-courts-mcp`, `swisstopo-mcp`); dort scheitert ein fest
verdrahtetes `origin/main` mit «couldn't find remote ref main». Wer das für ein
Netzproblem hält, arbeitet weiter auf genau dem veralteten Klon, vor dem dieser
Absatz warnt. Den `:?`-Schutz nicht weglassen: Bei leerem `B` fetcht git still
den Remote-HEAD und endet mit 0.

Ein veralteter Klon erzeugt eine rote CI, deren Ursache nicht im Diff steht.
Am 3.8.2026 zweimal passiert — beide Male fehlten genau die Commits, die
das Gate einführten, an dem der Branch scheiterte.

Seit dem SessionStart-Hook (`.claude/hooks/session-start.sh`) läuft diese
Prüfung automatisch beim Sessionstart und meldet den Rückstand ungefragt. Der
Hook blockiert nie und schweigt, wenn nichts fehlt — Schweigen heisst also
nicht, dass er nicht lief. Bei detached HEAD zählt er mit und sagt dazu,
dass HEAD detached ist. Details und die Gegenprobe: `.claude/hooks/README.md`.

Gates lokal fahren, mit der GEPINNTEN ruff-Version aus der CI. Eine andere
Version meldet Abweichungen, die niemand verursacht hat.

### Tests

Gegenprobe ist Pflicht. Ein Test, der grün bleibt, wenn man die
Implementierung entfernt, prüft nichts. Jede neue Zusicherung einzeln
neutralisieren und zeigen, dass genau die zugehörigen Tests fallen.

Zwei Fallen, die beide grün blieben:

- Eine Fake-Uhr, die nur beim Schlafen vorrückt, kann eine Zusicherung über
  echte Zeit nicht widerlegen.
- `monkeypatch.setattr(modul.asyncio, "sleep", ...)` greift ins Modul
  `asyncio` selbst und entschärft die Mechanik im ganzen Prozess. Patche
  einen Modul-Alias (`_sleep = asyncio.sleep`), nicht das fremde Modul.

Handgeschriebene Fixtures kodieren die Annahme des Autors und können sie
nicht widerlegen. Mindestens eine aufgezeichnete Antwort pro externem
Endpunkt, mit Aufnahmedatum.

### Wenn etwas rot ist

Roter Live-Test: erst die Quelle abfragen, dann einordnen. Nicht aus der
Fehlermeldung schliessen. Am 3.8.2026 hiess "nicht gefunden" nicht, dass der
Datensatz weg war, sondern dass die Quelle die Schreibweise ihrer Kopfzeile
gewechselt hatte — vier von sechs Datensätzen produktiv kaputt, alle
Unit-Tests grün.

**Ein 4xx ist kein Nein.** Am 29.8.2026 antwortete `past-publications` in
`swiss-procurement-mcp` auf jede Publikation mit Losen mit HTTP 400. Daraus war
geschlossen worden, die Quelle verweigere diese Auskunft; der Befund stand
datiert im Fixture-Nachweis, ein Test bestätigte ihn, alles blieb grün. Die
Spec desselben Endpunkts führt einen als *optional* deklarierten Parameter
`lotId` — für Publikationen mit Losen ist er Pflicht. Mit ihm antwortet
dieselbe Publikation mit 200. Ein Projekt trug sieben Vorgängerpublikationen,
die der Server als «Quelle nicht erreichbar» wegwarf.

Drei Handgriffe daraus:

- **Die Parameterliste der Spec durchgehen, bevor ein Statuscode eingeordnet
  wird.** «Optional» heisst dort oft «optional für die Mehrheit».
- **Einer deterministischen Absage keinen Wiederholungsrat geben.** «Nicht
  erreichbar, bitte später erneut» ist bei einem 400 falsch und liest sich für
  das Modell wie eine Störung. Den Status mitführen und den fehlenden
  Parameter benennen — den Status, nicht den Antwortkörper.
- **Beide Antworten aufzeichnen, mit und ohne den Parameter.** Eine
  Aufzeichnung nur des Fehlschlags kann nicht zeigen, dass er vermeidbar war;
  dass nur der 400er aufgezeichnet war, ist der Grund, warum der falsche
  Befund nicht auffiel.

**Und ein 403 ist gar keine Auskunft.** Am 29.8.2026 sollten für 42 Repos die
Dependabot-Labels nachgemessen werden. Alle 13 Abfragen des ersten Stapels
kamen zurück als:

```
Failed to find label: API rate limit already exceeded for user ID 8864492.
```

Der gefährliche Teil steht vorn: Das Werkzeug verpackt eine Sperre als
Fund-Fehlschlag. Wer die Zeile überfliegt oder nur auf ein leeres Ergebnis
prüft, zählt 39 Repos als «Label fehlt» und hat seine eigene Erschöpfung
gemessen. Das Limit hängt am Konto, nicht am Repo — derselbe Vormittag hatte
es mit 42 eröffneten und 42 gemergten PRs verbraucht.

Das ist der Absatz darüber, andersherum gelesen: dort war ein 400 eine echte,
wiederholbare Antwort und galt als Störung; hier ist eine Störung als Antwort
verpackt. Entscheidend ist nie der Statuscode, sondern ob die Quelle überhaupt
geantwortet hat.

- **Positivkontrolle im selben Repo.** Ein «nicht gefunden» wird erst dadurch
  zur Messung, dass eine gleichzeitige Abfrage etwas findet.
- **Die Messung entlang der Sperre teilen.** `raw.githubusercontent.com` ist
  ein CDN und nicht die REST-API. Um 11:19:27 UTC lieferte es für
  `register-mcp` HTTP 200, während die Label-Abfrage desselben Repos in
  derselben Minute die Sperre meldete. Alle 42 `dependabot.yml` kamen so
  durch, während die Label-Hälfte stand.
- **Am Token vorbei geht es nicht.** Beide Umwege enden am Agent-Proxy, und
  jeder mit einer eigenen irreführenden Begründung. `api.github.com` ohne
  Zugangsdaten:

  ```
  GitHub access is not enabled for this session. An org admin must connect
  the Claude GitHub App for this organization.
  ```

  Das ist keine Aussage über die Organisation, sondern das, was ohne Token
  kommt. Wer ihr folgt, sucht einen Admin für ein Problem, das keiner hat.
  Die HTML-Seite `github.com/<owner>/<repo>/labels` fällt ebenfalls, aber
  anders:

  ```
  This GitHub API path is not available: sessions are bound to their
  configured repositories. Use repository-scoped endpoints
  (repos/{owner}/{repo}/...).
  ```

  Der Proxy behandelt also auch `github.com` als API-Pfad; die zweite Meldung
  klingt nach einem Scope-Problem und ist doch nur dieselbe Sackgasse. Den
  Token aus der Umgebung in einen curl-Header zu setzen, blockiert der
  Klassifikator. Ob es überhaupt hülfe, ist offen: die Sperre nennt ein
  Nutzerkonto, und ob der Token zu diesem gehört, wurde nie geprüft.
- **Die Sperre gilt nicht dem Dienst, sondern dem Zugangspfad.** Unmittelbar
  nachdem eine Abfrage der Checks eines PR sauber durchlief, meldete die
  Label-Abfrage weiter die Sperre. Von einem blockierten Werkzeug also nicht
  auf «GitHub ist zu» schliessen — und umgekehrt eine gelungene Abfrage nicht
  als Entwarnung für die gesperrte nehmen.

Wann die Sperre fällt, geben diese Beobachtungen nicht her. Die Meldung nennt
keinen Zeitpunkt, und die `X-RateLimit`-Kopfzeilen sind hinter dem Proxy nicht
zu sehen. Belegt sind drei gesperrte Zeitpunkte — 11:14, 11:16 und 11:19 UTC.
Wer daraus eine Dauer macht, hat sie erfunden.

**Dieselbe Falle bei einer Konfigurationsoption: die Vorgabe lesen, bevor man
einen Schlüssel für wirkungslos hält.** Am 29.8.2026 fielen die
`labels:`-Zeilen aus den `dependabot.yml` des Portfolios, begründet mit
«Dependabot legt Labels nicht an». Eine Messung danach zeigte, dass
`dependencies` in 36 von 42 Repos sehr wohl existiert, 35 davon mit GitHubs
Standardbeschreibung. Das las sich zuerst wie ein Beleg, dass die Aktion
falsch war.

Die Optionsreferenz kehrt es um:

```
Dependabot creates these default labels automatically, as necessary in
your repository.

If you define more than one package manager, an additional label for the
ecosystem or language is added to each pull request.

The labels specified are used instead of the default labels.
```

Ohne `labels:` vergibt Dependabot also `dependencies` — und, sobald mehr als
ein Paketmanager deklariert ist, zusätzlich ein Ökosystem-Label — und legt sie
selbst an; eine eigene Liste **ersetzt** diesen Satz, und «if any of these
labels is not defined in the repository, it is ignored». Die Zeile war nicht
wirkungslos — sie tauschte einen sich selbst pflegenden Vorgabesatz gegen eine
starre Liste.

**Die Bedingung nicht weglassen.** Bei nur einem Paketmanager steht das
Ökosystem-Label gar nicht zu; wer es dort trotzdem erwartet, schreibt genau
den Fehlbefund auf, gegen den dieser Abschnitt geschrieben ist — der Abschnitt
liefe an sich selbst vorbei. Im Portfolio deklariert jede `dependabot.yml`
zwei (`pip` und `github-actions`), die Bedingung ist hier also überall
erfüllt; anderswo nicht unbedingt.

Was das kostet, ist an `openlex-mcp` gemessen: zwei Ökosysteme deklariert,
also stünden `dependencies` **und** ein Ökosystem-Label zu; vorhanden ist nur
das erste, `github-actions` und `github_actions` fehlen beide (Kontrolle `bug`
vorhanden). `register-mcp` ist die Gegenprobe: dort existieren alle vier
deklarierten Namen mit handgeschriebener Beschreibung, die Liste ist gewollt
und vollständig.

**Dreimal falsch eingeordnet, in drei Richtungen.** Erst die Zeile für bloss
wirkungslos gehalten. Dann die gefundenen Labels für einen Widerspruch. Dann,
auf denselben Fund gestützt, einen richtigen PR geschlossen mit dem Argument,
das Label existiere ja — obwohl es existiert, *weil* die Vorgabe es anlegt.
Der dritte Fehler ist der teuerste, weil er wie eine Messung aussah.

Was die Messung **nicht** hergibt: wer die 36 Labels angelegt hat. Die
Referenz sagt, Dependabot tue es; die Objekt-IDs liegen aber so dicht
beieinander, dass sie eher aus einem Stapellauf stammen. Beides passt zum
Befund, keines ist belegt — die Herkunft blieb ungemessen.

Beim Aufräumen gilt deshalb dieselbe Frage wie bei `lotId`: Was ist die
*Vorgabe*, wenn man das Ding weglässt — nicht bloss, ob der aktuelle Wert
etwas bewirkt.

**`results[0]` ist nur so verlässlich wie die Zusicherung danach.** Pinnt die
Abfrage einen bekannten Datensatz, ist der erste Treffer eine Drift-Wache und
in Ordnung. Hängt die Zusicherung dagegen davon ab, *welche* Variante die
Quelle heute zuoberst hat, prüft der Test den Tag: am 25.8.2026 rot, weil die
neueste Zürcher Publikation zufällig Lose hatte, am 26.8. grün, ohne dass sich
etwas geändert hätte. Den Fall gezielt wählen und beide Zweige fahren.

PR ohne jeden Check ist selten ein Repo ohne CI, meistens ein
Merge-Konflikt: GitHub berechnet dafür keinen Merge-Commit und startet nichts.

**Bei einem blockierten PR nennt der Merge-Versuch den Blocker, jede Ableitung
rät.** `mergeable_state: blocked` bei grüner CI heisst: ein required Kontext
fehlt oder steht nicht auf grün. Welcher, sagt die Einstellung — und die sperrt
der Agent-Proxy mit HTTP 403, ein MCP-Werkzeug dafür gibt es nicht. Der Ausweg
ist nicht Indizienarbeit, sondern ein Merge-Versuch über die API:

```
PUT /repos/<owner>/<repo>/pulls/<n>/merge
405 Required status check "Codex hat diesen Head geprueft" is expected.
```

Der Name steht dort wörtlich so, wie er in der Branch Protection eingetragen
ist. Scheitert der Versuch, kostet er nichts.

Am 24./25.9.2026 über drei Repos vermessen, nachdem ein Gate-Workflow entfernt
worden war und seinen required Kontext ohne Berichterstatter zurückliess:

| Repo | eingetragener Kontext | Art |
|---|---|---|
| `register-mcp` | `Codex hat den PR angesehen` | Check-Run |
| `srgssr-mcp` | `review-abgeschlossen` | Check-Run |
| `fedlex-mcp` | `Codex hat diesen Head geprueft` | Check-Run |

**Warum Ableiten hier systematisch fehlgeht.** GitHub nimmt als Check-Run-Name
den **Job**-Namen, nicht den des Workflows. Zwei der drei Kontexte enthalten die
Zeichenfolge «codex-gate» nicht, obwohl sie aus `codex-gate.yml` stammen; wer in
den Einstellungen danach sucht, findet nichts und hält die Regel für abwesend.
Trug der Job kein `name:`, nimmt GitHub die Job-ID — daher `review-abgeschlossen`.

Zwei Fehlschlüsse sind dabei belegt, beide aus **einer** Beobachtung gezogen:

- Aus einem Commit-Status auf den required Kontext geschlossen. In `fedlex-mcp`
  stand der Status `codex-gate` auf dem Head auf `success` und blockierte
  nichts, während der fehlende Check-Run den Merge hielt. Am Kontroll-PR waren
  beide rot — dort ist nicht zu unterscheiden, welcher von beiden eingetragen
  ist. Genommen wurde der auffälligere.
- Aus einer Check-Run-Liste auf den required Kontext geschlossen. Die Liste
  zeigt, was **berichtet** wurde; eingetragen sein kann ein Name, der gerade
  gar nicht erscheint. Genau das ist der Fall, um den es geht.

**Ein Vorbehalt, der zur Methode gehört:** Die Absage nennt immer nur den
**ersten** fehlenden Kontext. Ist ein zweiter eingetragen, zeigt ihn erst der
nächste Versuch. Nach jeder Änderung an der Einstellung also erneut versuchen,
bis der Merge durchgeht oder ein neuer Name fällt.

Die Kosten der Ableitung sind gemessen: ein Arbeitstag, an dem der PR-Text den
falschen Namen trug und in den Einstellungen nach einer Zeichenfolge gesucht
wurde, die dort nicht steht.

### Wenn zwei Agenten dasselbe tun

Vor dem Anlegen eines Branches mit vorgegebenem Namen prüfen, ob es ihn schon
gibt:

```bash
git ls-remote --heads origin claude/<name> | wc -l
```

Steht dort `1`, arbeitet jemand anderes daran — mit Schreibrecht auf denselben
Ref.

Ein PR mit leerem Diff wird geschlossen, nicht gemergt. Der Test ist
`get_files` auf dem PR: kommt `[]` zurück, ändert er nichts. Ein grüner Check
sagt dazu nichts — die CI prüft den Head, nicht die Differenz zur Basis.

Am 21.8.2026 liefen zwei Sessions dieselbe Aufgabe über 45 Repos, auf den
Branches `claude/codex-review-audit-templates-9sn6mx` und
`claude/codex-review-audit-7ioh56`. Wo die eine zuerst nach `main` kam, wurde
`main` in den Branch der anderen gemergt und der add/add-Konflikt zugunsten
von `main` aufgelöst. Übrig blieben 14 PRs, die durch sämtliche Gates grün
liefen und nichts enthielten; sie wurden gemergt und hinterliessen leere
Merge-Commits. Mit den zwei Folge-PRs, die aus demselben Grund gegenstandslos
waren, waren 16 der 59 PRs jenes Tages reine Reibung.

Dieselbe Klasse wie der handgeschriebene Stub, der denselben Feldnamen annahm
wie der Code: Nichts ist rot, weil nichts geprüft wird, worauf es ankommt.

## Teil 2 — Dieses Repo

**ruff: eine Quelle.** Der Pin steht in `pyproject.toml`, dort exakt, und
**nicht** mehr als eigener Install-Schritt in der CI. Die Version steht
bewusst nicht hier: Dieser Satz nannte sie einmal und war beim Lesen längst
überholt — eine zweite Nennung ist eine zweite Quelle, und die veraltet
still. Das Gate prüft den Pin, nicht die Prosa.

Der CI-Schritt lief nach dem Install der Abhängigkeiten und überschrieb sie.
Eine Abweichung im Pin konnte deshalb in der CI gar nicht auffallen, sondern
nur lokal — wo niemand sie erwartet. Ein manuelles Nachinstallieren von ruff
vor den Gates ist damit nicht mehr nötig und wäre schädlich: Es würde eine
spätere Anhebung hier stillschweigend überstimmen.

Vor dem Lauf `ruff --version` prüfen: ein älteres ruff früher im `PATH`
schlägt den Pin, ohne dass der Install etwas meldet.

**Gates, wörtlich aus `ci.yml`** — Python 3.11/3.12/3.13/3.14/3.15:

```bash
pip install -e ".[dev]"
PYTHONPATH=src pytest tests/ -m "not live"
python scripts/check_ruff_pin.py
ruff check src/ tests/ scripts/
ruff format --check src/ tests/ scripts/
python scripts/check_version_sync.py
PYTHONPATH=src pytest tests/test_allowlist.py -m "not live" -v   # eigener Job
```

Der Job `allowlist` läuft auf **3.12**, ohne Matrix — die letzte Zeile oben
gehört ihm. Der Rest fährt 3.11/3.12/3.13/3.14/3.15; ein `fail-fast: false` steht nicht
da.

**Ein vierter Gate hängt an jedem PR, ausserhalb von `ci.yml`:**
`security.yml` fährt gitleaks. Er stand in keiner Liste und lässt sich lokal
nicht nebenbei nachfahren — ein roter PR bei grünen Tests ist meistens er.

Dazu Job `docker`: Image bauen und UID ≥ 10000, seccomp-Modus 2, Read-only-Root,
Start-Verweigerung ohne `MCP_API_KEY`, UID löst auf `mcp` auf.

**Live-Tests:** geplanter Workflow vorhanden — `ci.yml` hat
`schedule: cron "17 3 * * *"` plus Job `live` (`pytest tests/ -m live -v`,
nur bei `schedule`/`workflow_dispatch`). DRIFT-005 ist damit erfüllt; PR-Läufe
schliessen Live-Tests über `-m "not live"` aus, ohne sie fallen zu lassen.

Die Kehrseite: Ein PR, der das Verhalten eines Werkzeugs ändert, kann
`tests/test_live.py` brechen, ohne dass ein Check es zeigt. Am 10.12.2026 stellte
der Wechsel auf `ToolError` (0.24.0) alle Unit-Tests um, den Live-Test der
gesperrten Rubrik nicht; sieben Nachtläufe blieben rot, bis es auffiel. Wer
Rückgabeform, Fehlerpfad oder Text eines Werkzeugs ändert, fährt deshalb vor
dem PR einmal `PYTHONPATH=src pytest tests/ -m live` mit.

**Der Cron nennt den frühesten Start, keinen Termin.** Gemessen über alle 144
geplanten Läufe vom 29.7. bis 20.12.2026, Cron durchgehend `17 3 * * *`: Kein
Lauf startete pünktlich, der früheste 36 Minuten danach. Median 5,9 h, 90 %
innerhalb von gut 10 h, Maximum 22,9 h. Die Verspätung wuchs über die Monate
(Median August 1,6 h, Dezember 11,1 h) und schwankt von Tag zu Tag. Eine feste
Uhrzeit, zu der das Ergebnis vorliegt, gibt die Messung nicht her. Die Minute 17
befolgt bereits GitHubs Rat gegen die volle Stunde; am Cron ist nichts mehr zu
holen. Daraus folgt:

- **Wer nach einem Merge den Live-Stand wissen will, löst `workflow_dispatch`
  aus**, statt auf den Nachtlauf zu warten. Ein Bruch zeigt sich sonst erst
  irgendwann am Tag.
- **Ein grüner Lauf per `workflow_dispatch` auf einem Branch schliesst das
  offene `upstream`-Issue schon vor dem Merge**, denn er fährt dieselbe
  Issue-Logik. #106 schloss so am 17.12.2026, sechs Sekunden vor dem Merge von
  #109. Bleibt der PR liegen, ist der nächste geplante Lauf auf `main` wieder
  rot und öffnet ein neues Issue — geplante Läufe fahren nur den
  Standard-Branch.
- **Ein Tag kann ausfallen.** Auf 145 Kalendertage kamen 144 Läufe. Welcher
  fehlt, lässt sich nicht zuordnen: Weil die Verspätung von Tag zu Tag springt,
  liegen auch ohne Ausfall bis zu 34 Stunden zwischen zwei Läufen (26./27.8.).
  Ein langer Abstand ist also kein Beleg für einen gestrichenen Lauf. GitHub
  schreibt dazu: «If the load is sufficiently high enough, some queued jobs may
  be dropped.»
- **In öffentlichen Repos schaltet GitHub geplante Workflows nach 60 Tagen ohne
  Aktivität ab**, und dieses Repo ist öffentlich. Dann läuft auch die
  Einordnung nicht, kein Issue geht auf, und das Schweigen sieht aus wie Grün.
  Was als Aktivität zählt, sagt die Doku nicht. Wieder einschalten:
  `gh workflow enable ci.yml` oder im Actions-Tab *Enable workflow*.

### Wo dieselbe Angabe mehrfach steht

Diese Stellen müssen zusammen geändert werden — sie sind schon einmal
auseinandergelaufen:

- **ruff-Version:** steht nur noch in `pyproject.toml` (dev-Extra) — hier ist
  also nichts abzugleichen. Die Zeile stand früher in dieser Liste, weil der
  Pin zusätzlich als Install-Schritt in `ci.yml` lag; genau diese Doppelung
  ist beseitigt (siehe Teil 2). Ein zweiter Pin entsteht gar nicht erst:
  `test_ruff_pin_lives_only_in_the_dev_extra` in `tests/test_tool_naming.py`
  fällt, sobald `ci.yml` sein eigenes ruff installiert.
- **Gate-Befehle:** `README.md`, `README.de.md`, `CONTRIBUTING.md`,
  `CONTRIBUTING.de.md` — alle vier nennen dieselben Befehle wie `ci.yml`.
  Nennt die Doku weniger als die CI prüft, ist man lokal grün und in der CI rot.
  `tests/test_gate_docs.py` hält die vier und die Gate-Liste oben gegen die
  `run:`-Zeilen der Jobs `test` und `allowlist`; jeder weitere Job in `ci.yml`
  muss dort begründet eingeordnet werden. Eine Testzahl nennt keiner der
  Abschnitte: die READMEs sagten 75, als es 471 waren.
- **Version:** `pyproject.toml` ↔ `server.json` / README / `src` — dafür gibt es
  ein Gate (`scripts/check_version_sync.py`), das die Divergenz selbst findet.
- **Python-Version:** CI-Matrix in `ci.yml`, Classifiers und `requires-python`
  in `pyproject.toml`, Basis-Image im `Dockerfile`, `target-version` bei ruff.
  `tests/test_python_versions.py` hält die fünf gegeneinander. Beim Aufnehmen
  von 3.14 kam heraus, dass das Image längst `python:3.14-slim` fuhr, während
  die Matrix bei 3.13 endete — ausgeliefert wurde also eine Version, die nie
  getestet wurde. Die READMEs und CONTRIBUTINGs nennen nur den Boden
  («Python 3.11+») und wandern deshalb nicht mit.

### Fixtures: aufgezeichnet

`tests/fixtures/` hält sieben echte Antworten, eine je Abfrageform. Herkunft,
Datum, Auswahlregel und SHA-256 je Datei stehen in
`tests/fixtures/PROVENANCE.md`; neu aufzeichnen mit
`PYTHONPATH=src python scripts/record_fixtures.py`, geladen wird über
`tests/fixture_data.py`.

**Nicht zu verwechseln mit `tests/fixtures.py`.** Das sind die gekürzten,
anonymisierten Stubs, und sie bleiben: sie tragen die Fehlerpfade und die
gesperrten Rubriken. Beides lässt sich nicht aufzeichnen — der Server holt es
gerade nicht ab — und beides ist als Erfindung in Ordnung. Was die Stubs nicht
können, ist die Form einer Erfolgs-Antwort belegen.

**Personendaten.** Der Ordner enthält keine, und das ist kein Zufall: der
Recorder fährt ausschliesslich durch die Werkzeuge und damit durch das
Green-Gate, und die Volltexte sind bewusst aus einer Beschaffungsrubrik
gewählt — eine Ausschreibung nennt Vergabestelle und Projekt, ein
HR-Detaileintrag dagegen die Organe mit Namen. Trefferlisten aus HR sind in
Ordnung: sie führen Firmen und Amtsstellen.
`test_keine_aufzeichnung_traegt_eine_gesperrte_rubrik` und
`test_die_volltexte_stammen_aus_der_beschaffung` prüfen das Ergebnis, statt dem
Verfahren zu vertrauen. Wer den Plan erweitert, prüft beides erneut — eine
Aufzeichnung ist eine Datei im Repository, kein flüchtiger Abruf.

**Was nicht gekürzt werden darf.** Kürzen ist nur dort harmlos, wo der Server
die Liste ganz liest. `gazette_list_rubrics` klassiert *jede* Rubrik gegen die
Freigabeliste; auf die ersten Zeilen geschnitten meldete die Taxonomie eine
Drift, die es nicht gibt. Sie liegt deshalb ungekürzt da (152 Rubriken, 825
Subrubriken, rund 930 KB) — und genau das ist ihr Zweck:
`test_jede_freigegebene_rubrik_gibt_es_in_der_taxonomie` hält die 49 Codes der
Freigabeliste gegen die Quelle. `total` bleibt beim Kürzen ebenfalls stehen: die
Quelle meint damit den ganzen Korpus, nicht die Zeilen der Seite.

**Die Publikations-ID des Volltexts wird beim Aufzeichnen gesucht**, nicht fest
verdrahtet. Publikationen laufen ab; eine feste UUID wäre beim nächsten Lauf ein
404. Der Test liest sie aus `PROVENANCE.md` — derselben Quelle, aus der auch der
Dispatcher die Zuordnung Anfrage → Datei nimmt. Der Nachweis trägt hier den
Abspielbetrieb, statt Prosa neben den Dateien zu sein.

Messung vom 15.08.2026, für die Feldbeschreibung von `ProcurementInput.canton`:
OB-AR 387 Publikationen (6 in 30 Tagen), OB-TI 2943 (69), OB-BS 2986 (0),
OB-VS 1053 (0), OB-BL 74 (0), OB-ZG 0 (0). Die Beschreibung nennt AR und TI
aktiv und BS/BL/VS als Archiv — das stimmt inhaltlich, obwohl die Taxonomie
OB-BS und OB-ZG als `active` führt. Das Flag sagt hier nichts über Inhalt.
