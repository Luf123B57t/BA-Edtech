# TASK-203 — Forecasting baselines

Naive: yhat(o+h)=y(o). Seasonal Naive lag-7: yhat(o+h)=y(o-6+((h-1) mod 7)).
H28/H56 repeat observed last value/week at the original origin; no future actuals, fitting or event features.
2 published-domain aggregate series; target category_enrollments, registrations/category/day. SYNTHETIC inputs; predictions DERIVED_FROM_SYNTHETIC_HISTORY.
78 fixed fold/category rows ×2 baselines =156 metadata rows: 144 eligible prefixes, 0 ineligible, 12 test-locked/unverified prefixes.
Tuning-only: 24 forecast paths / 1008 predictions; no actual outcome arrays saved.
All non-tuning stages: NOT_SCORED_LOCKED_OR_DEFERRED, metadata/eligibility only; final-test prefixes and targets never read.
Tuning scoring NOT_RUN_OPTIONAL_TUNING_SCORING; no MAE/RMSE/MAPE, selection or superiority claim. No ledger unlock/freeze/calibration receipts.
Baselines need 1/7 contiguous observations; all prefix counts include days0..origin. TASK-201 feature cold-start28 exclusion does not apply to these feature-free baselines.
Missing/null/negative/fractional/duplicate/gap/cross-scenario histories fail; never impute zero. Unknown schedules are unused, not predictive inputs.
Observed-relative diagnostic NOT_RUN_OPTIONAL: no additional W/mask/maturity baseline evaluation; 45 undated remain upstream quarantine.
39 origin/protocol IDs are not independent replications. Classical/ML/common-metric comparison E-209..E-212 remains TASK-204..206; NFR-009 model-level remains DEFERRED beyond these baseline-specific invariance tests.
H28 K18/H56 K7,n_effective UNKNOWN,CALIBRATION_ELIGIBILITY NOT_ESTABLISHED; no intervals/coverage/external validity claim.
Q-004 rubric/submission PENDING; Q-011 ASSUMED; cloud/publication DEFERRED. TASK-204+ NOT_RUN.

## Output schema and deterministic manifest

```json
{
  "calendar_event_features_used": false,
  "final_test": "LOCKED",
  "observed": "NOT_RUN_OPTIONAL",
  "outcome_reads": 0,
  "runtime": {
    "numpy": "1.26.4",
    "pandas": "2.3.3",
    "pyarrow": "25.0.1"
  },
  "schema": {
    "as_of_utc": "datetime64[ns, UTC]",
    "date": "datetime64[ns]",
    "horizon": "int64",
    "horizon_day": "int64",
    "model": "string",
    "origin": "int64",
    "origin_date": "datetime64[ns]",
    "prediction": "int64",
    "published_domain": "string",
    "scenario_id": "string"
  },
  "scoring": "NOT_RUN_OPTIONAL_TUNING_SCORING",
  "semantic_target_read_max_index": 927,
  "source_hashes": {
    "data/features/category-enrollment.parquet": "464d1ff32a77dc72eda380112f2f68eea478aab0ea07a0cfd773f9e5705d53ab",
    "reports/backtest-manifest.json": "6c5c0631c348ef7687b2799e9ae754c815c447a2abcc809418d74218f9291409",
    "reports/features-manifest.json": "9f9f7da617c769a02035460287c0182a95309cf4255d8e41fbb032a857022e88",
    "src/evaluation/splits.py": "e1df01894b929c2ccc864d7b05306002124036696bd91953a2607e454434e918",
    "src/models/baselines.py": "5fb2fcab87a55f22425d501fe50206662f464d24186139eb2c03a9af4ea80a3a"
  },
  "version": "TASK203-category-baselines-v1"
}
```

Transport has typed rows + schema + metadata (version,history_rows,history_max_actual_date,future_actuals_used=false,calendar_event_features_used=false). Same-runtime deterministic JSON/SHA-256; no clock/random seed required.

## Fixed fold / baseline evidence

