# TASK-204 — Fixed-recipe classical forecasting

E-207 execution status: **PASS**. Real statsmodels SimpleExpSmoothing / ETS(A,N,N); alpha=0.2 fixed,known initial level=first prefix observation,optimized=False.
Recipe chosen before fits without outcome/model selection; per-origin refits update states only. No seasonal/trend term; model fit is not a superiority/accuracy claim.
Two published domains STEM/Social Sciences; target category_enrollments (SYNTHETIC), units registrations/category/day; forecasts DERIVED_FROM_SYNTHETIC_HISTORY.
Final-test folds LOCKED: no fits/predictions/outcomes. Non-test calibration/diagnostic forecasts are unscored fixed-recipe candidate outputs, not calibration residuals or selection evidence.
No outcomes accessed, no AccessLedger unlock/fabricated receipts. Input semantic target reads<=927; each fit isolates category and prefix<=original origin. Global file hashes read bytes, not outcome labels.
Identity preprocessing, no future events/latent factors/noise/expected_rate. Nonnegative clamp max(raw,0),float64,no rounding; per-fold clamp counts saved.
Invalid history fails eligibility without imputation/fallback. Fit/forecast failure: MODEL_FIT_FAILED + type/message/runtime/warnings; optional served prediction explicitly FALLBACK_BASELINE and never counted classical success.
All fit timings are measured perf_counter seconds, excluded from semantic replay; params/predictions/schema/provenance/warnings/status/recipe hashes must match exactly. Full runtime-containing artifact bytes are not promised identical.
39 origin/protocol IDs and two correlated categories are not independent replications. H28 K18/H56 K7,n_effective UNKNOWN,calibration NOT_ESTABLISHED; no intervals/coverage/robust superiority/external validity claim.
Q-004 rubric/submission PENDING,Q-011 ASSUMED,cloud/publication DEFERRED. TASK-205/206 NOT_RUN; final model selection NOT_RUN.

## Configuration / counts / provenance

```json
{
  "AccessLedger": "NO_OUTCOME_ACCESS_OR_UNLOCK; FIXED_RECIPE_PREFIX_FITS_ONLY",
  "E-207": "PASS",
  "calibration": "NOT_ESTABLISHED",
  "counts": {
    "classical_fit_failed": 0,
    "classical_fit_success": 72,
    "eligible_non_test": 72,
    "fallback": 0,
    "folds": 78,
    "ineligible_non_test": 0,
    "locked": 6,
    "predictions": 2688
  },
  "determinism": "EXACT_SEMANTIC_REPLAY_EXCLUDING_MEASURED_TIMINGS",
  "final_test": "LOCKED",
  "metrics": "NOT_RUN_TASK206",
  "model": "ETS_ANN_SES_FIXED_ALPHA_0.2",
  "n_effective": "UNKNOWN",
  "outcome_reads": 0,
  "pipeline_runtime_seconds": 1.5193130250008835,
  "recipe": {
    "fallback": "seasonal_naive_7_if_history_ge7_else_naive",
    "family": "ETS(A,N,N)",
    "implementation": "statsmodels.tsa.holtwinters.SimpleExpSmoothing",
    "initial_level": "first_observed_prefix_value",
    "initialization_method": "known",
    "minimum_history": 2,
    "optimized": false,
    "postprocess": "maximum(raw_forecast,0); float64; no rounding",
    "remove_bias": false,
    "seasonality": null,
    "selection": "PREDECLARED_CODE_FIXED_NO_OUTCOME_SELECTION",
    "smoothing_level": 0.2,
    "trend": null
  },
  "recipe_sha256": "7981bf5b73f8a6523acf2429e6691aa7b6177eb852e71df65245b70d7eee0f58",
  "runtime_versions": {
    "numpy": "1.26.4",
    "pandas": "2.3.3",
    "pyarrow": "25.0.1",
    "scipy": "1.16.3",
    "statsmodels": "0.15.0"
  },
  "schema": {
    "as_of_utc": "datetime64[ns, UTC]",
    "date": "datetime64[ns]",
    "horizon": "int64",
    "horizon_day": "int64",
    "model": "string",
    "origin": "int64",
    "origin_date": "datetime64[ns]",
    "prediction": "float64",
    "published_domain": "string",
    "scenario_id": "string"
  },
  "scope": "aggregate_series",
  "semantic_sha256": "d99a5dad6150371e347af3da2345a4adac6808b41d636a184194cc14bc60ea88",
  "semantic_target_read_max_index": 927,
  "source_hashes": {
    "config/simulation.yaml": "0024978d06d977e11fd540103aa68defd7f7f52609ec374509c0c3e1323c6b27",
    "data/features/category-enrollment.parquet": "464d1ff32a77dc72eda380112f2f68eea478aab0ea07a0cfd773f9e5705d53ab",
    "docs/metadata/module-domain.md": "073cf3aeda534b7e45588d6832b8157d8e9bc22767bca3ba96333ae80117ad14",
    "reports/backtest-manifest.json": "6c5c0631c348ef7687b2799e9ae754c815c447a2abcc809418d74218f9291409",
    "reports/features-manifest.json": "9f9f7da617c769a02035460287c0182a95309cf4255d8e41fbb032a857022e88",
    "src/evaluation/splits.py": "e1df01894b929c2ccc864d7b05306002124036696bd91953a2607e454434e918",
    "src/features/build.py": "ac26e7fb3a657f267e3ab8e2fdd7bdfe816563ccac47123ebb898616dda746c1",
    "src/models/baselines.py": "5fb2fcab87a55f22425d501fe50206662f464d24186139eb2c03a9af4ea80a3a",
    "src/models/classical.py": "43d825c36c6d8532f242e268e3f1fca2064bd31a88043c5fad9ad903aaf607bf"
  },
  "target": "category_enrollments",
  "version": "TASK204-category-ETS-v1"
}
```

