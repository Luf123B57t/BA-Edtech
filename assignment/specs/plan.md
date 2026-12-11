# Implementation plan — HOW (chưa được phép thực hiện)

## Current closure contract — ADR-023 (2026-11-19)

TASK207pre-final scopedDoD: E214PASS,E215_PRE_FINAL_TESTPASS,frozenrecipe reliable historicalcontext,strict as-of access,aggregate/weekly/quantile/neff/coverage/fallback correctness,one freshly executed complete focused suite,replay/integrityPASS. FullE215_FINAL_TESTDEFERRED;this doesnot certifyCALIBRATED or final-test outcomes. Original68ACtexts/requirements unchanged. Independent A025eligibility remainsunchanged;honestEXPLORATORY/UNAVAILABLE canpass implementationacceptance.

Versioned context preserves original recipe/source/governance hashes and exact snapshots while pinning approved current execution sources/metadata separately;source/data/model/selection/method drift must FAIL_CLOSED. Original outputs never overwritten. Context creation documents independently verified recovery,not fabricated historical approval. New contexts needed for futuremetadataevolution;no blanket hash exemption.

Replay clock jointly monotonic acrossH28/H56. Calibration outcome I/O only atwindowmaturity;diagnostic interval construction atorigin using only alreadyavailable mature calibration windows,then diagnostic outcome reads/scoring atorigin+H. Purpose-specific caches;noall-calibration-read-before-earlier-diagnostic claim. Logical offline as-of execution doesnot create blinded historicalholdout. Final-test label start956 remainsforbidden,origins/splits/reserve unchanged.

After scoped207acceptance,only TASK208pre-test review may proceed;TASK208IN_PROGRESS/PRE_FINAL_TEST_REVIEW_COMPLETE,notDONE. Final-test protocol remains planned: H28origins955/983,H56origin955,frozenrecipes,MAE/RMSE/MAPE/counts/zerocoverage/pairedloss/intervalcoverage-width/CIlimits;explicit separate approval required for unlock/read/predict/refit/score,983refit separately. No TASK301. Actual verification/status lives in closure receipts,not assertions in this pre-execution contract.

## Workflow hiện hành — ADR-022 scoped acceptance (2026-11-19)

TASK-206 được nghiệm thu tuning-only theo ADR-022 sau independent evidence PASS;TASK-207 phụ thuộc TASK-206 DONE. Không thay68requirements hoặc nguyên vănAC/EvidenceIDs. Những historical “NOT_ALLOWED/TODO/PARTIAL” bên dưới là trạng thái trước quyết định này. Category metrics không chứng nhận legacy macro-course A-011. Final-test metrics vẫn DEFERRED_FINAL_TEST_LOCKED trong gated TASK-207→TASK-208 workflow,owner ML Engineer—Evaluation/Technical Lead,người dùng phê duyệt explicit final-test actions riêng;prompt này không unlock. TASK-208 chưa được mở.

Final-test DoD hậu-freeze tại TASK-208: frozen selection/model/interval policy và hash receipts trước calibration/diagnostic;approval riêng trước final-test label reads/model refits/predictions/scoring;report MAE/RMSE/MAPE/common support,paired losses,zero coverage,interval coverage/width/CI limits tạiH28test955/983,H56test955. Không retune trên test;nghĩa vụ FR036…039/FR041…042 không bị xóa hoặc giả đãPASS. Explicit gate vẫn bắt buộc dù eligibility dùng exploratory/nullfallback.


**Dependency clarification (ADR-022):** entry gate của hậu-freeze final-test substep trong TASK-208 là TASK-207 PRE_TEST_TECHNICAL_PACKAGE_COMPLETE (selection/recipefreeze/non-test residuals/diagnostics/fallback receipts và integrity),không đòi phần final-test đang deferred phải hoàn tất trước. TASK-207 có thể giữPARTIAL vì E215final components chưa chạy;điều đó không tạo vòng chờ TASK208→finaltest→TASK207DONE. Owner Evaluation/Technical Lead chỉ thực hiện substep khi có explicit approval riêng;TASK208 tổng thể/G6review vẫnTODO/chưa mở. Không tự phê duyệt gate hoặc đổi K/n_eff để cóCALIBRATED.

### TASK-207 — Policy đóng băng trước calibration

Selection duy nhất H28 tuning category-macro MAE,secondary RMSE/per-category/per-origin robustness;H56 là sensitivity riêng,không chọn recipe lại bằng calibration/diagnostic. Candidate recipes/parameters chỉ frozen artifacts đã có;không retrain. Freeze family/parameters/source/data/config/model/tuning hashes vàlogical cutoffs449(H28)/533(H56),wall-clock timestamp thật;không giả historical/blinded freeze.

