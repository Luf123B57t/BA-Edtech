# Current TASK-208 final-test evidence

**TASK-208_TECHNICAL_REVIEW=PASS; M2_TECHNICAL_EVIDENCE=COMPLETE; TASK-208=IN_PROGRESS / AWAITING_G6_APPROVAL (2026-11-19).** APPROVAL-208-A/B đã thực thi đúng một lần: H28 origin955→956..983, origin983→984..1011 (refit riêng history<=983), H56 origin955→956..1011. 896 forecast values/224 keys mỗi model; 6 ETS +6 ML fits thành công, 0 lỗi/fallback; 1424 metrics/56 paired comparisons/384 EXPLORATORY intervals. 49/49 focused fixture tests PASS, exit0; saved-output arithmetic/chronology PASS; 124/124 protected hashes và3/3 source pins MATCH. Test đã CONSUMED, không rerun/reselect/retune; reserve1012..1095 chưa đọc. Original TASK206/207 outputs vẫn nguyên bytes. M2/G6 owner sign-off, rubric/submission PENDING; Q011 ASSUMED, cloud/publication DEFERRED; TASK301 TODO/NOT_OPENED. Evidence reports/task208-run/verification.json và reports/m2-review.md. STOP_TASK208_AWAITING_G6_APPROVAL.

[Actual final-test review](m2-review.md), [verification](task208-run/verification.json), [final forecasts](task208-run/final-forecasts.csv), [intervals](task208-run/final-intervals.json).

| Protocol | Model | MAE | RMSE | MAPE % |
|---|---|---:|---:|---:|
| H28 | Naive | 77.500000 | 94.040455 | 357.227513 |
| H28 | Seasonal Naive-7 | 56.267857 | 74.595576 | 229.817839 |
| H28 | ETS α=0.2 | 63.732373 | 76.045729 | 288.373220 |
| H28 | ML seed42 | 29.159469 | 41.918683 | 88.589111 |
| H56 | Naive | 36.375000 | 46.793811 | 154.456603 |
| H56 | Seasonal Naive-7 | 35.053571 | 47.824269 | 114.806764 |
| H56 | ETS α=0.2 | 36.118098 | 46.728785 | 140.459753 |
| H56 | ML seed42 | 25.751100 | 39.834902 | 64.525213 |

ML H28origin955/STEM worse thanSeasonal7;2/1 testblocks insufficient superiority/coverageCI. H28daily coverage STEM83.93%/SocialSciences85.71%;H56daily69.64%/83.93%;allEXPLORATORY,not90%certified. Frozen tuning selection retained;no test-driven changes. Original card below is historical scopedpre-final evidence.

# TASK-207 — Model card và scoped interval evidence

## Current closure — 2026-11-19

**TASK207DONE/SCOPED_PRE_FINAL_TEST_ACCEPTED;E214PASS,E215_PRE_FINAL_TESTPASS,E215_FINAL_TESTDEFERRED(fullscopeE215notPASS).** [58-case full focused verification](task207-closure/verification.json),[immutablecontextv2](task207-closure/context-v2.json),[chronologicalexecution](task207-closure/intervals-chronological.json),[replayproof](task207-closure/replay-checksums.json),[M2pre-testreview](m2-review.md). Prior PARTIAL/replaylimitation statements below describev1beforefixes.

Provenanceissueclosedwith6exacthashfreeze snapshots andseparatepinned82scientificinputs/2execution sources/4approvedmetadatarevisions. Originalrecipe/results/verificationJSONunchanged. Runtimeguardrequiresallcontextpinsmatch;unapprovedsource/model/data/selection/methodevolutionFAILSCLOSED. Currentcontext permitsreplayagainstapprovedcurrentmetadata;futuremetadatachangesneedversionedcontext,notbypass.

ChronologyissueclosedbyglobalH28/H56asofclock:calibrationlabelwindowreadatmaturity,diagnosticbandsatoriginwithavailablecalibrationonly,diagnosticoutcomesread/scoredat origin+H.69ordered events/60labelaccesses/5constructionreceipts,maxindex955. v1retrospectiveorderingisnotclaimedstrictasof;v2offlinelogicalclockreplayisnotblindedhistoricalholdout.

Fresh58/58testsPASS/0fail-error-skip/exit0/25.979s;twoactualisolatedreplaysbyteMATCH andscientificprojectionexactv1. Numericcounts3072residuals/288scopes/672intervals/neff/coverage/quantiles/boundsunchanged;288EXPLORATORYstatusesretained. No modelretraining/TASK206rerun/finalpredictionorfitting. Statisticalindependence/credibleCIstillnotestablished;A025thresholdsnotlowered. TASK208pre-finalreviewcomplete,fullM2G6pending,finaltestLOCKED. STOP_TASK208_AWAITING_FINAL_TEST_APPROVAL.