[Machine artifact](classical-models.json) contains all78 fold rows, typed forecast transports,active fitted parameters,final level,history provenance,warnings,error/fallback ledger and actual runtime.

| Fold ID | Train cutoff | Target indices | Fit status | Source | Seconds | Forecast rows |
|---|---|---|---|---|---|---|
| SIM_42_MAIN:H28:tuning:o365:STEM | 365 | 366..393 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003318744998978218 | 28 |
| SIM_42_MAIN:H28:tuning:o365:Social Sciences | 365 | 366..393 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0024094120017252862 | 28 |
| SIM_42_MAIN:H28:tuning:o393:STEM | 393 | 394..421 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.002575900998635916 | 28 |
| SIM_42_MAIN:H28:tuning:o393:Social Sciences | 393 | 394..421 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.00306614399960381 | 28 |
| SIM_42_MAIN:H28:tuning:o421:STEM | 421 | 422..449 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.002392792001046473 | 28 |
| SIM_42_MAIN:H28:tuning:o421:Social Sciences | 421 | 422..449 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.002683434999198653 | 28 |
| SIM_42_MAIN:H28:calibration:o449:STEM | 449 | 450..477 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0026643769997463096 | 28 |
| SIM_42_MAIN:H28:calibration:o449:Social Sciences | 449 | 450..477 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0024636250018374994 | 28 |
| SIM_42_MAIN:H28:calibration:o477:STEM | 477 | 478..505 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003165046000503935 | 28 |
| SIM_42_MAIN:H28:calibration:o477:Social Sciences | 477 | 478..505 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0027627620002022013 | 28 |
| SIM_42_MAIN:H28:calibration:o505:STEM | 505 | 506..533 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.007554769999842392 | 28 |
| SIM_42_MAIN:H28:calibration:o505:Social Sciences | 505 | 506..533 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.004057256999658421 | 28 |
| SIM_42_MAIN:H28:calibration:o533:STEM | 533 | 534..561 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0029582470015157014 | 28 |
| SIM_42_MAIN:H28:calibration:o533:Social Sciences | 533 | 534..561 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0026192280020040926 | 28 |
| SIM_42_MAIN:H28:calibration:o561:STEM | 561 | 562..589 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.002782800998829771 | 28 |
| SIM_42_MAIN:H28:calibration:o561:Social Sciences | 561 | 562..589 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003127116997347912 | 28 |
| SIM_42_MAIN:H28:calibration:o589:STEM | 589 | 590..617 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0028278460013098083 | 28 |
| SIM_42_MAIN:H28:calibration:o589:Social Sciences | 589 | 590..617 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0026985399999830406 | 28 |
| SIM_42_MAIN:H28:calibration:o617:STEM | 617 | 618..645 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0033373360020050313 | 28 |
| SIM_42_MAIN:H28:calibration:o617:Social Sciences | 617 | 618..645 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.002942548002465628 | 28 |
| SIM_42_MAIN:H28:calibration:o645:STEM | 645 | 646..673 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003688036998937605 | 28 |
| SIM_42_MAIN:H28:calibration:o645:Social Sciences | 645 | 646..673 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0027838419991894625 | 28 |
| SIM_42_MAIN:H28:calibration:o673:STEM | 673 | 674..701 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003114416998869274 | 28 |
| SIM_42_MAIN:H28:calibration:o673:Social Sciences | 673 | 674..701 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0029053559992462397 | 28 |
| SIM_42_MAIN:H28:calibration:o701:STEM | 701 | 702..729 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0028792400007660035 | 28 |
| SIM_42_MAIN:H28:calibration:o701:Social Sciences | 701 | 702..729 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0035197430006519426 | 28 |
| SIM_42_MAIN:H28:calibration:o729:STEM | 729 | 730..757 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0031807479972485453 | 28 |
| SIM_42_MAIN:H28:calibration:o729:Social Sciences | 729 | 730..757 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0029248920000100043 | 28 |
| SIM_42_MAIN:H28:calibration:o757:STEM | 757 | 758..785 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0034839869986171834 | 28 |
| SIM_42_MAIN:H28:calibration:o757:Social Sciences | 757 | 758..785 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003309377996629337 | 28 |
| SIM_42_MAIN:H28:calibration:o785:STEM | 785 | 786..813 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0030696339999849442 | 28 |
| SIM_42_MAIN:H28:calibration:o785:Social Sciences | 785 | 786..813 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0033207119995495304 | 28 |
| SIM_42_MAIN:H28:calibration:o813:STEM | 813 | 814..841 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0032721210009185597 | 28 |
| SIM_42_MAIN:H28:calibration:o813:Social Sciences | 813 | 814..841 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0031168299974524416 | 28 |
| SIM_42_MAIN:H28:calibration:o841:STEM | 841 | 842..869 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0036019190010847524 | 28 |
| SIM_42_MAIN:H28:calibration:o841:Social Sciences | 841 | 842..869 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0031810919972485863 | 28 |
| SIM_42_MAIN:H28:calibration:o869:STEM | 869 | 870..897 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0035121199980494566 | 28 |
| SIM_42_MAIN:H28:calibration:o869:Social Sciences | 869 | 870..897 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0033776240015868098 | 28 |
| SIM_42_MAIN:H28:calibration:o897:STEM | 897 | 898..925 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003265715997258667 | 28 |
| SIM_42_MAIN:H28:calibration:o897:Social Sciences | 897 | 898..925 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003688340999360662 | 28 |
| SIM_42_MAIN:H28:calibration:o925:STEM | 925 | 926..953 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0033073680024244823 | 28 |
| SIM_42_MAIN:H28:calibration:o925:Social Sciences | 925 | 926..953 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0034054349998768885 | 28 |
| SIM_42_MAIN:H28:diagnostic:o871:STEM | 871 | 872..899 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003164439000101993 | 28 |
| SIM_42_MAIN:H28:diagnostic:o871:Social Sciences | 871 | 872..899 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0033730339964677114 | 28 |
| SIM_42_MAIN:H28:diagnostic:o899:STEM | 899 | 900..927 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003223615000024438 | 28 |
| SIM_42_MAIN:H28:diagnostic:o899:Social Sciences | 899 | 900..927 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003990810000686906 | 28 |
| SIM_42_MAIN:H28:diagnostic:o927:STEM | 927 | 928..955 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003274246002547443 | 28 |
| SIM_42_MAIN:H28:diagnostic:o927:Social Sciences | 927 | 928..955 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0035835470007441472 | 28 |
| SIM_42_MAIN:H28:test:o955:STEM | 955 | 956..983 | FINAL_TEST_LOCKED | None | None | 0 |
| SIM_42_MAIN:H28:test:o955:Social Sciences | 955 | 956..983 | FINAL_TEST_LOCKED | None | None | 0 |
| SIM_42_MAIN:H28:test:o983:STEM | 983 | 984..1011 | FINAL_TEST_LOCKED | None | None | 0 |
| SIM_42_MAIN:H28:test:o983:Social Sciences | 983 | 984..1011 | FINAL_TEST_LOCKED | None | None | 0 |
| SIM_42_MAIN:H56:tuning:o365:STEM | 365 | 366..421 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.002555798000685172 | 56 |
| SIM_42_MAIN:H56:tuning:o365:Social Sciences | 365 | 366..421 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0024497760023223236 | 56 |
| SIM_42_MAIN:H56:tuning:o421:STEM | 421 | 422..477 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0025938459984899964 | 56 |
| SIM_42_MAIN:H56:tuning:o421:Social Sciences | 421 | 422..477 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0027079709980171174 | 56 |
| SIM_42_MAIN:H56:tuning:o477:STEM | 477 | 478..533 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0030643909994978458 | 56 |
| SIM_42_MAIN:H56:tuning:o477:Social Sciences | 477 | 478..533 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0028227000002516434 | 56 |
| SIM_42_MAIN:H56:calibration:o533:STEM | 533 | 534..589 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0031894730018393602 | 56 |
| SIM_42_MAIN:H56:calibration:o533:Social Sciences | 533 | 534..589 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0025631069984228816 | 56 |
| SIM_42_MAIN:H56:calibration:o589:STEM | 589 | 590..645 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.002684803999727592 | 56 |
| SIM_42_MAIN:H56:calibration:o589:Social Sciences | 589 | 590..645 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0031956310012901668 | 56 |
| SIM_42_MAIN:H56:calibration:o645:STEM | 645 | 646..701 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.004695769002864836 | 56 |
| SIM_42_MAIN:H56:calibration:o645:Social Sciences | 645 | 646..701 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.004473746997973649 | 56 |
| SIM_42_MAIN:H56:calibration:o701:STEM | 701 | 702..757 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003595408001274336 | 56 |
| SIM_42_MAIN:H56:calibration:o701:Social Sciences | 701 | 702..757 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0031355770006484818 | 56 |
| SIM_42_MAIN:H56:calibration:o757:STEM | 757 | 758..813 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.002994802998728119 | 56 |
| SIM_42_MAIN:H56:calibration:o757:Social Sciences | 757 | 758..813 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0032486499985679984 | 56 |
| SIM_42_MAIN:H56:calibration:o813:STEM | 813 | 814..869 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003816229000221938 | 56 |
| SIM_42_MAIN:H56:calibration:o813:Social Sciences | 813 | 814..869 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0031220780001604 | 56 |
| SIM_42_MAIN:H56:calibration:o869:STEM | 869 | 870..925 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0040920350002124906 | 56 |
| SIM_42_MAIN:H56:calibration:o869:Social Sciences | 869 | 870..925 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003488885999104241 | 56 |
| SIM_42_MAIN:H56:diagnostic:o843:STEM | 843 | 844..899 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0031208750006044284 | 56 |
| SIM_42_MAIN:H56:diagnostic:o843:Social Sciences | 843 | 844..899 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.003291755998361623 | 56 |
| SIM_42_MAIN:H56:diagnostic:o899:STEM | 899 | 900..955 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.004312140998081304 | 56 |
| SIM_42_MAIN:H56:diagnostic:o899:Social Sciences | 899 | 900..955 | CLASSICAL_FIT_SUCCESS | CLASSICAL_ETS | 0.0036135400005150586 | 56 |
| SIM_42_MAIN:H56:test:o955:STEM | 955 | 956..1011 | FINAL_TEST_LOCKED | None | None | 0 |
| SIM_42_MAIN:H56:test:o955:Social Sciences | 955 | 956..1011 | FINAL_TEST_LOCKED | None | None | 0 |

