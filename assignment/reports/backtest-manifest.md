# TASK-202 — Temporal backtest manifest

Design/feature-prefix verification only; no model fit, predictions, scores or residuals.
Fixed A-008 schedule; 2 aggregate category series, 78 fold/category rows and 39 origin/protocol blocks.
Actual semantic target reads stop at t=927; final test remains LOCKED. No held-out actuals dumped.

| H | Stage | Category | Origin/date | Train labels | Ready train rows | Target indices/dates | Status / exclusions |
|---|---|---|---|---|---|---|---|
| 28 | tuning | STEM | 365/2024-12-31 | 0..365 | 338 | 366..393 / 2025-01-01..2025-01-28 | ELIGIBLE_PREFIX_ONLY |
| 28 | tuning | Social Sciences | 365/2024-12-31 | 0..365 | 338 | 366..393 / 2025-01-01..2025-01-28 | ELIGIBLE_PREFIX_ONLY |
| 28 | tuning | STEM | 393/2025-01-28 | 0..393 | 366 | 394..421 / 2025-01-29..2025-02-25 | ELIGIBLE_PREFIX_ONLY |
| 28 | tuning | Social Sciences | 393/2025-01-28 | 0..393 | 366 | 394..421 / 2025-01-29..2025-02-25 | ELIGIBLE_PREFIX_ONLY |
| 28 | tuning | STEM | 421/2025-02-25 | 0..421 | 394 | 422..449 / 2025-02-26..2025-03-25 | ELIGIBLE_PREFIX_ONLY |
| 28 | tuning | Social Sciences | 421/2025-02-25 | 0..421 | 394 | 422..449 / 2025-02-26..2025-03-25 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 449/2025-03-25 | 0..449 | 422 | 450..477 / 2025-03-26..2025-04-22 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 449/2025-03-25 | 0..449 | 422 | 450..477 / 2025-03-26..2025-04-22 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 477/2025-04-22 | 0..477 | 450 | 478..505 / 2025-04-23..2025-05-20 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 477/2025-04-22 | 0..477 | 450 | 478..505 / 2025-04-23..2025-05-20 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 505/2025-05-20 | 0..505 | 478 | 506..533 / 2025-05-21..2025-06-17 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 505/2025-05-20 | 0..505 | 478 | 506..533 / 2025-05-21..2025-06-17 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 533/2025-06-17 | 0..533 | 506 | 534..561 / 2025-06-18..2025-07-15 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 533/2025-06-17 | 0..533 | 506 | 534..561 / 2025-06-18..2025-07-15 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 561/2025-07-15 | 0..561 | 534 | 562..589 / 2025-07-16..2025-08-12 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 561/2025-07-15 | 0..561 | 534 | 562..589 / 2025-07-16..2025-08-12 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 589/2025-08-12 | 0..589 | 562 | 590..617 / 2025-08-13..2025-09-09 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 589/2025-08-12 | 0..589 | 562 | 590..617 / 2025-08-13..2025-09-09 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 617/2025-09-09 | 0..617 | 590 | 618..645 / 2025-09-10..2025-10-07 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 617/2025-09-09 | 0..617 | 590 | 618..645 / 2025-09-10..2025-10-07 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 645/2025-10-07 | 0..645 | 618 | 646..673 / 2025-10-08..2025-11-04 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 645/2025-10-07 | 0..645 | 618 | 646..673 / 2025-10-08..2025-11-04 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 673/2025-11-04 | 0..673 | 646 | 674..701 / 2025-11-05..2025-12-02 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 673/2025-11-04 | 0..673 | 646 | 674..701 / 2025-11-05..2025-12-02 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 701/2025-12-02 | 0..701 | 674 | 702..729 / 2025-12-03..2025-12-30 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 701/2025-12-02 | 0..701 | 674 | 702..729 / 2025-12-03..2025-12-30 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 729/2025-12-30 | 0..729 | 702 | 730..757 / 2025-12-31..2026-01-27 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 729/2025-12-30 | 0..729 | 702 | 730..757 / 2025-12-31..2026-01-27 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 757/2026-01-27 | 0..757 | 730 | 758..785 / 2026-01-28..2026-02-24 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 757/2026-01-27 | 0..757 | 730 | 758..785 / 2026-01-28..2026-02-24 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 785/2026-02-24 | 0..785 | 758 | 786..813 / 2026-02-25..2026-03-24 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 785/2026-02-24 | 0..785 | 758 | 786..813 / 2026-02-25..2026-03-24 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 813/2026-03-24 | 0..813 | 786 | 814..841 / 2026-03-25..2026-04-21 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 813/2026-03-24 | 0..813 | 786 | 814..841 / 2026-03-25..2026-04-21 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 841/2026-04-21 | 0..841 | 814 | 842..869 / 2026-04-22..2026-05-19 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 841/2026-04-21 | 0..841 | 814 | 842..869 / 2026-04-22..2026-05-19 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 869/2026-05-19 | 0..869 | 842 | 870..897 / 2026-05-20..2026-06-16 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 869/2026-05-19 | 0..869 | 842 | 870..897 / 2026-05-20..2026-06-16 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 897/2026-06-16 | 0..897 | 870 | 898..925 / 2026-06-17..2026-07-14 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 897/2026-06-16 | 0..897 | 870 | 898..925 / 2026-06-17..2026-07-14 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | STEM | 925/2026-07-14 | 0..925 | 898 | 926..953 / 2026-07-15..2026-08-11 | ELIGIBLE_PREFIX_ONLY |
| 28 | calibration | Social Sciences | 925/2026-07-14 | 0..925 | 898 | 926..953 / 2026-07-15..2026-08-11 | ELIGIBLE_PREFIX_ONLY |
| 28 | diagnostic | STEM | 871/2026-05-21 | 0..871 | 844 | 872..899 / 2026-05-22..2026-06-18 | ELIGIBLE_PREFIX_ONLY |
| 28 | diagnostic | Social Sciences | 871/2026-05-21 | 0..871 | 844 | 872..899 / 2026-05-22..2026-06-18 | ELIGIBLE_PREFIX_ONLY |
| 28 | diagnostic | STEM | 899/2026-06-18 | 0..899 | 872 | 900..927 / 2026-06-19..2026-07-16 | ELIGIBLE_PREFIX_ONLY |
| 28 | diagnostic | Social Sciences | 899/2026-06-18 | 0..899 | 872 | 900..927 / 2026-06-19..2026-07-16 | ELIGIBLE_PREFIX_ONLY |
| 28 | diagnostic | STEM | 927/2026-07-16 | 0..927 | 900 | 928..955 / 2026-07-17..2026-08-13 | ELIGIBLE_PREFIX_ONLY |
| 28 | diagnostic | Social Sciences | 927/2026-07-16 | 0..927 | 900 | 928..955 / 2026-07-17..2026-08-13 | ELIGIBLE_PREFIX_ONLY |
| 28 | test | STEM | 955/2026-08-13 | 0..955 | None | 956..983 / 2026-08-14..2026-09-10 | FINAL_TEST_LOCKED |
| 28 | test | Social Sciences | 955/2026-08-13 | 0..955 | None | 956..983 / 2026-08-14..2026-09-10 | FINAL_TEST_LOCKED |
| 28 | test | STEM | 983/2026-09-10 | 0..983 | None | 984..1011 / 2026-09-11..2026-10-08 | FINAL_TEST_LOCKED |
| 28 | test | Social Sciences | 983/2026-09-10 | 0..983 | None | 984..1011 / 2026-09-11..2026-10-08 | FINAL_TEST_LOCKED |
| 56 | tuning | STEM | 365/2024-12-31 | 0..365 | 338 | 366..421 / 2025-01-01..2025-02-25 | ELIGIBLE_PREFIX_ONLY |
| 56 | tuning | Social Sciences | 365/2024-12-31 | 0..365 | 338 | 366..421 / 2025-01-01..2025-02-25 | ELIGIBLE_PREFIX_ONLY |
| 56 | tuning | STEM | 421/2025-02-25 | 0..421 | 394 | 422..477 / 2025-02-26..2025-04-22 | ELIGIBLE_PREFIX_ONLY |
| 56 | tuning | Social Sciences | 421/2025-02-25 | 0..421 | 394 | 422..477 / 2025-02-26..2025-04-22 | ELIGIBLE_PREFIX_ONLY |
| 56 | tuning | STEM | 477/2025-04-22 | 0..477 | 450 | 478..533 / 2025-04-23..2025-06-17 | ELIGIBLE_PREFIX_ONLY |
| 56 | tuning | Social Sciences | 477/2025-04-22 | 0..477 | 450 | 478..533 / 2025-04-23..2025-06-17 | ELIGIBLE_PREFIX_ONLY |
| 56 | calibration | STEM | 533/2025-06-17 | 0..533 | 506 | 534..589 / 2025-06-18..2025-08-12 | ELIGIBLE_PREFIX_ONLY |
| 56 | calibration | Social Sciences | 533/2025-06-17 | 0..533 | 506 | 534..589 / 2025-06-18..2025-08-12 | ELIGIBLE_PREFIX_ONLY |
| 56 | calibration | STEM | 589/2025-08-12 | 0..589 | 562 | 590..645 / 2025-08-13..2025-10-07 | ELIGIBLE_PREFIX_ONLY |
| 56 | calibration | Social Sciences | 589/2025-08-12 | 0..589 | 562 | 590..645 / 2025-08-13..2025-10-07 | ELIGIBLE_PREFIX_ONLY |
| 56 | calibration | STEM | 645/2025-10-07 | 0..645 | 618 | 646..701 / 2025-10-08..2025-12-02 | ELIGIBLE_PREFIX_ONLY |
| 56 | calibration | Social Sciences | 645/2025-10-07 | 0..645 | 618 | 646..701 / 2025-10-08..2025-12-02 | ELIGIBLE_PREFIX_ONLY |
| 56 | calibration | STEM | 701/2025-12-02 | 0..701 | 674 | 702..757 / 2025-12-03..2026-01-27 | ELIGIBLE_PREFIX_ONLY |
| 56 | calibration | Social Sciences | 701/2025-12-02 | 0..701 | 674 | 702..757 / 2025-12-03..2026-01-27 | ELIGIBLE_PREFIX_ONLY |
| 56 | calibration | STEM | 757/2026-01-27 | 0..757 | 730 | 758..813 / 2026-01-28..2026-03-24 | ELIGIBLE_PREFIX_ONLY |
| 56 | calibration | Social Sciences | 757/2026-01-27 | 0..757 | 730 | 758..813 / 2026-01-28..2026-03-24 | ELIGIBLE_PREFIX_ONLY |
| 56 | calibration | STEM | 813/2026-03-24 | 0..813 | 786 | 814..869 / 2026-03-25..2026-05-19 | ELIGIBLE_PREFIX_ONLY |
| 56 | calibration | Social Sciences | 813/2026-03-24 | 0..813 | 786 | 814..869 / 2026-03-25..2026-05-19 | ELIGIBLE_PREFIX_ONLY |
| 56 | calibration | STEM | 869/2026-05-19 | 0..869 | 842 | 870..925 / 2026-05-20..2026-07-14 | ELIGIBLE_PREFIX_ONLY |
| 56 | calibration | Social Sciences | 869/2026-05-19 | 0..869 | 842 | 870..925 / 2026-05-20..2026-07-14 | ELIGIBLE_PREFIX_ONLY |
| 56 | diagnostic | STEM | 843/2026-04-23 | 0..843 | 816 | 844..899 / 2026-04-24..2026-06-18 | ELIGIBLE_PREFIX_ONLY |
| 56 | diagnostic | Social Sciences | 843/2026-04-23 | 0..843 | 816 | 844..899 / 2026-04-24..2026-06-18 | ELIGIBLE_PREFIX_ONLY |
| 56 | diagnostic | STEM | 899/2026-06-18 | 0..899 | 872 | 900..955 / 2026-06-19..2026-08-13 | ELIGIBLE_PREFIX_ONLY |
| 56 | diagnostic | Social Sciences | 899/2026-06-18 | 0..899 | 872 | 900..955 / 2026-06-19..2026-08-13 | ELIGIBLE_PREFIX_ONLY |
| 56 | test | STEM | 955/2026-08-13 | 0..955 | None | 956..1011 / 2026-08-14..2026-10-08 | FINAL_TEST_LOCKED |
| 56 | test | Social Sciences | 955/2026-08-13 | 0..955 | None | 956..1011 / 2026-08-14..2026-10-08 | FINAL_TEST_LOCKED |

