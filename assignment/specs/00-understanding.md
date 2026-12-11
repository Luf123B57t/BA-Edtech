# P0B — Hiểu bài toán và requirement register

**Scope hiện hành 2026-11-18 — ADR-020:** dự báo chính theo 2 published-domain categories (STEM/Social Sciences), grain `(scenario_id,published_domain,date)`, target `category_enrollments=sum(enrollments)` từ 7 module clean; module chỉ phân tích bổ sung. Frozen artifacts không đổi. `G6_INTERNAL_APPROVED_FOR_TASK_201`; `Q-004_RUBRIC_PENDING` và `AC-NFR-001_SUBMISSION_PENDING` tách riêng, không chặn internal TASK-201. TASK-202+ chưa được mở. Q-011 ACCEPTED_SCENARIO, tham số ASSUMED. Không suy forecast category thành staffing từng course hoặc giả định staff pooling; downstream phải có quyết định phân rã/capacity riêng. Các thiết kế per-course tương lai chỉ là lịch sử/proposal bị scope note này giới hạn; không thực thi hoặc sửa công thức/splits TASK-202+ trong lượt này.

Ngày tạo 2026-11-16; revision 2026-11-17; **G1 APPROVED_FOR_M1_PLANNING; TASK-101 DOCUMENTATION_COMPLETE; STOP_AT_G4 trước AI submission code**. Đã đọc toàn bộ prompt, PDF 4 trang bằng text và render, dataset local; chưa implementation.

## Source register