## Actual verification — TASK-204

**TASK-204 DONE / E-207 PASS; STOP_AFTER_TASK_204.** Final source/tests unchanged after full suite. Workspace CLI exit0:72/72 eligible non-test classical fits successful,0 fit failures,0 fallbacks,0 ineligible;6 final-test folds LOCKED;2,688 prediction rows. These are unscored candidates; no model choice,metrics,interval calibration or test outcomes.

### Giai đoạn A — TASK-203 closure

95 distinct collected/95 PASS/0 FAIL/0 ERROR/0 SKIP,exit0,pytest11.90s/runner14.541s. Start `2026-11-18T10:05:46.529404+00:00`,finish `2026-11-18T10:06:01.070903+00:00`. Native dependencies,14 read-only source/input copies in `/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task204-1vhe_rs4/project`; import assertion points to isolated current source. No TASK-203 source/test/report changes. TASK-20259/59 inherited,not rerun.

Two temp baseline reports MATCH values/schema/metadata/hash/bytes in integration test. Main approved generated body MATCH bytes/SHA `0ba4acb764d8232dcf6052183814f4e8db58b8f7aa01112c5eb050ec6d57b7fd`; historical execution appendix excluded from generated-body comparison. Full approved main report hash `22a7e6684985977dd0ba39c8be04b953fed9bc7dd0d9a987edcc1a8dcfe8fb3f` unchanged.61/61 protected pins MATCH after A before B. No substantive bug found;no corrective product changes.