## Overlap and access order

Full symmetric overlap matrices and origin IDs are in [JSON](backtest-manifest.json). Categories are not extra temporal replications.
| H | Left origin | Right origin | Shared target days |
|---|---|---|---|
| H28 | H28:calibration:o869 | H28:diagnostic:o871 | 26 |
| H28 | H28:calibration:o897 | H28:diagnostic:o871 | 2 |
| H28 | H28:calibration:o897 | H28:diagnostic:o899 | 26 |
| H28 | H28:calibration:o925 | H28:diagnostic:o899 | 2 |
| H28 | H28:calibration:o925 | H28:diagnostic:o927 | 26 |
| H56 | H56:calibration:o813 | H56:diagnostic:o843 | 26 |
| H56 | H56:calibration:o869 | H56:diagnostic:o843 | 30 |
| H56 | H56:calibration:o869 | H56:diagnostic:o899 | 26 |

Calibration/diagnostic labels overlap82days in each protocol; no independent pooling. H28/H56 test windows share56days; never pool protocols.
Diagnostic origins use only calibration windows mature at that original origin, not all later residuals.
Expanding train labels<=origin; direct samples require t+h<=cutoff; embargo0. Cold-start28rows/category excluded; unknown schedules/missing labels are not zero-filled.
Origin983 refit may use first-test labels through983 only after explicit unlock, with frozen recipe; never retune using them.
FE-CAT-01 metrics remains NEEDS_CATEGORY_ADAPTATION for TASK-206. FE-CAT-02: no course staffing allocation/pooling from category forecast.
TASK-203 NOT_RUN/NOT_ALLOWED. STOP_AFTER_TASK_202.