Interval candidate predeclared: unscaled absolute aggregate residual quantile,nominal target0.90;separate category/all-domain aggregate targets,daily horizon-step hoặc7-day origin-relative complete week-position scopes;no cross-category/horizon residual pooling. Compute aggregate residual sum(actual)−sum(point) before abs/quantile;never sum marginal bands. Finite-sample rank ceil((K+1)*0.90),fallback empirical higher0.90 labeled EXPLORATORY khi rank>K. Integer bounds floor/ceil/nonnegative. Normalized dependence series là signed vàabsolute origin error trong count-unit scale1;lags1..min(5,floor(K/4)),n_eff=min qua hai diagnostics,nonfinite/degenerate/insufficientK→UNKNOWN. Giữ K>=12/n_eff>=10;không chứng minh independence bằng n_eff heuristic. Actual CALIBRATED đòi đủ independent/stability và held-out diagnostic coverage CI evidence;3H28/2H56diagnostic blocks không đủ credible CI nên không tự certify. In-sample calibration coverage chỉ descriptive,không held-out guarantee.

Diagnostic intervals chỉ dùng calibration origin windows mature<=original diagnostic origin;later calibration residuals không được ảnh hưởng earlier bands. Calibration/diagnostic shared82days/protocol được report và không pool. Moving-block bootstrap CI (95%,seed42,500replicates,block length ceil(sqrtK)) lấy toàn origin vectors,cần>=12nondegenerate blocks;otherwise null+reason. Defaultprefer_calibrated eligiblepoints vẫn trả200 với EXPLORATORY hoặc UNAVAILABLE/null;strictrequire_calibrated409 khi bất kỳscope khôngCALIBRATED. Không implement API trongTASK207. Model/interval families/buckets/thresholds không đổi sau residual inspection.

**Scope hiện hành 2026-11-18 — ADR-020:** dự báo chính theo 2 published-domain categories (STEM/Social Sciences), grain `(scenario_id,published_domain,date)`, target `category_enrollments=sum(enrollments)` từ 7 module clean; module chỉ phân tích bổ sung. Frozen artifacts không đổi. `G6_INTERNAL_APPROVED_FOR_TASK_201`; `Q-004_RUBRIC_PENDING` và `AC-NFR-001_SUBMISSION_PENDING` tách riêng, không chặn internal TASK-201. TASK-202+ chưa được mở. Q-011 ACCEPTED_SCENARIO, tham số ASSUMED. Không suy forecast category thành staffing từng course hoặc giả định staff pooling; downstream phải có quyết định phân rã/capacity riêng. Các thiết kế per-course tương lai chỉ là lịch sử/proposal bị scope note này giới hạn; không thực thi hoặc sửa công thức/splits TASK-202+ trong lượt này.

**Revision2026-11-17 — G1 APPROVED_FOR_M1_PLANNING; TASK-101 tài liệu hoàn tất; STOP_AT_G4 trước AI submission code.** Kiến trúc là kế hoạch, không có sản phẩm/code/test source nào đã được viết. [Spec](spec.md), [audit](data-audit.md), [ADR](decisions.md), [tasks](tasks.md). A/Q register tại [understanding](00-understanding.md). Artifact implementation dưới đây đều planned; [charter TASK-101](../reports/business-understanding.md) đã tồn tại và có documentation evidence. Quyền giới hạn theo ADR-019, không blanket approval implementation.

## Architecture và data flow

```mermaid
flowchart LR
 R[Raw OULAD immutable] --> A[Relative observed aggregate + quarantine]
 MD[Paper Table1 module-domain mapping] --> A
 MD --> S
 A --> C[Train-partition calibration manifest]
 C --> S[Synthetic generator + event calendar + dictionary]
 S --> K[Canonical daily series + field provenance]
 K --> Q[Cleaning + before/after + coverage mask]
 K --> E[Raw EDA observed/synthetic separately]
 E --> Q
 Q --> EP[Post-cleaning EDA + plot delta]
 EP --> F
 Q --> F[As-of feature datasets]
 F --> B[Chronological backtests + naive/classical/ML]
 B --> M[Final model + optional interval state]
 M --> API[N-day API]
 API --> UI[Streamlit]
 API --> FS[Saved versioned forecasts]
 FS --> MON[Actual-arrival SIMULATED REPLAY monitoring]
 K --> MON
 UI --> D[Staffing/marketing scenario recommendations]
 MON --> D
```

EDA có bản trước cleaning và sau cleaning để document tác động; sau EDA quyết định cleaning không được chọn bằng final test errors. Không synthetic hóa nguyên raw hoặc nối historical runs thành calendar. Canonical target dùng SYNTHETIC lịch rõ; observed product là relative-index tách biệt.

## Stage contracts, forecast-time boundary và alternatives

