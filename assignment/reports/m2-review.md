# Current M2 owner internal acceptance

**Current follow-through: TASK-208 DONE / M2_INTERNAL_TECHNICAL_ACCEPTED, G6_INTERNAL_APPROVED_FOR_TASK301; TASK301DONE/localtechnicalPASS.** Owner approval recorded [ADR-024](../specs/adr-024-task301-local-serving.md)/[closure](task301-checks/g6-closure.json). LocalAPI73/73testsPASS/exit0,p95warm0.080598s;[new verification](task301-checks/verification.json). No M2finaltest/evaluation/fitting/tuning rerun,no historicaloutputchanges. Original final-test evidence and scientificlimitations retained;rubric/submissionPENDING/cloudpublicationDEFERRED/TASK302+notopened.

**TASK-208 DONE; G6_INTERNAL_APPROVED_FOR_TASK301 (2026-11-19).** Project Owner chấp nhận technical results và limitations trong yêu cầu hiện hành;Phase-A evidence148protected MATCH/native49PASS receipts verified read-only. [ADR-024](../specs/adr-024-task301-local-serving.md),[closure](task301-checks/g6-closure.json). Không finaltest/evaluation/fitting/tuning rerun. Chỉ mở localTASK301;rubric/submission PENDING,production/cloud/publication chưa approved. Báo cáo final-test dưới đây giữ nguyên số liệu và mô tả thời điểm trước owner approval.

# TASK-208 — Final-test execution và M2/G6 review

**TASK-208_TECHNICAL_REVIEW=PASS; M2_TECHNICAL_EVIDENCE=COMPLETE; TASK-208=IN_PROGRESS / AWAITING_G6_APPROVAL (2026-11-19).** APPROVAL-208-A/B đã thực thi đúng một lần: H28 origin955→956..983, origin983→984..1011 (refit riêng history<=983), H56 origin955→956..1011. 896 forecast values/224 keys mỗi model; 6 ETS +6 ML fits thành công, 0 lỗi/fallback; 1424 metrics/56 paired comparisons/384 EXPLORATORY intervals. 49/49 focused fixture tests PASS, exit0; saved-output arithmetic/chronology PASS; 124/124 protected hashes và3/3 source pins MATCH. Test đã CONSUMED, không rerun/reselect/retune; reserve1012..1095 chưa đọc. Original TASK206/207 outputs vẫn nguyên bytes. M2/G6 owner sign-off, rubric/submission PENDING; Q011 ASSUMED, cloud/publication DEFERRED; TASK301 TODO/NOT_OPENED. Evidence reports/task208-run/verification.json và reports/m2-review.md. STOP_TASK208_AWAITING_G6_APPROVAL.

[Manifest](task208-run/manifest.json), [verification](task208-run/verification.json), [forecasts](task208-run/final-forecasts.csv), [metrics](task208-run/final-metrics.csv), [paired losses](task208-run/final-paired-loss.csv), [intervals](task208-run/final-intervals.json), [fit receipts](task208-run/fit-receipts.json), [summary](task208-run/summary.json), [execution log](task208-run/evaluation.log), [pytest XML](task208-run/pytest.xml), [test console](task208-run/pytest.log).

## Approval, preflight và execution

Owner prompt cấp APPROVAL-208-A cho exact unlock/read/new fits/predict/score và APPROVAL-208-B riêng cho H28 origin983 refit. Đây là quyền thực thi final test, không phải phê duyệt M2/G6 hay submission. Không thay protocol/DoD/68AC, không cần scientific ADR mới. Original ADR-022/023 và context-v2 giữ nguyên. Manifest lưu SHA-256 của prompt thực, approval scope, source hashes, dependencies và pre-execution receipts; không tái tạo approval lịch sử.