## Actual execution — TASK-202

**PASS technical split/design scope —59distinct cases/59PASS,0FAIL/ERROR/SKIP/XFAIL/XPASS.** E-20621cases,E-21327cases,E-00910cases,+1deterministic pipeline case. Start2026-11-18T08:57:08.183544+00:00,finish2026-11-18T08:57:51.878301+00:00,pytest37.82s/runner43.692s,exit0. Finalsource hash `e1df01894b929c2ccc864d7b05306002124036696bd91953a2607e454434e918`; finaltest hash `f777ca2e6ac90a4eb0ec0378699974992c74aa153a4dda94c672d01bd17190ff`. M1/TASK-201suites không chạy lại.

Runner copy11neededsource/inputpaths vào temporaryproject,chmod0444; `PYTHONPATH` trỏ đúng temporaryproject, tests assertsource import thuộcproject đó. Các outputs/negativefixtures chỉ trongtmp_path; workspaceCLI chỉ tạo4reportartifacts mới. Python3.12.6,pytest9.1.1,pandas2.3.3,NumPy1.26.4,PyArrow25.0.1.3nonfatalCPU-cache sysctlwarnings củaPyArrow không ảnh hưởngexit0.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m pytest -q -p no:cacheprovider tests/test_splits.py --basetemp '/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task202-3j_xx539/pytest-work' --junitxml '/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task202-3j_xx539/initial.xml'
```

Lệnh trên thực chạy trong`/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task202-3j_xx539/project`, chỉ inputcopiesread-only; không dùngrootworkspace làm outputproject. Workspace tạo manifests bằng:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m src.evaluation.splits --root .
```