| Fold ID | Model | Target indices | History rows | Prefix eligible | Status / reason | Forecast transport SHA-256 |
|---|---|---|---|---|---|---|
| SIM_42_MAIN:H28:tuning:o365:STEM | naive | 366..393 | 366 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | 519bca5dc7a39c713c0387764813333ded81e470852bb8cbedfa842eb6457c4e |
| SIM_42_MAIN:H28:tuning:o365:STEM | seasonal_naive_7 | 366..393 | 366 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | 9adb9f3528f88057fcc5ef8e626d8717ba200f19d00f15a3cdec4b65c3d620e5 |
| SIM_42_MAIN:H28:tuning:o365:Social Sciences | naive | 366..393 | 366 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | ea60f73d2c7290f5523cbc74a3f13c574811e01ca4e602f37c885ac8887f2268 |
| SIM_42_MAIN:H28:tuning:o365:Social Sciences | seasonal_naive_7 | 366..393 | 366 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | 10559c470f2e983c762f60e92282a57f85d9347a053f5dc0548afba03cd6585b |
| SIM_42_MAIN:H28:tuning:o393:STEM | naive | 394..421 | 394 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | a4ddfcf9714e9ac60b384778798e6dc6914837b5806f039698cad0ae8b6582bb |
| SIM_42_MAIN:H28:tuning:o393:STEM | seasonal_naive_7 | 394..421 | 394 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | d88e158610b4c649495727bab228a47cf23aa933f50d7074ae83dcb9d0ff3530 |
| SIM_42_MAIN:H28:tuning:o393:Social Sciences | naive | 394..421 | 394 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | fdf0b0fb6502a102c438fda8732b803ffa60565d31994898e739e1459bb99c25 |
| SIM_42_MAIN:H28:tuning:o393:Social Sciences | seasonal_naive_7 | 394..421 | 394 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | bb7169a9cd9e7fcf2253b905517177222525a22cff40c610d05b6336c9c2b05e |
| SIM_42_MAIN:H28:tuning:o421:STEM | naive | 422..449 | 422 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | a96200e4db57dd1d752c53ca7975a678775f1e11a298188aecaa91008abfcaa2 |
| SIM_42_MAIN:H28:tuning:o421:STEM | seasonal_naive_7 | 422..449 | 422 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | 2d0704caba91fb20539c6cf4d7fb7bbb55f9d59657f4bea531409678e743613a |
| SIM_42_MAIN:H28:tuning:o421:Social Sciences | naive | 422..449 | 422 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | 4f06625f1cdef9a707fb9e3bcbe28938b848c87a0aaa02fac3a0915e245f0615 |
| SIM_42_MAIN:H28:tuning:o421:Social Sciences | seasonal_naive_7 | 422..449 | 422 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | aed575b1dd27d6ba384e7413f5ed51d6073d621a4d72fa3b55cd543fdc43ba75 |
| SIM_42_MAIN:H28:calibration:o449:STEM | naive | 450..477 | 450 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o449:STEM | seasonal_naive_7 | 450..477 | 450 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o449:Social Sciences | naive | 450..477 | 450 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o449:Social Sciences | seasonal_naive_7 | 450..477 | 450 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o477:STEM | naive | 478..505 | 478 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o477:STEM | seasonal_naive_7 | 478..505 | 478 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o477:Social Sciences | naive | 478..505 | 478 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o477:Social Sciences | seasonal_naive_7 | 478..505 | 478 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o505:STEM | naive | 506..533 | 506 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o505:STEM | seasonal_naive_7 | 506..533 | 506 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o505:Social Sciences | naive | 506..533 | 506 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o505:Social Sciences | seasonal_naive_7 | 506..533 | 506 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o533:STEM | naive | 534..561 | 534 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o533:STEM | seasonal_naive_7 | 534..561 | 534 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o533:Social Sciences | naive | 534..561 | 534 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o533:Social Sciences | seasonal_naive_7 | 534..561 | 534 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o561:STEM | naive | 562..589 | 562 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o561:STEM | seasonal_naive_7 | 562..589 | 562 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o561:Social Sciences | naive | 562..589 | 562 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o561:Social Sciences | seasonal_naive_7 | 562..589 | 562 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o589:STEM | naive | 590..617 | 590 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o589:STEM | seasonal_naive_7 | 590..617 | 590 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o589:Social Sciences | naive | 590..617 | 590 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o589:Social Sciences | seasonal_naive_7 | 590..617 | 590 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o617:STEM | naive | 618..645 | 618 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o617:STEM | seasonal_naive_7 | 618..645 | 618 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o617:Social Sciences | naive | 618..645 | 618 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o617:Social Sciences | seasonal_naive_7 | 618..645 | 618 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o645:STEM | naive | 646..673 | 646 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o645:STEM | seasonal_naive_7 | 646..673 | 646 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o645:Social Sciences | naive | 646..673 | 646 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o645:Social Sciences | seasonal_naive_7 | 646..673 | 646 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o673:STEM | naive | 674..701 | 674 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o673:STEM | seasonal_naive_7 | 674..701 | 674 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o673:Social Sciences | naive | 674..701 | 674 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o673:Social Sciences | seasonal_naive_7 | 674..701 | 674 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o701:STEM | naive | 702..729 | 702 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o701:STEM | seasonal_naive_7 | 702..729 | 702 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o701:Social Sciences | naive | 702..729 | 702 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o701:Social Sciences | seasonal_naive_7 | 702..729 | 702 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o729:STEM | naive | 730..757 | 730 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o729:STEM | seasonal_naive_7 | 730..757 | 730 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o729:Social Sciences | naive | 730..757 | 730 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o729:Social Sciences | seasonal_naive_7 | 730..757 | 730 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o757:STEM | naive | 758..785 | 758 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o757:STEM | seasonal_naive_7 | 758..785 | 758 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o757:Social Sciences | naive | 758..785 | 758 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o757:Social Sciences | seasonal_naive_7 | 758..785 | 758 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o785:STEM | naive | 786..813 | 786 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o785:STEM | seasonal_naive_7 | 786..813 | 786 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o785:Social Sciences | naive | 786..813 | 786 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o785:Social Sciences | seasonal_naive_7 | 786..813 | 786 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o813:STEM | naive | 814..841 | 814 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o813:STEM | seasonal_naive_7 | 814..841 | 814 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o813:Social Sciences | naive | 814..841 | 814 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o813:Social Sciences | seasonal_naive_7 | 814..841 | 814 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o841:STEM | naive | 842..869 | 842 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o841:STEM | seasonal_naive_7 | 842..869 | 842 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o841:Social Sciences | naive | 842..869 | 842 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o841:Social Sciences | seasonal_naive_7 | 842..869 | 842 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o869:STEM | naive | 870..897 | 870 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o869:STEM | seasonal_naive_7 | 870..897 | 870 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o869:Social Sciences | naive | 870..897 | 870 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o869:Social Sciences | seasonal_naive_7 | 870..897 | 870 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o897:STEM | naive | 898..925 | 898 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o897:STEM | seasonal_naive_7 | 898..925 | 898 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o897:Social Sciences | naive | 898..925 | 898 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o897:Social Sciences | seasonal_naive_7 | 898..925 | 898 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o925:STEM | naive | 926..953 | 926 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o925:STEM | seasonal_naive_7 | 926..953 | 926 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o925:Social Sciences | naive | 926..953 | 926 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:calibration:o925:Social Sciences | seasonal_naive_7 | 926..953 | 926 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:diagnostic:o871:STEM | naive | 872..899 | 872 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:diagnostic:o871:STEM | seasonal_naive_7 | 872..899 | 872 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:diagnostic:o871:Social Sciences | naive | 872..899 | 872 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:diagnostic:o871:Social Sciences | seasonal_naive_7 | 872..899 | 872 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:diagnostic:o899:STEM | naive | 900..927 | 900 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:diagnostic:o899:STEM | seasonal_naive_7 | 900..927 | 900 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:diagnostic:o899:Social Sciences | naive | 900..927 | 900 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:diagnostic:o899:Social Sciences | seasonal_naive_7 | 900..927 | 900 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:diagnostic:o927:STEM | naive | 928..955 | 928 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:diagnostic:o927:STEM | seasonal_naive_7 | 928..955 | 928 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:diagnostic:o927:Social Sciences | naive | 928..955 | 928 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:diagnostic:o927:Social Sciences | seasonal_naive_7 | 928..955 | 928 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H28:test:o955:STEM | naive | 956..983 | None | None | NOT_SCORED_LOCKED_OR_DEFERRED FINAL_TEST_LOCKED |  |
| SIM_42_MAIN:H28:test:o955:STEM | seasonal_naive_7 | 956..983 | None | None | NOT_SCORED_LOCKED_OR_DEFERRED FINAL_TEST_LOCKED |  |
| SIM_42_MAIN:H28:test:o955:Social Sciences | naive | 956..983 | None | None | NOT_SCORED_LOCKED_OR_DEFERRED FINAL_TEST_LOCKED |  |
| SIM_42_MAIN:H28:test:o955:Social Sciences | seasonal_naive_7 | 956..983 | None | None | NOT_SCORED_LOCKED_OR_DEFERRED FINAL_TEST_LOCKED |  |
| SIM_42_MAIN:H28:test:o983:STEM | naive | 984..1011 | None | None | NOT_SCORED_LOCKED_OR_DEFERRED FINAL_TEST_LOCKED |  |
| SIM_42_MAIN:H28:test:o983:STEM | seasonal_naive_7 | 984..1011 | None | None | NOT_SCORED_LOCKED_OR_DEFERRED FINAL_TEST_LOCKED |  |
| SIM_42_MAIN:H28:test:o983:Social Sciences | naive | 984..1011 | None | None | NOT_SCORED_LOCKED_OR_DEFERRED FINAL_TEST_LOCKED |  |
| SIM_42_MAIN:H28:test:o983:Social Sciences | seasonal_naive_7 | 984..1011 | None | None | NOT_SCORED_LOCKED_OR_DEFERRED FINAL_TEST_LOCKED |  |
| SIM_42_MAIN:H56:tuning:o365:STEM | naive | 366..421 | 366 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | 6a9f248a50c013f7c54f02ab577288eac19bd49d66317a552cf5f83c058a2c13 |
| SIM_42_MAIN:H56:tuning:o365:STEM | seasonal_naive_7 | 366..421 | 366 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | e3ae0a0b36996a9a976577022a5d35986504444a3d822ad310c299f98514f047 |
| SIM_42_MAIN:H56:tuning:o365:Social Sciences | naive | 366..421 | 366 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | 85b09e42a1f6d9ad866eef67d9bb303b7999a6ef3cfd8cfb7a07823ec71b2649 |
| SIM_42_MAIN:H56:tuning:o365:Social Sciences | seasonal_naive_7 | 366..421 | 366 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | 72d70030248a72e1bd15197d9d3eb6952e31f072831b809f37ec1899cf6d643c |
| SIM_42_MAIN:H56:tuning:o421:STEM | naive | 422..477 | 422 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | 54f1944fb1939d8c511347a3821808492fd802516373ec6977d3590ee61cd642 |
| SIM_42_MAIN:H56:tuning:o421:STEM | seasonal_naive_7 | 422..477 | 422 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | d14c81d86f0b0322c38250c78f8607c6a9e8fc4cca3480ebda009bbaf389fc03 |
| SIM_42_MAIN:H56:tuning:o421:Social Sciences | naive | 422..477 | 422 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | 3cf631333eed49d7020eaa5a70d6b386be81dc0ee98d4ea988ddfad48b55b320 |
| SIM_42_MAIN:H56:tuning:o421:Social Sciences | seasonal_naive_7 | 422..477 | 422 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | c220216f50959dfe165c632b7253994864d7c290a5786160d21ea1d35918aead |
| SIM_42_MAIN:H56:tuning:o477:STEM | naive | 478..533 | 478 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | 8ef1efa20bb5840c7b59377dc64186331398220cb56596c34b2f56f2421da821 |
| SIM_42_MAIN:H56:tuning:o477:STEM | seasonal_naive_7 | 478..533 | 478 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | 2a3ee8c4680eda7a3a722683f61afc43ee5ee875bffffe4e4181f3f83644c25c |
| SIM_42_MAIN:H56:tuning:o477:Social Sciences | naive | 478..533 | 478 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | 2659e344645e146ba8baabe0c4c42bbe4e1b6c738a9d71df8e4676ebfadbe954 |
| SIM_42_MAIN:H56:tuning:o477:Social Sciences | seasonal_naive_7 | 478..533 | 478 | True | FORECAST_ONLY_TUNING_NOT_SCORED  | b0a7b3992525e6d431773f17ada88367f4fb0ebf78faf43ee64929ee0f737dc8 |
| SIM_42_MAIN:H56:calibration:o533:STEM | naive | 534..589 | 534 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o533:STEM | seasonal_naive_7 | 534..589 | 534 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o533:Social Sciences | naive | 534..589 | 534 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o533:Social Sciences | seasonal_naive_7 | 534..589 | 534 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o589:STEM | naive | 590..645 | 590 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o589:STEM | seasonal_naive_7 | 590..645 | 590 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o589:Social Sciences | naive | 590..645 | 590 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o589:Social Sciences | seasonal_naive_7 | 590..645 | 590 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o645:STEM | naive | 646..701 | 646 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o645:STEM | seasonal_naive_7 | 646..701 | 646 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o645:Social Sciences | naive | 646..701 | 646 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o645:Social Sciences | seasonal_naive_7 | 646..701 | 646 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o701:STEM | naive | 702..757 | 702 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o701:STEM | seasonal_naive_7 | 702..757 | 702 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o701:Social Sciences | naive | 702..757 | 702 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o701:Social Sciences | seasonal_naive_7 | 702..757 | 702 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o757:STEM | naive | 758..813 | 758 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o757:STEM | seasonal_naive_7 | 758..813 | 758 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o757:Social Sciences | naive | 758..813 | 758 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o757:Social Sciences | seasonal_naive_7 | 758..813 | 758 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o813:STEM | naive | 814..869 | 814 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o813:STEM | seasonal_naive_7 | 814..869 | 814 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o813:Social Sciences | naive | 814..869 | 814 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o813:Social Sciences | seasonal_naive_7 | 814..869 | 814 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o869:STEM | naive | 870..925 | 870 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o869:STEM | seasonal_naive_7 | 870..925 | 870 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o869:Social Sciences | naive | 870..925 | 870 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:calibration:o869:Social Sciences | seasonal_naive_7 | 870..925 | 870 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:diagnostic:o843:STEM | naive | 844..899 | 844 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:diagnostic:o843:STEM | seasonal_naive_7 | 844..899 | 844 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:diagnostic:o843:Social Sciences | naive | 844..899 | 844 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:diagnostic:o843:Social Sciences | seasonal_naive_7 | 844..899 | 844 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:diagnostic:o899:STEM | naive | 900..955 | 900 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:diagnostic:o899:STEM | seasonal_naive_7 | 900..955 | 900 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:diagnostic:o899:Social Sciences | naive | 900..955 | 900 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:diagnostic:o899:Social Sciences | seasonal_naive_7 | 900..955 | 900 | True | NOT_SCORED_LOCKED_OR_DEFERRED  |  |
| SIM_42_MAIN:H56:test:o955:STEM | naive | 956..1011 | None | None | NOT_SCORED_LOCKED_OR_DEFERRED FINAL_TEST_LOCKED |  |
| SIM_42_MAIN:H56:test:o955:STEM | seasonal_naive_7 | 956..1011 | None | None | NOT_SCORED_LOCKED_OR_DEFERRED FINAL_TEST_LOCKED |  |
| SIM_42_MAIN:H56:test:o955:Social Sciences | naive | 956..1011 | None | None | NOT_SCORED_LOCKED_OR_DEFERRED FINAL_TEST_LOCKED |  |
| SIM_42_MAIN:H56:test:o955:Social Sciences | seasonal_naive_7 | 956..1011 | None | None | NOT_SCORED_LOCKED_OR_DEFERRED FINAL_TEST_LOCKED |  |

