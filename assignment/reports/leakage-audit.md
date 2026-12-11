# TASK-202 — Leakage audit

Scope: split/feature/preprocessor/access guard, not actual model predictions or residual calibration.
- Label maturity: actual training date<=origin; direct label t+h<=cutoff, purge pending labels. No random shuffle/future backfill.
- Fit per-fold eligible training rows only; standard and identity preprocessing from TASK-201, no global fit. Missing/unknown schedule rows excluded explicitly.
- Forecast calendar publication<=original origin; multi-step feature paths append stub predictions, never post-origin actuals.
- Final-test target column not read for design; semantic target I/O bounded<=927. Calendar metadata and byte hashes may cover the whole existing file; this is not blinded/OS-level secrecy.
- AccessLedger enforces tune->freeze->calibration->diagnostic->test unlock; protocol/receipt hashes and purpose checks prevent accidental selection reuse. Test receipts are synthetic fixtures; actual model receipt ledger NOT_RUN.
- Origin983 permits matured first-test history only after unlock and with unchanged recipe; final-test/reserve cannot select/tune.
- Target perturbation tests and deterministic stub path are E-009 feature-level evidence. Actual model prediction-invariance=NOT_RUN_DEFER_TO_MODEL_TASKS.
- Entity overlap1801 is inherited P0A, not re-audited. No student IDs/demographics/VLE joins. Synthetic same-scenario categories share a timeline, not independent histories.
- [Machine manifest](backtest-manifest.json) contains windows/counts/status, not held-out target values, predictions or residual arrays.
- Q-004_RUBRIC_PENDING / AC-NFR-001_SUBMISSION_PENDING unchanged; cloud/publication DEFERRED.
Actual pytest and SHA-256 evidence is appended only after execution; this generated design does not certify tests itself.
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

## Actual evidence scopes

| Evidence | Actual verification | Status | Deferred limit |
|---|---|---|---|
| E-206 / FR-033 |21cases:goldenschedule/targetboundaries;3SPEC_CONFLICTnegativefixtures; directh1/28/56purge/embargo; per-categorytrainonlystandard/identity/coldstart;missinglabelscope/unknownplans/calendarnegatives | PASS_SPLIT_FEATURE_SCOPE | Modelpipeline/directmodelassembly không thuộcTASK202 |
| E-213 / FR-040 |27cases:78rows/39originIDs; overlapmatrixH28/H56;7as-ofcalibrationchecks;4aggregategeometryscopes;stageorder/wrongpurpose/digestguards;defaulttestlock;refit983toyfixture;targetI/Obound | PASS_DESIGN_ACCESS_SCOPE | Actualfreeze/calibration/diagnostic/modelaccessreceiptsNOT_RUN |
| E-009 / NFR-009 component |10cases:6futurepoisonvariants(2horizons×large/NaN/text);3heldouttestpoisonvariants;no-modelclaimcheck. Earlierfoldrow,trainingX,train-onlytransformstate,stubrecipehash/configSHA vàH28/H56recursivefeaturepaths invariant | PASS_FEATURE_TRANSFORM_STUB_SCOPE | Actualmodelpredictioninvariance=NOT_RUN_DEFER_TO_MODEL_TASKS;wholeNFR009khôngPASS |
| Determinism |1integrationcase:2newtempoutputroots,all4reportartifactbytes identical;overwritefails;readonlyinputhashesunchanged | PASS | KhôngrerunTASK201generator/replay |

Finaltestlock làguard trongAPI/workflow, khôngOSsecurity: Parquetphysicallypresent vàpriorretrospectiveEDA đãexposedhistory. SHA đọc toàn bộbytes; predicate-pushedlabelread chỉ trảtarget<=927 cho design, không đọcsemanticallyheldoutactual để chọnmodel. Lịchđãbiết/candidatewindows làmetadata, khôngmodelresults.