### Giai đoạn B — Native tests và execution

74 distinct collected/74 PASS/0 FAIL/0 ERROR/0 SKIP,exit0,pytest13.34s/runner16.013s. Start `2026-11-18T10:11:16.470399+00:00`,finish `2026-11-18T10:11:32.483980+00:00`. Final source/code recipe pinned before fits at `2026-11-18T10:11:16.466740+00:00`; not a retrospective claim of a historical model-selection freeze.

Runtime dependencies:Python3.12.6,pytest9.1.1,statsmodels0.15.0,scipy1.16.3,numpy1.26.4,pandas2.3.3,pyarrow25.0.1. Fixed alpha0.2,known initial state=first observed value,no optimizer. States fit on each expanding prefix0..origin; actual library fit called once per valid fold in integration. Calendar/events/latent factors unused; identity preprocessing. JSON forecast transport uses nanosecond ISO dates and float15 encoding.

| H | Category | Successful fits | Fit failures | Fallbacks | Locked | Predictions |
|---|---|---|---|---|---|---|
| 28 | STEM | 24 | 0 | 0 | 2 | 672 |
| 28 | Social Sciences | 24 | 0 | 0 | 2 | 672 |
| 56 | STEM | 12 | 0 | 0 | 1 | 672 |
| 56 | Social Sciences | 12 | 0 | 0 | 1 | 672 |

