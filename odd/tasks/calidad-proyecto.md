# Project quality: package structure, generated web data, hardening, CI

Objective: leave the project in an optimal, maintainable state after the review of 2026-12-17.
Branch: `fix/revision-calidad`. Delivery: work-unit commits on the branch; push/PR are the user's decision.
Test runner: `cd analisis && python -m unittest` (stdlib unittest; Node.js for JS parity).

## Specs
- S1: Parity between the Python engine and `web/motor.js` is enforced by tests. (done in f32e0e2)
- S2: The LLM bridge rejects cross-site requests and validates LLM output. (done in d80f7d8)
- S3: External text is escaped before `innerHTML`. (done in 15a2cc7)
- S4: Docs give one consistent message about the LLM and tests. (done in 6bbaa22)
- S5: Close the verifier's non-blocking notes: deeply nested JSON (`RecursionError`), provider
  responses that raise `StopIteration`/`IndexError`/`TypeError`, same-origin page on port 80
  (Origin without port), and slow bodies (socket timeout).
- S6: Restructure `analisis/` into a package that separates domain, data access and interfaces
  (recommended in the review: "Separar en `dominio/`, `datos/` e `interfaces/`"), with tests in
  `tests/`, keeping every golden value unchanged.
- S7: One CLI entry point `python -m aerogenerador <command>` replaces the per-script commands;
  `servir.bat`, READMEs and docs are updated to the new commands.
- S8: `web/datos.js` is generated from `datos/*.csv` by a committed script (its header already
  claims "Generado automaticamente" but no generator exists); a test fails if it is stale.
- S9: CI runs the test suite (Python + Node) on every push and pull request.
- S10: Fix the documented overestimation factor inconsistency ("3–6×" vs "3–5×") using the
  value the code actually produces.
- User request (L2): "realiza todo lo necesario para que el proyecto quede optimo".

## Tasks
| ID | Specs | Route | Status | Commit |
|---|---|---|---|---|
| T1 | S1-S4 | inline | done | f32e0e2, d80f7d8, 15a2cc7, 6bbaa22 |
| T2 | S5 | inline | done | (this commit) |
| T3 | S6, S7 | inline | done | (refactor commit) |
| T4 | S8 | inline | done | (generator commit) |
| T5 | S9 | inline | done | (ci commit) |
| T6 | S10, S7 docs | inline | done | (docs commit) |

Route evidence: single writer, sequential units sharing the same files (imports, docs), so no
parallel-writer reason; all inline.

## Log
- L1 (2026-12-17): "Revisa el proyecto de esta carpeta (tesis_aerogenerador). Dame tu criterio, en español."
  then "realiza lo que me estas indicando".
- L2 (2026-12-17): "realiza todo lo necesario para que el proyecto quede optimo"
- L3: Independent verifier on d80f7d8: no blockers; notes listed in S5.
- L4: T3 differential check: experto, simular (Miraval + example station), curvas, villonaco,
  asistente, traza and poc outputs are byte-identical before/after the restructure.
- L5: T4 regenerated datos.js is semantically identical (DENSID only reordered).
- L6: S10 measured factors (Miraval 1999): nominal x hours vs curve = 2.95-5.1x at sea level and
  3.95-6.9x with altitude correction; SWIFT outlier 7.9x / 10.6x. Pinned in tests/test_motor.py.
- L7: Closed. 86 tests green. Push/PR remain the user's decision.
