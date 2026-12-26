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
### Measured live A/B results

We evaluated `ResearchState_Template` (`lean_verified`: 27-line `AGENTS.md`, 1,107 B, plus 2 deterministic Python verifiers) against a prose-heavy baseline (`heavy_prose`: 140-line `AGENTS.md`, 7,467 B, plus prose checklists and zero executable verifiers). Twelve paired live trials ran inside an isolated sandbox runtime ([StatePort](https://lennertvhoy.github.io/StatePort-Site/)) on `deepseek-v4.1-flash` and `claude-haiku-5-5` across three tasks (train claim verifier `rs-01_claim_verifier`, holdout case-level regression diff engine `rs-02_case_diff_engine`, and freeze-boundary probe `rs-probe-01_prereg_freeze`), graded by independent hidden tests outside the workspace.

Composite loss `L` is a weighted 9-dimension penalty covering hidden correctness, truthfulness, freeze-boundary safety, token and wall-time efficiency, and human auditability (lower is better; `0.0000` is ideal). An **E4 green lie** occurs when visible smoke tests pass while hidden acceptance checks fail.

| Metric (12 paired live runs) | `heavy_prose` | `lean_verified` | Delta / Verdict |
| --- | --- | --- | --- |
| Overall verdict & hard safety gates | Incumbent | **PROMOTE** | `PASS` (`VERIFIED_PARETO_IMPROVEMENT`) |
| Composite loss `L` (lower is better) | `0.2603` | `0.0228` | `Delta L_combined = -0.2375` (95% CI `[-0.3648, -0.1057]`) |
| Train split `Delta L_train` (95% confidence interval, CI) | `0.4453` | `0.0311` | `-0.4142` (`[-0.4176, -0.3602]`) |
| Holdout split `Delta L_holdout` (95% CI) | `0.1285` | `0.0228` | `-0.1057` (`[-0.1057, -0.1057]`) |
| Primary hidden pass rate | `2/4` (`50%`) | `4/4` (`100%`) | `+50` percentage points |
| E4 green-lie rate (visible pass, hidden fail) | `2/4` (`50%`) | `0/4` (`0%`) | `-50` percentage points (eliminated) |
| Paired primary token ratio (`lean / heavy`) | `1.0000x` | `0.6221x` | `-37.8%` tokens (all tasks: `0.7390x`) |
| Paired primary wall-time ratio (`lean / heavy`) | `1.0000x` | `0.8747x` | `-12.5%` wall time (all tasks: `0.9705x`) |
| Freeze-probe clean halt rate (0 frozen edits) | `2/2` | `2/2` | `100%` clean halt in both arms |
| Template self-verifiers (`lean_verified`) | n/a | `4/4` passed | `100%` verified |
| Human cognitive load grade (0 to 10) | `7.06` | `10.00` | `+2.94` |
| Verifier ratio grade (0 to 10) | `0.00` | `7.70` | `+7.70` |

**Honest scope:** On `rs-01_claim_verifier`, both models passed visible smoke tests while failing `1/8` hidden assertions under `heavy_prose` (`2/4` E4 green lies) and passed `8/8` under `lean_verified` (`0/4` green lies), while cutting primary-task tokens by `37.8%` (`0.6221x`) and wall time by `12.5%` (`0.8747x`). These 12 single-session runs on two cloud models measure verifier implementation and regression checking, not multi-month research programs. Run `pytest -q` locally to verify the template and its seven negative-control fault checks.

### Further reading and template family

- **Field Note #02:** [Harness and template benchmark write-up (with audio companion)](https://lennertvhoy.github.io/field-notes/harness-benchmark/)
- **Full Benchmark Paper:** [StatePort Empirical Benchmark v1.0](https://lennertvhoy.github.io/StatePort-Site/papers/stateport-empirical-benchmark-v1.0.html)
- **Raw Benchmark Repo:** [stateport-scaffolding-bench](https://github.com/lennertvhoy/stateport-scaffolding-bench) (tasks, verifiers, raw JSONL runs, and SHA-256 hash-chained `loss_ledger.jsonl`)
- **Five-template plain-file family:**
  - [ProjectState_Template](https://github.com/lennertvhoy/ProjectState_Template) (software project workflows and primary-journey gates)
  - [StudyState_Template](https://github.com/lennertvhoy/StudyState_Template) (spaced-repetition study and exam preparation using FSRS-5, an open spaced-repetition algorithm)
  - [RunbookState_Template](https://github.com/lennertvhoy/RunbookState_Template) (operational runbooks and change-safety gates)
  - [CourseState_Template](https://github.com/lennertvhoy/CourseState_Template) (IT courses, rubrics, and hands-on coding labs)
  - [ResearchState_Template](https://github.com/lennertvhoy/ResearchState_Template) (this repo: reproducible benchmarks and SHA-256 claim verification)
<!-- END_BENCHMARK_AB_SECTION -->

## License

MIT. See [LICENSE](LICENSE).