| Stage / task | Input contract | Output contract/artifact | Known-at-forecast-time boundary | Alternatives / resource / risk |
|---|---|---|---|---|
| Raw discovery / TASK-001..002 | 7 source CSV hashes/schema trong audit; read-only | Source manifest, keys/joins/DQ; đã thực thi | Historical snapshot không có arrival timestamp; không suy complete realtime history | Streaming chunks vs full-load; đã dùng chunks + memory SQLite exact; RAM peak chưa đo |
| Observed aggregate / TASK-102 |32548dated+45undated, immutable hashes; source license citations | Recorded-known-date relative series với W/estimand/zero-policy/mask; quarantine45; audit-ready source và snapshot tests M1 | W fullspan là retrospective support, không feature biết trước; không true-demand coverage claim | A-009 zero-complete-in-snapshot vs unknown-mask; không impute undated; source/tests phải theo quyền học thuật |
| Calibration / TASK-102..103 | 2013-coded runs only; per-run totals/event-day distribution | Frozen module volume/relative-profile config + pooled CCC fallback, calibration scope manifest | Không dùng 2014 để tune; không gọi 2013B/J real dates; shared students được disclose | Empirical profile/smoothed kernel sensitivity; không annual/weekday/campaign inference từ observed |
| Synthetic extension / TASK-103..104 | Frozen calibration + S-PAPER-T1 published-domain mapping + A-004/006/010/023 config/seed/events | 7×1096 daily rows, event/config/diagnostic manifests, every-field dictionary/provenance | Scheduled calendar/campaign flags only nếu event_known_at<=origin; future realized noise/effect không feature | NumPy/pandas do sinh viên viết, không no-code/AutoML; count process Poisson vs negative-binomial theo dispersion justification; simulation assumptions |
| Canonical/cleaning / TASK-106 | Spec dictionary schema; complete synthetic ledger vs observed estimand-specific zero/mask contracts | Validated regular series, untouched raw, rules before/after ledger | Fit learned cleaning chỉ train; không future-target thresholds; không gọi no-row44.6984% là missing rate | Explicit quarantine/domain rules, robust flags; không auto winsorize spikes/zero-fill all gaps |
| EDA / TASK-105 | Separate raw observed relative / synthetic series + masks; pre/post variants | Trend/seasonality/ACF/decompose/outlier/group charts and insights | Full descriptive EDA được label retrospective; model/tuning decisions chỉ training EDA, test sealed | STL period7 on synthetic vs weekly aggregation sensitivity; STEM/Social Sciences published-domain comparison primary, module/B-J supplemental, optional SIM_CAT riêng; post-cleaning plot update ở TASK-107; Q-004 sign-off pending |
| Features / TASK-201 | As-of canonical series; categorical/campaign known_at; train folds | Fold-specific features/transforms/feature availability manifest | Calendar known ahead; lag/rolling from y<=as_of; transforms fit train; future outcome/diagnostics banned | Pandas pipeline vs sklearn pipelines; tree identity scale justified; fixed categorical vocabulary metadata không target-derived |
| Split/backtest / TASK-202 | Full schema and availability masks, locked config | Origin/target/horizon/train/calibration/test manifests; predictions keyed series/origin/date/version | No train label beyond origin; direct h requires t+h<=origin; recursive uses own predictions | Rolling-origin preferred; expanding vs fixed train window compare validation only; entity/seed/calibration overlap disclose |
| Candidates / TASK-203..206 | Identical folds/features/metrics domain | Naive, lag7 seasonal naive, ETS or SARIMA, lag-tree ML comparison with params/runtime | Hyperparams/train statistics selected without final test; multistep no future actual/campaign response | ETS vs SARIMA; sklearn HistGradientBoosting fallback vs XGBoost/LightGBM nếu package được phép; không cài lúc này |
| Final/intervals / TASK-207 | Validation residuals, frozen selection; final test unlocked once | Versioned model card, interval method/coverage/width by horizon and grouping | Test residuals không calibration/tune; refit only history matured<=origin; artifact cutoff never future | Empirical/conformal normalized residual buckets; quantile alternative; no arbitrary ±10%; finite-sample/time dependence risk |
| API / TASK-301 | Eligible model/data version + request schema | N-day points + optional interval states/metadata/errors; domain-mapping version; saved forecast ledger | Requested historical as_of cần artifact cutoff<=as_of; no backdated forecast with future-trained model | FastAPI vs Flask; default28 max56 chỉ khi validated; readiness/runtime smoke planned |
| Dashboard/deploy / TASK-302..303 | API outputs and historical source labels | Streamlit history/forecast/prediction bands, live free-tier links | Show as_of/version/provenance và scenario dates; no live-real claims | Local first; provider deferred until free-tier checks; deploy BLOCKED G2/G4 |
| Monitoring / TASK-304 | Saved forecasts immutable before arrivals + replay actual watermark | Actual/predicted join, rolling MAE/MAPE/coverage, drift/trigger report | Metric only matured targets; revisions versioned; no selecting best origin after outcomes | Notebook monitoring hoặc Evidently optional; dashboard report acceptable; actual stream deferred |
| Recommendations/delivery / TASK-401..405 | Forecast distributions/weekly sums; A-017 ratios/budget; all evidence | Staffing/marketing rules+sensitivity, PDF/PPTX/demo and 5-deliverable checklist | Scheduled budget/capacity are scenario inputs; no inferred causal marketing effects | Onboarding flow capacity vs active staffing needs lifecycle data; public GitHub BLOCKED until license/authorship permission |

## Data-grain decisions dựa audit

