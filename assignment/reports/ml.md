# TASK-205 — Reviewed technical PASS

**TASK-205 DONE / E-208 PASS; STOP_AFTER_TASK_205_REVIEW.** Reviewed `2026-11-18T14:28:32.478544+00:00` from user-run outputs;no retraining or new tests. Raw execution metadata below keeps its original pending-review labels;independent evidence here resolves that review.

| Verification | Actual result | Status |
|---|---|---|
| Full tests |39unique/39PASS/0FAIL/0ERROR/0SKIP,exit0,110.20s;pytest source pins match current/run source | PASS |
| Real fits |72/72non-test,48H28/24H56,36per category;0failed/0fallback/0ineligible | PASS |
| Forecasts |2688unique finite nonnegative predictions,correct origin/date/horizon/category/schema | PASS |
| Final test |6foldsLOCKED,no fits/params/predictions;outcome_reads0 | PASS |
| Leakage/eligibility |Train-only cutoffs/identity/one-hot,lag/shifted rolling,recursive own predictions,known schedules;native mutation/negative tests PASS | PASS |
| Determinism |2existing full-test replays and main MATCH all non-timing content/schema/params/provenance/hashes | PASS |
| Protected integrity |66/66current hashes MATCH training before/after;3/3current source hashes MATCH pytest/run pins | PASS |
| Model warnings/clamps |0warnings,0clamped real predictions | VERIFIED |
| Metrics/selection/intervals/M2G6 |Not part of TASK-205;not executed/review-approved | DEFERRED |

Run `2026-11-18T14:21:01.736291+00:00`→`2026-11-18T14:22:02.702598+00:00`,runtime60.965s,exit0.

| H | Category | Fits | Predictions | Locked |
|---|---|---|---|---|
| 28 | STEM | 24 | 672 | 2 |
| 28 | Social Sciences | 24 | 672 | 2 |
| 56 | STEM | 12 | 672 | 1 |
| 56 | Social Sciences | 12 | 672 | 1 |

Manifest SHA-256 `dff301ee821274f2839cb8d4c49ff868210dee8a68d8303c3cfebd21ae4d2189`. Semantic SHA-256 `80d0bec13fb343111b6c985e45972fd20550d96199b9a9e23574bbf22bab7434`;only runtime/start/finish fields excluded,not predictions or source/provenance. Full timed JSON bytes not claimed reproducible.

[Summary](task205-run/summary.json),[pytest XML](task205-checks/pytest.xml),[source pins at tests](task205-checks/pytest-source-hashes.json),[recorded pytest temp directory](task205-checks/pytest-temp-dir.txt),[train log](task205-run/train.log). Existing replay manifests:

- `/private/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task205-tests.XqSHNx/pytest/task205-full-user0/one/ml-models.json`
- `/private/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task205-tests.XqSHNx/pytest/task205-full-user0/two/ml-models.json`

No root manifest/summary/log/code/data/config mutations during review. Historical immutability without authenticated earlier baseline remains NOT_VERIFIED. Rubric/submission PENDING,Q-011 ASSUMED,cloud/publication DEFERRED. TASK-206 TODO/NOT_RUN;no accuracy/superiority/calibration/coverage/external-validity claims.

## Original runner output — historical pending-review stage

# TASK-205 — User-run ML outputs, pending review

E-208 NOT_VERIFIED_PENDING_REVIEW; project task status is not changed by this runner.
All predictions are unscored; final test LOCKED. No TASK-206/selection/calibration.

```json
{
  "E-208": "NOT_VERIFIED_PENDING_REVIEW",
  "calibration": "NOT_ESTABLISHED",
  "counts": {
    "eligible": 72,
    "failed": 0,
    "fallback": 0,
    "folds": 78,
    "ineligible": 0,
    "locked": 6,
    "predictions": 2688,
    "success": 72
  },
  "coverage_check": "PASS",
  "final_test": "LOCKED",
  "finished_utc": "2026-11-18T14:22:02.533363+00:00",
  "metrics": "NOT_RUN_TASK206",
  "n_effective": "UNKNOWN",
  "outcome_reads": 0,
  "pipeline_runtime_seconds": 60.795800985000824,
  "protected_integrity": "MATCH",
  "recipe": {
    "categorical": "train_only_one_hot_published_domain",
    "fallback": "NONE_FAIL_EXPLICITLY",
    "features": [
      "weekday",
      "month",
      "time_index",
      "semester_start_flag",
      "semester_end_flag",
      "holiday_flag",
      "campaign_flag",
      "lag_1",
      "lag_7",
      "lag_14",
      "lag_28",
      "rolling_mean_7",
      "rolling_mean_28"
    ],
    "forecasting": "recursive_original_origin",
    "loky_max_cpu_count": 1,
    "minimum_training_rows": 32,
    "model": "HistGradientBoostingRegressor_fixed_seed42",
    "params": {
      "categorical_features": null,
      "early_stopping": false,
      "l2_regularization": 1.0,
      "learning_rate": 0.05,
      "loss": "squared_error",
      "max_iter": 80,
      "max_leaf_nodes": 15,
      "min_samples_leaf": 10,
      "random_state": 42,
      "warm_start": false
    },
    "postprocess": "max(prediction,0);float64;no rounding",
    "preprocessing": "identity_tree_train_only",
    "selection": "FIXED_BEFORE_RUN_NO_OUTCOME_TUNING",
    "thread_limit": 1
  },
  "recipe_sha256": "acc0c6354dfdf3d29f98ad29e752803a3220af2fe40a8ae860a5e0347ee467a8",
  "runtime_versions": {
    "numpy": "1.26.4",
    "pandas": "2.3.3",
    "pyarrow": "25.0.1",
    "scikit-learn": "1.8.0",
    "threadpoolctl": "3.6.0"
  },
  "schema": {
    "as_of_utc": "datetime64[ns, UTC]",
    "date": "datetime64[ns]",
    "fold_id": "string",
    "horizon": "int64",
    "horizon_day": "int64",
    "model": "string",
    "origin": "int64",
    "origin_date": "datetime64[ns]",
    "prediction": "float64",
    "protocol": "string",
    "published_domain": "string",
    "scenario_id": "string"
  },
  "semantic_sha256": "80d0bec13fb343111b6c985e45972fd20550d96199b9a9e23574bbf22bab7434",
  "semantic_target_read_max_index": 927,
  "source_hashes": {
    "scripts/run_task205_ml.py": "7398075ad6792414bf447936367d00d5cf0a4c2a8126ef4e98dc8f2389b35017",
    "src/models/ml.py": "dfed310956bb7fd53527b9e6d53e72c97fc49e99b61d128e4bee8beb93db3363",
    "tests/test_ml.py": "5f22524b150c4ecbf42720e99dc6c6f8f6c860421a11aafa2c50b1fc61d1303a"
  },
  "started_utc": "2026-11-18T14:21:01.736291+00:00",
  "version": "TASK205-category-HistGB-v1"
}
```

[Fold-level model manifest](ml-models.json); [small summary](task205-run/summary.json).
