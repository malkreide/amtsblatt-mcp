# Contributing to amtsblatt-mcp

[🇩🇪 Deutsche Version](CONTRIBUTING.de.md)

Thank you for your interest in contributing! This server is part of the [Swiss Public Data MCP Portfolio](https://github.com/malkreide).

## Reporting Issues

Open a GitHub issue with the tool call, the parameters, and what you expected.
For anything touching the rubric allow-list, read
[SECURITY.md](SECURITY.md) first — some of those belong in a private advisory.

## Pull Requests

1. Fork and branch from `main`.
2. `pip install -e ".[dev]"`
3. Make the change.
4. `PYTHONPATH=src pytest tests/ -m "not live"` — all green.
5. `python scripts/check_ruff_pin.py` — passes. It checks that the `ruff` on
   your `PATH` is the one pinned in the `dev` extra; an older ruff earlier on
   the `PATH` would otherwise win without the install saying anything.
6. `ruff check src/ tests/ scripts/` and `ruff format --check src/ tests/ scripts/`
   — clean. Both run over the same three directories CI does; the pinned ruff
   comes from the `dev` extra in step 2.
7. `python scripts/check_version_sync.py` — passes.
8. `PYTHONPATH=src pytest tests/test_allowlist.py -m "not live" -v` — all
   green. Step 4 already runs these tests; CI runs them again as a job of their
   own, so that a failure in the allow-list stands out in the checks list.
9. Use [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`,
   `fix:`, `docs:`, `refactor:`, `test:`, `chore:`).

Steps 2 and 4–8 are the commands CI runs, in its order;
`tests/test_gate_docs.py` holds them against `ci.yml`. CI additionally builds
the Docker image and runs gitleaks (`security.yml`); neither is part of this
list.

## Dependencies

There is no lockfile. The version ranges in `pyproject.toml` are the contract,
and every install path resolves them afresh: CI (`pip install -e ".[dev]"`),
the Docker image (`pip install .`) and every user (`pip install` or `uvx`,
from the PyPI wheel, which carries no lock). CI therefore tests the newest
versions the ranges allow — the same ones a user gets that day. That is how
the break in `mcp` 2.4.0 showed up on 19.12.2026, the day after its release.

- Change dependencies in `pyproject.toml` and nowhere else. Upper bounds such
  as `mcp[cli]<3` are deliberate: a new major version is taken on purpose, by
  raising the bound, not by a resolver.
- Pin exactly only where a local run must reproduce CI to the version — today
  that is `ruff` in the `dev` extra.
- Do not commit a `uv.lock`. `uv run` and `uv sync` create one locally, which
  is why it is in `.gitignore`. A lockfile that no install path reads goes
  stale without anyone noticing: the last one still said 0.23.0 after the
  0.24.0 release, and Dependabot's ruff bump of 01.12.2026 (ecosystem `pip`)
  had changed `pyproject.toml` only.

## Changing the rubric allow-list

**This is the one change that needs more than a passing test suite.**

`src/amtsblatt_mcp/rubrics.py` decides what personal data an AI agent can
systematically query. Releasing a rubric is a data-protection decision, not a
feature. A PR that touches `GREEN_RUBRICS` or `GREEN_SUB_RUBRICS` must:

- Name the rubric code and its German title from the live taxonomy.
- State what kind of person appears in it, and in what role. "Institutional"
  is a conclusion, not evidence — cite an actual publication's structure.
- Update [`docs/rubric-classification.md`](docs/rubric-classification.md) in the
  same commit.
- Keep the set **literal**. Never introduce prefix or glob matching; a glob
  auto-greens future upstream rubrics without review, which is precisely what
  the fail-closed rule forbids. `test_green_set_is_literal_codes_not_globs`
  enforces this.

When the upstream taxonomy grows, `test_every_live_rubric_is_explicitly_classified`
fails. That is intentional: the new rubric is already blocked, and the failing
test is the prompt to classify it deliberately rather than leave it on the
implicit default.

## Code Style

- Python 3.11+, type hints required.
- Ruff, line length 100.
- Follow the existing MCPServer / Pydantic v2 patterns in `server.py`: one
  Pydantic input model per tool, German docstrings in Google style.
- Tools are typed `-> str`, and what they return is a result
  (`isError: false`). A tool that cannot deliver data raises `ToolError`
  instead (since 0.24.0, `OBS-001`), so the client sees `isError: true`:
  refusals (blocked rubric, unknown code, a filter the source silently
  dropped, denied egress) end in `_provenance: refused`, source failures (HTTP
  error, timeout, no connection, unparsable XML) in `_provenance: degraded`.
  The message is the full envelope — attribution, sentence, footer — never a
  bare sentence: build it with `_note(...)` or `_handle_error(e)` from
  `_envelope.py`.
- Everything else is a result, with its footer: an empty hit list (with the
  actionable `empty_note`), an explanation that is itself the answer
  (`gazette_search_procurement` for a canton without a procurement rubric,
  `_provenance: no_call`), full texts that `gazette_search_detailed` withholds
  (listed in `withheld_ids`; the hit list stands) and `gazette_source_status`
  reporting the source as unreachable.
- New tools need tests. Tools that touch rubrics need allow-list tests.

## Testing conventions

- `respx` mocks httpx. Fixtures come in two kinds, and they prove different
  things:
  - **Recorded responses** in `tests/fixtures/`, loaded via
    `tests/fixture_data.py`. Use them wherever a test depends on what a real
    success response looks like. Re-record with
    `PYTHONPATH=src python scripts/record_fixtures.py`: the recorder goes
    through the tools, and so through the green allow-list, and rewrites
    `tests/fixtures/PROVENANCE.md` with origin, date, selection and SHA-256.
    Never touch up a recording by hand — a corrected response is an invented
    one again, and `test_die_pruefsumme_im_nachweis_stimmt` fails.
  - **Stubs** in `tests/fixtures.py`, written by hand as Python literals, for
    what cannot be recorded: the blocked rubrics, the error paths and edge
    shapes of the source. A stub encodes the author's assumption; it proves
    nothing about the source's real shape.
- Tools are invoked directly (`await gazette_search_publications(SearchInput(...))`),
  not through an MCP client. A refusal or outage then surfaces as the raised
  `ToolError`: assert it with `expect_tool_error` from `tests/_tool_error.py`,
  which returns the message for checks on text and footer. `isError` itself
  only appears in the protocol response, so tests about it — or about anything
  else the protocol adds, such as cache hints — drive a real client
  (`tests/test_error_paths.py`, `tests/test_cache_hints.py`).
- Assert on the outgoing query with `route.calls[0].request.url.params`.
- For anything blocked, assert `route.call_count == 0` — the point is that no
  request was made, not merely that no data came back.
- Live tests carry `@pytest.mark.live`. On pull requests and pushes to `main`
  they do not run: the `test` job excludes them with `-m "not live"`, and the
  `live` job of `ci.yml` runs only on the schedule and on `workflow_dispatch`
  (see *The live suite* below). A change to a tool's return shape, error path
  or text can therefore break `tests/test_live.py` without any check on the PR
  showing it — run `PYTHONPATH=src pytest tests/ -m live` once before opening
  the PR.
- Fixtures must contain **no real personal data**. Stubs get there by
  anonymising: invented placeholders, consistently. Recordings are not
  anonymised; they stay free of personal data through what is recorded — only
  through the tools, with full texts from a procurement rubric rather than the
  commercial register. Whoever extends the recording plan checks this again:
  `test_keine_aufzeichnung_traegt_eine_gesperrte_rubrik` and
  `test_die_volltexte_stammen_aus_der_beschaffung` must still pass. A
  recording is a file in the repository, not a passing fetch.

## Data Sources

**No-Auth-First:** this server targets the freely accessible read API of
amtsblattportal.ch. Features requiring credentials (publishing, retrieving
unpublished records) are out of scope.

## The live suite: when it runs, and who sees a red result

**Cadence:** daily 03:17 UTC, plus on demand via *Actions → CI → Run
workflow*. See [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

**Who sees it:** a red run opens an issue titled `Live-Tests gegen amtsblattportal.ch rot …` with
the `upstream` label, and comments on the existing one instead of opening a
second. A run that goes green again closes it. The live suite lives in the
`live` job of `ci.yml`; on pull requests that job is skipped.

**Three answers, not two.** `scripts/classify_live_run.py` reads the JUnit XML rather than
the exit code and separates `clear` (ran, green), `finding` (ran, something
fell) and `unknown` (did not run — install failed, nothing collected,
everything skipped). An `unknown` never closes an issue: closing would claim a
comparison that never happened.

**A red live run does not necessarily mean *our* bug.** It means the contract
with the source has changed, or the source is down. Both belong seen; only the
first belongs fixed. Please read the run before disabling the job — that is how
this check dies, and it is the only one in the repository that can contradict a
wrong assumption about amtsblattportal.ch as it is today. Every other test
asserts against a fixture: a stub, written from the same assumption as the code,
or a recording, which shows the source as it was on the day it was recorded.

## License

By contributing you agree that your contributions are licensed under the MIT
License of this project.
