"""Die Gate-Befehle der Doku sind die Gate-Befehle der CI.

`CLAUDE.md` (Teil 2, «Wo dieselbe Angabe mehrfach steht») verlangt, dass
`README.md`, `README.de.md`, `CONTRIBUTING.md` und `CONTRIBUTING.de.md`
dieselben Befehle nennen wie `ci.yml`: Nennt die Doku weniger, als die CI
prueft, ist man lokal gruen und in der CI rot.

Am 20.12.2026 war genau das der Fall. `scripts/check_ruff_pin.py` und der
eigene Allowlist-Job fehlten in allen vier Dokumenten, und die READMEs nannten
eine Testzahl (75), die bei 471 laengst nicht mehr stimmte. Die Liste in
`CLAUDE.md` selbst war vollstaendig; sie steht hier als fuenftes Dokument mit,
weil sie sich ausdruecklich «woertlich aus `ci.yml`» nennt.

Die Erwartung kommt aus `ci.yml`, nicht aus einer Kopie in diesem Test: eine
fest verdrahtete Liste hier waere eine weitere Stelle, die mitwandern muesste.
Geprueft wird eine Richtung: Was die CI faehrt, muss die Doku nennen. Die
Gegenrichtung bleibt frei, weil die Doku zu Recht mehr nennt, etwa
`pytest -m live`, das die CI nur nach Zeitplan und mit anderen Flags faehrt.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
CI = REPO_ROOT / ".github" / "workflows" / "ci.yml"

# Jobs, deren `run:`-Befehle lokal nachzufahren sind. Jeder davon muss in
# jedem Dokument unten stehen.
GATE_JOBS = ("test", "allowlist")

# Jobs in `ci.yml`, die kein Dokument als lokalen Befehl nennen muss. Der Grund
# ist Pflicht: Ohne diese Einordnung fiele ein neuer Job still aus der Pruefung.
NICHT_LOKAL = {
    "docker": "baut das Image und prueft dessen Haertung; braucht Docker, nicht die venv",
    "live": "laeuft nur nach Zeitplan oder von Hand gegen die echte Quelle; kein PR-Gate",
}

# Wo jedes Dokument seine Gate-Befehle fuehrt: Datei und Ueberschrift.
DOKUMENTE = (
    ("README.md", "## Testing"),
    ("README.de.md", "## Tests"),
    ("CONTRIBUTING.md", "## Pull Requests"),
    ("CONTRIBUTING.de.md", "## Pull Requests"),
    ("CLAUDE.md", "## Teil 2 — Dieses Repo"),
)

_SCHLUESSEL = re.compile(r"^(?P<einzug>\s*(?:- )?)(?P<name>[\w-]+):\s*(?P<wert>.*)$")
_BLOCKSKALAR = re.compile(r"[|>][+-]?")
_KOMMENTAR = re.compile(r"(?:^|\s+)#.*$")


def _norm(befehl: str) -> str:
    return " ".join(befehl.split())


def _einzug(zeile: str) -> int:
    return len(zeile) - len(zeile.lstrip(" "))


def _jobs() -> dict[str, list[str]]:
    """Die `run:`-Befehle je Job, als Text gelesen — pyyaml ist keine Abhaengigkeit.

    Blockskalare (`run: |`, aber auch `script: |`) werden ganz verbraucht,
    damit eine Zeile wie `run: …` in einem eingebetteten Skript nicht als
    Schritt zaehlt. Bei `run: |` ist jede nichtleere Zeile ein Befehl.
    """
    zeilen = CI.read_text(encoding="utf-8").splitlines()
    assert "jobs:" in zeilen, "kein `jobs:` in ci.yml"
    jobs: dict[str, list[str]] = {}
    job: str | None = None
    i = zeilen.index("jobs:") + 1
    while i < len(zeilen):
        zeile = zeilen[i]
        i += 1
        if not zeile.strip() or zeile.lstrip().startswith("#"):
            continue
        if _einzug(zeile) == 0:
            break
        kopf = re.fullmatch(r"  ([\w-]+):\s*", zeile)
        if kopf:
            job = kopf.group(1)
            jobs[job] = []
            continue
        treffer = _SCHLUESSEL.match(zeile)
        if not treffer:
            continue
        spalte = len(treffer.group("einzug"))
        wert = treffer.group("wert").strip()
        ist_run = treffer.group("name") == "run" and job is not None
        if _BLOCKSKALAR.fullmatch(wert):
            while i < len(zeilen) and (not zeilen[i].strip() or _einzug(zeilen[i]) > spalte):
                inhalt = _KOMMENTAR.sub("", zeilen[i]).strip()
                if ist_run and inhalt:
                    jobs[job].append(_norm(inhalt))
                i += 1
        elif ist_run:
            jobs[job].append(_norm(_KOMMENTAR.sub("", wert)))
    return jobs


def _gate_befehle() -> list[str]:
    jobs = _jobs()
    befehle: list[str] = []
    for job in GATE_JOBS:
        for befehl in jobs.get(job, []):
            if befehl not in befehle:
                befehle.append(befehl)
    return befehle


def _abschnitt(datei: str, ueberschrift: str) -> list[str]:
    """Die Zeilen unter `ueberschrift` bis zur naechsten gleich hohen oder hoeheren.

    Zeilen in Codebloecken zaehlen nicht als Ueberschrift: ein Shell-Kommentar
    `# …` am Zeilenanfang wuerde den Abschnitt sonst mitten im Block beenden.
    """
    zeilen = (REPO_ROOT / datei).read_text(encoding="utf-8").splitlines()
    assert ueberschrift in zeilen, f"{datei}: Abschnitt {ueberschrift!r} nicht gefunden"
    start = zeilen.index(ueberschrift) + 1
    ebene = len(ueberschrift) - len(ueberschrift.lstrip("#"))
    ende_muster = re.compile(rf"#{{1,{ebene}}} ")
    im_block = False
    for i in range(start, len(zeilen)):
        if zeilen[i].lstrip().startswith("```"):
            im_block = not im_block
        elif not im_block and ende_muster.match(zeilen[i]):
            return zeilen[start:i]
    return zeilen[start:]


def _befehle(zeilen: list[str]) -> set[str]:
    """Jede Zeile eines Codeblocks und jede Inline-Code-Spanne, ohne Kommentar."""
    befehle: set[str] = set()
    prosa: list[str] = []
    im_block = False
    for zeile in zeilen:
        if zeile.lstrip().startswith("```"):
            im_block = not im_block
            continue
        if im_block:
            befehl = _KOMMENTAR.sub("", zeile).strip()
            if befehl:
                befehle.add(_norm(befehl))
        else:
            prosa.append(zeile)
    # Inline-Code darf ueber einen Zeilenumbruch laufen; `_norm` faltet ihn.
    befehle.update(_norm(span) for span in re.findall(r"`([^`]+)`", "\n".join(prosa)))
    return befehle


def test_die_gate_jobs_fahren_befehle() -> None:
    """Vorbedingung: Ohne Befehle aus `ci.yml` liesse jeder Vergleich unten alles durch."""
    jobs = _jobs()
    for job in GATE_JOBS:
        assert jobs.get(job), f"Job {job!r} in ci.yml fehlt oder hat keinen `run:`-Schritt"
    assert len(_gate_befehle()) >= 3


def test_jeder_job_der_ci_ist_eingeordnet() -> None:
    """Ein neuer Job ist entweder ein lokales Gate oder begruendet ausgenommen."""
    jobs = set(_jobs())
    eingeordnet = set(GATE_JOBS) | set(NICHT_LOKAL)
    assert jobs == eingeordnet, (
        f"nicht eingeordnet: {sorted(jobs - eingeordnet)}; "
        f"eingeordnet, aber nicht mehr in ci.yml: {sorted(eingeordnet - jobs)}"
    )


@pytest.mark.parametrize(("datei", "ueberschrift"), DOKUMENTE)
def test_das_dokument_nennt_jeden_gate_befehl_der_ci(datei: str, ueberschrift: str) -> None:
    genannt = _befehle(_abschnitt(datei, ueberschrift))
    fehlt = [befehl for befehl in _gate_befehle() if befehl not in genannt]
    assert not fehlt, (
        f"{datei} ({ueberschrift}) nennt nicht, was ci.yml faehrt: {fehlt} — "
        "lokal gruen, in der CI rot"
    )


@pytest.mark.parametrize(("datei", "ueberschrift"), DOKUMENTE)
def test_das_dokument_nennt_keine_testzahl(datei: str, ueberschrift: str) -> None:
    """Eine fest eingetragene Testzahl veraltet still; die READMEs sagten 75 bei 471."""
    text = "\n".join(_abschnitt(datei, ueberschrift))
    gefunden = re.findall(r"\b\d+\s+(?:unit-)?tests?\b", text, re.IGNORECASE)
    assert not gefunden, f"{datei} ({ueberschrift}) nennt eine Testzahl: {gefunden}"
