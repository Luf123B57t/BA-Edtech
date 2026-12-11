# TASK-101 — Business understanding và charter

Ngày 2026-11-17. **DOCUMENTATION_COMPLETE — REVIEW_READY; G1 APPROVED_FOR_M1_PLANNING; STOP_AT_G4 trước AI-generated submission code.** Nguồn quyền: phê duyệt giới hạn (`historical source unavailable`), [ADR-019](../specs/decisions.md#adr-019--g1-giới-hạn-và-charter-task-101). Đây là charter đề xuất có bằng chứng kiểm tài liệu/số học; Q-004/Q-011 vẫn PENDING, không phải phê duyệt của giảng viên hoặc business owner.

## Bài toán và quyết định

Theo [PDF gốc](<../EdTech_Enrollment_Forecasting_Project_Announcement (1).pdf>) p1–2, cần dự báo số đăng ký mới theo course/published domain trong các tuần tới để lập kế hoạch onboarding và marketing theo scenario. Đơn vị là **signup flow**, không phải số học viên đang theo học hoặc teaching load. Một người học nhiều run được tính mỗi run; snapshot không đủ để tạo event tái đăng ký trong cùng run.

Actors theo A-001: operations planner xem thiếu/dư onboarding capacity và chi phí bổ sung; marketing planner xem phân bổ ngân sách theo capacity hiện có; team/instructor reviewer kiểm nguồn, KPI, giả định và rubric. Đây là vai trò đề xuất, chưa có cá nhân được chỉ định. Mọi đề xuất staffing/spend đều là what-if; không giao việc hoặc chi tiền thật.

## Dữ liệu và estimands

[Audit đã thực hiện ngày 2026-11-16](../specs/data-audit.md#enrollment-target-và-time-index-feasibility) ghi **32,548 dated + 45 undated = 32,593 registration records**, 7 modules/22 runs. TASK-101 kế thừa số liệu này, không độc lập chạy lại content audit. Lượt này chỉ đọc PDF/tài liệu, đối chiếu SHA256 và số học aggregate.

| Sản phẩm/nguồn | Estimand, grain và thời gian | Giới hạn |
|---|---|---|
| OULAD OBSERVED → DERIVED | recorded_known_date_signups = count distinct (module,presentation,student) theo relative_day/run; không export student ID | A-003/A-009: trong W_run=[min_known_day,max_known_day] của fixed dated snapshot, ngày không row có recorded count=0; true_enrollment_demand vẫn UNKNOWN |
| Undated quarantine | 45 records thiếu ngày, giữ ngoài timed target; reconcile riêng | Không gán ngày/zero/impute để tăng sample; no-row share 44.698370% không phải tỷ lệ missing demand |
| Sensitivity | Cùng W và dated counts, che no-row dates bằng UNKNOWN thay vì 0 | Báo mẫu số/common keys; ngoài W không zero-fill. W là retrospective support, không feature biết trước |
| SYNTHETIC riêng | New signups/course/day, calendar 2024-01-01..2026-12-31, 1,096 ngày; A-006/A-010 | Calendar, term starts 01-02/01-10, holidays/campaigns/weekly effects là scenario assumptions; không ánh xạ observed OULAD vào ngày Gregorian thật |

Tầng 1 sẽ đo forecasting accuracy trên synthetic chronological holdout. Tầng 2 sẽ so OULAD 2014 relative profiles/run totals sau freeze calibration 2013; CCC dùng pooled fallback có nhãn. Audit đã nhìn thấy 2014 từ 2026-11-16 nên không gọi 2014 blinded holdout. Không retune từ sensitivity, không dùng synthetic accuracy để chứng minh live-demand generalization. Chi tiết [freeze protocol](../specs/plan.md#hai-tầng-evaluation-và-freeze-protocol), A-008/A-010/A-023.

**Primary grouping** theo [OULAD 2017, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC5704676/), nguồn đã được xác minh ở round 2, kế thừa tại [source register](../specs/00-understanding.md#source-register): AAA/BBB/GGG → **Social Sciences**; CCC/DDD/EEE/FFF → **STEM**. Đây là published external metadata, source EXTERNAL_VERIFIED_PAPER_TABLE_1, version OULAD_2017_TABLE_1, không phải cột courses.csv. Module→domain unique 7/7; join run/day M:1 phải bảo toàn rows/signup totals. SIM_CAT chỉ optional scenario_group, mặc định tắt; không thay primary grouping. Q-004 chỉ còn rubric equivalence của broad domains, không còn câu hỏi metadata có tồn tại.

## KPI, horizon và tổng hợp

Các giá trị A-002/A-007/A-011/A-012/A-013/A-025 là **đề xuất planning**, chưa business-verified hoặc measured performance.

| KPI/contract | Quy tắc kiểm chứng |
|---|---|
| Point forecast | Kỳ vọng signup float hữu hạn ≥0/course/day; realized target integer ≥0. Không round point trước metrics hoặc weekly sum |
| Horizon | Default N=28; cấu hình integer 1..56 **chỉ khi point model/data/as_of/horizon được validate**. 56 là schema upper bound, chưa có bằng chứng support. as_of là cuối ngày; dự báo đúng ngày as_of+1..as_of+N |
| Forecast week | W_k={as_of+7(k−1)+1,..,as_of+7k} cắt theo N. N28 có 4 tuần đủ; N56 có 8. Tổng weekly lấy đúng daily points, không nhân 7 với daily average tùy ý |
| Partial week | N30 = 4 tuần đủ + 2 ngày; ghi window_start/end, covered_days=2 và partial=true, không extrapolate đủ 7 ngày. Staffing/cost/budget theo tuần chỉ áp dụng tuần đủ; chưa tự prorate phần lẻ khi Q-011 chưa duyệt |
| Calendar-week view | Nếu hiển thị thêm tuần Mon–Sun của synthetic calendar, cắt đúng requested dates và gắn partial/covered_days; không dùng lẫn với forecast weeks. Observed relative_week=floor(relative_day/7) giữ run riêng, không suy weekday hoặc tuần lịch thật |
| Published domain | Point/domain/date = tổng constituent course points cùng scenario/as_of/date/version. Thiếu constituent → INCOMPLETE_GROUP, không coi là 0 hoặc âm thầm xuất full-domain total. Observed so relative profiles theo run/B-J, không giả các runs đồng thời |
| Error metrics | MAE=mean(abs(y−p)); RMSE=sqrt(mean((y−p)^2)), đơn vị signups/day hoặc signups/đúng-window, công bố n_pairs; tính riêng course/domain/horizon/origin |
| MAPE | 100×mean(abs(y−p)/y) chỉ y>0; báo n_positive/n_pairs, zero_count, zero_rate và coverage=n_positive/n_pairs. All-zero → undefined; coverage<20% → LOW_COVERAGE (A-012). Không epsilon hoặc thay MAPE bằng WAPE/sMAPE |
| Tolerance đề xuất | Trên cùng eligible keys ở 3 tuning origins H28: macro-course MAE_model ≤ MAE_seasonal-naive; mỗi course lấy mean absolute daily errors qua origins/horizon, rồi average đều courses có support; công bố exclusions. RMSE/tail error/runtime là tie-break, không ngưỡng đạt mới. Tất cả mức course/domain và từng origin vẫn phải report |
| Benchmark | Seasonal-naive lag7 ưu tiên, naive last-value bổ sung (A-022); multi-step lag7 sau ngày 7 dùng dự báo/past-known state, không future actual. Classical/ML vẫn phải train và so sánh sau gates; nếu kém baseline có thể chọn baseline với lý do, không che comparison |
| Intervals | Nominal 90% chỉ khi method/A-025 eligibility đúng scope: ≥12 non-overlap candidate blocks, n_effective≥10 với dependence evidence; không bảo đảm test coverage. 85–95% empirical là diagnostic A-011, không pass guarantee |

MAE/RMSE/MAPE ở domain được tính **sau** khi aggregate actual/point theo cùng keys; không average MAPE courses thành domain MAPE. Weekly errors tính trên sum actual − sum point của đúng cửa sổ; không cộng daily MAE thành weekly MAE. Báo cả micro (mọi eligible pairs) và macro (đều trọng số series), số series/pairs bị loại. Domain staffing nếu cần là tổng recommendations/cost của courses đã khai báo baseline, không áp ceil sau pooling như thể instructors giữa courses hoán đổi được.

Default API prefer_calibrated vẫn trả eligible points khi interval EXPLORATORY/UNAVAILABLE; require_calibrated chỉ opt-in. Bounds null không được vẽ band. Domain/week interval cần actual aggregate residuals, không cộng marginal bounds để claim 90%. Method, evidence/warnings và unsupported horizon phải rõ ([contract](../specs/spec.md#api-observable-proposal--a-006a-007a-013a-021), ADR-015/017).

**Sức mạnh thống kê:** A-008 giữ 3 tuning origins và 2 final-test origins H28; 18 calibration candidates không bổ sung test replication, H56 chỉ 7 calibration origins. Courses/domains/horizon days/seeds không phải independent temporal replicates. Chưa có effect size/variance/dependence để tính power: **NOT_ESTIMATED**. Với 2 test blocks, coverage CI=null, **NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS**; empirical losses/coverage chỉ descriptive, không robust superiority/90% coverage/external generalization. Mọi model/backtest/metric/interval runtime evidence **PLANNED**, không đổi timeline/splits/replay reserve.

## Business scenario và kiểm tra số học

### Inputs và công thức

A-017 **ASSUMED, chưa business-verified, không phải số từ PDF/OULAD**: q=40 new signups/instructor-week; c=10,000,000 VND/instructor-week; B=2,000,000 VND/tuần cho toàn nhóm courses được khai báo, không nhân B thêm lần nữa theo domain.

E_c = tổng weekly point forecast của course c trên tuần đủ. existing_instructors=n_existing,c phải là input độc lập có nguồn/scenario/version, integer≥0; q>0, c≥0, B là integer VND≥0, E hữu hạn≥0. Không lấy ceil(E/q) làm existing staff. Inputs thiếu/invalid phải ghi thiếu/invalid, không auto-fill. Thiếu existing baseline → EXISTING_CAPACITY_MISSING cho capacity/marketing recommendations phụ thuộc; forecast points vẫn có thể hợp lệ.

- n_required=ceil(E/q); n_additional=max(0,n_required−n_existing); n_after=n_existing+n_additional. Không tự cắt giảm existing staff.
- C_existing=q×n_existing; C_after=q×n_after, đơn vị signups/tuần. existing_slack=max(0,C_existing−E); post_staffing_slack=max(0,C_after−E).
- cost_existing=c×n_existing; cost_after=c×n_after; cost_incremental=c×n_additional, đơn vị VND/tuần. cost_after−cost_existing=cost_incremental.
- Marketing dùng s_c=max(0,C_existing,c−E_c); S=Σs_c. Nếu S>0: w_c=s_c/S; spend_c=floor(B×w_c) integer VND; unallocated=B−Σspend_c. Nếu S=0: mọi spend=0, unallocated=B. Luôn Σspend+unallocated=B.
- Scope budget/course roster cố định, cùng scenario/as_of/window. Thiếu baseline của bất kỳ course trong roster → không xuất một full-budget allocation giả; subset what-if chỉ khi khai báo roster/budget riêng. Không lấy post-staffing capacity chưa được duyệt làm primary marketing driver.

Onboarding capacity không mô tả giảng dạy dài hạn. Staffing là point-planning scenario; risk-case chỉ dùng calibrated aggregate-week upper khi thực sự đủ method/evidence; exploratory phải ghi nhãn, null không suy 90% protection. Marketing ưu tiên existing slack là **heuristic**, không ước lượng conversion, causal ROI hoặc tối ưu lợi nhuận. S→0 có thể làm normalized weights nhảy; cost staffing có step tại ngưỡng ceil. Kiểm sensitivity là kiểm số học của giả định, không xác nhận business realism.

### Boundary 39/40/41 và 79/80/81

DERIVED_FROM_ASSUMPTIONS; q40, c10 triệu, B2 triệu. Baseline existing1 quanh40, existing2 quanh80; một reference course có existing slack10. Chi phí bảng theo triệu VND/tuần. Số học đã kiểm read-only trong memory; runtime implementation vẫn PLANNED.

| E | Existing | C_existing | Required | Additional | C_after | Existing slack | Post slack | Cost existing | Cost after | Increment |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 39 | 1 | 40 | 1 | 0 | 40 | 1 | 1 | 10 | 10 | 0 |
| 40 | 1 | 40 | 1 | 0 | 40 | 0 | 0 | 10 | 10 | 0 |
| 41 | 1 | 40 | 2 | 1 | 80 | 0 | 39 | 10 | 20 | 10 |
| 79 | 2 | 80 | 2 | 0 | 80 | 1 | 1 | 20 | 20 | 0 |
| 80 | 2 | 80 | 2 | 0 | 80 | 0 | 0 | 20 | 20 | 0 |
| 81 | 2 | 80 | 3 | 1 | 120 | 0 | 39 | 20 | 30 | 10 |

Ở E39/79: own weight1/11; own spend181818 + reference1818181 + unallocated1 = 2000000 VND. E40/41/80/81: own0 + reference2000000 + unallocated0. Mọi course slack0: spend0 + unallocated2000000. Nếu E0/existing2, required0/additional0/after2, cost_after20 triệu: không tự giảm biên chế. Existing0/E41 → required2/additional2/C_after80, incremental20 triệu, own marketing slack0.

### Sensitivity 0.5× và 2×

Thay từng tham số riêng, giữ các inputs còn lại; không giả hiệu quả demand thay đổi theo spend. Mọi kết quả dưới đây là illustrative scenario arithmetic đã kiểm, không model results. Runtime sensitivity/recommendations TASK-401 vẫn PLANNED.

| q signups/instructor-week, E41/existing1/c10 triệu | Required | Additional | C_existing | C_after | Existing slack | Cost after triệu | Increment triệu |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 20 (0.5×) | 3 | 2 | 20 | 60 | 0 | 30 | 20 |
| 40 | 2 | 1 | 40 | 80 | 0 | 20 | 10 |
| 80 (2×) | 1 | 0 | 80 | 80 | 39 | 10 | 0 |

Thay q phải recompute capacity/slack của **mọi** course từ existing inputs; reference slack10 ở boundary là fixture cố định, không giả giữ nguyên khi q thay đổi. Bảng q chỉ minh họa staffing course đang xét, không đủ input để tính allocation cả roster.

| c triệu/instructor-week, E41/q40/existing1 | Cost existing triệu | Cost after triệu | Increment triệu |
|---:|---:|---:|---:|
| 5 (0.5×) | 5 | 10 | 5 |
| 10 | 10 | 20 | 10 |
| 20 (2×) | 20 | 40 | 20 |

| B VND/tuần, own slack1/reference10 | Own spend VND | Reference spend VND | Unallocated VND |
|---:|---:|---:|---:|
| 1000000 (0.5×) | 90909 | 909090 | 1 |
| 2000000 | 181818 | 1818181 | 1 |
| 4000000 (2×) | 363636 | 3636363 | 1 |

**Under/overforecast:** giả định actual onboarding Y=41, q40/existing1/c10 triệu. E39 đề xuất after1/capacity40/cost10 triệu, thiếu1 signup nếu Y xảy ra. E41 đề xuất after2/capacity80/cost20 triệu, dư39. E81 đề xuất after3/capacity120/cost30 triệu, dư79; tăng10 triệu so plan E41. Không có penalty/ROI thật để quy thiếu1 thành tiền hoặc gọi plan nào optimal. Với E39, heuristic còn có thể chi marketing dù Y41 đã vượt existing40: chỉ ra rủi ro forecast/response, không phải causal evidence.

## Requirement, scope và decision ledger

| Requirement | PDF trang | Acceptance / evidence | TASK-101 chứng minh được gì |
|---|---|---|---|
| FR-001 | 1 | AC-FR-001; E-101/E-301 | Charter xác định estimand/course/domain/units; forecast/API/weekly output thực tế vẫn PLANNED |
| FR-014 | 2 | AC-FR-014; E-112 | N28/default/max56 có điều kiện; as_of/day/week/partial-week contract và lý do coming weeks; DOCUMENT_REVIEW PASS |
| FR-015 | 2 | AC-FR-015; E-113 | Tolerance macro-MAE vs seasonal-naive, MAPE/zero policy và assumptions; DOCUMENT_REVIEW PASS, chưa đo đạt tolerance |
| FR-016 | 2 | AC-FR-016; E-114 | Costs/units/formulas/boundaries/0.5×–2×/under-over implications; DOCUMENT_REVIEW PASS, chưa chấp thuận business hoặc thực thi recommendation |

AC gốc tại [spec](../specs/spec.md#acceptance-criteria); source/page tại [requirement register](../specs/00-understanding.md#requirement-register); actual scopes tại [traceability](../specs/traceability.md#task-101--evidence-tài-liệu). “Review/duyệt” trong E-112/E-113 ở TASK-101 là kiểm completeness của proposal; quyết định của instructor/business reviewer phải có record riêng, không được suy từ documentation PASS.

| Quyết định | Người/role phải quyết định | Trạng thái / evidence còn cần |
|---|---|---|
| G1 limited M1 planning | User đã yêu cầu thực hiện file approval; không định danh thêm người phê duyệt | APPROVED_FOR_M1_PLANNING theo file quyền; bounded design trong ADR-019, không blanket ACCEPTED cả ADR-001..018 |
| Q-004: STEM/Social Sciences có đáp ứng course-category rubric không? | Course instructor/rubric reviewer; nhóm chuẩn bị evidence, chưa có tên cá nhân | OPEN/PENDING: reviewer/date/decision/scope/limitations; technical G1 không thay rubric sign-off |
| Q-011: onboarding flow có đáp ứng business use case; ai cung cấp existing staff từng course/week; q/c/B và partial-week policy nào được chấp nhận? | Operations/business reviewer + marketing reviewer, instructor xem course scope; chưa có người được xác nhận | OPEN/PENDING: named role acceptance/input provenance/units/ratios/cost/budget roster và staffing fungibility. Charter không coi defaults là được duyệt |
| Q-001 / G4: AI-generated submission code có được phép và đến mức nào? | Course instructor | OPEN: PDF p1,4 yêu cầu team-authored code; technical G1 không miễn |
| Q-010 / intervals | Evaluation reviewer sau model evidence | OPEN: method/n_effective/coverage chưa đo; không 90% guarantee |
| G2/G4 release/cloud | User/team account owner và người duyệt quyền tương ứng | Q-002/Q-012/Q-019 OPEN; không credentials/deploy/publish/pay/Git action |

Trong phạm vi TASK-101: charter/docs, contract, số học aggregate và consistency review. Ngoài lượt này: source/notebook/generator/implementation tests/model training/API/dashboard/deploy/final PDF/PPTX, raw edits, downloads, installs, cloud/accounts/chi tiền/Git/publication. Student-level scoring, live production feed, inferred historic calendar, causal ROI và active teaching load không thuộc đề xuất sản phẩm hiện tại.

Rủi ro chưa giải quyết: A-003/A-009 không identify true platform demand; A-004 còn rubric sign-off; A-006 calendar giả định; A-007 max horizon chưa validated; A-011/A-025 thiếu empirical error/interval evidence; A-017 thiếu business baseline/ratios; Q-001/G4 chưa có AI exception. Nhãn nguồn/giả định phải theo mọi artifact sau này.

## Definition of Done và evidence

| Given / When / Then | Evidence thực tế | Trạng thái và giới hạn |
|---|---|---|
| Given PDF p1/2 và audit; When review charter; Then flow, actors, source/units/domain riêng và target ambiguity rõ | Mục bài toán/dữ liệu; E-101 (charter portion), A-001/A-003/A-004/A-009; đọc lại PDF4/4 | PASS — tài liệu; AC-FR-001 runtime chưa hoàn thành |
| Given N28/N56/N30; When partition requested days; Then 4/8 tuần đủ hoặc 4 tuần+2 ngày; tổng windows bằng N, không overlap | KPI contract, E-112; đã kiểm partition arithmetic N=1..56 trong memory | PASS — reconciliation thiết kế; forecast output tests PLANNED |
| Given cùng course/date/origin/version; When aggregate; Then domain/day/week sums dùng đúng keys, không sum errors/bounds sai | KPI contract; E-112/E-113; review đơn vị và grouping | PASS — contract review; data/model aggregation runtime PLANNED |
| Given tolerance proposal; When review; Then metric/aggregation/threshold và MAPE zero rõ, power limits không che | KPI/statistical limits, E-113/A-011/A-012/A-025 | PASS — document review; mọi performance/coverage checks PLANNED |
| Given q/c/B và existing độc lập; When tính 6 boundaries/0.5×–2×/zero cases; Then costs/slack/increment và budget reconcile | Các bảng scenario, E-114/A-017; temporary exact-rational arithmetic, không lưu script/data | PASS — arithmetic/document review; business sign-off và runtime chưa đạt |
| Given Q-004/Q-011; When kết thúc charter; Then decisions/reviewer roles/PENDING được giữ, không giả human approval | Decision ledger; ambiguity register; ADR-019 | PASS — transparency; 2 sign-offs vẫn OPEN/PENDING |
| Given trước/sau; When kiểm local links/IDs/DAG/hashes; Then không reference lỗi, raw/PDF nguyên bytes, writes đúng quyền | [Báo cáo kiểm TASK-101](../specs/review-report.md#task-101--kiểm-tra-hiện-tại), E-005/E-011/E-012 | PASS — scoped documentation/integrity checks; không rerun P0A–P2 |

**TASK-101 DONE chỉ cho việc tạo charter đầy đủ và review-ready**, theo DoD ở [tasks](../specs/tasks.md). Q-004/Q-011 là sign-offs riêng chưa hoàn tất; không dùng DONE để chấp nhận rubric/business defaults, hoàn thành M1 hoặc mở G4. FR-014/015/016 có documentation evidence; FR-001 và mọi model/runtime vẫn PLANNED.

**STOP_AT_G4 trước TASK-102 source:** PDF p1,4 quy định code do team members viết. Option A (khuyến nghị): sinh viên tự viết, Codex review/giải thích/thiết kế kiểm tra trong phạm vi được giao. Option B: xin giảng viên xác nhận rõ phạm vi AI coding được phép rồi review gate lại. Không mặc định B đã được chấp thuận. Công việc độc lập còn được phép: review charter/contract và hướng dẫn cách sinh viên tự thực hiện; không tự gọi task source kế tiếp.

