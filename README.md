# ResearchState

Two runs pass eight cases out of ten. The new version fixes case nine and breaks case eight. Would your report show both?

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
python scripts/check_metric_regression.py --baseline artifacts/sample_summary.json --candidate artifacts/sample_candidate.json
python -m pytest -q
```

On Windows with PowerShell, use `py -3 -m venv .venv` and `.\.venv\Scripts\Activate.ps1` for the two environment steps.

Expect `PASS` for two claims from one result file, then `OK` for **8/10 to 9/10**. The candidate fixes `trace-09`. The [tests](tests/test_research_verifiers.py) also create the 8/10 tie above and check that the comparison reports `REGRESSION` for `trace-08` and exits with code 1.

## What the numbers mean

- The [study plan](state/preregistration.yaml) records the hypotheses, exclusions and random seed before the experiment. A checksum detects edits. Give a revised study a new identifier and keep the locked plan intact.
- The [two claims](state/claims.yaml) describe the cache hit rate and latency across 200 simulated traces. Each points to a value in the [baseline results](artifacts/sample_summary.json). The verifier checks the file checksum, allowed difference, sample size and confidence interval. It checks structured fields, so review the wording yourself.
- The [candidate results](artifacts/sample_candidate.json) and baseline each list ten illustrative cases. Only those cases enter the comparison. A missing baseline case, a newly failing case or a score drop beyond the tolerance counts as a regression. Higher scores are better.

The scripts neither run the experiment nor calculate statistical significance.

## Related templates and benchmarks

Use [ProjectState](https://github.com/lennertvhoy/ProjectState_Template) to track changes to the experiment code or [StudyState](https://github.com/lennertvhoy/StudyState_Template) to schedule personal study sessions.

The [coding-agent benchmark](https://lennertvhoy.github.io/harness-benchmark/) [NL] and its [data](https://github.com/lennertvhoy/stateport-scaffolding-bench) compare ways of giving instructions to coding agents.

<!-- BENCHMARK_AB_SECTION -->
In a [separate comparison](https://github.com/lennertvhoy/stateport-scaffolding-bench/tree/main/followup), two models each tried two tasks. Long instructions passed every hidden check in **2/4 runs** and shorter instructions with executable checks in **4/4**. The shorter version used **0.6221×** as many tokens (geometric mean of four paired ratios). On separate requests to leave files unchanged, the models stopped cleanly in 2/2 and 2/2 runs respectively.

These [12 recorded runs](https://github.com/lennertvhoy/stateport-scaffolding-bench/blob/main/followup/ResearchState.jsonl) used [earlier verifiers](https://github.com/lennertvhoy/ResearchState_Template/tree/9b8b6d0a303e406fa7d9a6e92bcc14d0771cbcc2/scripts). They do not measure the fixes in this checkout.
<!-- END_BENCHMARK_AB_SECTION -->

[MIT license](LICENSE)