## Actual verification — TASK-203

**PASS — TASK-203 DONE; STOP_AFTER_TASK_203.** Full final source suite:95 distinct collected/95 PASS/0 FAIL/0 ERROR/0 SKIP; exit0,pytest10.19s/runner11.971s. Start `2026-11-18T09:38:01.103327+00:00`,finish `2026-11-18T09:38:13.074885+00:00`. Không source/test changes sau full PASS.

Phase A: [TASK-202 closure](task202-verification-closure.md)59/59 PASS, deterministic approved JSON semantics/bytes MATCH,57 protected paths MATCH. Không sửa splitter hoặc approved manifest.

| Test group | Distinct PASS cases |
|---|---|
| `test_hand_calculated_multistep` | 10 |
| `test_weekly_periodicity_and_full_output_contract` | 1 |
| `test_start_of_series_minimum_history` | 4 |
| `test_future_and_other_category_poison_invariance` | 24 |
| `test_each_category_uses_own_origin_and_week` | 2 |
| `test_invalid_histories_fail_without_imputation` | 28 |
| `test_invalid_horizons` | 5 |
| `test_invalid_api_contract` | 4 |
| `test_invalid_real_fold_prefix` | 5 |
| `test_final_test_blocked_before_data_access` | 3 |
| `test_invalid_frozen_fold_or_stage` | 4 |
| `test_unknown_schedule_unused_and_no_diagnostic_features` | 1 |
| `test_actual_fold_eligibility_schema_and_no_outcome_access` | 1 |
| `test_missing_history_only_excludes_affected_scope` | 1 |
| `test_pipeline_replay_transport_and_report_bytes_integrity` | 1 |
| `test_source_pin_tampering_rejected_before_loading` | 1 |