MainCLI exit0:78fold/categoryrows,39origin/protocolIDs,72eligiblefeature-prefixrows,6finaltestrowsLOCKED (geometryonly). H28categoryrows:tuning6/cal36/diag6/test4;H56:tuning6/cal14/diag4/test2. Không7moduleforecastseries hoặc78independentreplicates. MachineJSON SHA256 `6c5c0631c348ef7687b2799e9ae754c815c447a2abcc809418d74218f9291409`.

**51/51protectedSHA256MATCH** từbeforeTASK202 2026-11-18T08:43:53.317356+00:00 đếnafteractualrun 2026-11-18T09:00:49.532919+00:00; gồm frozenraw/derived/processed/config/generator/dictionary,M1 vàTASK201source/tests/category/manifest/report/closure.5allowedstatusdocs không nằm trongbyte-preservationclaim. Không coiđây làhistoricalproof trướcTASK201; closureHISTORICAL_NOT_VERIFIEDgiữ nguyên. GitdiffcheckNOT_AVAILABLE (workspace khôngGit); khônggitinit.

Modelpredictioninvariance,actualmodelrecipefreeze,residualdependence/n_effective,empiricalcoverage/intervals **NOT_RUN_DEFER_TO_MODEL_TASKS**. TASK-202DONE chỉsplit/feature/stubscope; TASK-203TODO/NOT_RUN/NOT_ALLOWED. Q-004_RUBRIC_PENDING/AC-NFR-001_SUBMISSION_PENDING giữ riêng; cloud/publicationDEFERRED. STOP_AFTER_TASK_202.

## Train support và direct-label semantics

`training_partition`/`fit_preprocessor` là supervisedone-step prefix cho recursiveforecast, không direct-H model training. Origin365 có366maturedlabels/category,28cold-start rows,338readytrainingrows; standard/identityfit chỉ338rows củađúngcategory/cutoff (13numeric+1train-onlydomainonehot), khôngfitallfuturefolds.

Direct-hsampledùngfeatureorigin t (historicalfeature rowdate=t+1), label t+h. `purge_direct_labels` phải áp trước directlabelassembly/transformfit của modeltask: t+h<=cutoff. Tạiorigin365,339candidateorigins27..365: h1eligible338/purge1;h28eligible311/purge28;h56eligible283/purge56. Không lấy338recursive-readyrows làm311direct-H28samples. Optionalembargo fixture7 làm H28eligible304; actualdesignembargo0, khôngtune hoặc đổiorigin. Actualdirectmodel/datasetassembly/fit thuộcTASK205, chưa thực hiện.

`mature_calibration_origins` tạiH28diagnostic871/899/927 lầnlượt15/16/17blocks;H56diag843/899 là5/6. Finaltest955có18H28hoặc7H56candidatewindowsmatured. Không dùng các residuals từorigins tươnglai dùofflineprocessingchạycalibration trước diagnostics.

Manifest chỉghiindexes/dates/counts/status/metadata; khôngheldouttarget arrays, predictions hoặcresiduals. [Protected hashes vàleakage evidence](leakage-audit.md#protected-sha-256-beforeafter) và[calibration feasibility](calibration-feasibility.md).