Actual workspace total pipeline runtime `1.5193130250008835` seconds;sum fit/forecast durations `0.23375516298983712` seconds;0 model warnings. All successful fold timings are positive finite; locked rows have null timings. Predictions float64,finite/nonnegative;zero actual clamps across real folds (clamp branch checked with injected negative forecast fixture). Fitting failures/warnings and baseline fallbacks exercised only with explicit test fixtures;real ledger has0 failures/fallbacks.

| Test group | Unique PASS cases |
|---|---|
| `test_real_ets_known_series_level_recursion` | 8 |
| `test_minimum_history_boundary` | 2 |
| `test_future_target_and_other_category_isolation` | 24 |
| `test_row_order_and_repeatability` | 4 |
| `test_invalid_history_fails_before_fit_no_fallback` | 13 |
| `test_invalid_horizon` | 5 |
| `test_final_test_guard_before_any_data_or_fit` | 3 |
| `test_invalid_stage_category_scenario` | 4 |
| `test_fit_failures_are_explicit_and_fallback_not_classical` | 3 |
| `test_short_valid_history_fit_failure_has_declared_naive_fallback` | 1 |
| `test_warning_and_clamp_are_recorded` | 1 |
| `test_no_events_or_diagnostic_features_used` | 1 |
| `test_integration_real_fit_each_non_test_fold_no_outcomes` | 1 |
| `test_ineligible_scope_does_not_impute_or_mask_acceptance` | 1 |
| `test_failed_fits_never_satisfy_e207` | 1 |
| `test_two_temp_replays_reload_schema_provenance_integrity` | 1 |
| `test_source_hash_tamper_rejected` | 1 |