PositiveAccessLedger tests dùngdigest của`fixture-recipe`/`fixture-calibration-declaration`/`fixture-diagnostic-declaration`. Origin983refit positivecase dùng in-memorylabel123 chofixture928..983 vàpoisontext sau983; **không actualheldoutlabels**, khôngimputation trongproduction, khôngrecipe/modelapproval giả. Mainpipelinekhông tạofreeze/residualreceipts hoặcunlocktest.

Entityoverlap1801/cross-yearcalibration làINHERITED_P0A, khôngnewIDaudits hoặcentity-independentclaim;noIDfeatures.2013-onlygeneratorprior/2014postfreeze sensitivity vàCCCfallback kế thừa, khôngretune. Calendar2024..2026/academic01-02,01-10 làsyntheticassumptions, khôngOUhistoricdates/causaleffects.

## Protected SHA-256 before/after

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
| `reports/business-understanding.md` | `aa3fbbdd608369f61eec132952c18fc80504e1360f3ff77170518ae62d124fe7` |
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
| `src/features/build.py` | `ac26e7fb3a657f267e3ab8e2fdd7bdfe816563ccac47123ebb898616dda746c1` |
| `tests/test_audit_snapshots.py` | `c634e4ef2a187e058c0cdc069a7c392d0c3aef6c5c80b2eff8bac755fab0cd2d` |
| `tests/test_clean.py` | `1c3d3bbae500f7e560d87bcb657e9f353cd6ef277aecb5079600ab59d8a595e2` |
| `tests/test_features.py` | `fa526ae59367242fb622892bfa7b2fd07e7f8dcc0bcd212ae559fffafa2906b5` |
| `tests/test_m1_postclean_verify.py` | `500c238d456423a5092219812c3f8fd8f05d6264b3f89c4e2c63935e7747685f` |
| `tests/test_simulation.py` | `e6ab0ad81c29543550bef8c651d79b1bceb21982cd7f116c6c30e67d938db595` |

51current-taskhashesMATCH,không thayclaimHISTORICAL_NOT_VERIFIED củaTASK201closure. Khôngdata/freeze/M1/TASK201artifactchanges. **STOP_AFTER_TASK_202.**

## Final scope/status validation

**PASS** 2026-11-18T09:06:33.374568+00:00:27activeMarkdown docs,469local links/anchors,0broken;whitespacePASS;dependencyDAGacyclic;29tasks13DONE/14TODO/2BLOCKED;68primaryrequirements33PASS/6BLOCKED/29PLANNED. NFR009wholePLANNED/modellevelDEFERRED, không nângPASS từstubchecks.51/51protectedSHA256MATCH. GitdiffcheckNOT_AVAILABLE_NO_GIT_WORKTREE.

Files mới6: `src/evaluation/splits.py`, `tests/test_splits.py`, `reports/backtest-manifest.md`, `reports/backtest-manifest.json`, `reports/calibration-feasibility.md`, `reports/leakage-audit.md`. Files status/scope sửa5: `AGENTS.md`, `specs/tasks.md`, `specs/traceability.md`, `specs/review-report.md`, `specs/decisions.md`. Không xóa files; không oldsource/test/data/config/feature/closure changes. Source/test không đổi sau59/59fullsuitePASS.

Diff inspection từsnapshot trướcTASK202 (không phảiGitbaseline):

| File | Diff stat |
|---|---|
| `AGENTS.md` | +3/−1 lines |
| `specs/tasks.md` | +4/−2 lines |
| `specs/traceability.md` | +18/−4 lines |
| `specs/review-report.md` | +14/−0 lines |
| `specs/decisions.md` | +11/−0 lines |
| `reports/backtest-manifest.json` | NEW 5215 lines |
| `reports/backtest-manifest.md` | NEW 139 lines |
| `reports/calibration-feasibility.md` | NEW 47 lines |
| `reports/leakage-audit.md` | NEW 110 lines |
| `src/evaluation/splits.py` | NEW 524 lines |
| `tests/test_splits.py` | NEW 351 lines |

**TASK-202 DONE trongboundedtechnicalscope; TASK-203 TODO/NOT_RUN/NOT_ALLOWED. STOP_AFTER_TASK_202.**
