# Specification — WHAT / WHY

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

**Revision2026-11-17 — G1 APPROVED_FOR_M1_PLANNING; TASK-101 tài liệu hoàn tất; STOP_AT_G4 trước AI submission code.** [Source/requirements](00-understanding.md#requirement-register), [audit](data-audit.md), [constitution](constitution.md) là điều kiện đọc trước. Tất cả tên field/path/ngưỡng engineering dưới đây là proposal **A-002..A-025**, PDF không quy định schema API hay cấu trúc source. Không có code/model/test/deployment đã tạo.

## Business question, actors và phạm vi

Bao nhiêu **new signups** mỗi course trong 4 tuần tới và cần bao nhiêu onboarding instructor capacity/marketing budget theo scenario? Actors A-001 dùng forecast+intervals; reviewer kiểm evidence và provenance. Flow khác active enrollment stock: không cộng dồn đăng ký thành active load nếu thiếu lifecycle. Business KPIs: MAE/RMSE/MAPE và coverage, forecast horizon, cost sensitivity, onboarding seat deficit và budget conservation. Ngưỡng KPI theo A-011/A-017 chưa do giảng viên/business reviewer xác nhận. [Charter TASK-101](../reports/business-understanding.md) là proposal đã kiểm completeness/số học; Q-004/Q-011 vẫn PENDING. ADR-019 ghi quyền giới hạn, không blanket accept ADR-001..018.

In scope: 8 modules, OULAD observed calibration + required synthetic extension, EDA/cleaning/features/model comparison/chronological backtest/interval/API/Streamlit/live free-tier deployment sau gates/monitoring replay/recommendations và 5 deliverables. Out of scope lượt này: mọi implementation/code/notebook/test source/API/dashboard/cloud/PDF/PPTX cuối; phạm vi sản phẩm không bao gồm real student-level scoring, production actual feed, causal marketing attribution hoặc inferred real calendar/category.

## User stories và outputs theo 8 modules

| Module | User story | Data product/output dự kiến | Requirement coverage | Evidence |
|---|---|---|---|---|
| 1 | Planner muốn target/KPI/horizon/cost và data đủ realism để đánh giá demand | Charter; observed relative aggregate+quarantine; synthetic daily series+event manifest; dictionary | FR-001, FR-004..FR-016 | E-101..E-114, E-111; audit reconciliation |
| 2 | Analyst muốn hiểu trend/seasonality/autocorrelation và khác biệt groups | Raw và post-cleaning plots; primary comparison STEM/Social Sciences từ published mapping; module/B-J supplemental, SIM_CAT optional | FR-017..FR-022 | E-115..E-120; Q-004 scope sign-off cần trước claim FR-022 hoàn thành |
| 3 | Engineer muốn series có contract/coverage và cleaning explainable | Clean canonical series+unknown mask+before-after ledger, không mutate raw | FR-023..FR-027 | E-121..E-125 |
| 4 | Modeler muốn feature có sẵn tại forecast time | Calendar/lag/shifted rolling/train-only encoded/scaled fold datasets | FR-028..FR-033 | E-201..E-206 |
| 5 | Evaluator muốn comparison đáng tin và uncertainty có calibration | Frozen folds, naive/seasonal naive, classical+ML results, final model card, metrics/interval coverage | FR-034..FR-042; NFR-009 | E-207..E-215/E-009 |
| 6 | Planner muốn forecast N ngày qua ứng dụng accessible | FastAPI/Flask contract, Streamlit historical vs forecast+prediction bands, live free-tier URLs | FR-043..FR-045 | E-301..E-303; live steps BLOCKED G2/G4 |
| 7 | Operator muốn thấy drift/error và retraining recommendation | Saved forecasts+arrival replay, rolling MAE/MAPE, drift report/monitoring notebook, trigger log | FR-046..FR-050 | E-304..E-308, SIMULATED REPLAY label |
| 8 | Planner/reviewer muốn action và presentation có evidence | Staffing/marketing scenario recommendations, limitations, final PDF/PPTX, demo | FR-002, FR-003, FR-051..FR-056 | E-401..E-408 |

## Data products và count/time contract

**Observed product:** grain(module,presentation,relative_day), `estimand=recorded_known_date_signups`, time_basis=RELATIVE; contract thêm `observation_window,zero_policy,coverage_assumption,missing_day_mask,undated_count,source_hashes`. Target=count distinct dated student-run rows;32548 known+45 undated quarantine=32593. Không ID export/re-registration tự tạo/VLE join để count. Nhu cầu platform thật là estimand khác chưa xác định; xem [zero policy](#estimands-và-zero-policy).

**Synthetic product:** grain (scenario_id,course_code,date); 7 course labels từ OULAD catalog, 1096 calendar days từ 2024-01-01 qua 2026-12-31 theo A-006, 7672 daily output rows nếu đủ contract. Đây là calendar **SYNTHETIC**, không observed lịch 2013/2014. Forecast-week summary dùng các block7ngày từ as_of+1, cắt đúng N; N28=4tuần/N56=8tuần/N30=4tuần+2ngày. Partial ghi dates/covered_days, không extrapolate/pro-rate staffing/budget trước Q-011. Calendar-week view Mon–Sun riêng phải clipped/partial; observed relative_week giữ run riêng. Published-domain mapping A-004/S-PAPER-T1 là external metadata cho observed và synthetic courses; scenario_group optional, disabled mặc định. Không append synthetic vào raw observed rồi train như same truth.

**Proposed dictionary contract** (là spec schema, chưa phải generated-data deliverable): mọi field sẽ xuất trong canonical/event/config/diagnostic manifests phải bổ sung dictionary đủ name/type/unit/range/logic; không chỉ fields dưới đây. Provenance là field-level, ngoài row-level `provenance`. Cột unknown metadata không tự fabricate.

| Column | Dtype | Unit | Valid range/domain | Generation logic/business assumption | Provenance |
|---|---|---|---|---|---|
| scenario_id | string | scenario | SIM_42_MAIN / SIM_43_STRESS / SIM_44_STRESS | Seed/scenario manifest A-010; không coi seed variants độc lập lịch sử | SYNTHETIC |
| series_id | string | series | scenario_id+course_code, unique/date | Build từ scenario và course; không student ID | DERIVED |
| course_code | string | module label | AAA..GGG | Reference module catalog; không claim course title/subject | DERIVED từ OBSERVED codes |
| published_domain | string | broad academic domain | STEM / Social Sciences | Join module→domain theo [paper Table1 contract](00-understanding.md#published-domain-metadata-contract--m-05), không từ CSV | EXTERNAL_VERIFIED_PAPER_TABLE_1 |
| published_domain_source | string | source locator | EXTERNAL_VERIFIED_PAPER_TABLE_1 | Bài OULAD2017, DOI10.1038/sdata.2017.171, Table1, accessed2026-11-17 | EXTERNAL_VERIFIED_PAPER_TABLE_1 |
| module_domain_mapping_version | string | metadata version | OULAD_2017_TABLE_1 | Version external mapping7/7, module unique; joins M:1 không tăng rows/count | DERIVED lineage metadata |
| scenario_group | nullable string | optional scenario group | null / SIM_CAT_01..03 | Optional A-004 explicit simulation only, disabled mặc định, không primary business grouping | SYNTHETIC optional |
| date | date ISO | calendar day | 2024-01-01..2026-12-31 | A-006 anchor+t; actual calendar arithmetic, synthetic history | SYNTHETIC |
| time_index | int | day | 0..1095 | Difference from synthetic anchor | DERIVED từ SYNTHETIC date |
| enrollments | int | new signups/day | >=0 | Count draw từ calibrated expected rate với scenario factors; A-003/A-023 | SYNTHETIC |
| coverage_status | enum | coverage | COMPLETE / UNKNOWN | Complete generator ledger; unknown ingest không default zero | DERIVED |
| semester_start_flag | bool | flag | 0/1 | Synthetic academic calendar, start event window A-006 | SYNTHETIC |
| semester_end_flag | bool | flag | 0/1 | Synthetic academic calendar, end event window | SYNTHETIC |
| holiday_flag | bool | flag | 0/1 | Scenario holiday manifest, không real institution holidays | SYNTHETIC |
| campaign_flag | bool | flag | 0/1 | Approved scenario schedule known before forecast cutoff | SYNTHETIC |
| event_known_at | datetime | scenario timestamp | <=origin nếu dùng feature | Schedule publication timestamp, không actual realized response | SYNTHETIC |
| provenance | enum | label | SYNTHETIC | Label của target series; không thay field-level catalog | DERIVED metadata |
| calibration_partition | string | manifest version | nonempty; 2013_only hoặc pooled_fallback | Source rows/calibration recipe references, no raw IDs | DERIVED |
| generator_version | string | version | nonempty | Nhóm version recipe/config; không hash bịa | DERIVED metadata |
| seed | int | random seed | 42/43/44 scenario | A-010 fixed seed | ASSUMED config |
| trend_factor | float | multiplier | >0, bounded config | Trend A-023, diagnostic only, normalized | SYNTHETIC diagnostic |
| weekday_factor | float | multiplier | >0, 7 factors normalize mean1 | Weekly pattern assumed, không estimated real weekday | SYNTHETIC diagnostic |
| semester_factor | float | multiplier | >0, config bounds | Start/end effect theo scenario | SYNTHETIC diagnostic |
| holiday_factor | float | multiplier | >0, config bounds | Holiday effect assumed | SYNTHETIC diagnostic |
| campaign_factor | float | multiplier | >=1, config bounds | Campaign spikes assumed, không causal inference | SYNTHETIC diagnostic |
| expected_rate | float | expected signups/day | >=0 finite | Sum cohort profiles×scenario multipliers; diagnostics không future feature | DERIVED từ synthetic recipe |
| noise_component | float | signups residual | finite; target vẫn integer>=0 | Sample minus expected_rate; không đưa realized future noise vào model | SYNTHETIC diagnostic |

Diagnostic fields có thể ở bảng riêng grain cùng series/date; feature allowlist không gồm expected_rate/noise/realized factors không biết trước. Config phải chốt bounds số cụ thể khi M1 duyệt; hiện không giả bounds từ OULAD. Nếu thêm field thì dictionary equality gate fail cho tới khi documented. Encoding/scaling transforms có artifacts riêng, không sửa dictionary raw.

## Estimands và zero policy

| Estimand/product | Window và provenance | Zero / missing policy | Cách diễn giải |
|---|---|---|---|
| recorded_known_date_signups | DERIVED từ OULAD dated records, W_run=[min_known_day,max_known_day], relative index | Dưới A-009 snapshot là danh sách cố định đầy đủ dated records đang xét: không row trong W→count0;45 undated quarantine không impute; ngoài W→OUT_OF_WINDOW | Recorded events, không true total platform signups |
| true_enrollment_demand | Business estimand, không identifiable từ snapshot | UNKNOWN cả selection/coverage và undated allocation; no-row share không phải missing-demand rate | Không claim live external-validity/teaching load |
| observed_unknown_mask_sensitivity | Cùng recorded events/W, mask riêng | No-row dates bị mask UNKNOWN thay vì đưa0 vào benchmark; không phân bổ45 undated | Báo sample denominator và common-key comparison, không chọn policy bằng final-test score |
| synthetic_new_signups | SYNTHETIC daily calendar/complete ledger | Generated zero là realized0; gaps ingest ngoài contract không auto-zero | Accuracy chỉ simulation-internal |

W từ full snapshot là retrospective measurement support, không biết trước trong live forecasting. Không đưa future min/max event day làm feature hoặc suy closed registration window từ tương lai. Observed backtest chỉ là conditional retrospective diagnostic; prospective coverage thiếu thì không claim live baseline hay zero ngoài declared window.

**Fixtures chỉ đặc tả, chưa viết/chạy test implementation** (TASK-102/106, E-102/E-121):

| Fixture ID | Given / When | Expected contract |
|---|---|---|
| FIX-01 | W=[−2,2], dated counts day−2=1/day0=2/day2=1 | recorded series=[1,0,2,0,1], sum4; true demand UNKNOWN |
| FIX-02 | FIX-01 thêm1 undated record | Quarantine1, không gán ngày; known4+undated1=5 |
| FIX-03 | Same W, unknown-mask sensitivity | Days−1/+1 UNKNOWN, known counts vẫn4; report3 eligible days vs5 của zero policy |
| FIX-04 | Query day3 ngoài W | OUT_OF_WINDOW/UNKNOWN, không zero-fill kéo dài |
| FIX-05 | Real OULAD reconciliation sau implementation |32548 dated+45 undated=32593; no-row share44.698370% không đổi tên thành missing rate |
| FIX-06 | Negative relative day hoặc spike DQ-009 | Ngày âm hợp lệ theo OU; spike flag/review, không mặc định delete hay campaign cause |

## Hai tầng evidence và business scope

1. **Tầng1 — simulation-internal:** chronological synthetic holdout với MAE/RMSE/MAPE/backtest/interval diagnostics; không suy live real-demand accuracy từ test cùng generator.
2. **Tầng2 — post-freeze OULAD sensitivity:** frozen2013 calibration/config hash trước xem2014; so2014 relative profiles/run totals/pre-start share và zero-vs-mask, tách B/J, CCC pooled fallback riêng. Không retune generator/model bằng2014. Optional observed relative-day naive baseline chỉ với eligible windows/cutoffs rõ; evidence là distributional/sensitivity, không live-calendar accuracy.

TASK-103/105/107 phải dùng published_domain(STEM/Social Sciences) làm grouping chính cho observed và synthetic; mapping từ paper Table1, module→domain1:1, repeated run/day join M:1, assert row/count conservation và missing/duplicate mapping rejection. So normalized profiles/run totals tách B/J, không ghép runs thành historic calendar. Module-level comparison bổ sung; SIM_CAT optional, có thể trộn domains nên không primary category. FR-022 giữ nguyên PDF; Q-004 chỉ chờ broad academic domain có đủ rubric course category, không còn hỏi metadata tồn tại. Sign-off reviewer/date/scope/limitations vẫn PENDING.

Staffing chỉ **onboarding new-signup capacity/week**, không active-course teaching load. Marketing là **rule-based scenario heuristic**, không causal ROI optimization. Q-011 sign-off actor/use case/units/ratios còn PENDING. TASK-101 đã kiểm số học scenario0.5x/2x và budget conservation tại charter; runtime/recommendations TASK-401 vẫn PLANNED, không phân bổ thật.

## API observable proposal — A-006/A-007/A-013/A-021

FastAPI/Flask N-day endpoint proposed `POST /forecast`: `scenario_id`, `grouping={level:course|published_domain,code}`, `as_of` ISO end-of-day và `horizon_days` integer1..56 (default28, chỉ trong point-supported horizon). Domain codes là STEM/Social Sciences theo external mapping version; SIM_CAT không được ngầm giải như published domain. Chỉ phục vụ dated SYNTHETIC calendar, không tạo historic calendar/ID requests.

`interval_mode=prefer_calibrated|require_calibrated`, **default prefer_calibrated** (ADR-017). Tách point eligibility khỏi interval eligibility: point model/data/cutoff/horizon hợp lệ phải trả **200 và đủN point forecasts** dù calibration thiếu. Chỉ explicit require_calibrated mới409INSUFFICIENT_CALIBRATION khi A-025 không đạt.

Response đề xuất: `scenario_id,grouping,as_of,horizon_days,model_version,data_version,generator_version,module_domain_mapping_version,training_cutoff,time_basis,provenance,interval_status,interval_level,interval_target_level,interval_method,calibration_evidence,warnings,predictions`. Predictions đúngN unique dates as_of+1..N, mỗi item `{date,horizon_day,point,lower,upper}`, units signups/day. Domain point=sum constituent course points tại cùng origin/date; domain/week interval cần actual aggregate residuals, không sum marginal bounds để claim coverage.

| Interval state | Khi nào | Default prefer_calibrated | Fields / display |
|---|---|---|---|
| CALIBRATED | Method và A-025 calibration eligibility đủ theo đúng course/domain/horizon |200 +N points vàbounds | interval_level90% là nominal target có assumptions, không test coverage guarantee; method/evidence/warnings rõ |
| EXPLORATORY | Calibrated gate không đủ nhưng có>=2 valid residuals và documented empirical exploratory method |200 +N points vàresidual-basedbounds | interval_level=null, target_level90% chỉ mục tiêu; warning EXPLORATORY_NOT_CALIBRATED; không arbitrary ±10% |
| UNAVAILABLE | Không có đủ residual/method cho exploratory hoặc horizon/group không có interval support |200 +N points, lower/upper=null trên mọi affected day | interval_level=null, interval_method=null, warning INTERVAL_UNAVAILABLE, reason/calibration evidence rõ |

Status và eligibility kiểm theo từng requested grouping/horizon. Nếu response nhiều days có support khác nhau, response status là worst-case UNAVAILABLE >EXPLORATORY >CALIBRATED; item phải thêm `interval_status`/method nếu mixed, bounds null chỉ affected days; header interval_level chỉ non-null khi mọi item CALIBRATED cùnglevel. Strict mode yêu cầu **mọi requested day** calibrated, nếu không trả409 với unsupported horizon/scope evidence, không partial-success giả.

`calibration_evidence` có n_raw, candidate_origin_blocks, n_effective (nullable+reason), represented_course_count, aggregate_scope, data/model/recipe versions và coverage/CI status. CALIBRATED nghĩa recipe/eligibility calibration có evidence, không robust holdout certification; hai test origins có thể vẫn `test_coverage_ci_status=NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS`. UNAVAILABLE không đồng nghĩa point unavailable. Không leak actual future hay dùng training artifact cutoff>as_of.

Target realized integer>=0; point float finite>=0, không round trước metrics. Bounds khi có phải finite/nonnegative integer và lower<=point<=upper theo A-013; khi unavailable lower=upper=null, không ép thành0 hoặc interval width0 giả.

Errors:422 invalid date/grouping/horizon hoặc unsupported **point** horizon;409 insufficient point history/cutoff evidence, hoặc explicit require_calibrated thiếu calibration;503 model unavailable. Default không409 chỉ vì thiếu interval. Health liveness/readiness tách rõ; error có error_code/message/request_id/provenance, không secrets/student records. H56 point support phải được validate riêng; thiếu H56 interval không tự chặn point support đã hợp lệ.

### API và dashboard fixtures — M-06

Chỉ fixture specs/expected behavior, **tests PLANNED**, không source/test implementation vòng này.

| Fixture | Given | Expected |
|---|---|---|
| API-01 |Point eligible, allrequested intervals đủA-025 |Default200,Npoints,CALIBRATED, validbounds +nominal/method/evidence caveats |
| API-02 |Point eligible, calibration yếu nhưng residual-based exploratory method đủ |Default200,Npoints,EXPLORATORY,nonnullbounds,levelnull vàwarning |
| API-03 |Point eligible, no usable interval residuals/method |Default200,Npoints,UNAVAILABLE,nullbounds vàwarning; pointkhông bị chặn |
| API-04 |API-02/03 với require_calibrated opt-in |409INSUFFICIENT_CALIBRATION, evidence/reason; defaultmodevẫn200 |
| API-05 |Point-supportedH56 nhưng calibration7origins thiếugate |Default200points với exploratory/nullinterval; strict409, không suy pointunsupported từ intervalunsupported |
| API-06 |Point model/history/date/horizon khôngeligible |Correct422/409/503 theo pointcontract, không fabricatehistory |
| API-07 |Response mixed interval availability acrossrequestedhorizon |Per-daystatus/bounds hợp lệ, aggregateworst-casestatus; strict409 nếu bất kỳday chưacalibrated |
| DEMO-01 |Ứng dụng demo hoàn chỉnh |Historical+Ndaypoints luôn rõ; đủ3intervalstates/screenshots; **>=1scenario có actual computed uncertainty bands** từ savedresiduals/calibration (exploratory chúgiải nếu chưa đủgate), không mock/arbitraryband. Nếu chưa có bands thì demoDoD chưaDONE |

Dashboard không vẽband khi boundsnull; hiển thị why/warnings/evidence và không gọi exploratory là90%confidence. Point-only availability không miễn yêu cầu uncertainty demonstration của PDF p3. Model/API/dashboard/fixtures này đều chưa được implementation.

## Model/evaluation acceptance rules

- Split chronology và fitting boundary theo [plan](plan.md#chronological-evaluation-và-statistical-rules), không random split; benchmark SHOULD naive/seasonal-naive và classical+ML MUST. Cutoff, origin, horizon, labels, transforms, recursive state có manifests.
- MAE/RMSE trên mọi eligible pair; MAPE chỉ y>0, công bố n/zero_count/coverage; all-zero=undefined, coverage<20% LOW_COVERAGE; không thay bằng WAPE. Report per course/horizon, micro và macro có mẫu số rõ.
- Final model/recipe frozen trước final test; interval eligibility A-025 đòi >=12 non-overlapping origin blocks, n_effective>=10 và diversity counts, không coi21raw residual/horizon hoặc n_raw>=100 là đủ. Empirical coverage, mean width, confidence limits và dependence diagnostics theo slice; aggregate-week/category residuals riêng. Đủ gate chỉ cho target90% dưới assumptions, không guarantee; default point vẫn trả cùng exploratory/null interval, strict require_calibrated mới409INSUFFICIENT_CALIBRATION. Quy trình tại plan.
- Staffing=ceil(weekly onboarding signups/40) theo A-017, không active teaching load; category/week uncertainty calibrate trên actual aggregate errors. Marketing là rule-based scenario heuristic theo **existing capacity** chứ không rounded recommendation; budget2triệu/tuần, boundary39/40/41/79/80/81 và Q-011 sign-off; không tối ưu ROI.

## Business boundary và statistical-strength acceptance

**I-07:** existing_instructors là scenario input có nguồn/A-017; required recommendation=ceil(E/40), additional=max(0,required−existing), after_staffing=existing+additional (không tự giảm biên chế). Marketing slack=max(0,40×existing−E), không dùng40×ceil(E/40) làm existing capacity. `existing_capacity,required_staff,additional_staff,capacity_after_staffing,existing_slack,post_staffing_slack,cost_existing,cost_after_staffing,cost_incremental` là outputs/units có dictionary; existing baseline thiếu thì ghi recommendation marketing unavailable, không bịa. Boundary fixtures và sensitivity budget ở [plan](plan.md#business-heuristic-và-boundary-sensitivity--i-07). Global smoothness không guaranteed ở zero-total-slack; phải báo budget unallocated và sensitivity, không claim ROI optimal.

**I-08:**3tuning và2final-test temporal origin blocks là ít;7courses×28horizons không nhiều independentreplicates. Statistical power **NOT_ESTIMATED** (thiếu effect-size/variance/dependence evidence), không claim robust model superiority/external90%coverage. Report seasonal-naive benchmark ưu tiên, per-origin paired loss và conditional uncertainty/samplecounts. Với2testblocks, credible block-bootstrap CI không được coi reliable; coverage confidence limits=null/NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS, vẫn report empirical coverage như descriptive. Không sửa split/timeline/replay reserve ở revision này; thay đổi cần ADR/G1.

## Acceptance criteria

Các criterion dưới đây là **dự kiến** trừ audit/spec checks và E-112/E-113/E-114 documentation evidence hiện tại trong [review](review-report.md). “Duyệt” E-112/E-113 ở TASK-101 là review completeness proposal; human rubric/business sign-offs Q-004/Q-011 độc lập, vẫn PENDING; không suy đã đạt performance. Given/When/Then không biểu thị test đã chạy. Mỗi AC trỏ requirement nguyên tử và manual/automated evidence cụ thể; trace nối task/artifact.

| AC | Requirement | Given / When / Then | Cách chứng minh dự kiến |
|---|---|---|---|
| AC-FR-001 | FR-001 | Given eligible point model/data/cutoff; When defaultforecast; Then đủNpoints vàweeklysum theo course/published_domain dùintervalunsupported, trạng tháiuncertainty honest. | E-101/E-301: pointavailability táchintervalmode vàdomain aggregation |
| AC-FR-002 | FR-002 | Given existingstaff scenario vàweekly onboardingpoints; When recommendstaff; Then existing/required/additional/aftercapacity vàcosts tách rõ, boundary39/40/41/79/80/81 khớp, Q-011scopepending hoặcapproved. | E-401: existing-vs-planned boundary/cost sensitivity vàscope sign-off |
| AC-FR-003 | FR-003 | Given approved existingcapacity vàbudget; When marketingheuristic; Then existing-slackdriver khôngroundedrecommendation, exactspend+unallocated=budget cảfloor/zeroslack, disclose discontinuities/noROIoptimum. | E-402: boundary39/40/41/79/80/81, fixedother-slack10 vàbudget conservation |
| AC-FR-004 | FR-004 | Given immutable source; When aggregate; Then estimand/window/zero policy rõ,32548dated+45quarantine=32593; audit-ready source/snapshot tests được viết ở M1 theo quyền học thuật. | E-102/E-005: FIX-01..FIX-06; source hash/snapshot reproducibility |
| AC-FR-005 | FR-005 | Given config/seed; When nhóm chạy simulation; Then có chuỗi count liên tục với provenance SYNTHETIC. | E-103: replay seed và kiểm tra schema/count |
| AC-FR-006 | FR-006 | Given generator config; When cô lập trend; Then đường kỳ vọng thay đổi theo tham số đã công bố. | E-104: ablation trend và sensitivity |
| AC-FR-007 | FR-007 | Given daily scenario; When tổng hợp theo thứ; Then chu kỳ 7 ngày khớp config đã khai báo. | E-105: weekly factors/ACF kiểm chứng |
| AC-FR-008 | FR-008 | Given academic scenario calendar; When ở cửa sổ đầu/cuối kỳ; Then effect xuất hiện đúng lịch giả định. | E-106: boundary semester start/end |
| AC-FR-009 | FR-009 | Given holiday calendar synthetic; When ngày holiday; Then factor được áp dụng, không gắn nhãn quan sát. | E-107: đối chiếu holiday/event manifest |
| AC-FR-010 | FR-010 | Given campaign scenario; When campaign bắt đầu/kết thúc; Then spike theo config, không claim impact thật. | E-108: campaign ablation và effect bounds |
| AC-FR-011 | FR-011 | Given seed/noise config; When lặp lại; Then cùng seed tái lập, seed khác tạo biến thiên count hợp lệ. | E-109: cùng seed/khác seed; distribution check |
| AC-FR-012 | FR-012 | Given2013 calibration frozen trước2014 sensitivity; When validate realism; Then có synthetic internal metrics và2014 post-freeze profile/total sensitivity riêng, no-retune log, không live external-validity claim. | E-110: two-tier report, config freeze/access order, CCC fallback |
| AC-FR-013 | FR-013 | Given everygenerated/metadatafield; When dictionarycheck; Then100%name/type/unit/range/logic/provenance, published_domain/source/version vàoptional scenario_group khôngtrộn. | E-111: dictionaryequality vàEXTERNAL_VERIFIED_PAPER_TABLE_1 lineage |
| AC-FR-014 | FR-014 | Given business charter; When duyệt; Then ghi N, đơn vị, default/max và lý do. | E-112: review A-007 và daily/weekly reconciliation |
| AC-FR-015 | FR-015 | Given KPI charter; When duyệt; Then tolerance có metric, aggregation, ngưỡng và nhãn assumption. | E-113: review A-011; không claim đạt trước evaluation |
| AC-FR-016 | FR-016 | Given cost scenario; When so under/overforecast; Then có costs/units và sensitivity được giải thích. | E-114: kiểm tra A-017 và cost sensitivity |
| AC-FR-017 | FR-017 | Given observed/synthetic series tách biệt; When EDA; Then có trend plot và nhận xét dựa evidence. | E-115: manual review trend figure và source label |
| AC-FR-018 | FR-018 | Given đủ chu kỳ; When EDA; Then có seasonality plot hoặc lý do không đủ observed evidence. | E-116: seasonal plots; không suy weekday từ relative index |
| AC-FR-019 | FR-019 | Given chuỗi regular có mask; When EDA; Then ACF/PACF hoặc ACF có lag/sample context. | E-117: ACF plots và confidence interpretation |
| AC-FR-020 | FR-020 | Given synthetic daily đủ chu kỳ; When decompose; Then 3 components và reconstruction/residual review. | E-118: decomposition reconstruction và missing-day policy |
| AC-FR-021 | FR-021 | Given robust detector; When flag spike; Then có event join/unknown cause, không xóa spike hợp lệ mặc định. | E-119: outlier evidence với campaign labels synthetic |
| AC-FR-022 | FR-022 | Given7unique module→published_domain entries từpaperTable1; When enrich/compare; Then mapping7/7, rows/signup totals conserved, STEM/Social Sciences primary choobserved/synthetic; SIM_CAT optionalriêng; chỉ broad-domain/categoryrubric equivalence chờQ-004sign-off. | E-120: paperTable1 mapping/M:1join, primarydomain comparisons vàrubric-only sign-off |
| AC-FR-023 | FR-023 | Given defined snapshot W và estimand; When clean; Then recorded no-row=0 dưới A-009, true demand UNKNOWN; unknown-mask sensitivity/out-of-window và undated quarantine riêng. | E-121: FIX-01..FIX-06; zero/mask denominators, no-null-date imputation |
| AC-FR-024 | FR-024 | Given duplicate full-row/business key; When clean; Then policy và tổng trước/sau được reconcile. | E-122: duplicate fixture và join-count conservation |
| AC-FR-025 | FR-025 | Given labels/mapping; When normalize; Then không merge presentations hay biến synthetic category thành observed. | E-123: label mapping review và collision check |
| AC-FR-026 | FR-026 | Given DQ-001..DQ-009; When clean; Then có disposition đủ9issues; negative relative days hợp lệ, DQ-009 spikes review không auto-delete/causal claim. | E-124/E-119: DQ-001..DQ-009 disposition và domain checks |
| AC-FR-027 | FR-027 | Given raw/clean versions; When M1 review; Then before/after counters và post-cleaning EDA rerun/plot delta đầy đủ hoặc documented unchanged. | E-125/E-115..E-120: TASK-107 post-cleaning reconciliation |
| AC-FR-028 | FR-028 | Given SYNTHETIC calendar; When featurize; Then features known-as-of và đúng lịch scenario. | E-201: future-calendar allowed, metadata availability check |
| AC-FR-029 | FR-029 | Given as_of; When featurize/predict; Then lag chỉ dùng y sẵn có, không đọc future actual. | E-202: perturb future actual không đổi prediction trước cutoff |
| AC-FR-030 | FR-030 | Given cutoff; When rolling; Then shift trước rolling, không gồm target cùng ngày. | E-203: hand-computed shifted windows |
| AC-FR-031 | FR-031 | Given foldtrain vàstatic externaldomainmetadata; When encodecourse/domain/campaign; Then fittrainonly, unseenlabelpolicy rõ vàkhôngnhậnSIM_CAT nhưpublished_domain. | E-204: train-only/unseenlabel vàpublished-domain namespace validation |
| AC-FR-032 | FR-032 | Given classical/ML pipelines; When preprocess; Then scaler fit train-only; identity cho tree được giải thích. | E-205: scaler fit boundaries và model-specific rationale |
| AC-FR-033 | FR-033 | Given dates/as_of; When split; Then max(train target) trước validation origin và test chưa dùng để chọn model. | E-206: fold boundary/purge checks |
| AC-FR-034 | FR-034 | Given hợp lệ folds; When train; Then ETS hoặc SARIMA có params/runtime và predictions. | E-207: classical fold results/model card |
| AC-FR-035 | FR-035 | Given train-only features; When train; Then lag-based ML có params/runtime và predictions. | E-208: ML fold results/model card |
| AC-FR-036 | FR-036 | Given classical/ML/baselines samefolds; When compare; Then metric/unit/support tươngđồng, seasonal-naive reference vàper-origin pairedloss;3tuning/2testblocks chỉconditional descriptive, khôngrobustsuperiority. | E-209: commonkeys/runtime vàI-08 origin-count/power limitations |
| AC-FR-037 | FR-037 | Given forecasts/actual pairs; When score; Then MAE theo course/horizon và overall có sample counts. | E-210: metric hand calculation |
| AC-FR-038 | FR-038 | Given forecasts/actual pairs; When score; Then RMSE theo course/horizon và overall có units. | E-211: metric hand calculation |
| AC-FR-039 | FR-039 | Given zero actual; When score; Then MAPE chỉ trên y>0, zero/coverage công bố; all-zero trả undefined. | E-212: zero/mixed/all-zero fixtures theo A-012 |
| AC-FR-040 | FR-040 | Given frozen fold design; When backtest; Then lưu primary và extra-origin sensitivity riêng, n_raw/counts/dependence rõ; không pool duplicate/overlapping forecast keys thành independent samples. | E-213: origin/block manifest, purge và sample/dependence checks |
| AC-FR-041 | FR-041 | Given3tuningorigins vàfrozenrecipe trướccalibration/test; When finalselection; Then rationale/freeze rõ, khôngretune2testorigins hoặcclaimstatisticalsuperiority từítblocks. | E-214: selectionfreeze, per-origin baseline comparison vàI-08 limitations |
| AC-FR-042 | FR-042 | Given intervaleligibility A-025 theo scope; When forecast; Then empiricalcoverage/width/n_eff/counts vàCIstatus đúng; defaultpoint vẫn cóexploratory/nullbounds; strictopt-in409; aggregateerrorcalibration và2testblock limitation rõ. | E-215: calibrationgate, threeintervalstates, aggregateerrors vàNOT_ESTIMABLE testCI |
| AC-FR-043 | FR-043 | Given validpointrequest; When prefer_calibrated default; Then200+Npoints trongCALIBRATED/EXPLORATORY/UNAVAILABLE, nullbounds/status/warning đúng; require_calibratedopt-in thiếugate mới409; invalidpoint contracts vẫnerror. | E-301: API-01..API-07 point-first/mixed-state/strict/domainmapping fixtures PLANNED |
| AC-FR-044 | FR-044 | Given APIresponses; When Streamlit/demo; Then points/provenance và3intervalstates reconcile; nullbounds khôngvẽband;>=1actual computed residual-based bandscenario cócalibrated/exploratorylabel, khôngmock/guaranteed90%. | E-302: DEMO-01 actual-band scenario vàthree-state screenshots PLANNED |
| AC-FR-045 | FR-045 | Given G2/G4 approvals; When deploy; Then cả API và dashboard truy cập được trên free tier, smoke evidence. | E-303: live URL/time/smoke evidence; không thực hiện trước duyệt |
| AC-FR-046 | FR-046 | Given saved forecast và replay arrivals; When join; Then khớp series/target/as_of/version không so nhầm horizon. | E-304: deterministic SIMULATED REPLAY with arrival watermark |
| AC-FR-047 | FR-047 | Given mature actual window; When monitor; Then MAE, window và sample count hiển thị. | E-305: rolling MAE calculation and late arrivals |
| AC-FR-048 | FR-048 | Given mature actual window; When monitor; Then MAPE/zero coverage hiển thị đúng A-012. | E-306: rolling MAPE zero-window fixture |
| AC-FR-049 | FR-049 | Given replay run; When report; Then có actual/predicted/error/drift và notebook hoặc Evidently report. | E-307: replay outputs/manual dashboard evidence |
| AC-FR-050 | FR-050 | Given error/drift trigger; When threshold breached; Then ghi alert/retrain recommendation có version, không tự deploy. | E-308: trigger/borderline/no-trigger scenarios |
| AC-FR-051 | FR-051 | Given two-tierevidence; When finalreport; Then internal/sensitivity validity, broad-domainrubric/onboardinglimits và3tuning/2testblock lowstrength rõ; powerNOT_ESTIMATED/CI NOT_ESTIMABLE nếuthiếuevidence. | E-403: M-05/M-06/I-07/I-08 validity/business/statistical-strength checklist |
| AC-FR-052 | FR-052 | Given rehearsal; When present; Then có flow forecast→recommendations→monitoring và bằng chứng demo. | E-404: rehearsal checklist và recording/live evidence |
| AC-FR-053 | FR-053 | Given nhóm tự viết code và publication approval; When bàn giao; Then repo chứa code/runbook và lịch sử authorship hợp lệ. | E-405: repository review; không init/commit/push lượt này |
| AC-FR-054 | FR-054 | Given dictionary FR-013; When bàn giao; Then Markdown mở được, đủ synthetic schema và assumption links. | E-406: manual dictionary deliverable review |
| AC-FR-055 | FR-055 | Given evidence artifacts; When export sau implementation; Then PDF mở được và cover 8 modules/limitations. | E-407: rendered PDF page review và citation/evidence audit |
| AC-FR-056 | FR-056 | Given final report; When trình bày; Then PPTX mở được, số liệu nhất quán với report và demo. | E-408: rendered slides and numerical reconciliation |
| AC-NFR-001 | NFR-001 | Given coding task; When bắt đầu; Then có authorship policy và xác nhận giảng viên nếu định dùng AI tạo mã nộp. | E-001: human review permission/authorship; Q-001/G4 |
| AC-NFR-002 | NFR-002 | Given architecture/tools; When review; Then không có no-code/AutoML trong implementation/delivery. | E-002: dependency/tooling review |
| AC-NFR-003 | NFR-003 | Given hosting option; When approval; Then quotas/cost verified trước deploy, không tự dùng paid tier. | E-003: dated official quota evidence và budget guard, G2 |
| AC-NFR-004 | NFR-004 | Given final package; When review; Then grading rows đều có artifact và evidence. | E-004: grading-to-evidence checklist |
| AC-NFR-005 | NFR-005 | Given before/after manifests; When kết thúc; Then checksum không đổi, chỉ artifacts được user cho phép trong scope hiện tại được ghi (TASK-102 gồm source/tests/derived). | E-005: final SHA256/file-list comparison |
| AC-NFR-006 | NFR-006 | Given enrichedproduct; When inspectlineage; Then OBSERVEDtargetinputs/DERIVED/SYNTHETIC phânbiệt paperdomainmetadata EXTERNAL_VERIFIED_PAPER_TABLE_1 vàmappingversion; khônggánsourcecourses.csv. | E-006: fieldprovenance/domainmap source/version contract |
| AC-NFR-007 | NFR-007 | Given CC BY4.0 upstream verified; When release review; Then attribution/license link/change notice/local source hashes rõ và không student ID/row demographics; privacy/repo/publication approval vẫn cần. | E-007: source-license verified; attribution/privacy/publication checks PLANNED/BLOCKED |
| AC-NFR-008 | NFR-008 | Given cùng input/config/seed; When rerun; Then count outputs/model manifest tái lập trong tolerance ghi rõ. | E-008: seed replay and version manifest |
| AC-NFR-009 | NFR-009 | Given perturb future/heldout outcomes; When predict earlier; Then outputs không đổi; mọi fold có knowledge cutoff. | E-009: temporal mutation + entity/calibration overlap audit |
| AC-NFR-010 | NFR-010 | Given eligibledefaultpointrequest; When warmrun; Then finite nonnegativepoints, validorderedintegerbounds khi có hoặcnullUNAVAILABLE, p95<2sởdemoA-021; strictcalibration khôngdefault. | E-010: null/finitebound/status validation vàtimedwarmsmoke PLANNED |
| AC-NFR-011 | NFR-011 | Given traceability; When review; Then PLANNED/PASS/FAIL/BLOCKED có evidence tương ứng. | E-011: reference/status audit |
| AC-NFR-012 | NFR-012 | Given yêu cầu thay đổi; When thực hiện; Then cập nhật spec/tasks/traceability và gate trước code/deploy. | E-012: gate/ADR/task synchronization review |

## Acceptance của 5 deliverables

| Deliverable PDF p3 | Acceptance | Proof và gate |
|---|---|---|
| D1 Source code GitHub | FR-053/NFR-001/NFR-002/NFR-007: student-authored runnable repo, source/runbook/version manifest; không raw/secret public | E-405/E-007/authorship review, TASK-404, BLOCKED G2/G4 |
| D2 Dictionary Excel/Markdown | FR-013/FR-054: 100% generated fields đủ5 attributes, assumptions/provenance | E-111/E-406, TASK-104; Markdown chosen proposed |
| D3 Live API+dashboard | FR-043..FR-045: N valid days/error paths, historical/forecast+interval chart, accessible live links free tier | E-301..E-303, TASK-301..303; actual deployment BLOCKED G2/G4 |
| D4 Monitoring notebook/Evidently report | FR-046..FR-050: saved forecasts joined arrivals, rolling MAE/MAPE, drift/triggers; replay label visible | E-304..E-308, TASK-304; notebook option proposed |
| D5 Final report PDF + slides PPTX | FR-051/FR-052/FR-055/FR-056: 8 modules, methods/results/limits/actions, real evidence and demo | E-403/E-404/E-407/E-408, TASK-402/403; render manual review |

Các deliverables implementation hiện **PLANNED/BLOCKED**, chưa được xuất. Source trace/grading coverage xem [traceability](traceability.md).


## Charter M1 và scope hoàn thành

[Charter TASK-101](../reports/business-understanding.md#definition-of-done-và-evidence) đã ghi estimand, KPI/tolerance macro-course MAE<=seasonal-naive trên tuning same keys, horizon/partial weeks, existing-capacity/cost/budget scenarios và Q-004/Q-011 pending. Domain points cần đủ constituent keys; domain/week metrics tính sau aggregation, không cộng daily MAE/marginal bounds. Staffing domain chỉ tổng course-level recommendations/cost theo baseline đã khai báo, không giả instructor fungibility hoặc nhân lại B theo domains. Missing baseline trong budget roster không âm thầm phân bổ đủ B cho phần còn lại. E-101 phần charter hoàn tất, AC-FR-001 forecast vẫn PLANNED; AC-FR-014/015/016 chỉ documentation review PASS. G1 mở planning theo ADR-019; sau charter dừng G4 trước source TASK-102.