1. **Daily/weekly — ADR-001:**22runs167–478ngày (median243.5),25–69relative weeks,44.6984% no-row share. Đây là recorded zero days trong W dưới A-009, không missing-data rate. Daily synthetic + weekly report đã được chấp thuận cho M1 planning theo ADR-019, chưa mở implementation; weekly sensitivity giảm sparsity nhưng giảm sample count và cần disaggregation cho daily API.
2. **Flow/stock — ADR-002/013:**32548dated count cho `recorded_known_date_signups`,45undated riêng; true demand không identified. Flow chỉ onboarding;22521null unregister không current active stock. Zero/mask sensitivity theo [fixtures](spec.md#estimands-và-zero-policy), không zero-fill ngoài W.
3. **Module/run/published domain — ADR-003/016:** CSV không categorycolumn; paper Table1 có AAA/BBB/GGG→Social Sciences, CCC/DDD/EEE/FFF→STEM. Primary observed/synthetic grouping=published_domain, source EXTERNAL_VERIFIED_PAPER_TABLE_1, version OULAD_2017_TABLE_1. Module/B-J supplement; SIM_CAT optional disabled mặc định. Metadata module→domain1:1, repeated row join M:1, conserve rows/signup totals; unknown/duplicate mapping fail. Q-004 chỉ broad-domain/category rubric equivalence.
4. **Relative/calendar — ADR-004:**[OU official](https://research.stem.open.ac.uk/ouanalyse/open-dataset-more/) đã EXTERNAL VERIFIED offsets/duration và B-Feb/J-Oct, chưa exact day. Synthetic anchor2024–2026/1096days, term starts01-02/01-10 ASSUMED; không historical dates.
5. **Business scope — ADR-011:**staffing là onboarding flow, marketing là rule-based scenario heuristic, không teaching load hay ROI optimization; Q-011 scope/ratios cần sign-off.

## Synthetic realism và lineage design

Không lấy observed registrations→fake date rồi gọi real time series. Proposed construction: lấy train-calibration distribution enrollment volume V theo module/run và empirical normalized profile p(relative_day) từ **dated recorded event counts**, declared W và A-009 zero/mask sensitivity (không impute45 undated). Khi module CCC không có2013 dùng pooled profile/volume fallback có nhãn. Sinh academic-run schedule mới trong scenario, start01-02 và01-10 mỗi năm để khớp thángB/J của OU; ngày01 là synthetic assumption; dates/end windows là assumptions phải ở event manifest, không lịch OU thật. Manifest extend ít nhất322 ngày trước và sau exported window để không cắt cohort contributions ở biên; exported target luôn 1096 ngày/scenario course.

Expected daily rate: tổng contributions V×p(day−synthetic_run_start) trên các scenario runs, nhân positive trend/weekday/semester/holiday/campaign factors, công bố normalization. Semester end duration có thể tham chiếu observed lengths234–269 nhưng không giả actual start/end calendar. Count draw Poisson/negative-binomial tùy dispersion rationale, integer>=0. Campaign effects là config knobs; không estimate causal effect từ OULAD. Trend/weekly/calendar/noise assumptions cần ablation và 0.5x/2x sensitivity, seed stress42/43/44. Giữ latent truth fields ở diagnostics cấm predictive access nếu không known-at-origin.

Realism report: volumes/normalized relative-event profile so calibration subset với uncertainty/bounds, concentration trước start, sparsity sensitivity và peaks; A-023 ±20% run-volume proposed cho fully covered scenario run sau normalization, partial boundary runs báo riêng; pooled fallback CCC disclosed. Effect-specific assertions kiểm generator/config, không chứng minh simulated holidays/campaign là thực tế. 2014 chỉ post-freeze descriptive sensitivity, không retune rồi vẫn gọi holdout. Không accuracy guarantee trên unseen real platform.

## Hai tầng evaluation và freeze protocol

| Tầng / artifact | Fit/selection data | Evaluation evidence | Không được suy |
|---|---|---|---|
|1 Forecasting simulation-internal / reports/model-comparison.md | Synthetic training/tuning trước calibration/test, frozen2013 OULAD calibration | Chronological holdout MAE/RMSE/MAPE, backtest, residuals/interval coverage-width-confidence limits; course/horizon và n rõ | Không live actual enrollment/marketing generalization từ same-generator test |
|2 OULAD2014 post-freeze / reports/oulad-2014-sensitivity.md |2013-only generator calibration/config hash frozen trước2014 sensitivity/parameter-use; CCC dùng pooled prior |2014 relative profiles/run totals/pre-start shares; B/J và7modules riêng; zero-vs-mask sensitivity/mismatch; không accuracy proxy | Không dùng2014 retune generator/model rồi vẫn gọi untouched holdout; no causal uplift |
| Optional observed baseline / reports/observed-baseline.md | Per-run historical prefix với relative as_of, declared W và eligible labels | Naive/relative baseline khi đủ geometry/coverage policy; macro/micro/sample masks; retrospective conditional target | Không absolute-calendar/live-demand accuracy; không claim independent students |

Freeze record phải có config/data-source hashes, creator role, freeze timestamp và2014 access log. **2014 đã được xem trong descriptive audit2026-11-16, nên không phải blinded/untouched holdout.** Freeze áp dụng trước generator fitting/tuning bằng2014 và trước post-freeze sensitivity; log phải ghi exposure ban đầu, không bịa initial-access timestamp sau freeze. Existing full-data descriptive audit không được dùng lén chọn parameters từ2014. Freeze2013 recipe trước2014 distributional sensitivity; sau khi xem2014 không chỉnh config trong cùng reported evaluation. Nếu đổi phải tạo version mới, đánh dấu2014 đã consumed và cần holdout mới. Tầng2 dùng từ “post-freeze sensitivity”, không external-generalization proof. TASK-103 thực hiện freeze/sensitivity; TASK-203 baseline optional; TASK-206/402 giữ hai bảng evidence riêng.

## Chronological evaluation và statistical rules

**A-008 primary/tuning/calibration H28:**t=0..1095, min365 ngày train; origin end-of-day o, labels o+1..o+h. Tuning/model-family/interval-recipe selection chỉ origins365/393/421,h28 (labels366..449); freeze choices ở449. Calibration origins449,477,…,925 (18 origins,step28, non-overlapping target windows450..953), refit parameters tới từng origin nhưng không retune recipe bằng calibration outcomes. Primary validation origins871/899/927,h28 vẫn giữ như report diagnostic (21raw residual/horizon); labels872..955 không dùng chọn model/bucket. Primary và extra-origin samples overlap thời gian, tuyệt đối không pool đếm độc lập.

Final model promotion/interval diagnostics hoàn tất trước test origin955; test955/983,h28 labels956..1011; recipe/calibration không tune bằng test, second origin có thể refit với matured history tới983. Replay reserve1012..1095. TASK-206/207 phải thực hiện nội bộ theo thứ tự tune→freeze→calibrate→diagnostic primary→single final-test report, dù source chạy offline; log access order.

**H56 sensitivity:**tuning origins365/421/477,h56, freeze533; calibration533/589/…/869 chỉ7 non-overlapping origins; diagnostic843/899 và test955 riêng, không pooling vớiH28. Ngay cả tối đa geometry trước955 chỉ khoảng10 origin blocks nếu bỏ tuning, vẫn dưới A-025 min12; do đó schema max56 là upper bound, chưa được hứa calibrated support. Defaultprefer_calibrated trả eligibleH56points với exploratory/nullintervals, strictrequire_calibrated mới409. PointH56support phải validated riêng; tăng timeline/đổi gate cần ADR/G1 trước, không tự sinh thêm dữ liệu để che thiếu mẫu. Tất cả fold/sample counts này là thiết kế/geometry, chưa run backtest.

Relative observed folds90/28 chỉ upper bound2–13; baseline chỉ khi target/window/mask rõ. Không chuyển true demand unknown thành zero để tăng eligible sample.

**Leakage protections:**

- Không random shuffle time series; train/validation/test theo target dates/origin. Direct multistep labels t+h<=train_cutoff; purge labels vượt fold boundary; rolling shifts trước aggregation. Transform fit chỉ fold train. Missing values không interpolate từ future; outlier thresholds learned train-only.
- Forecast t+1 dùng lag actual<=as_of; t+2..t+N recursive state dùng predictions trước đó hoặc direct trained horizon model, cấm actual tương lai. Test bằng perturb tất cả future actual không đổi earlier predictions. Campaign/holiday/calendar chỉ nếu schedule published<=origin; không dùng realized campaign response/noise/expected_rate tương lai.
- Không dùng final_result/score/VLE post-origin/demographics/student IDs; no student leakage via joins. 1801 shared students giữa year-coded subsets được report, không claim entity-independent; sensitivity holdout run/module nếu đủ support, CCC fallback rõ. Seed variants split theo scenario, không chia correlated duplicate series vào train/test rồi coi independent.
- Calibration OULAD ngoài chronological synthetic folds là prior nguồn **2013-only frozen**; phải có manifest và limitation vì synthetic time không historical actual chronology. Không dùng2014 eval/observed whole-data stats để tune simulator/folds. Full audit descriptives không phải model-fit parameters.

**Tolerance A-011:** tuning macro-course MAE_model<=MAE_seasonal-naive trên common course/origin/day keys; lấy MAE từng course qua tuning origins/horizon rồi average đều eligible courses. Disclose exclusions/sample counts, micro và domain metrics riêng; documentation đã có, chưa đo đạt ngưỡng. [Charter KPI](../reports/business-understanding.md#kpi-horizon-và-tổng-hợp).

**Metrics:** MAE=mean abs error; RMSE=sqrt(mean squared error), count units. MAPE=100 mean(abs(error)/actual) chỉ actual>0; coverage n_positive/n_pairs, zero_count, all-zero undefined, <20% low-coverage. Không epsilon thay denominator để lách zero hoặc dùng WAPE thay MAPE. Report micro và macro per course/horizon, n và fallback metrics WAPE/sMAPE optional. Model comparison same eligible keys, bias/residual ACF và error by event regime; synthetic explanatory labels không làm evidence nhân quả thật.

**Intervals — A-014/A-025/ADR-015:**chọn method/horizon buckets bằng tuning only trước calibration; scale fit train-only. Primary3 origins×7courses=21raw residual/horizon, không21 independent observations và không đủ A-025. ExtendedH28 calibration có18 candidate non-overlap origin blocks, chưa chứng minh independent; H56 chỉ7 không đủ. Horizon buckets vẫn là alternatives, không được nhân n_effective bằng số courses/horizons.

| Gate/diagnostic | Proposed minimum hoặc policy | Evidence bắt buộc |
|---|---|---|
| Non-overlapping independent-origin candidates |K>=12 per interval scope; disjoint label windows là cần, không đủ độc lập | Origin/window/purge manifest, temporal dependence diagnostics; số effective blocks riêng |
| Course representation |>=1 cho single-course; >=5representedcourses khi cross-course residualpool. Aggregate-domain/week là1targetseries dùng actualaggregateerrors và temporal gates; không phải hạ5pool rule cho3/4domainconstituents | Social Sciences3/STEM4constituents làmetadata, không3/4independentcourses; sameorigin jointvector1cluster. Ghi scope_type=single_series/cross_course_pool/aggregate_series, không chọnpool sau xemtest để đạtgate |
| Effective calibration size |n_effective>=10 theo diagnostic conservative bên dưới, không n_raw>=100 thay thế |n_raw,K,course_count,n_effective,estimator/max-lags/missing status, dependence warnings; threshold làA-025, khôngPDF |
| Calibration/selection isolation |Residual labels không được dùng tune method/model/buckets | Freeze/access order; nếu reuse selection outcomes thì EXPLORATORY dù đạt count |
| Empirical coverage evidence |n/coverage/mean width và95% confidence limits theo course/horizon/group/week | Block bootstrap trên toàn origin vectors, không IID rows; nếuK quá ít hoặc CI không đáng tin, ghi NOT_ESTIMABLE/exploratory. Confidence limits của coverage khác prediction interval |
| Failure |Insufficient K/n_effective/scope support hoặc n_effective không estimate đáng tin |Defaultprefer_calibrated200eligiblepoints+EXPLORATORY/UNAVAILABLE, warnings/evidence; require_calibratedopt-in409INSUFFICIENT_CALIBRATION; no nominal guarantee |

Proposed n_effective diagnostic: n_eff=min(K,K/(1+2Σmax(0,rho_l))), rho tính trên predeclared origin-level normalized residual/coverage-score series, l=1..min(5,floor(K/4)); lấy minimum qua diagnostics hợp lệ trong scope. Không estimate ổn định/series degenerate thì n_eff=UNKNOWN, không mặc địnhK. Negative correlation không inflate size; đây là conservative heuristic, không chứng minh exchangeability/coverage guarantee. Cross-course shocks giữ chung vector, report independent-course count là UNKNOWN thay vì7 nếu không evidence. Nếu blocks vẫn dependent, merge/time-block sensitivity và recompute; không chọn grouping để đạt gate sau khi xem test.

Nominal90% chỉ target;85–95% empirical diagnostic A-011 không guarantee. Report confidence limits và sample limits ngay cả khi eligibility đạt; stress seeds/scenario shifts không thành real independent histories. Per-course/horizon sparse slice báo n và fallback, không dùng pooled coverage che slice yếu. Floor/ceil/nonnegative theo A-013 rồi đo lại coverage.

Aggregate-week/category intervals calibrate trên **aggregate forecast error thực sự**: e_g,o = Σactual cùng group/target window − Σpoint cùng keys/origin; chuẩn hóa/calibrate/held-out coverage theo đúng aggregation và common-origin dependence. Không sum arbitrary marginal bands để nhận90% aggregate. Nếu aggregate calibration thiếu, default vẫn eligiblepoints với exploratory/nullinterval; strictopt-in mới409INSUFFICIENT_CALIBRATION; scenario staffing risk case không được nói có guaranteed90% protection.



Selection rule proposed: tuning-only MAE tại365/393/421 là primary, RMSE/tail/runtime tie-break; MAPE/coverage reported. Freeze family/params/interval recipe trước calibration; primary871/899/927 và final test không được dùng chọn lại. So seasonal naive A-011 trên cùng eligible keys. Nếu model không hơn baseline, chọn baseline final có lý do sau khi đã huấn luyện/so classical+ML; không bỏ yêu cầu comparison. Nếu insuff history, fail eligibility và ghi plan B weekly sensitivity/pooling, không fake scores hoặc invented training data.

## Sức mạnh thống kê và giới hạn — I-08

Giữ A-008:3tuning origins,18calibration origins(H28),2final-test origins955/983. Primary3diagnostic origins không thêm independenttestblocks;7courses,2published domains và28horizon steps không nhân số temporalreplicates. Secondtest origin983 có refit trên maturedactuals nên không mặc định IID acrossorigins.

Với2testblocks, report MAE/RMSE/MAPE và paired per-origin loss vs seasonal-naive như **conditional descriptive comparison**; không robust model superiority/stable90%coverage/external-validity claim. **Statistical power NOT_ESTIMATED:** chưa có effectsize/variance/dependence evidence, không gán80%power hay reliable significance. CoverageCI=null với NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS, không bootstrap2blocks rồi claim meaningful95%CI; n_eff>=10 ởcalibration không bổ sungtestblocks. Vẫn report empirical coverage/width/n có limitations.

Prioritize seasonal-naive benchmark, disclose tuning-selection fragility và freeze. Không retune2testorigins hay dùng seeds như independent histories. Thêm history/origins/đổi split/replayreserve phải ADR/G1; revision này giữ nguyên timeline/horizon split. TASK-101/202/206/207/modelcard/finalreport phải có limitation này.

## Deployment, monitoring và business rules

**Local design→live:** API/schema/errors theo [spec](spec.md#api-observable-proposal--a-006a-007a-013a-021). FastAPI/Flask options; Streamlit mandatory theo PDF. Team quản lý environment/version file khi implementation; CPU-only, demo7672 rows/course catalog7, max56/request. Quotas/cold start/storage/sleep/security/free-tier eligibility chưa kiểm vì no network; candidates Render/Hugging Face Spaces/Streamlit Cloud là ví dụ PDF. G2/G4 clearance, no-secrets publish và official dated quota evidence trước cloud. Local tests không thay live-link requirement. Health/readiness/error/smoke + manual graph/interval/live URL review.

**Replay monitoring:** saved forecast key=(scenario_id,series_id,model_version,as_of,target_date,horizon); uniqueness thêm prediction version nếu revisions. Arrival key=(scenario_id,series_id,target_date,actual_version,arrived_at); join chỉ available<=watermark, forecast created trước arrival, no best-origin cherry-pick. Rolling28 mature target dates MAE/MAPE+counts/coverage, A-016 n>=20. Drift PSI>0.2 với n>=100 và baseline window/version. MAE hoặc MAPE>1.25×validation reference trong2 windows trigger review; MAPE chỉ trigger khi coverage>=20%. Khi reference<=1e-8, dùng absolute threshold MAE>2 signups/day hoặc MAPE>5% theo A-016, report undefined ratio, không chia0. Reference phải cùng horizon support, không so mix horizons. Retraining trigger chỉ ticket/recommendation; team duyệt/kiểm G2/G4 và rerun eval trước replace model. Banner **SIMULATED REPLAY**, không production actual monitoring.

## Business heuristic và boundary sensitivity — I-07

**Scenario units A-017:** E_c=sumweekly point new-signups; q=40newsignups/instructor-week; unitcost10triệuVND/instructor-week; budgetB2triệuVND/week. Existingstaff n_existing,c là baseline input đã khai báo, không lấy từ ceilforecast. Thiếu input→EXISTING_CAPACITY_MISSING cho capacity-basedmarketing, không fabricate; point API vẫn hoạt động.

**Staffing:** n_required=ceil(E/q); n_additional=max(0,n_required−n_existing); n_after=n_existing+n_additional; C_existing=q*n_existing; C_after=q*n_after. Không tự giảm existingstaff khi demand thấp. Existingcost=unitcost*n_existing; afterstaffingcost=unitcost*n_after; incrementalcost=unitcost*n_additional. Recommendation khác approved/committed capacity, không triển khai staffing thật. Risk case dùng calibrated aggregateweekupper nếu có; exploratory có label; nullinterval→pointplanning+uncertaintyunavailable, không giả90%protection.

**Marketing primary heuristic:** s_existing,c=max(0,C_existing,c−E_c), S=sums_existing. S>0→w_c=s_existing,c/S, spend_c=floor(B*w_c) integerVND, unallocated=B−sumspend>=0. S=0→allspend0, entirebudgetunallocated. Driver là **existing capacity**, không roundedrecommendation. Post-staffing variant chỉ explicitwhat-if nếu approvedcapacity input rõ.

Roundingstaff vẫn tạo stepcost ở40/80 nhưng không tự tạo marketingheadroom từ additionalstaff chưaapproved. Với other slack cố định>0, ownweight không tăng khi E tăng chỉ doceil. **Không guarantee global smoothness:** normalized allocation có thể nhảy tại zero-total-slack; sensitivity phải công bố spend/unallocated và assumptions. Không causalROI/marketingoptimization.

### Boundary fixtures — planned runtime checks

Hai baseline riêng: existing1 quanh40, existing2 quanh80; othercourses có sumexisting-slack10; B2triệu. Bảng là expected scenario arithmetic, không observed businessdata. Runtime/source tests vẫn PLANNED.

| E | Existing staff | Existing capacity | Required staff | Additional | After capacity | Post-staff slack | Existing slack (marketing) | After cost (triệuVND) | Own marketing weight |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
|39 |1 |40 |1 |0 |40 |1 |1 |10 |1/11 |
|40 |1 |40 |1 |0 |40 |0 |0 |10 |0 |
|41 |1 |40 |2 |1 |80 |39 |0 |20 |0 |
|79 |2 |80 |2 |0 |80 |1 |1 |20 |1/11 |
|80 |2 |80 |2 |0 |80 |0 |0 |20 |0 |
|81 |2 |80 |3 |1 |120 |39 |0 |30 |0 |

Trong mỗi bộ39/40/41 và79/80/81: post-staff slack=1→0→39; existing slack=1→0→0, nên own marketing weight=1/11→0→0 khi other slack=10. Weight1/11→ownspend181818VND/reference1818181/unallocated1 saufloor; zeroownslack vớiother10→own0/reference2000000/unallocated0. Allslack0→allspend0/unallocated2000000.

TASK-101 đã kiểm temporary scenario arithmetic tại [charter](../reports/business-understanding.md#business-scenario-và-kiểm-tra-số-học); TASK-401 runtime vẫn PLANNED:39/40/41/79/80/81; q/cost/budget0.5x/2x; sameinputs deterministic; incrementcost khớpadditional; exactbudgetconservation cả rounding/zero-slack; missingexistingbaseline; domainaggregation không suy staffingratio từcoursecount. Q-011 sign-off businesslogic/units/allowable discontinuity PENDING. Không claim teachingload/ROIoptimization.

## Resources, risks và milestones

Không cài dependency hoặc network sản phẩm ở G1; user chỉ cho phép web metadata/license OU/UCI/Kaggle và paper/PMC ở round2 revision2026-11-17. Kế hoạch NumPy/pandas, sklearn ML fallback/ETS package availability sẽ kiểm read-only sau approval; XGBoost/LightGBM/Prophet ví dụ, không bắt buộc tất cả. Nếu thiếu thư viện, team viết phần được phép/đổi alternative qua ADR; không tự install. CPU/working RAM spec chưa benchmark; audit exact in-memory index10.6M rows có chi phí RAM, future enrollment pipeline chỉ cần registration32593 rows. Warm p95<2s proposal chưa đo; free-tier memory/runtime/storage phải xác minh trước live.

M0=Data audit+spec+P2 hoàn tất; **G1 APPROVED_FOR_M1_PLANNING** theo file approval2026-11-17. TASK-101 DONE documentation, Q-004/Q-011 pending; **STOP_AT_G4 trước AI submission code**. Không đồng nghĩa hoàn tất M1 hoặc thông qua G6. M1=Modules1–3; M2=Modules4–5; M3=Modules6–7; M4=Module8+5deliverables. G6 kết thúc từng M1–M4; không có official dates. Role allocation4–5 người gợi ý: DE; DA; ML modeling; ML evaluation; MLOps (team4 gộp một role). Effort28.75 person-days gồm M0 và revision (A-019; task estimates cập nhật) là A-019, không timetable cam kết. Dependency graph chi tiết tại [tasks](tasks.md).

Risks HIGH: Q-001/002/003/004/006/008/010/011/012/017/019/020 và A tương ứng trong understanding; xử lý bằng explicit provenance/masks/frozen partitions, instructor/user approval và source metadata. Nếu cần scope khác hẳn mà không có căn cứ: G3; nếu cùng nguyên nhân fail3 lần: G5 ghi logs+ít nhất2options. Chỉ thực hiện TASK-101/docs trong scope G1 được duyệt, không tự tiếp TASK-102 source; G4 AI coding chưa clear.


Revision source/governance: OU/UCI CC BY4.0 đã EXTERNAL VERIFIED, kèm attribution/change notices; không miễn privacy/repo/account approvals. TASK-102 M1 phải có audit-ready source/checksum/schema/key/join snapshot tests để tái lập báo cáo, do sinh viên viết hoặc theo quyền AI đã được xác nhận; không tạo source ở lượt này. TASK-107 bắt buộc post-cleaning EDA rerun/plot delta, DQ-009 nối cả TASK-105/106. Live free-tier link và GitHub vẫn final deliverables bắt buộc, execution giữ BLOCKED G2/G4.

Round2 M-06: TASK-301 defaultprefer_calibrated200points với CALIBRATED/EXPLORATORY/UNAVAILABLE, strictrequire_calibratedopt-in409. TASK-302/demo cần >=1scenario có actual computed uncertaintybands từ residuals (exploratory chúgiải nếu chưacalibrated), screenshots3states, khôngmockbands. Pointavailability táchintervalsupport không miễnuncertaintydemo/live-link yêu cầuPDF.

## TASK-101 — Handoff tài liệu

Charter đã kiểm window partition N1..56, boundaries39/40/41/79/80/81, q/c/B0.5×–2×, zero-slack và floor-budget conservation trong memory. Đây là document/arithmetic evidence, không pipeline/model/API tests. Weekly business unit là block7ngày từ as_of+1; partial windows báo covered_days, chưa prorate chi phí/ngân sách trước Q-011. Domain aggregation cần common keys/đủ constituents; domain staffing tổng courses, budget B dùng một lần cho declared roster. Q-004 rubric và Q-011 business baseline/ratios/partial-week policy vẫn OPEN/PENDING. Tiếp được phép chỉ review charter/contracts hoặc hướng dẫn sinh viên tự làm; không sinh submission code. Hai options G4: A team tự code, agent review/thiết kế kiểm tra (khuyến nghị); B instructor xác nhận rõ scope AI rồi review gate lại.
