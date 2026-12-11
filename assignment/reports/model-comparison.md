# TASK-206 — Review kết quả tuning-only

**Current acceptance2026-11-19: TASK-206 DONE/SCOPED_TUNING_ONLY_ACCEPTED under ADR-022. Final-test metrics DEFERRED_FINAL_TEST_LOCKED,retained in gated TASK-208. Tuning figures and immutable run outputs unchanged. Previous PARTIAL statements below describe historical review before scoped approval.**

**TUNING_ONLY_TECHNICAL_PASS; TASK-206 PARTIAL.** E-209…E-212 PASS trong phạm vi category/tuning được giao; nghiệm thu toàn task NOT_VERIFIED do final-test metric DoD còn DEFERRED_FINAL_TEST_LOCKED. Không final-model promotion hoặc mở TASK-207.

[Machine result](task206-run/model-comparison.json),[summary](task206-run/summary.json),[metrics CSV](task206-run/metrics.csv),[paired losses](task206-run/paired-loss.csv),[coverage](task206-run/coverage.csv),[checksums](task206-run/checksums.json),[review evidence](../specs/review-report.md#task-206--user-run-output-review). Run outputs giữ nguyên bytes và execution-stage labels;overview này thay cho PREPARED_NOT_EVALUATED sau user-run thực tế.

63/63native tests PASS/exit0/4.642s;productionrun exit0/5.786s wall;81protected/3source/8output hashes MATCH. 12fold-categoryorigins/504commonkeyspermodel/2016forecastvalues,1472metric/80paired/1472coverage rows. Reviewer không evaluation rerun,recompute baseline hoặc retrain.

## So sánh tổng hợp — micro, tuning-only

MAE/RMSE có đơn vị registrations/category/day. MAPE% chỉ trên actual>0;H28 mỗi model168pairs/112positive/56zero,coverage66.67%;H56 mỗi model336pairs/261positive/75zero,coverage77.68%. Protocols riêng,H28 primary,H56 sensitivity;3origins mỗi protocol,không coi categories/horizon days là independent experiments.

| Protocol | Model | MAE | RMSE | MAPE % | ΔMAE vs Seasonal Naive-7 |
|---|---|---:|---:|---:|---:|
| H28 | Naive | 24.880952 | 45.519357 | 360.997925 | +10.250000 |
| H28 | Seasonal Naive-7 | 14.630952 | 28.078970 | 236.996866 | +0.000000 |
| H28 | ETS | 17.616094 | 30.710155 | 286.936519 | +2.985142 |
| H28 | ML | 13.161633 | 25.961280 | 212.611635 | -1.469319 |
| H56 | Naive | 31.157738 | 53.995287 | 740.142724 | +11.666667 |
| H56 | Seasonal Naive-7 | 19.491071 | 35.713435 | 444.708811 | +0.000000 |
| H56 | ETS | 19.232202 | 31.001797 | 394.081541 | -0.258869 |
| H56 | ML | 19.169288 | 31.570415 | 398.999142 | -0.321783 |

ML có MAE pooled thấp nhất trong cả2protocol;không đồng nghĩa tốt nhất từng category/metric: H56SocialSciences ML14.700551 >seasonal13.220238/ETS12.854144;H56ETS RMSE31.001797 <ML31.570415. H28ML thắng pooled origin mean3/3,H56ML2/3;power NOT_ESTIMATED,n_effectiveUNKNOWN,no statistical-superiority or final-selection claim. MAPE lớn cần đọc cùng MAE/RMSE/zero counts;không dùng positive-only MAPE thay sai số trên toàn support.

## Metric policy và evidence

Micro equal forecast keys;macro equal category loss,macroRMSE=sqrt(mean categoryMSE),không averageRMSE. MAPE=100mean(abs error/actual) trênactual>0,all-zero null+reason,coverage<20% LOW_COVERAGE.1472metricrows có1464VALID/8UNDEFINED MAPE:4all-zero H56STEMhorizon-day50 cases và4macro slices có category undefined. Paired absolute loss samekeys/referenceseasonal,80rows gồm48category-origin;point/origin win/tie/loss vàΔMAE reconcile. Full details/denominators/runtime scopes/provenance trong immutable machine result.

Samekey support enforced failclosed,no inner-join shrink/no zeroimputation. ETS/ML forecasts read frozen,no fitting;two fixed baselines recomputed by user-run only from owncategory originprefix and checked TASK-203 transport hashes. Access authorization precedes labels I/O,H28cutoff449,H56cutoff533;no calibration/diagnostic/finaltest scoring.6testfolds per frozen model remainLOCKED/nullforecasts.

Single-run semantic SHA256 `579d92f814e71b6814e24de899b16c84d3b5e8ccc2146abe9372d207b6f1ec22` MATCH;native deterministic serialization/shuffle/poison fixtures PASS. Full real-data two-run replay NOT_RUN,not inferred from a matching saved hash. Runtime comparisons limited by inherited model fit+forecast versus newly computed baseline scope.

## Giới hạn và trạng thái

SYNTHETIC category accuracy only,not real OU learner accuracy. Published domains STEM/Social Sciences,not SIM_CAT/course outputs. Legacy A-011 macro-course tolerance NOT_VERIFIED_NOT_APPLICABLE_TO_CATEGORY_ARTIFACTS;2014post-freeze sensitivity NOT_RUN_OPTIONAL.

TASK-206 PARTIAL: current final-test DoD not waived,final-test metrics DEFERRED_FINAL_TEST_LOCKED. Cần quyết định nghiệm thu tuning-only có ghi rõ deferral trước khi có thể DONE theo scope;không tự dùng testoutcomes hoặc mở test. M2/G6/rubric/submissionPENDING,Q011ASSUMED,cloud/publicationDEFERRED;TASK-207TODO. Không phát hiện lỗi code cần sửa hoặc lý do phải chạy lại tuning evaluation.

STOP_AFTER_TASK206_REVIEW.