Preflight PASS trước target I/O: TASK206/207 DONE; original recipe semantic SHA `77645712b7cdbb4beba55ea3b396dbf8e709c315a4d2453b3593afbf8bd69dd4`; context-v2,6 exact freeze snapshots,82 scientific pins,2 approved interval-source pins,4 governance revisions;124 combined protected files MATCH. Original model test rows vẫn LOCKED/null; TASK207 receipts maxlabel955, không có previous TASK208 directory. Kết luận no-prior-consumption giới hạn ở workspace/receipts hiện có; historical/blinded holdout NOT_VERIFIED, không giả bằng chứng bên ngoài workspace.

Actual single execution `2026-11-19T10:14:39.879262+00:00` → `2026-11-19T10:14:48.549461+00:00`. 6 category folds ×4 approaches; ETS6/ML6 successful new fits,12 baseline paths,0failures/0fallbacks. Original training/evaluation của TASK205/206 không rerun. Reuse immutable single-history methods và metric arithmetic; adapter TASK208 cấp quyền explicit trước I/O, không giả calibration fold để vượt test guard. 27 events gồm6 phase declarations,6 history reads,6 exact label-window reads,6 forecast receipts và3 persisted interval constructions. Cả H28/H56 origin955 paths/bands được lưu trước test outcome access; clock955→983→1011. Origin983 dùng mature history<=983 theo approvalB,không thay parameters bằng previous test scores. Không đọc target hoặc calendar reserve1012..1095.

Canonical key `scenario_id,protocol,published_domain,origin,horizon_day,target_date`; logical target grain `scenario_id,published_domain,date`. H28=112keys/model(2origins×2categories×28),H56=112keys/model(1×2×56),tổng224/model/896values. Output `final-forecasts.csv` chứa actual để audit cùng predictions sau khi unlock. Không student IDs hoặc latent diagnostic features.

## Final-test comparison

Đơn vị MAE/RMSE: registrations/category/day; MAPE phần trăm.112pairs/112positive/0zero/100% positive coverage mỗi protocol/model. Micro và equal-category macro cùng MAE/RMSE do equal category support; MAPE macro cũng khớp trong tolerance. Các metric category/origin/horizon-day đầy đủ trong CSV. H28 primary,H56 sensitivity; không pool như independent trials.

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

ML H28 ΔMAE vs Seasonal=-27.108389,80wins/0ties/32losses ở forecast-key level,nhưng chỉ1/2 origin wins. Origin955 ML36.784273 >Seasonal35.107143;STEM53.191801 >40.642857 (RMSE67.635930 >60.225173). Origin983 ML21.534664 <77.428571;không che yếu điểm origin955 bằng pooled mean. H28 category MAE: STEM38.460970 vs66.482143;SocialSciences19.857967 vs46.053571. ML MAPE origin983 còn114.269869%,SocialSciences130.989068%,sai số tương đối còn lớn dù tốt hơn baseline.

H56 ML ΔMAE=-9.302471,77wins/0ties/35losses;1/1 origin win. Category MAE STEM35.796092 vs43.910714;SocialSciences15.706108 vs26.196429. ML tốt hơn các baselines ở aggregated final metrics của cả2categories trong lượt này,không chứng minh dominance từng origin/day hoặc external validity. Chỉ2H28/1H56 temporal blocks;power NOT_ESTIMATED,statistical superiority NOT_ESTABLISHED. Final selected model giữ ML theo frozen H28 tuning;không reselect/retune từ test.

## Frozen-policy intervals và statistical limitations

384 actual bands:192H28(96scopes×2origins),192H56(192×1). Category/all-domain daily và complete origin-relative7day aggregates;sum points/actuals trước aggregate residual quantile,không cộng marginal bounds. Construction chỉ dùng TASK207 non-test calibration windows mature<=testorigin;không đưa first-test residuals vào calibration tại983. Có384available/0missing/0UNAVAILABLE,allEXPLORATORY,interval_level=null. H28K18,n_eff4.388947..16.826704;H56K7,n_effUNKNOWN. Original thresholds/policy/quantiles giữ nguyên.

