# TASK-207 closure — provenance/as-of verification scope

ADR-023 authorizes fixes and independent chronological verification. Existing v1calibration statistics below remain evidence of retrospective computation;they do not prove physical chronological label-access ordering. Context-v2 and closure receipt will establish the corrected as-of execution,or leave mandatorycriteria NOT_VERIFIED. [Closure verification](task207-closure/verification.json) and [M2 pre-test review](m2-review.md) contain actual gated outcomes after execution. This metadata is fixed before the context-v2 snapshot;no claims of unseen tests having passed.

Scientific method/params/A025 thresholds unchanged. H28K18,n_eff approximately4.389..16.827/H56K7UNKNOWN;3/2diagnostic originblocks,independence/crediblecoverageCI notestablished. AllEXPLORATORY remainsvalid and cannot certify90%coverage. E215finaltestDEFERRED;no final-test execution underthisprompt.

## Prior actual evidence (unchanged)

# TASK-207 — Actual calibration feasibility (current)

**Non-test residual/diagnostic executionPASS;E215PARTIAL/whole acceptance pending;all actual interval scopesEXPLORATORY.** Current evidence supersedes geometry-only statements in the historical TASK202section retained below. [Modelcard](model-card.md),[actual scopes/residuals](task207-intervals.json),[recipe](task207-recipe.json),[verification](task207-verification.json).

| Protocol | Aggregate targets | Daily/week-position scopes | K | n_eff range | n_eff>=10 | Diagnosis |
|---|---|---:|---:|---|---:|---|
| H28 |STEM/SocialSciences/ALL_DOMAINS|96|18|4.388947…16.826704|48/96|K count passes;independence/credible CI not established;EXPLORATORY|
| H56 |STEM/SocialSciences/ALL_DOMAINS|192|7|UNKNOWN|0/192|FailsK>=12;EXPLORATORY|

3072actual signed calibration residuals/672diagnostic intervals. Aggregate/week errors verified as actual sum errors,not summed marginalbands. Source forecast recipe unchanged;no retrain/testscoring. Each scope remainsoneaggregate target/one observation per origin,not18×28independent samples. H28diagnostic3origins use15/16/17mature calibration blocks;H56diagnostic2origins use5/6. Shared82calendar label days/calibration-diagnostic overlap disclosed,notindependent holdout;protocolsneverpool.

Per-scope empirical diagnostic coverage/meanwidth in machine result and modelcard;95%CI null/NOT_ESTIMABLE_INSUFFICIENT_ORIGIN_BLOCKS. High descriptivecoverage is not nominal90%certification. Calibration in-sample coverage labeled separately;independence not inferred from n_effheuristic. H56finite-sample90%rank8>K7 uses empiricalhigher fallback EXPLORATORY. Defaultpoint availability preserved,strictopt-in409fixturesPASS. Final-test coverage/width/metrics NOT_RUN/DEFERRED_FINAL_TEST_LOCKED;2H28/1H56testblocks cannotprovide robustcoverageCI. No statisticalgate relaxation or new data/origins.

Final-test obligation kept in gated TASK208afterTASK207pre-testpackage and separateexplicitapproval. TASK207PARTIAL/E214PASS/E215PARTIAL;TASK208TODO. STOP_BEFORE_FINAL_TEST_UNLOCK.

## Historical TASK-202 geometry-only evidence

# TASK-202 — Calibration feasibility

Geometry only. No model/residual evidence; n_effective=UNKNOWN, CALIBRATION_ELIGIBILITY=NOT_ESTABLISHED.

| H | Aggregate category | K candidates | Candidate daily keys | Candidate week windows | K>=12 | n_effective>=10 | Status |
|---|---|---|---|---|---|---|---|
| 28 | STEM | 18 | 504 | 72 | PASS_CANDIDATE_COUNT_ONLY | UNKNOWN | NOT_ESTABLISHED |
| 28 | Social Sciences | 18 | 504 | 72 | PASS_CANDIDATE_COUNT_ONLY | UNKNOWN | NOT_ESTABLISHED |
| 56 | STEM | 7 | 392 | 56 | FAIL_INSUFFICIENT_CANDIDATES | UNKNOWN | NOT_ESTABLISHED |
| 56 | Social Sciences | 7 | 392 | 56 | FAIL_INSUFFICIENT_CANDIDATES | UNKNOWN | NOT_ESTABLISHED |

K18 H28 is candidate geometry, not independence or calibration certification. H56 K7 fails the minimum12; no extra origins added.
scope_type=aggregate_series. STEM4/Social Sciences3 contributors are metadata, not independent courses. Cross-course pool>=5 rule is not applied to aggregate targets.
Category/week calibration needs actual aggregate forecast errors at the same origin/window; never sum marginal prediction intervals. Week/horizon/category rows do not multiply K.
Dependence diagnostics and n_effective estimation require predeclared model residuals: NOT_RUN_DEFER_TO_MODEL_TASKS. n_raw_residuals/empirical coverage/width are unknown, not fake zero measurements.
H28 has2 final-test blocks; H56 has1. power=NOT_ESTIMATED; final-test coverage CI=NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS. No robust superiority/coverage claim.
2014 OULAD remains post-freeze sensitivity, not blinded holdout; no re-audit/refit. TASK-203 NOT_RUN. STOP_AFTER_TASK_202.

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

## Candidate counts không phải observed residual sample size

H28:18candidates/category,horizon28→504candidateforecastkeys/category hoặc18/horizonstep;4weeklywindows/origin→72weekwindows nhưngK vẫn18. H56:7candidates×56→392keys/category,8weeklywindows/origin→56weekwindows nhưngK vẫn7. Hai category cùngorigin làjointdependencecluster, không cộngK thành36/14. `n_raw_residuals=null`, `n_effective=null/UNKNOWN`: chưa residualmodel thực để ước lượng theoA-025.

H28K-gatePASS_CANDIDATE_COUNT_ONLY;H56K-gateFAIL_INSUFFICIENT_CANDIDATES là kết quả geometry đúng yêu cầu, không phảiTASK202testFAIL. `CALIBRATION_ELIGIBILITY=NOT_ESTABLISHED` cả4category/horizon scopes. Singleaggregatecategory vàaggregate-week dùng aggregate residual thật;3/4modulecontributors không đủ/không cần trở thành>=5cross-coursepool. Không chọnpool/metric/bucket sau xemtest để đạtngưỡng.

FE-CAT-01 temporal/eligibilitypolicy đã thíchnghi; lựa chọnmetric thaymacro-course cũ vẫn **NEEDS_CATEGORY_ADAPTATION_TASK_206**, chưa tự chốtmetric mới. FE-CAT-02 staffing/course vẫndeferred. Chỉ2H28testblocks/1H56block,3tuningorigins không có robustness/powerclaims; CIstatusNOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS.
