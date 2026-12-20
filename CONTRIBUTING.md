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

- `respx` mocks httpx; fixtures live in `tests/fixtures.py` as Python literals.
- Tools are invoked directly (`await gazette_search_publications(SearchInput(...))`),
  not through an MCP client.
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
- Fixtures must contain **no real personal data**, consistently anonymised.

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
wrong assumption about amtsblattportal.ch. Every other test asserts against a fixture, and
the fixture was written from the same assumption as the code.

## License

By contributing you agree that your contributions are licensed under the MIT
License of this project.