| H | Scope | Unit | N / origin blocks | Coverage | Mean width | Width min / median / max |
|---|---|---|---:|---:|---:|---|
| H28 | ALL_DOMAINS | daily | 56 / 2 | 91.07% | 215.232 | 91.0 / 203.0 / 400.0 |
| H28 | ALL_DOMAINS | week | 8 / 2 | 100.00% | 1317.125 | 787.0 / 1415.5 / 1708.0 |
| H28 | STEM | daily | 56 / 2 | 83.93% | 138.804 | 45.0 / 130.5 / 271.0 |
| H28 | STEM | week | 8 / 2 | 100.00% | 886.625 | 620.0 / 932.0 / 1079.0 |
| H28 | Social Sciences | daily | 56 / 2 | 85.71% | 81.107 | 33.0 / 82.0 / 141.0 |
| H28 | Social Sciences | week | 8 / 2 | 87.50% | 426.750 | 167.0 / 489.5 / 619.0 |
| H56 | ALL_DOMAINS | daily | 56 / 1 | 75.00% | 158.161 | 46.0 / 145.5 / 405.0 |
| H56 | ALL_DOMAINS | week | 8 / 1 | 62.50% | 801.375 | 203.0 / 935.0 / 1233.0 |
| H56 | STEM | daily | 56 / 1 | 69.64% | 105.446 | 22.0 / 94.5 / 252.0 |
| H56 | STEM | week | 8 / 1 | 50.00% | 562.375 | 150.0 / 678.0 / 784.0 |
| H56 | Social Sciences | daily | 56 / 1 | 83.93% | 62.839 | 17.0 / 59.5 / 154.0 |
| H56 | Social Sciences | week | 8 / 1 | 62.50% | 299.125 | 54.0 / 334.0 / 482.0 |

Width có đơn vị registrations trên daily/week scope tương ứng;quartiles p25/p75 đầy đủ trong JSON. Coverage ở một số scopes dưới90% (đặc biệt H56 STEMweekly50%);đây là kết quả phải công bố,không phải lý do retune hoặc nâng trạng thái. Aggregate groups/weeks/horizon positions tương quan,không thêm temporal blocks. Independence/stability chưa established;CI lower/upper=null,`NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS`. Descriptive coverage không chứng nhận nominal90%. Q011scenario/numericaldefaults vẫn ASSUMED;accuracy chỉ simulation-internal,không real OULAD demand hoặc causal/external-validity claim.

## Verification và reproducibility

49distinct focused cases/49PASS/0FAIL/0ERROR/0SKIP,exit0,25.99s pytest (28.723s subprocess wall);test-source pins khớp actual source. Fixtures/non-test evidence only trong pytest,không đọc workspace final labels. Initial fixture invocation47PASS/1FAIL do assertion metric-row count ghi1432 thay vì1424;đã sửa assertion và bổ sung paired-origin regression trước actual run. Cả hai receipts giữ trong run directory;không đếm repeated invocations thành unique tests. Model/metric method không đổi. Final successful suite chạy một invocation trên source cuối.

Saved-output verification read-only PASS: strict896samekeys,1424MAE/RMSE/MAPE/support rows,56paired rows,384aggregate points/actuals/quantiles/bounds/coverage/widths,as-of receipts và fit states. Không fitting/forecasting/full evaluation replay. Deterministic serialization/shuffle/future-poison fixtures PASS;prior model deterministic evidence kế thừa. Actual final execution chỉ1lần;full actual final two-run replay NOT_RUN theo one-shot restriction,không nhận saved hash là replay.

124/124 protected inputs trước/sau MATCH,3/3 new source pins MATCH;original raw CSV/PDF/data/config/generator/feature/model/calibration/tuning/TASK207 snapshots+receipts nguyênbytes. SHA-256 output forecasts `fdc6134881ccf1433622bf2fc913c8f0b38fbb1ae43193c748b4f924c565b828`; intervals `f6170b03f6a573accceeff0b9ca25f6bbf3e53bb1a5f07175ca488a8bdaad41b`. Full baseline/output hashes và package versions trong manifest/verification. Có thể rerun fixture tests an toàn bằng `python3 -m pytest tests/test_final_test.py -q`;runner final có guard chống existingrun,không chạy lại final test.