```sh
# Phase A, cwd temporary project
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH='/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task204-1vhe_rs4/project' python3 -B -m pytest -q -p no:cacheprovider tests/test_baselines.py --basetemp '/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task204-1vhe_rs4/pytest-a' --junitxml '/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task204-1vhe_rs4/phase-a.xml'
# Phase B, same isolated project;16 necessary input/source files
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH='/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task204-1vhe_rs4/project' python3 -B -m pytest -q -p no:cacheprovider tests/test_classical.py --basetemp '/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task204-1vhe_rs4/pytest-b' --junitxml '/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task204-1vhe_rs4/phase-b.xml'
# Workspace production execution; refuses overwriting approved results
PYTHONDONTWRITEBYTECODE=1 python3 -B -m src.models.classical --root .
```

Two temporary ETS runs MATCH all non-timing fields exactly:predictions,active fitted parameters,recipe,status/warnings,dates/schema/provenance and source hashes. Reload JSON equals returned result;Markdown equals rendering. Main workspace semantic projection MATCH temp result. Only3 measured timing fields removed recursively (`runtime_seconds`,`fallback_runtime_seconds`,`pipeline_runtime_seconds`);no parameter/target/prediction tolerance masking. Full JSON bytes differ with timing;not claimed byte-identical. Stable semantic SHA-256 `d99a5dad6150371e347af3da2345a4adac6808b41d636a184194cc14bc60ea88`.

### Integrity và giới hạn

| Artifact | SHA-256 |
|---|---|
| src/models/classical.py | `43d825c36c6d8532f242e268e3f1fca2064bd31a88043c5fad9ad903aaf607bf` |
| tests/test_classical.py | `f4cbc6cec153f5ee4e9939ac04baa4b31b99b4432dd2ca467c3afc10750d907e` |
| reports/classical-models.json (includes measured runtimes) | `162ec9a1f38b02ca4378d3f5160c86cc92a12950b76109a182edcfc952ca58ee` |
| Generated report body before execution appendix | `afedbed551ae5a40770656436a0bf51ee84a808626ec8ae480af5c2a546d5ea4` |

**61/61 protected inputs/artifacts MATCH** baseline `2026-11-18T10:05:46.508120+00:00` through `2026-11-18T10:12:13.910535+00:00`. Covers raw7CSV/PDF,frozen data/config/dictionary,M1,TASK-201/202/203 artifacts/source/tests/reports. SHA reads raw bytes only,no CSV/VLE re-audit. Baseline below is current-turn proof;historical immutability before TASK-203 remains NOT_VERIFIED when no authenticated baseline exists. No recreated historical approvals. Git diff --check/--stat NOT_AVAILABLE_NO_GIT_WORKTREE;no git init. PyArrow3 nonfatal CPU-cache sysctl warnings;native commands exit0.