Isolated project `/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task203-fi2vktnm/project`:14 necessary source/input copies read-only, dependencies Python3.12.6/pytest9.1.1/pandas2.3.3/numpy1.26.4/pyarrow25.0.1. Không suite M1/TASK-201 hoặc generator rerun. Temporary negative fixtures không thay inputs.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH='/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task203-fi2vktnm/project' python3 -B -m pytest -q -p no:cacheprovider tests/test_baselines.py --basetemp '/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task203-fi2vktnm/pytest-b' --junitxml '/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task203-fi2vktnm/phase-b.xml'
```

Workspace CLI thực chạy exit0:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m src.models.baselines --root .
```

Result156fold/model rows,144 eligible non-test prefixes/0 ineligible/12 locked test prefixes;24 tuning forecast paths/1008 prediction rows. Per model:6 H28 paths/168 daily predictions +6 H56 paths/336 predictions.10 output columns;both models use identical scenario/category/origin/horizon/date keys. Input2,192×14/62,247 remains upstream approved snapshot,verified current SHA (không tính lại held-out target total). Calibration/diagnostic metadata only; unknown future schedules unused because no schedule-derived features. No label scoring/model selection/calibration/residual estimation.

Two temp runs MATCH all predictions/schema/provenance/metadata/transport hashes and generated report bytes; main generated report MATCH same bytes before this execution appendix. Generated-body SHA-256 `0ba4acb764d8232dcf6052183814f4e8db58b8f7aa01112c5eb050ec6d57b7fd`. Appended evidence is not part of deterministic generator output. No wall clock in generated content.