## Evidence và acceptance

| Evidence | Actual status | Bằng chứng / giới hạn |
|---|---|---|
| E-209 | PASS final-test technical | 4 approaches,224 exact keys/model,896 values; không support shrink; H28/H56 tách riêng; paired origin/category support đầy đủ |
| E-210 | PASS final-test | MAE và1424 metric rows đối chiếu saved forecasts bằng arithmetic độc lập; micro/equal-category macro |
| E-211 | PASS final-test | RMSE từ squared losses; macro sqrt(mean category MSE), không meanRMSE |
| E-212 | PASS final-test | MAPE positive-only;112pairs/112positive/0zero mỗi H/model; fixture mixed/all-zero/undefined PASS; no imputation |
| E-213 | PASS inherited + final fit-state checks | Train-only preprocessing/chronological dependency giữ; actual training states<=origin, feature as-of<origin; future-poison fixture PASS; không rerun TASK202 |
| E-214 | PASS retained + final comparison | ML vẫn chọn bằng H28 tuning, original recipe không đổi; final outcomes chỉ descriptive, không chọn lại |
| E-215 | PASS pre-final + final-test technical components | 384 actual frozen-policy EXPLORATORY intervals; coverage/width/support/CI limits checked; CALIBRATED/nominal90% NOT_ESTABLISHED. Production API behavior vẫn TASK301/NOT_RUN, không tuyên bố global FR042 hoàn tất |


TASK208 technical evidence COMPLETE;task giữ IN_PROGRESS/AWAITING_G6_APPROVAL vì G6 owner sign-off chưa được cấp trong approval executionA/B. Không sửa DoD để tự DONE.68requirements giữ nguyên IDs/ACs;FR042 global còn PLANNED cho downstream serving/API;NFR004 toàn project không tự PASS.29tasks=18DONE/8TODO/2BLOCKED/1IN_PROGRESS.

| Issue | Severity / cause | Status / recommended next input |
|---|---|---|
| M2/G6 acceptance | Gate blocker: cần owner review kết quả/limitations sau execution | PENDING;project owner chấp thuận hoặc yêu cầu giải trình evidence;không cần rerun đãPASS |
| Weak/unstable empirical coverage;few blocks | Statistical limitation,H28K18/H56K7,2/1testblocks | EXPLORATORY only;không test-retune/nominal-guarantee. Nghiên cứu độc lập tương lai cần protocol/data và approval mới |
| Rubric/submission/Q004 | Acceptance riêng chưa xác nhận | PENDING;người chịu trách nhiệm rubric/submission duyệt,tách khỏi technical execution |
| Category→staffing/course allocation | Downstream business dependency,không suy staff pooling | DEFERRED tới task nghiệp vụ và quyết định owner;Q011defaults ASSUMED |
| Cloud/publication | Ngoài scope | DEFERRED;approval action-specific trước thực hiện |

TASK301 technical inputs sẵn để owner xem xét,nhưng TASK301 vẫnTODO/NOT_AUTHORIZED và M2/G6 chưa APPROVED;chưa được chuyển M3. Không phát hiện critical implementation/leakage/integrity defect.

**STOP_TASK208_AWAITING_G6_APPROVAL.**


## Historical pre-final-test review — superseded status

# TASK-208 — M2 / G6 pre-final-test technical review

**IN_PROGRESS / PRE_FINAL_TEST_REVIEW_COMPLETE. M2_PRE_FINAL_TEST_TECHNICALLY_READY. TASK207DONE/SCOPED_PRE_FINAL_TEST_ACCEPTED. FinaltestLOCKED;TASK208notDONE;fullM2G6notapproved.** This invocation authorizes pre-test review only under ADR023. NoTASK301/API/deploy/publication.