| Protected path | Before = after SHA-256 |
|---|---|
| `EdTech_Enrollment_Forecasting_Project_Announcement (1).pdf` | `2532aa88f3a781a79db684a7cf672d33d08c98fcf892538b77c27d0802f164f5` |
| `archive/assessments.csv` | `8cc738fb88ad760571d6f2a23059bfee0ffcae3bcd830514c9cbd5c6d5a046f1` |
| `archive/courses.csv` | `4f16eee7454b15e109b0a21a0e43be820e6846ed6f9301bb7feb5ab5ad737a75` |
| `archive/studentAssessment.csv` | `fd5320786328d05af841ee7dd4b5871b9dada3b9fe9d6a3642b2f42635510a6e` |
| `archive/studentInfo.csv` | `7e6f3e474a5eee00639d2a414a6c7e928745823c2d2c2563ca1780145f99b0d6` |
| `archive/studentRegistration.csv` | `0d32676285372aaf2e7a80304e5b274b4fba24313e2ca4c04317225e1ec90170` |
| `archive/studentVle.csv` | `52668253d876c5becbcb72185977152700cecab2942aca807fecc3dd54b937f0` |
| `archive/vle.csv` | `d1b28303dea802ad87b4484e1196e878e06824850b9a4fe8aa34693439fe87e9` |
| `config/simulation.yaml` | `0024978d06d977e11fd540103aa68defd7f7f52609ec374509c0c3e1323c6b27` |
| `data/derived/observed-enrollment.parquet` | `2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c` |
| `data/derived/synthetic-enrollment.parquet` | `e719f15b07eb432f4bd329c061f733e2051f5e87b136b75429500cc38262c6f0` |
| `data/features/category-enrollment.parquet` | `464d1ff32a77dc72eda380112f2f68eea478aab0ea07a0cfd773f9e5705d53ab` |
| `data/processed/observed-enrollment-clean.parquet` | `d645ee849b9b11ec4691e1d49d83f7e354dad51749b8b4682446972aceec521d` |
| `data/processed/synthetic-enrollment-clean.parquet` | `9f56ee6ce4e0cc39ae0c276ad304c89be89c5c2b2a59a848dac1cab331a724e6` |
| `docs/data-contracts.md` | `5bc03621ab8c1504534c36df47646a354ecd9d0ccf4434e13d80ce467d1f1d0b` |
| `docs/data-dictionary.md` | `46c822c388a24d883104b1c4b11522fe9cf1814beabb5ef30c5a8db4eb7bb4a6` |
| `docs/metadata/module-domain.md` | `073cf3aeda534b7e45588d6832b8157d8e9bc22767bca3ba96333ae80117ad14` |
| `docs/reproducibility.md` | `d82ad9a890fbb55c3ccdc75ae6d544019e9bd8efc39ae6695ff66432c98ac2bd` |
| `notebooks/02_eda.ipynb` | `9e57e7d655c1864fe5ed1e00561de3106b08065304732e278567b80d909602c2` |
| `reports/backtest-manifest.json` | `6c5c0631c348ef7687b2799e9ae754c815c447a2abcc809418d74218f9291409` |
| `reports/backtest-manifest.md` | `024dfe1f34743b5bcc8024c1073a9a249f2a1fb81297daf6bdbd985b3bab82a7` |
| `reports/business-understanding.md` | `aa3fbbdd608369f61eec132952c18fc80504e1360f3ff77170518ae62d124fe7` |
| `reports/calibration-feasibility.md` | `8fe16d7a35e07a7d7d910d00d66273b7e531d2b961664bf8ac44e1345d9ef383` |
| `reports/cleaning.md` | `58f1930d744cf4da196e613061b8c1164f3252cc75f986a4ab8540a44c024c5f` |
| `reports/eda.md` | `8b27137e8d1df09f7ad3047b5d687d1ca1b6ac8e8c373ab05380a46f907eae04` |
| `reports/features-manifest.json` | `9f9f7da617c769a02035460287c0182a95309cf4255d8e41fbb032a857022e88` |
| `reports/features.md` | `5b05df8dc981dda1b4c1a34cd7f9cebc7631a87d254886a24defef2e4b934ee2` |
| `reports/figures/eda/01_trend.png` | `f8b7f87c3b0d27439d9d5f273464e16bfabc980267b706336d612d90089bcd89` |
| `reports/figures/eda/02_seasonality.png` | `2ff2759c1b6ae353f149ed258661945008b2f023ff6410d5c79d297040d66d15` |
| `reports/figures/eda/03_acf.png` | `ed45b5f547945e3c7c7566bd80ef12e7623c7555936f568ca5d1435ab28f0ce2` |
| `reports/figures/eda/04_stl.png` | `d18634bf3ecfb8e8db923a8190b24d171bd2a2ce357920acc7a3fbf2c362730e` |
| `reports/figures/eda/05_spikes.png` | `20fae43ccac8b4981c874dbb69999d8064b6d3ce202d31fd461fab41b3853c2c` |
| `reports/figures/eda/06_groups.png` | `cc25e0b64bd34364e3181c650f713df6964110917d0165353bc718616bfb0408` |
| `reports/figures/eda/07_relative_runs.png` | `3fb259279c1279ef81a65c46960ce4851e005c324375f9b5b8f72f7e559d90ed` |
| `reports/figures/m1-review/pre-post-overlay.png` | `dbbbdfaca05d2da123ea461d631685ab43fe9c99106635ad3ba3f4624f239fcf` |
| `reports/leakage-audit.md` | `648a37d8936c53d3a1dcf815f86abf85d84ee9a6253f10b0aa0f55496c1a4f81` |
| `reports/m1-review.md` | `c2f5cb31473cb5f20788c1424c1f6206f7239590d01b58167bef021fd4233be4` |
| `reports/oulad-2014-sensitivity.md` | `38c2a619e85ff4433153102a7469603b8d5893b632eff40f62780cc3c850dce3` |
| `reports/simulation-validation.md` | `1dad96674353c2180795bd8bacf3e7fcdad59c9c676f384b0c57554125f2636a` |
| `reports/source-manifest.md` | `0b6d1562a27d00856e93755cddb7b525c53309baa7e5ca0b183aacc707057769` |
| `reports/task201-verification-closure.md` | `69c05a9c87e0ec8bd50c25f40545fe04587814338b67b7b11229ca98a56c0190` |
| `scripts/m1_postclean_verify.py` | `86dfe797aa7796220bc55b7ac6d3d16f44153ec7d9987d50699b6a57008f908b` |
| `specs/00-understanding.md` | `ebcb0efe38fe0b3e6a75a76031eca9823cdd8c5a0bc9e7782f3f5553dc1e348c` |
| `specs/plan.md` | `a80714db7f1b944eac10167435f4508c630eb6fe51d79d2676250e7d5180a0f1` |
| `specs/spec.md` | `3ee607f74c051affe3cf5793684c6cdd66514ae9adf2cc57d5640f238ae661ce` |
| `src/data/aggregate.py` | `c60017e97163fad9890e8ce656f15a691041d25ea10e2a84ea37f2303e534075` |
| `src/data/audit.py` | `077fda76ccc68517c0ec79e26274491700c53f8a4b5cb7b6ac4e05945f638777` |
| `src/data/clean.py` | `b8d8927858f12fe29fd132310437de248862e3b30bf86d7bafaa906f9b7ea61f` |
| `src/data/simulate.py` | `d258c8900478ca08e919c4cc31a936940d76d293c8176bc190b75fad5d62c81a` |
| `src/evaluation/splits.py` | `e1df01894b929c2ccc864d7b05306002124036696bd91953a2607e454434e918` |
| `src/features/build.py` | `ac26e7fb3a657f267e3ab8e2fdd7bdfe816563ccac47123ebb898616dda746c1` |
| `tests/test_audit_snapshots.py` | `c634e4ef2a187e058c0cdc069a7c392d0c3aef6c5c80b2eff8bac755fab0cd2d` |
| `tests/test_clean.py` | `1c3d3bbae500f7e560d87bcb657e9f353cd6ef277aecb5079600ab59d8a595e2` |
| `tests/test_features.py` | `fa526ae59367242fb622892bfa7b2fd07e7f8dcc0bcd212ae559fffafa2906b5` |
| `tests/test_m1_postclean_verify.py` | `500c238d456423a5092219812c3f8fd8f05d6264b3f89c4e2c63935e7747685f` |
| `tests/test_simulation.py` | `e6ab0ad81c29543550bef8c651d79b1bceb21982cd7f116c6c30e67d938db595` |
| `tests/test_splits.py` | `f777ca2e6ac90a4eb0ec0378699974992c74aa153a4dda94c672d01bd17190ff` |
| `reports/task202-verification-closure.md` | `9cc13f1e70003f979c518b2702f10429ccd32fc173caf4cf4cf926ed400e4143` |
| `src/models/baselines.py` | `5fb2fcab87a55f22425d501fe50206662f464d24186139eb2c03a9af4ea80a3a` |
| `tests/test_baselines.py` | `0975cd2a42de53dd47bf57e920cf04ed747760787d1211d365ddf90b756a75e2` |
| `reports/baselines.md` | `22a7e6684985977dd0ba39c8be04b953fed9bc7dd0d9a987edcc1a8dcfe8fb3f` |

Baseline-specific and classical prediction invariance PASS;whole NFR-009 remains PLANNED with ML/end-to-end/residual/entity-independence checks DEFERRED. FR-036 common classical/ML/baseline metrics and E-209..212 remain TASK-206;TASK-205/206 TODO/NOT_RUN. H28 K18/H56 K7,n_effective UNKNOWN,CALIBRATION_ELIGIBILITY NOT_ESTABLISHED. Rubric/submission PENDING,Q-011 ASSUMED,cloud/publication DEFERRED. No technical blocker for TASK-204;no final model selection or permission to proceed automatically. **STOP_AFTER_TASK_204.**