| Artifact | SHA-256 |
|---|---|
| src/models/baselines.py | `5fb2fcab87a55f22425d501fe50206662f464d24186139eb2c03a9af4ea80a3a` |
| tests/test_baselines.py | `0975cd2a42de53dd47bf57e920cf04ed747760787d1211d365ddf90b756a75e2` |
| category-enrollment.parquet (unchanged) | `464d1ff32a77dc72eda380112f2f68eea478aab0ea07a0cfd773f9e5705d53ab` |
| backtest-manifest.json (unchanged) | `6c5c0631c348ef7687b2799e9ae754c815c447a2abcc809418d74218f9291409` |

**58/58 protected paths MATCH** at `2026-11-18T09:38:39.939795+00:00`:57 pre-turn raw/PDF/frozen/M1/TASK-201/TASK-202 paths +new closure pinned before phase B. Full baseline hashes in closure; new closure SHA `9cc13f1e70003f979c518b2702f10429ccd32fc173caf4cf4cf926ed400e4143`. Current before/after proof only; HISTORICAL_NOT_VERIFIED remains. Git diff/check/stat NOT_AVAILABLE_NO_GIT_WORKTREE,no git init. PyArrow sysctl warnings nonfatal;all execution commands exit0.

Baseline-specific prediction invariance PASS for both horizons/categories against future and other-category numeric/NaN/text poison. NFR-009 full model-level remains DEFERRED;classical/ML,common model comparisons E-209..E-212,n_effective,real calibration/intervals and final-test evaluation are NOT_RUN. FR-036/NFR-008 component evidence added,whole downstream acceptance not asserted. Q-004 rubric/submission PENDING,Q-011 ASSUMED,cloud/publication DEFERRED. TASK-204 TODO/NOT_RUN. **STOP_AFTER_TASK_203.**

Một assertion trong helper thu evidence ban đầu đếm cả pytest symlink `current` như thư mục replay thứ hai; sửa helper dùng resolved unique paths,không sửa source/tests hoặc chạy lại suite. Main/replay bytes đã MATCH; không product failure.
