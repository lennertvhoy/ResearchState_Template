# ResearchState Template

Plain-file scaffolding for reproducible benchmarks, experiments, and technical investigations built alongside coding agents.

ResearchState separates locked study design from reported findings and checks every quantitative claim against its underlying JSON artifact and SHA-256 digest before anything is published.

## Scope and prerequisites

- **What it does:** Verifies that `state/preregistration.yaml` matches its SHA-256 lock, enforces pinned integer random seeds, checks every claim in `state/claims.yaml` against its artifact's SHA-256, JSON dot-path metric value, tolerance, sample size `n`, and confidence interval `[ci_low, ci_high]`, and flags case-level regressions including equal-score swaps.
- **What it does not do:** It does not execute training jobs, manage datasets, or replace statistical analysis libraries.
- **Supported platforms:** Linux, macOS, and Windows.
- **Requirements:** Python 3.11+ and PyYAML (`PyYAML>=6.0`). No cloud account or paid API is required.

## Quickstart

```bash
git clone https://github.com/lennertvhoy/ResearchState_Template.git
cd ResearchState_Template
python3 -m venv .venv
source .venv/bin/activate  # On Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt pytest

python3 scripts/verify_claims.py
python3 scripts/check_metric_regression.py \
  --baseline artifacts/sample_summary.json \
  --candidate artifacts/sample_candidate.json
pytest -q
```

All three commands exit `0` on the starter template.

## Repository layout

| Path | Role |
| --- | --- |
| `AGENTS.md` | Compact coding-agent contract: read order, verifier commands, and fail-closed boundaries. |
| `PROJECT.md` | Researcher, goal, scope, non-goals, and durable constraints. |
| `STATE.yaml` | Current study slice, frozen preregistration files, and safety boundaries. |
| `state/preregistration.yaml` | Locked hypotheses, primary metrics, exclusion rules, random seed, sample-size target, and `lock_sha256`. |
| `state/preregistration_lock.sha256` | File-level SHA-256 integrity lock for `state/preregistration.yaml`. |
| `state/claims.yaml` | Structured quantitative claims citing `artifact_path`, `artifact_sha256`, `metric_path`, `expected_value`, `tolerance`, `n`, `ci_low`, and `ci_high`. |
| `artifacts/sample_summary.json` | Synthetic baseline artifact allowing the template to run green out of the box. |
| `artifacts/sample_candidate.json` | Synthetic candidate artifact with zero case-level regressions. |
| `scripts/verify_claims.py` | Verifies preregistration lock integrity, pinned seeds, and claim-to-artifact consistency (`--json` supported). |
| `scripts/check_metric_regression.py` | Case-by-case comparator that flags hidden equal-score swaps as `REGRESSION` (`--json` supported). |
| `tests/test_research_verifiers.py` | Starter check plus negative-control fault injection tests covering seven failure modes. |

## What the verifiers catch

1. Stale or mismatched `artifact_sha256` values when an underlying result file changes without updating claims.
2. Reported numbers in `state/claims.yaml` that disagree with the artifact beyond `tolerance`.
3. Silent post-lock edits to `state/preregistration.yaml` (hypotheses, exclusion rules, seeds, or targets).
4. Unpinned or `null` `random_seed` declarations.
5. Claims missing sample size `n`, missing confidence intervals (`ci_low`, `ci_high`), or using inverted/misaligned CI bounds.
6. Hidden equal-score swaps in case-level evaluations (for example, 8/10 vs 8/10 where one case improved while another regressed).

## Verification and benchmarks

<!-- BENCHMARK_AB_SECTION -->
Live paired A/B benchmark results comparing this lean verifier-backed template against a heavy-prose baseline are not yet published in this README. Run `pytest -q` locally to verify the template and its seven negative-control fault checks.
<!-- END_BENCHMARK_AB_SECTION -->

## License

MIT. See [LICENSE](LICENSE).