**TASK-206 DONE/SCOPED_TUNING_ONLY_ACCEPTED;TASK-207 PARTIAL/PRE_TEST_TECHNICAL_PACKAGE_COMPLETE. E214PASS;E215PARTIAL (non-test technical executionPASS,final-test componentsDEFERRED).** No TASK208 execution or final-test unlock/read/score.

[Source](../src/models/intervals.py),[focused tests](../tests/test_intervals.py),[recipe freeze](task207-recipe.json),[actual residuals/diagnostics](task207-intervals.json),[verification receipt](task207-verification.json),[feasibility](calibration-feasibility.md),[ADR-022](../specs/decisions.md#adr-022--scoped-task-206-acceptance-và-hậu-freeze-final-test-gate).

## Selection và freeze — E214

Selected **HistGradientBoostingRegressor_fixed_seed42** for both published categories/protocols from primary H28 equal-category macroMAE. Fixed candidate parameters unchanged:seed42/early_stoppingFalse/80iterations;original 14predictor/recursive train-only model artifacts reused,no retrain. H28ML MAE13.161633 vs seasonal14.630952,RMSE25.961280 vs28.078970;both categories improve MAE and pooled originmean3/3wins. H28SocialSciences RMSE favors seasonal;H56SocialSciences ML worse than seasonal/ETS and H56ETS pooledRMSE better. H56 is sensitivity,not retuning input. Statisticalpower NOT_ESTIMATED;3tuningorigins cannot establish superiority. Runtime scopes not comparable for reliable speed-based selection.

Recipe family/parameters/absolute-error quantile method/per-step and weekly-position scopes/A025gates frozen before calibration labels. Wall-clock freeze `2026-11-19T07:09:50.592475+00:00`,logical cutoff449H28/533H56. This is offline workflow provenance,not a historical/blinded freeze. Recipe SHA256 `77645712b7cdbb4beba55ea3b396dbf8e709c315a4d2453b3593afbf8bd69dd4`;original ML parameter-recipe SHA `acc0c6354dfdf3d29f98ad29e752803a3220af2fe40a8ae860a5e0347ee467a8`. Source/data/config/model/tuning hashes recorded in recipe. Calibration labels read at freeze=0;AccessLedger transitions freeze→calibration→diagnostic;no unlock method called.

## Actual execution — E215 non-test components

One actual newTASK207 pipeline run,read only category-enrollment feature target with category/window filters and stage authorization before I/O.50calibrationfold-label reads+10diagnosticfold-label reads;max semantic target index955 (<first test label956). Original ETS/ML frozen predictions for cal/diag reused;no model.fit,oldpipeline/evaluation rerun,regeneration of tuning forecasts or test prediction.

3aggregate targets(STEM,SocialSciences,ALL_DOMAINS),daily horizon-step and7-day origin-relative complete-week positions.3072signed aggregate residuals over288scopes;672actual diagnostic bands. Category/member aggregation and week sums use sum(actual)−sum(point) before absolute value/quantile,not summed marginal bands. ALL_DOMAINS retains cross-category shocks,not extra independent evidence. Each scope K is18H28 or7H56;days/categories/weeks do not multiply temporal blocks.

| Protocol | Scopes | K/scope | n_effective measured | Scopes n_eff>=10 | Status |
|---|---:|---:|---|---:|---|
| H28 |96|18|4.388947…16.826704|48/96|EXPLORATORY96/96|
| H56 |192|7|UNKNOWN;insufficientK|0/192|EXPLORATORY192/192|

n_eff=min of conservative signed/absolute origin-error correlation diagnostics,lags1..min(5,K//4),normalization unit1. K18 count alone not independence proof. H28half of scopes fail n_eff>=10;remaining still lack independence/stability and credible held-out CI. H56failsK>=12 and finite-sample90%rank is8>K7. All actual bands are **EXPLORATORY**,interval_level=null,target_level0.9 assumption only. No CALIBRATED certification or nominal90% guarantee. UNAVAILABLE/null is implemented/tested for no mature residuals;strict require_calibrated→409,prefer_calibrated retains200eligiblepoints. API itself not implemented.

Method finite-sample absolute residual rankceil((K+1)*0.90);rank>K uses empirical higher quantile labeledexploratory. Integer bounds=max(0,floor(point−q)),ceil(point+q);coverage computed after rounding/clamping. Counts/CI/width stored per scope. Diagnostic origins use only mature calibration windows:15/16/17H28,5/6H56. Later calibration residuals cannot affect earlier diagnostic bands (focused poisoning regression). Calibration/diagnostic labels overlap82days/protocol and are not independent holdout;H28/H56 never pooled.

## Descriptive diagnostics — no independent-coverage claim

| H | Aggregate target | Unit | Diagnostic rows | Covered fraction | Mean width |
|---|---|---|---:|---:|---:|
|28|STEM|daily|84|0.976190|116.714286|
|28|STEM|week|12|1.000000|745.166667|
|28|Social Sciences|daily|84|0.988095|64.226190|
|28|Social Sciences|week|12|1.000000|341.916667|
|28|ALL_DOMAINS|daily|84|0.976190|176.630952|
|28|ALL_DOMAINS|week|12|1.000000|1088.250000|
|56|STEM|daily|112|0.946429|91.348214|
|56|STEM|week|16|1.000000|517.562500|
|56|Social Sciences|daily|112|0.991071|52.080357|
|56|Social Sciences|week|16|1.000000|266.500000|
|56|ALL_DOMAINS|daily|112|0.955357|136.660714|
|56|ALL_DOMAINS|week|16|1.000000|749.437500|

These row fractions pool horizon positions descriptively,not independent trials. Per-scope held-out coverage has only3H28/2H56origin vectors:95%coverage CI NOT_ESTIMABLE_INSUFFICIENT_ORIGIN_BLOCKS,null bounds. Moving-block bootstrap implementation preserves whole origin vectors,seed42/500replicates/blockceil(sqrtK);not used to fake CI from3/2blocks or constant calibration coverage. In-sample calibration coverage is labeledin_sample,not validation certification. Weekly intervals can be wide;no staffing guarantee follows.

## Tests, integrity và reproducibility

38unique focused cases latestPASS:initial36/36PASS1.159s;affected3/3PASS2.795s including2new cases after strengthening complete-protocol/model-source provenance checks.39executions are not39distinct;no claim of one final38-case fullsuite. Toy pipeline executed twice and output matched exactly;finite rank,category/week cancellation,mature residual poisoning,ledger ordering,test-before-I/O denial,unknown/degenerate neff,three states/strict mode,deterministic blockbootstrap/no training tested. Native63TASK206cases inherited and independently receipt-verified,not rerun.

Run semantic SHA `e812f4816f35c47f3cd5d3800bb27ae0810267355c9c275194b31c8d55de28bb`. Source hashes and per-test receipts in task207-verification.json;actual recipe/output JSON remain immutable after execution. Before governance updates81/81legacy protected hashesMATCH. After authorized edits,spec.md/plan.md/decisions.md/calibration-feasibility.md metadata changes recorded separately;77other protected paths+3evaluation sources+19TASK206run/testreceipts mustMATCH. No raw/config/data/model/source-old or tuning output edits. Do not mistake authorized metadata edits for unchanged81/81 after the change.

Frozen recipe hashes describe its exact source+governance snapshot. Later authorized documentation updates produce expected metadata differences;strict load_recipe guard rejects a replay against changed snapshots. A new output/consistent versioned provenance context would be required for a future authorized replay;no bypass or full real-data second run performed. Numeric determinism verified on toy pipeline,not two independent actual pipeline replays. ExistingCLI outputs/recipe reject overwrites.

## Gate và giới hạn

SYNTHETIC category-level internal evidence only;not real OU accuracy/causal effects. Legacy course A011 NOT_VERIFIED_NOT_APPLICABLE_TO_CATEGORY_ARTIFACTS. All-domain/week scopes not course residual pooling. No calibration/test outcomes used for recipe selection or posthoc thresholds/buckets.

TASK207 remainsPARTIAL because whole E215final/held-out evidence not complete;pre-test technical package is complete with exploratory fallback. TASK208final-test substep may only be opened by separate explicit approval after that package,not after its own deferred output;no circular DoD requirement. Final-test metrics remain a project obligation under ADR022,owner Evaluation/TechnicalLead,with frozen recipes/receipts/integrity and exact unlock/read/refit/score approval first. TASK208TODO/NOT_OPENED. M2G6/rubric/submissionPENDING,Q011ASSUMED,cloud/publicationDEFERRED. No request to change K/n_eff gates.

STOP_BEFORE_FINAL_TEST_UNLOCK.