| Source | Vị trí và phạm vi | Đã kiểm | Vai trò |
|---|---|---|---|
| S-PDF | [PDF gốc](<../EdTech_Enrollment_Forecasting_Project_Announcement (1).pdf>), 177727 byte, 4 trang | PDFKit text 4/4, thumbnail render 4/4; SHA256 trong data-audit | Nguồn quy định chính; số trang trong mọi FR/NFR là trang gốc |
| S-PROMPT | [Prompt tác vụ](../CODEX_EDTECH_FULL_START_DATA_AUDIT_SPEC_PROMPT.md), toàn bộ 25654 byte | Đọc trọn; P0A→P0B→P1→P2, chỉ Markdown | Giới hạn tác vụ gốc; S-G1-APPROVAL chỉ mở thêm TASK-101/charter, giữ G2–G6 |
| S-DATA | [Data audit](data-audit.md), 7 CSV tại archive/ | FULL_SCAN 10900970 rows; không download | Bằng chứng về schema, dates, joins, feasibility; không phải quy định giảng viên |
| S-REPO | Workspace root, chưa Git/README/config/spec | pwd/tree/git status đã chạy | Không có code cần giữ/triển khai; không git init |
| S-REVIEW | Round1 review `G1_Independent_Review_EdTech_2026-11-17.md` là provenance lịch sử, file hiện không có trong workspace | Không đọc lại/khôi phục giả; disposition cũ còn trong docs | Không suy mất file là permission mới; nguồn quyền hiện tại S-G1-APPROVAL |
| S-REVIEW2 | Round2 review `G1_Independent_Review_Round2_2026-11-17.md` hiện không có trong workspace; [disposition đã lưu](review-report.md#round-2--disposition) | Vòng trước đã đọc; TASK-101 chỉ kế thừa dispositions M-05/M-06/I-07/I-08, không giả đọc lại nguồn thiếu | Historical evidence, không instructor consent |
| S-G1-APPROVAL | G1/TASK-101 approval2026-11-17 (`historical source unavailable`), đọc toàn bộ theo yêu cầu user | APPROVED_FOR_M1_PLANNING, chỉ TASK-101 và doc checks; [charter](../reports/business-understanding.md) | Quyền user giới hạn; không AI coding, rubric/business sign-off, cloud/publication hoặc blanket ADR acceptance |
| S-PAPER-T1 | [Kuzilek/Hlosta/Zdrahal (2017), OULAD, Table1](https://pmc.ncbi.nlm.nih.gov/articles/PMC5704676/), DOI10.1038/sdata.2017.171, kiểm2026-11-17 | EXTERNAL_VERIFIED_PAPER_TABLE_1: 7module→2broad academic domains | Không category column của CSV, không detailed subject taxonomy |
| S-OU | [OU official data description](https://research.stem.open.ac.uk/ouanalyse/open-dataset-more/), kiểm 2026-11-17 | EXTERNAL VERIFIED: offset registration/unregistration, length theo ngày, B=tháng2/J=tháng10; exact day không có | Metadata, không phải nguồn yêu cầu PDF hay bằng chứng completeness local |
| S-UCI | [UCI OULAD, DOI 10.24432/C5KK69](https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset), kiểm 2026-11-17 | EXTERNAL VERIFIED: CC BY 4.0, authors Kuzilek/Hlosta/Zdrahal; OU cùng xác nhận license | Attribution bắt buộc; không tự cấp quyền public student-level/account/cloud |
| S-KAGGLE | [Kaggle listing được PDF chỉ định](https://www.kaggle.com/datasets/anlgrbz/student-demographics-online-education-dataoulad), mở 2026-11-17 | NOT_VERIFIED: trang không có readable lines; không login/download | Không claim đã verify license/version Kaggle hoặc local mirror identity |

Bảng PDF p1: course/domain/cloud/coding requirement; p2: Modules 1–5 và 5 thuộc tính dictionary; p3: tiếp Module5, Modules6–8, **5 deliverables**, suggested roles; p4: roles tiếp, grading, logistics. “8-week timeline” p2 là gợi ý điều chỉnh, không deadline; cả 5 mốc p4 ghi **[insert date]**. “e.g.” technologies/roles là ví dụ, không mandatory vendor. PDF nói classical vs ML; lựa chọn ETS/tree là proposal.

## Business problem

Dự báo số lượt ghi danh mới theo course trong các tuần tới để kế hoạch instructor/staffing và marketing, tránh thiếu capacity hoặc chi idle budget (PDF p1). Server load/content planning là bối cảnh p1, không tự mở thành deliverable riêng. Actors **A-001**: operations planner, marketing planner; reviewer là nhóm/giảng viên. Success gồm clarity, realism, chronological evaluation, accessible deployment và functioning monitoring, không chỉ accuracy (p4).

Business KPI proposed: daily new-signup forecast tổng theo 4 tuần (A-007); MAE/RMSE/MAPE+coverage; error tolerance vs seasonal naive (A-011); onboarding seats, scenario staffing cost và marketing budget conservation (A-017). Chưa có actual costs/capacity/ROI hay deadline chính thức.

## Requirement register

**68 nguyên tử: 56 FR + 12 NFR.** PDF-origin MUST là yêu cầu giảng viên; ENGINEERING rows có trang làm bối cảnh, **không** claim PDF viết chi tiết đó. Không có yêu cầu OPTIONAL bị suy thành MUST; baseline, runtime SLA và WAPE là proposals SHOULD. AC đầy đủ Given/When/Then và cách chứng minh tại [spec — acceptance criteria](spec.md#acceptance-criteria); verification mô tả evidence dự kiến; E-112/E-113/E-114 đã có documentation review ở TASK-101, không phải runtime hoặc human sign-off.

| ID | PDF trang | Priority | Origin | Yêu cầu nguyên tử | AC / kiểm chứng dự kiến |
|---|---|---|---|---|---|
| FR-001 | 1 | MUST | PDF | Dự báo enrollment theo course hoặc category cho các tuần tới. | [AC-FR-001](spec.md#acceptance-criteria); E-101/E-301: pointavailability táchintervalmode vàdomain aggregation |
| FR-002 | 1,3 | MUST | PDF | Chuyển forecast thành khuyến nghị instructor/staffing. | [AC-FR-002](spec.md#acceptance-criteria); E-401: existing-vs-planned boundary/cost sensitivity vàscope sign-off |
| FR-003 | 1,3 | MUST | PDF | Chuyển forecast thành phân bổ marketing spend. | [AC-FR-003](spec.md#acceptance-criteria); E-402: boundary39/40/41/79/80/81, fixedother-slack10 vàbudget conservation |
| FR-004 | 1 | MUST | PDF | Dùng OULAD làm nguồn base bắt buộc. | [AC-FR-004](spec.md#acceptance-criteria); E-102/E-005: FIX-01..FIX-06; source hash/snapshot reproducibility |
| FR-005 | 1,2 | MUST | PDF | Sinh chuỗi enrollment daily hoặc weekly bằng Python. | [AC-FR-005](spec.md#acceptance-criteria); E-103: replay seed và kiểm tra schema/count |
| FR-006 | 2 | MUST | PDF | Synthetic có thành phần trend. | [AC-FR-006](spec.md#acceptance-criteria); E-104: ablation trend và sensitivity |
| FR-007 | 2 | MUST | PDF | Synthetic có weekly seasonality. | [AC-FR-007](spec.md#acceptance-criteria); E-105: weekly factors/ACF kiểm chứng |
| FR-008 | 2 | MUST | PDF | Synthetic có semester start/end effects. | [AC-FR-008](spec.md#acceptance-criteria); E-106: boundary semester start/end |
| FR-009 | 2 | MUST | PDF | Synthetic có holiday effects. | [AC-FR-009](spec.md#acceptance-criteria); E-107: đối chiếu holiday/event manifest |
| FR-010 | 2 | MUST | PDF | Synthetic có marketing-campaign spikes. | [AC-FR-010](spec.md#acceptance-criteria); E-108: campaign ablation và effect bounds |
| FR-011 | 2 | MUST | PDF | Synthetic có random noise. | [AC-FR-011](spec.md#acceptance-criteria); E-109: cùng seed/khác seed; distribution check |
| FR-012 | 2,4 | MUST | PDF | Giải thích realism và document simulation logic. | [AC-FR-012](spec.md#acceptance-criteria); E-110: two-tier report, config freeze/access order, CCC fallback |
| FR-013 | 2,3,4 | MUST | PDF | Dictionary mọi synthetic field có name/type/unit/range/logic hoặc assumption. | [AC-FR-013](spec.md#acceptance-criteria); E-111: dictionaryequality vàEXTERNAL_VERIFIED_PAPER_TABLE_1 lineage |
| FR-014 | 2 | MUST | PDF | Xác định forecast horizon làm KPI. | [AC-FR-014](spec.md#acceptance-criteria); E-112: review A-007 và daily/weekly reconciliation |
| FR-015 | 2 | MUST | PDF | Xác định forecast error tolerance. | [AC-FR-015](spec.md#acceptance-criteria); E-113: review A-011; không claim đạt trước evaluation |
| FR-016 | 2 | MUST | PDF | Xác định staffing/marketing cost implications. | [AC-FR-016](spec.md#acceptance-criteria); E-114: kiểm tra A-017 và cost sensitivity |
| FR-017 | 2 | MUST | PDF | EDA phân tích trend. | [AC-FR-017](spec.md#acceptance-criteria); E-115: manual review trend figure và source label |
| FR-018 | 2 | MUST | PDF | EDA phân tích seasonality. | [AC-FR-018](spec.md#acceptance-criteria); E-116: seasonal plots; không suy weekday từ relative index |
| FR-019 | 2 | MUST | PDF | EDA phân tích autocorrelation. | [AC-FR-019](spec.md#acceptance-criteria); E-117: ACF plots và confidence interpretation |
| FR-020 | 2,4 | MUST | PDF | EDA decomposition trend/seasonal/residual. | [AC-FR-020](spec.md#acceptance-criteria); E-118: decomposition reconstruction và missing-day policy |
| FR-021 | 2 | MUST | PDF | EDA nhận diện outlier spikes. | [AC-FR-021](spec.md#acceptance-criteria); E-119: outlier evidence với campaign labels synthetic |
| FR-022 | 2 | MUST | PDF | So sánh patterns giữa category hoặc platform. | [AC-FR-022](spec.md#acceptance-criteria); E-120: paperTable1 mapping/M:1join, primarydomain comparisons vàrubric-only sign-off |
| FR-023 | 2 | MUST | PDF | Cleaning xử lý missing dates. | [AC-FR-023](spec.md#acceptance-criteria); E-121: FIX-01..FIX-06; zero/mask denominators, no-null-date imputation |
| FR-024 | 2 | MUST | PDF | Cleaning xử lý duplicates. | [AC-FR-024](spec.md#acceptance-criteria); E-122: duplicate fixture và join-count conservation |
| FR-025 | 2 | MUST | PDF | Cleaning xử lý inconsistent course/category labels. | [AC-FR-025](spec.md#acceptance-criteria); E-123: label mapping review và collision check |
| FR-026 | 2 | MUST | PDF | Cleaning xử lý anomalies/gaps/implausible counts. | [AC-FR-026](spec.md#acceptance-criteria); E-124/E-119: DQ-001..DQ-009 disposition và domain checks |
| FR-027 | 2,4 | MUST | PDF | Cleaning có before/after comparisons. | [AC-FR-027](spec.md#acceptance-criteria); E-125/E-115..E-120: TASK-107 post-cleaning reconciliation |
| FR-028 | 2 | MUST | PDF | Tạo calendar features day-of-week/month/semester/holiday. | [AC-FR-028](spec.md#acceptance-criteria); E-201: future-calendar allowed, metadata availability check |
| FR-029 | 2 | MUST | PDF | Tạo lagged enrollment features. | [AC-FR-029](spec.md#acceptance-criteria); E-202: perturb future actual không đổi prediction trước cutoff |
| FR-030 | 2 | MUST | PDF | Tạo rolling-average features. | [AC-FR-030](spec.md#acceptance-criteria); E-203: hand-computed shifted windows |
| FR-031 | 2 | MUST | PDF | Encode categorical variables. | [AC-FR-031](spec.md#acceptance-criteria); E-204: train-only/unseenlabel vàpublished-domain namespace validation |
| FR-032 | 2 | MUST | PDF | Scale numerical features khi phù hợp. | [AC-FR-032](spec.md#acceptance-criteria); E-205: scaler fit boundaries và model-specific rationale |
| FR-033 | 2,4 | MUST | PDF | Train/validation split theo chronology, không shuffle. | [AC-FR-033](spec.md#acceptance-criteria); E-206: fold boundary/purge checks |
| FR-034 | 2 | MUST | PDF | Huấn luyện ít nhất một classical forecasting approach. | [AC-FR-034](spec.md#acceptance-criteria); E-207: classical fold results/model card |
| FR-035 | 2 | MUST | PDF | Huấn luyện ít nhất một ML forecasting approach. | [AC-FR-035](spec.md#acceptance-criteria); E-208: ML fold results/model card |
| FR-036 | 2,3 | MUST | PDF | So sánh các forecasting approaches. | [AC-FR-036](spec.md#acceptance-criteria); E-209: commonkeys/runtime vàI-08 origin-count/power limitations |
| FR-037 | 3,4 | MUST | PDF | Đánh giá MAE. | [AC-FR-037](spec.md#acceptance-criteria); E-210: metric hand calculation |
| FR-038 | 3,4 | MUST | PDF | Đánh giá RMSE. | [AC-FR-038](spec.md#acceptance-criteria); E-211: metric hand calculation |
| FR-039 | 3,4 | MUST | PDF | Đánh giá MAPE. | [AC-FR-039](spec.md#acceptance-criteria); E-212: zero/mixed/all-zero fixtures theo A-012 |
| FR-040 | 3 | MUST | PDF | Dùng rolling-origin hoặc walk-forward backtesting. | [AC-FR-040](spec.md#acceptance-criteria); E-213: origin/block manifest, purge và sample/dependence checks |
| FR-041 | 3 | MUST | PDF | Chọn final model có căn cứ. | [AC-FR-041](spec.md#acceptance-criteria); E-214: selectionfreeze, per-origin baseline comparison vàI-08 limitations |
| FR-042 | 3 | MUST | PDF | Định lượng forecast uncertainty bằng prediction intervals. | [AC-FR-042](spec.md#acceptance-criteria); E-215: calibrationgate, threeintervalstates, aggregateerrors vàNOT_ESTIMABLE testCI |
| FR-043 | 3 | MUST | PDF | API FastAPI/Flask trả N-day-ahead enrollment forecast. | [AC-FR-043](spec.md#acceptance-criteria); E-301: API-01..API-07 point-first/mixed-state/strict/domainmapping fixtures PLANNED |
| FR-044 | 3 | MUST | PDF | Streamlit hiển thị lịch sử/forecast với bands. | [AC-FR-044](spec.md#acceptance-criteria); E-302: DEMO-01 actual-band scenario vàthree-state screenshots PLANNED |
| FR-045 | 1,3,4 | MUST | PDF | Deployment cloud free tier có live link API/dashboard. | [AC-FR-045](spec.md#acceptance-criteria); E-303: live URL/time/smoke evidence; không thực hiện trước duyệt |
| FR-046 | 3 | MUST | PDF | So actual với predicted khi dữ liệu mới đến để track drift. | [AC-FR-046](spec.md#acceptance-criteria); E-304: deterministic SIMULATED REPLAY with arrival watermark |
| FR-047 | 3 | MUST | PDF | Monitor rolling MAE. | [AC-FR-047](spec.md#acceptance-criteria); E-305: rolling MAE calculation and late arrivals |
| FR-048 | 3 | MUST | PDF | Monitor rolling MAPE. | [AC-FR-048](spec.md#acceptance-criteria); E-306: rolling MAPE zero-window fixture |
| FR-049 | 3,4 | MUST | PDF | Monitoring dashboard hoặc report hoạt động. | [AC-FR-049](spec.md#acceptance-criteria); E-307: replay outputs/manual dashboard evidence |
| FR-050 | 3,4 | MUST | PDF | Định nghĩa retraining triggers. | [AC-FR-050](spec.md#acceptance-criteria); E-308: trigger/borderline/no-trigger scenarios |
| FR-051 | 3 | MUST | PDF | Thảo luận limitations và future improvements. | [AC-FR-051](spec.md#acceptance-criteria); E-403: M-05/M-06/I-07/I-08 validity/business/statistical-strength checklist |
| FR-052 | 3 | MUST | PDF | Trình bày live hoặc recorded demo. | [AC-FR-052](spec.md#acceptance-criteria); E-404: rehearsal checklist và recording/live evidence |
| FR-053 | 3,4 | MUST | PDF | Deliver source code notebooks/scripts qua GitHub repository. | [AC-FR-053](spec.md#acceptance-criteria); E-405: repository review; không init/commit/push lượt này |
| FR-054 | 3 | MUST | PDF | Deliver data dictionary Excel hoặc Markdown. | [AC-FR-054](spec.md#acceptance-criteria); E-406: manual dictionary deliverable review |
| FR-055 | 3 | MUST | PDF | Deliver final report PDF. | [AC-FR-055](spec.md#acceptance-criteria); E-407: rendered PDF page review và citation/evidence audit |
| FR-056 | 3 | MUST | PDF | Deliver slides PPTX. | [AC-FR-056](spec.md#acceptance-criteria); E-408: rendered slides and numerical reconciliation |
| NFR-001 | 1,4 | MUST | PDF | Code do team members tự viết. | [AC-NFR-001](spec.md#acceptance-criteria); E-001: human review permission/authorship; Q-001/G4 |
| NFR-002 | 1 | MUST | PDF | Không dùng no-code/AutoML. | [AC-NFR-002](spec.md#acceptance-criteria); E-002: dependency/tooling review |
| NFR-003 | 1,3 | MUST | PDF | Chỉ dùng cloud free tier. | [AC-NFR-003](spec.md#acceptance-criteria); E-003: dated official quota evidence và budget guard, G2 |
| NFR-004 | 4 | MUST | PDF | Evidence rõ cho realism/EDA/cleaning/features/evaluation/deployment/monitoring/originality. | [AC-NFR-004](spec.md#acceptance-criteria); E-004: grading-to-evidence checklist |
| NFR-005 | 1 | MUST | ENGINEERING; yêu cầu lượt này | Raw/PDF immutable; thao tác trong sandbox, không commit/push. | [AC-NFR-005](spec.md#acceptance-criteria); E-005: final SHA256/file-list comparison |
| NFR-006 | 1,2 | MUST | ENGINEERING; A-005/A-006 | Field-level provenance OBSERVED/DERIVED/SYNTHETIC/ASSUMED và external published metadata có source/version rõ. | [AC-NFR-006](spec.md#acceptance-criteria); E-006: fieldprovenance/domainmap source/version contract |
| NFR-007 | 1,3 | MUST | ENGINEERING; privacy/license G4 | Tối thiểu hóa dữ liệu cá nhân và xác minh license trước sharing. | [AC-NFR-007](spec.md#acceptance-criteria); E-007: source-license verified; attribution/privacy/publication checks PLANNED/BLOCKED |
| NFR-008 | 2 | MUST | ENGINEERING; A-010 | Reproducible seed/config/environment/data manifest. | [AC-NFR-008](spec.md#acceptance-criteria); E-008: seed replay and version manifest |
| NFR-009 | 2,3 | MUST | ENGINEERING mở rộng FR-033; A-008 | Không leakage từ future target/entity/outcome/transform fitting. | [AC-NFR-009](spec.md#acceptance-criteria); E-009: temporal mutation + entity/calibration overlap audit |
| NFR-010 | 3 | MUST | ENGINEERING; A-013/A-021 | Counts nonnegative; API validation/errors/health/runtime measurable. | [AC-NFR-010](spec.md#acceptance-criteria); E-010: null/finitebound/status validation vàtimedwarmsmoke PLANNED |
| NFR-011 | 3,4 | MUST | ENGINEERING; evidence discipline | Không claim PASS cho test chưa chạy; kiểm tra manual cụ thể. | [AC-NFR-011](spec.md#acceptance-criteria); E-011: reference/status audit |
| NFR-012 | 4 | MUST | ENGINEERING; yêu cầu lượt này | Spec-first, ADR trước đổi scope; tuân phạm vi G1 được duyệt và G2–G6. | [AC-NFR-012](spec.md#acceptance-criteria); E-012: gate/ADR/task synchronization review |

## Assumptions

Các lựa chọn/ngưỡng A dưới đây giữ **scenario assumptions/PROPOSED cho implementation**, dù bounded design được G1 chấp thuận để lập M1 planning theo ADR-019. TASK-101 ghi đầy đủ proposal, không coi q/c/B/tolerance là business-verified. Riêng A-005 giữ ID lịch sử nhưng semantic facts đã EXTERNAL VERIFIED qua S-OU; risk LOW áp dụng phần chọn/áp metadata, không gọi facts là giả định. Có thêm A-025 cho interval feasibility.

| ID | Risk | Proposed assumption | Rationale/evidence | Task kiểm chứng |
|---|---|---|---|---|
| A-001 | MEDIUM | Operations planner và marketing planner là actors; giảng viên/team là reviewer. | PDF p1 nêu chức năng, không định danh người dùng. | TASK-101 |
| A-002 | MEDIUM | Daily canonical synthetic; forecast week là các block7 ngày sau as_of; phần lẻ ghi covered_days/partial, không tự prorate staffing/budget; weekly model là sensitivity. | 22 run có 167–478 ngày, API yêu cầu N-day; daily giữ event effects. | TASK-101 |
| A-003 | HIGH | Observed estimand=recorded_known_date_signups: COUNT DISTINCT (module,presentation,student) theo relative_day; synthetic target là new-signup scenario; true_enrollment_demand là business estimand chưa identifiable từ snapshot. | 32548 known-date rows và45 undated quarantine; không suy re-registration hay active stock. | TASK-102 |
| A-004 | HIGH | Primary grouping observed/synthetic=published_domain từ S-PAPER-T1: AAA/BBB/GGG→Social Sciences; CCC/DDD/EEE/FFF→STEM. SIM_CAT01..03 chỉ optional scenario_group, disabled mặc định, không business category chính. | Mapping fact EXTERNAL_VERIFIED_PAPER_TABLE_1; dùng broad domain như course category là proposed choice, chỉ Q-004 rubric equivalence còn cần sign-off. Module→domain1:1; run/day join M:1, không tăng rows/count. | TASK-103, TASK-105 |
| A-005 | LOW | EXTERNAL VERIFIED S-OU: registration/unregistration là ngày so với start; module duration theo ngày; B=tháng2/J=tháng10. Giữ ID để trace, không còn working semantic assumption HIGH. | Chưa biết exact day-of-month; local header module_presentation_length đối chiếu ý nghĩa length, không tự rename raw hay suy actual dates/completeness. | TASK-102 |
| A-006 | HIGH | SYNTHETIC calendar2024-01-01+t, t=0..1095; scenario term starts01-02 và01-10 mỗi năm để khớp tháng OU. | Ngày01, holiday/end windows là ASSUMED; không phải actual historic start day; không anchor2013/2014 runs vào lịch thật. | TASK-103 |
| A-007 | MEDIUM | Default horizon28 ngày; API integer1..56 chỉ khi point support validated; báo cáo4tuần, tối đa8tuần; horizon support thực tế chưa đo. | PDF chỉ nói coming weeks và N-day, không định N. | TASK-101 |
| A-008 | HIGH | H28 tuning365/393/421→freeze449; calibration449..925 step28 (18candidate origins); primary871/899/927 chỉdiagnostic; test955/983→labels956..1011; replay1012..1095. H56 riêng, calibration533..869 step56 chỉ7origins. | Chưa backtest; minimum train365; no reuse selection labels for calibration; A-025 determines eligibility, không21raw residual/horizon thành independent evidence. | TASK-202 |
| A-009 | HIGH | Trong W_run=[min_known_day,max_known_day], snapshot treated as fixed complete list of dated records: recorded_known_date_signups ở ngày không row=0. Ngoài W không extrapolate. true_enrollment_demand vẫn UNKNOWN; sensitivity unknown-mask che các no-row days. | 44.6984% là no-row rate, không measured missing-demand rate;45 undated rows quarantine, không gán ngày; giả định không bảo đảm toàn platform. | TASK-106 |
| A-010 | MEDIUM | Seed42 main/43–44 stress; OULAD2013-only parameters frozen trước2014. Hai tầng: synthetic holdout đo simulation-internal forecast accuracy;2014 chỉ post-freeze relative-profile/run-total sensitivity. | Không dùng2014 retune; không đồng nhất nguồn synthetic/real hoặc biến seed variants thành independent histories; log config hash và access order. | TASK-103 |
| A-011 | MEDIUM | KPI proposed: tuning macro-course MAE không tệ seasonal naive trên cùng eligible course/origin/day keys (ngưỡng chênh lệch<=0); interval nominal target90%, empirical85–95% là diagnostic target, chỉ xét khi A-025 đủ calibration; không coverage guarantee. | n_raw>=100 không thay n_effective/independent-origin checks; báo confidence limits và insufficient slices. | TASK-101 |
| A-012 | MEDIUM | MAPE=100*mean(abs(y-p)/y) với y>0; báo zero_count, n_valid/n_pairs; all-zero=undefined; coverage<20% gắn LOW_COVERAGE; WAPE/sMAPE optional bổ sung. | Không thay MAPE bắt buộc bằng metric khác; micro/macro đều công bố. | TASK-206 |
| A-013 | MEDIUM | Observed/synthetic realized y là integer>=0; point forecast là kỳ vọng float>=0; interval lower floor(max(0,min(point,L))), upper ceil(max(point,U)); staffing dùng ceil. | Đánh giá point chưa làm tròn; interval đo lại coverage sau constraint. | TASK-301 |
| A-014 | MEDIUM | Default interval_mode=prefer_calibrated: point forecast hợp lệ trả200 kể cả interval thiếu; CALIBRATED nếu A-025 đủ, EXPLORATORY nếu có residual method, còn lại UNAVAILABLE/null bounds. require_calibrated opt-in mới409INSUFFICIENT_CALIBRATION. | Không nominal claim ở exploratory/unavailable; interval_level=null, warnings và evidence đầy đủ. Hai test blocks không certify90%coverage; aggregate-domain/week cần aggregate-error calibration riêng. | TASK-207, TASK-301 |
| A-015 | MEDIUM | Monitoring SIMULATED REPLAY; forecast phải được lưu trước watermark actual arrival. | Không có live actual streaming nguồn này. | TASK-304 |
| A-016 | MEDIUM | Rolling28 mature target dates, n>=20; alert nếu MAE>1.25*ref hoặc MAPE>1.25*ref trong2 windows; MAPE coverage>=20%; ref<=1e-8 dùng MAE>2 signups/day hoặc MAPE>5%; drift PSI>0.2 với n>=100. | Ngưỡng scenario; alert là recommendation, retrain/deploy cần approval; so cùng horizon support. | TASK-304 |
| A-017 | HIGH | Onboarding40signups/instructor-week và10triệuVND/staff-week; marketing budget2triệuVND/tuần. Existing staff là scenario input riêng; recommendation=ceil(E/40), additional=max(0,recommended−existing), post-plan capacity riêng. Marketing primary weights dùng slack existing capacity, không rounded recommended capacity. | Pure scenario heuristic, không active teaching/ROI optimum; Q-011 sign-off. Boundary39/40/41/79/80/81, staff-cost/budget/zero-slack/rounding sensitivity PLANNED; existing capacity thiếu thì không bịa từ recommendation. | TASK-101, TASK-401 |
| A-018 | HIGH | FastAPI + Streamlit; hosting ứng viên Render/Hugging Face Spaces/Streamlit Community Cloud, chưa chọn provider hoặc xác minh quota. | Không network/cost/deploy lượt này; phải G2/G4. | TASK-303 |
| A-019 | LOW | Effort person-days ước lượng; roles 4–5 người là suggested allocation, không định danh nhân sự; milestones không official dates. | PDF p3–4 đề xuất roles; dates đều placeholder. | TASK-003 |
| A-020 | HIGH | Chỉ được sửa docs; AI coding/cloud/public upload chưa có quyền. OU/UCI CC BY4.0 đã verify nhưng attribution/change notices/local-source trace và privacy/repo release vẫn phải review. | Metadata/license web read-only được cho phép ở revision; G1 không miễn G4; thiếu AI permission thì sinh viên tự code. | TASK-003 |
| A-021 | LOW | Quy mô demo 7 synthetic courses ×1096 ngày=7672 daily rows; warm API p95<2s tại 1 request đồng thời, batch<=56/course; không cam kết cold start/SLA. | Performance proposal, không PDF mandate hoặc benchmark đã chạy. | TASK-301 |
| A-022 | MEDIUM | Naive last-value và seasonal-naive lag7 là benchmark SHOULD; ETS classical, lag-based tree ML; scaling identity cho tree có document. | Lựa chọn engineering; PDF yêu cầu so classical và ML, ví dụ công nghệ không bắt buộc. | TASK-203 |
| A-023 | HIGH |2013 calibration volumes/relative profiles; synthetic realism±20% theo module có support là proposal. Sau freeze,2014 so run totals, normalized profiles, pre-start shares và no-row-policy sensitivity; CCC pooled fallback riêng. |2014 không dùng chỉnh generator/model; chênh lệch phải báo cáo. Hai tầng không chứng minh live real-demand forecasting/marketing effect. | TASK-103 |
| A-024 | MEDIUM | Không dùng student demographics/final_result/score/VLE làm forecast features; aggregate registration tối thiểu; overlap entities kiểm bằng ID trong memory rồi không export. | Giảm privacy/leakage; SV duplicates không ảnh hưởng target flow khi không join. | TASK-102 |

| A-025 | HIGH | Interval gate giữ >=12non-overlap origin candidates, n_effective>=10; course-specific>=1, cross-course residual pool>=5representedcourses. Aggregate-domain/week là single aggregate target series, dùng actual aggregate residuals và temporal gate; không phải hạ5pool rule cho domains3/4courses. | Joint course/horizon vector không7independent samples; n_eff chưa đo. Calibration eligibility không test power:3tuning/2testblocks chỉ descriptive evidence; insufficient→prefer mode200exploratory/null, strictopt-in409. | TASK-207 |

## Ambiguity ledger

Không hỏi cho chi tiết có thể tự chọn: đã có phương án tạm có nhãn. G2/G4 future actions giữ BLOCKED, không cản spec local. Các Q HIGH chưa được phép hiểu thành đã duyệt. Không có conflict G3 không thể chọn ở phạm vi tài liệu hiện tại.

| Q | Risk | Source page/data evidence | Vấn đề | Phương án/selection | A & lý do | Verify action | Gate | Status |
|---|---|---|---|---|---|---|---|---|
| Q-001 | HIGH | PDF p1,4: code team-authored | AI-generated submission code có được phép? | Chỉ docs/review; nếu chưa có phép thì team tự viết. | A-020 | Giảng viên xác nhận phạm vi hỗ trợ AI trước coding bằng AI. | G4 | OPEN — không chặn docs, chặn AI coding |
| Q-002 | HIGH | S-OU/S-UCI EXTERNAL VERIFIED CC BY4.0; Kaggle unreadable; local hashes có | License đã rõ, release còn cần gì? | Ghi attribution/license link/change notice, source hashes và mirror-version uncertainty; không tự public IDs. | A-020 | Review local provenance, privacy, account/repo ownership trước publication. | G2/G4 release | PARTIALLY_RESOLVED_LICENSE — release OPEN |
| Q-003 | HIGH | S-OU B=Feb/J=Oct; thiếu exact day/start_date | Calendar thật của từng run? | Chỉ year/month known; observed relative; synthetic start01-02/01-10 ASSUMED riêng. | A-005, A-006 | Cần exact-date metadata nếu muốn historic weekdays/calendar; không tự nối runs. | G1/G4 nếu cần metadata | OPEN |
| Q-004 | HIGH | PDFp2 FR-022; S-PAPER-T1 | Published domain có đáp ứng category rubric? | 2026-11-18: 2published-domain categories primary;7modules supplemental; không taxonomy mới/thay data. | A-004; ADR-020 | Internal design chủ dự án chấp thuận; rubric chưa nghiệm thu; không nâng FR-022PASS. | G6 internal vs submission riêng | INTERNAL_DESIGN_ACCEPTED; Q-004_RUBRIC_PENDING |
| Q-005 | LOW | S-OU official description, read2026-11-17 | Semantics offset/duration? | EXTERNAL VERIFIED; giữ missing exact calendar day ở Q-003. | A-005 | TASK-102 lưu source citation/access date và contract local-header mapping; không cần permission lại để dùng metadata đã đọc. | DOCS; future contract review G6 | RESOLVED_EXTERNAL |
| Q-006 | HIGH |44.6984% no-row trong defined spans;45 undated rows | Zero của estimand nào? | recorded_known_date_signups zero-complete-in-snapshot dưới A-009; true_enrollment_demand unknown; unknown-mask sensitivity. | A-009 | Fixtures zero vs unknown vs out-of-span; sum known32548 và quarantine45; sign-off observation window/coverage assumption. | G1 | OPEN — POLICY_PROPOSED |
| Q-007 | MEDIUM | PDF p1–3 không ghi N | Horizon N và duration simulation? | 28 default/56 max, 1096 daily points/course. | A-006, A-007 | Duyệt scenario/horizon bằng business charter. | G1 | DOCUMENTED_FOR_M1_PLANNING — charter proposal, chưa business/performance validated |
| Q-008 | HIGH | PDFp2,4 realism; synthetic same-generator test | Internal vs external validity đủ chưa? | Synthetic chronological metrics là internal;2014 post-freeze sensitivity riêng, no retune; observed relative baseline chỉ khi coverage policy/eligibility đủ. | A-010, A-023 | Freeze/access log; báo2014 mismatch và CCC fallback, không claim live external validity. | G1/G6 | OPEN |
| Q-009 | MEDIUM | Không có actual arrival feed; PDF p3 monitoring | Actual streaming hay replay? | SIMULATED REPLAY arrivals. | A-015 | G1 duyệt replay label; demo kiểm saved-before-actual. | G1 | OPEN |
| Q-010 | HIGH | A-025calibration chưa đo;3tuning/2testoriginblocks | Tách point availability, interval evidence và test strength thế nào? | prefer_calibrated default200point; CALIBRATED/EXPLORATORY/UNAVAILABLE rõ; require_calibrated opt-in409; n_eff gate không coverage guarantee. | A-014, A-025 | Fixture3states+strict/error; report conditional samplecounts/CIstatus NOT_ESTIMABLE khi chỉ2testblocks; demo>=1actual residual-based band scenario. | G1/G6 | OPEN |
| Q-011 | HIGH | PDF không ratios/costs; ceil capacity tạo jump ở40/80 | Existing vs recommended staffing và marketing sensitivity? | Chấp nhận onboarding-only; capacity40 registrations/person-week; cost10triệuVND/person-week; marketing2triệuVND/week toàn scenario; existingstaff độc lập; marketing existingcapacity; không prorate partialweeks hoặc giả định điều chuyển. | A-017; tham số ASSUMED | User chấp nhận scenario ngày2026-11-18; baseline từngcourse/week và roster phải được khai báo khi chạy, không suy từ recommendation; runtime TASK-401 vẫn PLANNED. [Decision](review-report.md#m1--final-decisions-và-g6-review-2026-11-18). | G1/G6 | ACCEPTED_SCENARIO; PARAMETERS_ASSUMED |
| Q-012 | HIGH | PDF p1,3 cloud ví dụ; chưa network | Provider/quota/token/free-tier quyền? | FastAPI/Streamlit local design; provider deferred. | A-018 | Dated official quotas + permission trước cloud. | G2/G4 | OPEN — deployment BLOCKED |
| Q-013 | MEDIUM | PDF p4 tất cả [insert date] | Deadline chính thức? | Milestones theo dependency, không tự đặt ngày. | A-019 | Giảng viên điền lịch; không block spec. | G1 | OPEN |
| Q-014 | MEDIUM | SV 787170 exact duplicates; business key không unique | Trùng SV là duplicate lỗi hay event hợp lệ? | Không auto-delete; exclude khỏi target, giữ audit. | A-024 | Official grain clarification nếu sau này dùng click features. | G1 | OPEN |
| Q-015 | MEDIUM | studentInfo final_result; assessments score | Future outcomes làm features? | Loại bỏ outcomes/demographics khỏi pipeline. | A-024 | Leakage audit trước model. | G1/G6 | RESOLVED_BY_PROPOSAL |
| Q-016 | MEDIUM | 22 run span 167–478; weeks25–69 | Daily hay weekly model? | Daily canonical, weekly reporting; weekly sensitivity optional. | A-002 | Compare sparsity/backtest sensitivity sau G1. | G1 | DOCUMENTED_FOR_M1_PLANNING — charter proposal, chưa business/performance validated |
| Q-017 | HIGH | 1801 students nằm cả 2013 và 2014 | Shared entities/calibration leakage? | Không student features; calibration2013,2014 locked sensitivity; báo entity overlap. | A-008, A-010, A-024 | Partition manifest và mutation/leakage tests. | G1/G6 | OPEN |
| Q-018 | MEDIUM | PDF p2 không tolerance, p3 bắt MAPE | Tolerance và actual=0? | A-011 validation targets; A-012 zero policy, không substitute MAPE. | A-011, A-012 | Duyệt metric charter trước evaluation. | G1 | DOCUMENTED_FOR_M1_PLANNING — charter proposal, chưa business/performance validated |
| Q-019 | HIGH | git status báo not a git repository | Repo GitHub và public release? | Chỉ plan source deliverable; không git init/commit/push. | A-020 | User/team tạo repository và duyệt publication/license ở lượt sau. | G2/G4 | OPEN |
| Q-020 | HIGH | Observed relative index; API N-day PDF p3 | API date/as_of diễn giải thế nào? | Chỉ API synthetic calendar dated; observed relative product không expose calendar giả. | A-005, A-006, A-007 | Contract review date bounds, unknown history=422/409, no fallback fabricated history. | G1 | OPEN |

## Data inventory references

[Inventory/schema/key/join](data-audit.md#inventory-và-integrity) và [coverage per run](data-audit.md#coverage-per-run) là evidence đo. 7 modules/22 runs; 32593 registration rows, 32548 known-date, 45 unknown; 28785 students; 32312 negative registration index; relative span167/243.5/478 min/median/max; 44.698370% conditional no-record days; SV787170 full duplicates. Không dùng name match thay content audit.

Observed offset semantics đã EXTERNAL VERIFIED (A-005/Q-005). CSV không category column nhưng published academic domains đã có từ S-PAPER-T1; chưa có detailed subject taxonomy/platform, exact start day hoặc platform-demand completeness. FR-022 giữ nguyên PDF; chỉ equivalence broad domain→course category chờ rubric sign-off, không dùng SIM_CAT làm grouping chính. [ADR](decisions.md) ghi các alternatives và tác động; [traceability](traceability.md) nối từng requirement đến tasks/artifacts/evidence.


## External evidence và attribution

S-OU/S-UCI đã đọc trực tiếp 2026-11-17; license CC BY4.0 và relative semantics là EXTERNAL VERIFIED, không phải yêu cầu bổ sung từ PDF. Attribution dự kiến: Kuzilek, Hlosta & Zdrahal, OULAD; [UCI dataset DOI](https://doi.org/10.24432/C5KK69); [OU publication citation](https://doi.org/10.1038/sdata.2017.171); [CC BY4.0](https://creativecommons.org/licenses/by/4.0/), attribution và change notice đã đối chiếu EXTERNAL VERIFIED2026-11-17; ghi derived/synthetic changes. Citation không chứng minh file local là mirror/version cụ thể: pin bằng7SHA256 của audit, không bịa version. Kaggle license/version không đọc được, không gọi VERIFIED. Chưa upload/share/deploy hay gọi dataset APIs.

## Published-domain metadata contract — M-05

Nguồn [paper Table1](https://pmc.ncbi.nlm.nih.gov/articles/PMC5704676/), Kuzilek et al.(2017), DOI10.1038/sdata.2017.171; kiểm2026-11-17. Đây là external published metadata, không sinh từ CSV hoặc fitted từ target. Contract version `OULAD_2017_TABLE_1`.

| code_module | published_domain | source | mapping_version |
|---|---|---|---|
| AAA | Social Sciences | EXTERNAL_VERIFIED_PAPER_TABLE_1 | OULAD_2017_TABLE_1 |
| BBB | Social Sciences | EXTERNAL_VERIFIED_PAPER_TABLE_1 | OULAD_2017_TABLE_1 |
| CCC | STEM | EXTERNAL_VERIFIED_PAPER_TABLE_1 | OULAD_2017_TABLE_1 |
| DDD | STEM | EXTERNAL_VERIFIED_PAPER_TABLE_1 | OULAD_2017_TABLE_1 |
| EEE | STEM | EXTERNAL_VERIFIED_PAPER_TABLE_1 | OULAD_2017_TABLE_1 |
| FFF | STEM | EXTERNAL_VERIFIED_PAPER_TABLE_1 | OULAD_2017_TABLE_1 |
| GGG | Social Sciences | EXTERNAL_VERIFIED_PAPER_TABLE_1 | OULAD_2017_TABLE_1 |

Mapping key module unique7/7; every run/day row joins many-to-one. Future pipeline rejects duplicate/unknown mapping keys, asserts before/after row count and signup totals equal. `published_domain_source` và `module_domain_mapping_version` phải theo field-level lineage. Broad domains không subject taxonomy chi tiết hoặc platform metadata; residual aggregation theo domain không tạo thêm independent origins.

Round2 statistical note I-08:3tuning origins và2final-test origins không đủ kết luận robust model superiority/coverage. Prioritize seasonal-naive benchmark; report per-origin paired loss/sensitivity, counts và NOT_ESTIMABLE nếu coverage CI không credible; statistical power chưa ước lượng, không target80%power giả. Giữ nguyên timeline/split/replay reserve, đổi cần ADR/G1.

## TASK-101 và quyền G1 hiện tại

[Charter](../reports/business-understanding.md) đã hoàn tất tài liệu E-101 (phần contract)/E-112/E-113/E-114; Q-004/Q-011 vẫn OPEN/PENDING, không tự điền reviewer hoặc approval. Bounded design daily synthetic + weekly aggregation, observed relative riêng, paper domains, two-tier evaluation, anti-leakage, point-first honest uncertainty được dùng cho M1 planning theo ADR-019. Trước approval là STOPPED_AT_G1; hiện STOP_AT_G4 trước AI submission code. Không blanket chấp thuận mọi A/ADR hoặc tiếp TASK-102 tự động.