[ADR023](../specs/decisions.md#adr-023--task-207-scoped-pre-final-test-closure-provenance-context-và-as-of-replay),[scoped verification](task207-closure/verification.json),[versioned context](task207-closure/context-v2.json),[chronological execution](task207-closure/intervals-chronological.json),[replay hashes](task207-closure/replay-checksums.json),[pytest XML](task207-closure/pytest.xml),[console log](task207-closure/pytest.log),[modelcard](model-card.md).

## Technical review matrix

| Area | Result | Evidence and practical limitation |
|---|---|---|
| Selection/freeze |PASS pre-test|H28category-macroMAE selectsML;originalrecipehash/parameters/policy unchanged;H56separate sensitivity;no claim of statisticalsuperiority|
| TASK206comparison |PASS inherited scoped|504keys/model(168H28+336H56),2016forecastvalues;4models;63tests/prioracceptance retained,no evaluationrerun or artifactsmodified|
| Calibration/diagnostic |PASS pre-test|3072signedresiduals/288scopes/672diagnosticbands;actualfrozenML reconciliationPASS;allEXPLORATORY|
| Statistics |LIMITED,correctly reported|H28K18/neff4.389..16.827;H56K7UNKNOWN;diagnostic3/2originblocks;independence/credibleCI notestablished;no artificialindependent-rowcounts|
| Chronological isolation |PASS v2|Sharedclock acrossH28/H56;cal labelsreadatwindowmaturity,diagnosticintervalsat originalorigin andlabels/scoringat origin+H;69events/60labelaccesses/5constructionreceipts;maxsemanticlabel955,no956+|
| Provenance/replay |PASS|6exactfreeze snapshots/82scientificpins/2currentimplementationpins/4approvedmetadatarevisions;2actualisolatedreplaysbyteidentical,scientificprojectionexactv1;strictguards rejectunapprovedchanges|
| Same keys/paired method |PASS design/inheritedtuning|Canonicalscenario/protocol/category/origin/day/date keys;failclosedmissing/extra/duplicates,seasonalreference,per-originΔAE/ΔMAE/win-tie-loss;no innerjoinshrink/zeroimputation|
| Intervals/coverage/width |PASS pre-test,notnominalcertification|Aggregation/week beforeabs/quantile,integerbounds/actualcoverage verified;CI null withinsufficientblocks;point-first200/strict409 fixturesPASS;actual288scopesEXPLORATORY|
| Final-test protocol |PLANNED_NOT_RUN|Frozenrecipes,origins955/983H28and955H56 only;no retune/reselection;exactactions require separateownerapproval|
| Final-test gate/M2G6 |PENDING|Project owner user authorizes explicitunlock/read/newprediction/fitting/scoring;pre-test review is not fullM2acceptance/rubric/submissionapproval|

## Selection rationale và constraints

MLwinsprimaryH28pooledMAE13.161633 vs14.630952seasonal and pooled originmean3/3,withonly3tuningblocks. H56ML19.169288 vs19.491071seasonal,smallmargin;H56SocialSciences worse thanseasonal/ETS,H56ETS pooledRMSEbetter. H28SocialSciences RMSEalso favorsseasonal. Choose frozenMLpolicy byprimaryMAE,do not imply dominance or power. Runtimeinheritedfit+forecast vsrecomputedbaselines is not a reliable controlledspeedbenchmark. No newselectionusingcalibration/diagnostic/testlabels.

Intervalmethod absolute aggregate residual quantiles,nominaltarget0.9 assumption;H28K18has48/96scopesneff>=10,remainingfailthethreshold;evenpassingheuristic scopeslackindependence/credibleheldoutCI. H56K7cannotpassK>=12. AllbandstatusesEXPLORATORY/nullinterval_level,notCALIBRATED. Calibration/diagnosticshared82labeldays/protocol andsamegenerator syntheticseries precludeindependent/blinded/externalvalidityclaims. Actual v2asoflabelaccessorder provesworkflowisolation,notunknownhistoricaldata. AggregateALL_DOMAINS andweeks arecorrelatedtargets,notadditionalindependentblocks.

## Planned final-test protocol — NOT EXECUTED

1. Owner TechnicalLead/ML Engineer—Evaluation prepares exactaction/output scope;userapproval must explicitly authorize final-testunlock,whichlabels/windows mayberead,whichnewpredictions/fitsmayberun,andscoring. Recipe/context/data/source integrity andpre-test receipts rechecked first. This prompt providesnoneofthese permissions.
2. H28origin955→labels956..983;H28origin983→labels984..1011;H56origin955→labels956..1011. Replayreserve1012..1095unused. Noorigin/splitexpansion,horizonsfixed28/56;H28/H56neverpool asindependenttrials.
3. Usefrozenmodel/intervalfamily/parameters/method/buckets/eligibility. Fourcanonicalfamilies Naive,SeasonalNaive7,ETSfixedalpha0.2,HistGBfixedseed42;comparisons mustshareexacteligiblekeys. CurrentfrozenmodelJSONtestrows havenoforecast/params/runtime;newpredictionsarenotavailableandmustnotbeinferredor fabricated. Originalartifactsneveroverwritten;produceversionedtestoutputs onlyafterapproval.
4. Origin955fits/newpredictions need explicitauthorization;trainingprefix<=955. Origin983refit mustbeseparatelyapproved andchronologicallyvalid usingmaturehistory<=983;no retuning basedonfirst-testresults,model/bucketselectionalreadyfrozen. If983refitnotauthorized,do not silentlyomit/substitutefrozen955path:reportthatgate/metriccomponentDEFERRED.
5. Calibrationforfinalbands canuseonlynon-testcalibrationresidualwindowsmatured<=originaltestorigin underfrozenpolicy. Do notusefinal-testoutcomes torecalibrate,upgradestatus,reselectmodel orchangeparameters. H28K18/H56K7 remain temporalblockcounts;unsupportedCALIBRATEDclaims prohibited. Eligibilityfailurepreservespoint-first/exploratory/nullfallback;strictmode409.
6. Report MAE/RMSE/MAPE(positiveactualsonly,allzeronull,n_pairs/n_positive/n_zero/coverage),percategory/horizon/origin andmicro/equal-categorymacro;RMSEfromsquaredloss. Pairedlossdifferences againstseasonalreferenceonsamekeys,per-origin/support/win-tie-loss;no IIDhorizon/categoryassumption.
7. Reportintervalempiricalcoverage/width afterrounding/clamping,scope/bucket/K/n_eff/eligibility/CIstatus. H28two/H56onetestoriginblocks cannotproducecrediblecoverageCI or robustsuperiority:NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS,notfakeconfidencebounds. KeepH56sensitivity separate.
8. M2/G6fullreviewonlyafterapprovedfinalexecutionoraseparateexplicitscope/deferraldecision. Noposthocmodelselectionbasedontest. Q004rubric/academicacceptance,cloud/publication andTASK301 remainseparate.

## Readiness và outstanding approvals

Pre-test technicalpackage READY withvalidexploratoryfallback andexactversionedprovenance. Mandatorynon-testE215PASS;E215_FINAL_TESTDEFERRED/fullscopeE215notPASS. Scientificlimitationsareknown,notbugs requiring gate relaxation. Currentblockingpermission is separate final-testactionapproval underADR022/023;exactrequestmustname unlock/read/predict/fit/refit/score,protocolorigins,artifactsandowner. Noapprovalassumedfromthisreview.

No critical implementation/integrity/statistical arithmetic defect remains afterclosurechecks. Versionedcontext mustbeupdated explicitly for futureapprovedmetadata/sourceevolution;unrecordedchangereplayFAILSCLOSED. Sixfreeze snapshots preserve realhash-verifiedcontent,not recovereddeletedapprovalhistory. Originalrecipe/results/verificationJSONunchanged.

STOP_TASK208_AWAITING_FINAL_TEST_APPROVAL.
