# ResearchState

**Both runs pass 8/10.** The baseline fails `trace-09` and `trace-10`. The new version fails `trace-08` and `trace-10`. Which case would you investigate before shipping?

ResearchState helps benchmark authors catch losses hidden by a headline score. It compares cases by name and checks the numbers you plan to publish against saved results. The example uses synthetic data from a cache experiment.

## Try the comparison

Use Git and Python 3.11 or later with `venv` and `pip`. These commands run in Bash on Linux or macOS. You need internet access for setup. The checks run locally without an account or a coding agent.

```bash
git clone https://github.com/lennertvhoy/ResearchState_Template.git
cd ResearchState_Template
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt pytest
python scripts/verify_claims.py
```

On Windows with PowerShell, use `py -3 -m venv .venv` and `.\.venv\Scripts\Activate.ps1` for the two environment steps.

Expect `PASS` for two claims from one result file. Now compare the [baseline](artifacts/sample_summary.json) with the [tied run](artifacts/sample_tied.json). The next command **exits with code 1 on purpose**. Use `--json` to see the names of both the fixed and the broken cases.

```bash
python scripts/check_metric_regression.py --baseline artifacts/sample_summary.json --candidate artifacts/sample_tied.json --json
```

Look for `"verdict": "REGRESSION"` and `"hidden_swap_detected": true`. The `regressed` list names `trace-08`. Its score fell from 0.77 to 0.40 and it now fails. The `fixed` list names `trace-09`, whose recovery offsets that loss in the total.

Compare the same baseline with the [original candidate](artifacts/sample_candidate.json), which fixes `trace-09` and keeps `trace-08` passing.

```bash
python scripts/check_metric_regression.py --baseline artifacts/sample_summary.json --candidate artifacts/sample_candidate.json
python -m pytest -q
```

The comparison prints this line before the [tests](tests/test_research_verifiers.py) run.

```text
OK: baseline=8/10 (80.0%), candidate=9/10 (90.0%), fixed=1, regressed=0, score_regressed=0, hidden_swap=False
```

A different run could reach **9/10** by fixing both failures and breaking `trace-08`. For a search benchmark, that would mean two queries now return the right result and one previously reliable query fails. Review the lost query even when the total improves.

## What the numbers mean

- The [study plan](state/preregistration.yaml) records the hypotheses, exclusions and random seed before the experiment. A checksum detects edits. Give a revised study a new identifier and keep the locked plan intact.
- The [two claims](state/claims.yaml) describe the cache hit rate and latency across 200 simulated traces. Each points to a value in the [baseline results](artifacts/sample_summary.json). To trace the reported 84.5% hit rate, follow `claim-01-hit-rate` to `metrics.hit_rate.value` in that file. Its value is `0.845`. The verifier checks the file checksum, allowed difference, sample size and confidence interval. It checks structured fields, so review the wording yourself.
- The comparison uses ten illustrative cases per file. The 8/10 counts how many passed. The tied file contains no hit rate or latency measurements. A missing baseline case, a newly failing case or a score drop beyond the tolerance counts as a regression. Higher scores are better.

The scripts neither run the experiment nor calculate statistical significance.

## Related templates and benchmarks

Use [ProjectState](https://github.com/lennertvhoy/ProjectState_Template) to track changes to the experiment code or [StudyState](https://github.com/lennertvhoy/StudyState_Template) to schedule personal study sessions.

The [coding-agent benchmark](https://lennertvhoy.github.io/harness-benchmark/) [NL] and its [data](https://github.com/lennertvhoy/stateport-scaffolding-bench) compare ways of giving instructions to coding agents.

<!-- BENCHMARK_AB_SECTION -->
In a [separate comparison](https://github.com/lennertvhoy/stateport-scaffolding-bench/tree/main/followup), two models each tried two tasks. Long instructions passed every hidden check in **2/4 runs** and shorter instructions with executable checks in **4/4**. The shorter version used **0.6221×** as many tokens (geometric mean of four paired ratios). On separate requests to leave files unchanged, the models stopped cleanly in 2/2 and 2/2 runs respectively.

These [12 recorded runs](https://github.com/lennertvhoy/stateport-scaffolding-bench/blob/main/followup/ResearchState.jsonl) used [earlier verifiers](https://github.com/lennertvhoy/ResearchState_Template/tree/9b8b6d0a303e406fa7d9a6e92bcc14d0771cbcc2/scripts). They do not measure the fixes in this checkout.
<!-- END_BENCHMARK_AB_SECTION -->

[MIT license](LICENSE)
