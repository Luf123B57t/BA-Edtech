# TASK-206 — Tuning-only evaluation, pending review

No final promotion;final test LOCKED. Category-primary SYNTHETIC metrics only.
Course-level A-011 NOT_VERIFIED_NOT_APPLICABLE_TO_CATEGORY_ARTIFACTS;power NOT_ESTIMATED.

[Machine result](model-comparison.json),[metrics](metrics.csv),[paired losses](paired-loss.csv),[coverage](coverage.csv).

```json
{
  "A-011_course_tolerance": "NOT_VERIFIED_NOT_APPLICABLE_TO_CATEGORY_ARTIFACTS",
  "E-209..E-212": "NOT_VERIFIED_PENDING_REVIEW",
  "OULAD_2014_sensitivity": "NOT_RUN_OPTIONAL",
  "access_events": {
    "H28": [
      {
        "event": "OUTCOME_ACCESS_AUTHORIZED",
        "fold_id": "SIM_42_MAIN:H28:tuning:o365:STEM",
        "knowledge_cutoff": 449,
        "purpose": "selection",
        "recipe_digest": null
      },
      {
        "event": "OUTCOME_ACCESS_AUTHORIZED",
        "fold_id": "SIM_42_MAIN:H28:tuning:o365:Social Sciences",
        "knowledge_cutoff": 449,
        "purpose": "selection",
        "recipe_digest": null
      },
      {
        "event": "OUTCOME_ACCESS_AUTHORIZED",
        "fold_id": "SIM_42_MAIN:H28:tuning:o393:STEM",
        "knowledge_cutoff": 449,
        "purpose": "selection",
        "recipe_digest": null
      },
      {
        "event": "OUTCOME_ACCESS_AUTHORIZED",
        "fold_id": "SIM_42_MAIN:H28:tuning:o393:Social Sciences",
        "knowledge_cutoff": 449,
        "purpose": "selection",
        "recipe_digest": null
      },
      {
        "event": "OUTCOME_ACCESS_AUTHORIZED",
        "fold_id": "SIM_42_MAIN:H28:tuning:o421:STEM",
        "knowledge_cutoff": 449,
        "purpose": "selection",
        "recipe_digest": null
      },
      {
        "event": "OUTCOME_ACCESS_AUTHORIZED",
        "fold_id": "SIM_42_MAIN:H28:tuning:o421:Social Sciences",
        "knowledge_cutoff": 449,
        "purpose": "selection",
        "recipe_digest": null
      }
    ],
    "H56": [
      {
        "event": "OUTCOME_ACCESS_AUTHORIZED",
        "fold_id": "SIM_42_MAIN:H56:tuning:o365:STEM",
        "knowledge_cutoff": 533,
        "purpose": "selection",
        "recipe_digest": null
      },
      {
        "event": "OUTCOME_ACCESS_AUTHORIZED",
        "fold_id": "SIM_42_MAIN:H56:tuning:o365:Social Sciences",
        "knowledge_cutoff": 533,
        "purpose": "selection",
        "recipe_digest": null
      },
      {
        "event": "OUTCOME_ACCESS_AUTHORIZED",
        "fold_id": "SIM_42_MAIN:H56:tuning:o421:STEM",
        "knowledge_cutoff": 533,
        "purpose": "selection",
        "recipe_digest": null
      },
      {
        "event": "OUTCOME_ACCESS_AUTHORIZED",
        "fold_id": "SIM_42_MAIN:H56:tuning:o421:Social Sciences",
        "knowledge_cutoff": 533,
        "purpose": "selection",
        "recipe_digest": null
      },
      {
        "event": "OUTCOME_ACCESS_AUTHORIZED",
        "fold_id": "SIM_42_MAIN:H56:tuning:o477:STEM",
        "knowledge_cutoff": 533,
        "purpose": "selection",
        "recipe_digest": null
      },
      {
        "event": "OUTCOME_ACCESS_AUTHORIZED",
        "fold_id": "SIM_42_MAIN:H56:tuning:o477:Social Sciences",
        "knowledge_cutoff": 533,
        "purpose": "selection",
        "recipe_digest": null
      }
    ]
  },
  "calibration_diagnostic_scoring": "NOT_RUN",
  "common_keys_sha256": "370c15fce8b095e52dd25e313ed76bf281cb10af4a3568f5e797ac1839e9ada3",
  "counts": {
    "ETS_paths": 12,
    "ML_paths": 12,
    "baseline_paths": 24,
    "common_keys_per_model": 504,
    "forecast_values": 2016,
    "models": 4,
    "tuning_fold_category_origins": 12
  },
  "final_model_promotion": "NOT_RUN",
  "final_test": "LOCKED",
  "final_test_metrics": "DEFERRED_FINAL_TEST_LOCKED",
  "finished_utc": "2026-11-18T16:56:15.079340+00:00",
  "n_effective": "UNKNOWN",
  "outcome_cutoffs": {
    "H28": 449,
    "H56": 533
  },
  "power": "NOT_ESTIMATED",
  "protocol_roles": {
    "H28": "PRIMARY",
    "H56": "SENSITIVITY_NOT_POOLED"
  },
  "provenance": "SYNTHETIC_CATEGORY_TARGET_NOT_REAL_OU_ACCURACY",
  "rankings": [
    {
      "mae": 13.161633428310235,
      "model": "HistGradientBoostingRegressor_fixed_seed42",
      "protocol": "H28",
      "rank": 1,
      "role": "DESCRIPTIVE_TUNING_ONLY_NO_PROMOTION"
    },
    {
      "mae": 14.630952380952381,
      "model": "seasonal_naive_7",
      "protocol": "H28",
      "rank": 2,
      "role": "DESCRIPTIVE_TUNING_ONLY_NO_PROMOTION"
    },
    {
      "mae": 17.6160938840286,
      "model": "ETS_ANN_SES_FIXED_ALPHA_0.2",
      "protocol": "H28",
      "rank": 3,
      "role": "DESCRIPTIVE_TUNING_ONLY_NO_PROMOTION"
    },
    {
      "mae": 24.88095238095238,
      "model": "naive",
      "protocol": "H28",
      "rank": 4,
      "role": "DESCRIPTIVE_TUNING_ONLY_NO_PROMOTION"
    },
    {
      "mae": 19.16928812438789,
      "model": "HistGradientBoostingRegressor_fixed_seed42",
      "protocol": "H56",
      "rank": 1,
      "role": "DESCRIPTIVE_TUNING_ONLY_NO_PROMOTION"
    },
    {
      "mae": 19.232202464240896,
      "model": "ETS_ANN_SES_FIXED_ALPHA_0.2",
      "protocol": "H56",
      "rank": 2,
      "role": "DESCRIPTIVE_TUNING_ONLY_NO_PROMOTION"
    },
    {
      "mae": 19.491071428571427,
      "model": "seasonal_naive_7",
      "protocol": "H56",
      "rank": 3,
      "role": "DESCRIPTIVE_TUNING_ONLY_NO_PROMOTION"
    },
    {
      "mae": 31.157738095238095,
      "model": "naive",
      "protocol": "H56",
      "rank": 4,
      "role": "DESCRIPTIVE_TUNING_ONLY_NO_PROMOTION"
    }
  ],
  "reference": "seasonal_naive_7",
  "runtime_seconds": 5.20327973899839,
  "runtime_versions": {
    "numpy": "1.26.4",
    "pandas": "2.3.3",
    "pyarrow": "25.0.1"
  },
  "semantic_sha256": "579d92f814e71b6814e24de899b16c84d3b5e8ccc2146abe9372d207b6f1ec22",
  "source_hashes": {
    "scripts/run_task206_evaluation.py": "3cbe0bb398a8814af2f476d90cacfc1cd1b77721803a8c4bb174a7d4a64b62fd",
    "src/evaluation/metrics.py": "666d029bc8683885b3202fa05215c2b6e43dde059f2c9a34061cf0bb70d84762",
    "tests/test_metrics.py": "af5e29bc5a87d088ce4c1d645b6464b43ee5c64e1474f1868f30c53fd532ef5d"
  },
  "started_utc": "2026-11-18T16:56:09.802328+00:00",
  "status": "EVALUATED_PENDING_REVIEW",
  "timestamp_display_policy": "PANDAS_UTC_JSON_SUB_MICROSECOND_TRUNCATION_ONLY;PROTOCOL_CUTOFF_UNCHANGED",
  "units": "registrations/category/day",
  "version": "TASK206-tuning-category-metrics-v1"
}
```
