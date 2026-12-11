# Architecture Decision Records

## ADR-023 — TASK-207 scoped pre-final-test closure, provenance context và as-of replay

- **Status:** ACCEPTED_FOR_INTERNAL_SCOPED_WORKFLOW,2026-11-19;theo prompt “TASK-207 CLOSURE, VERIFICATION & TASK-208 TRANSITION”. Chỉ fixes/focusedverification/scoped207acceptance/pre-test208review;không final-test unlock/read/predict/refit/score hoặcTASK301.
- **Boundary:** TASK207 chỉ DONE/SCOPED_PRE_FINAL_TEST_ACCEPTED sau E214PASS và mandatory E215_PRE_FINAL_TESTPASS,complete focused suite mới chạy một invocation,snapshot/replay/chronological guard/arithmetic/sourceintegrity checksPASS. E215full-scope không ghiPASS;E215_FINAL_TEST vẫnDEFERRED thuộcTASK208/ADR022. CALIBRATED không là điều kiệnđóngtask khi A025 đúngfully yieldsEXPLORATORY/UNAVAILABLE.
- **Provenance:** giữ original recipe/result/verificationJSON nguyênbytes;6content snapshots (4governance+2implementation) chỉ nhận khi SHA256exactmatch original recipe.4authorizedmetadata before/after phải khớp recorded receipt. Context-v2 phân biệt82immutable predecessor scientific pins,6immutable freeze snapshots,2newexecution source pins và4approvedcurrentgovernance revisions. Không bỏ checksum,khôngsilently thay historicalhash. Context selfdigest/recipe-filehash/parameter-method equality/82scientificpins mandatory;unauthorized data/config/model/source/method changes FAIL_CLOSED. Mỗi governance/source evolution tiếp theo cần context version mới rõ ràng,không genericskip.
- **Chronology:** một shared monotonically increasing as-of clock choH28/H56;freeze events tại449/533;calibration labels chỉ I/O khi window kết thúc;diagnostic bands dựng tại originalorigin t với only residual windows end<=t,diagnostic labels/scoring tách ra tới t+H. Cache/calibration vàdiagnostic purposes riêng,không retune/chuyển phases đểđọc future labels. Finaltest>=956 alwaysforbidden. Existing offline v1 read-all-cal-then-diagnostic không được gọi strict chronological;v2 là offline chronological as-of replay,không historical/blinded holdout.
- **Scientific invariants:** freeze chosenML/modelparams/origins/policyA008/A014/A025 giữ;quantile/aggregate/week/rounding/n_eff/three-state logic không thay. H28K18/H56K7,diag3/2blocks,independence/credibleCIunknown vàallEXPLORATORY có thể là kết quả đúng. Nếu scientificprojection differs,v1 khôngoverwrite,versioned replacement phải giải thích vàacceptance chưaPASS cho tới resolve.
- **TASK208:** chỉ PRE_FINAL_TEST_REVIEW được mở sau207scopedacceptance. Owner TechnicalLead/Evaluation;reviewmodelselection/freeze/calibration/access/provenance/testplan. TASK208 IN_PROGRESS/PRE_FINAL_TEST_REVIEW_COMPLETE không DONE;M2G6/globalsubmission/cloud/publication vẫnpending. Explicit userapproval riêng cho exact final-test unlock/labelreads/newprediction/fitting/scoring;origin983refit phải nêu riêng. Projectfinalmetrics/coverage-width/CI/support/paired obligations giữ nguyên;không xóa68requirements/AC/EIDs.
- **Stop:** criticalproof failure→STOP_TASK207_TECHNICAL_FAILURE;missingmandatory scoped evidence→STOP_TASK207_ACCEPTANCE_BLOCKED;207acceptance+208pretestreview→STOP_TASK208_AWAITING_FINAL_TEST_APPROVAL.

## ADR-022 — Scoped TASK-206 acceptance và hậu-freeze final-test gate

- **Status:** ACCEPTED_FOR_INTERNAL_SCOPED_WORKFLOW,2026-11-19. Căn cứ quyết định của chủ dự án trong prompt “TASK-206 SCOPED ACCEPTANCE → TASK-207 IMPLEMENTATION” ở phiên này. Không academic submission/instructor/cloud/publication approval.
- **Conflict và quyết định:** TASK-206 completion boundary là tuning-only comparison/E-209…E-212 trên frozen common keys,2published categories,H28primary/H56sensitivity riêng. Final-test metrics không là prerequisite của TASK-206 vì model/interval recipe phải được chọn và freeze ở TASK-207 trước final-test. Không xóa nghĩa vụ test khỏi project. Không yêu cầu real-data two-run replay cho scoped DoD này;test fixture determinism và single-run semantic checksum phải công bố đúng giới hạn.
- **Acceptance:** independent existing-evidence verification63/63tests/exit0/504keys/model/2016values/1472metrics/80paired/1472coverage,81protected/3source/8outputchecksumsMATCH;metric arithmetic/paired/reference/stage/scope PASS. Khi registry/DAG nhất quán,TASK-206 DONE/SCOPED_TUNING_ONLY_ACCEPTED;final-test metrics DEFERRED_FINAL_TEST_LOCKED.
- **TASK-207 boundary:** FR-041/E-214 tuning-only model selection/recipefreeze trước calibration labels;FR-042/E-215 actual calibration/diagnostics/eligibility/aggregate errors. Giữ ADR-015/017/020/021 và A-008/014/025,không thay threshold/schedule/modelparameters. TASK-207 chỉ DONE khi mandatory scoped E214/E215 có đủ evidence;không tự coi testsPASS là wholeDoD.
- **Nghĩa vụ hậu-freeze:** TASK-208 owner ML Engineer—Evaluation/Technical Lead;project decision owner là người dùng. Trước execution cần TASK-207 recipe hash/selection provenance,calibration+diagnostic receipts/limitations,fallback policy,protected integrity,explicit final-test approval riêng cho exact unlock/read/fit/score actions. Không cho quyền đó ở prompt này. Sau approval mới tạo final-test predictions mới theo frozen recipes trên same keys,giữ original frozen JSON nguyên;H28origins955/983,H56origin955,không retune;983maturedhistory refit chỉ khi được phép riêng. DoD hậu-freeze: MAE/RMSE/MAPE/support/zero coverage của model comparisons,per-origin paired loss,interval coverage/width/CIstatus và sample limits;E-209…E-212/E-214/E-215 traced as deferred final-test components trong TASK-208 review. Không dùng test để chọn lại model/method/buckets. Gate outcome phải ghi riêng,không blanket M2G6.
- **Dependency boundary:** TASK-208 final-test substep có thể được phê duyệt riêng sau TASK-207 PRE_TEST_TECHNICAL_PACKAGE_COMPLETE;không yêu cầu final-test evidence để đạt chính entry gate đó. TASK207PARTIAL vì deferred E215final components không tạo circular DoD. TASK208 toàn bộ vẫnNOT_OPENED;không blanket M2/G6 approval.
- **Integrity/versioning:** cho phép sửa đúng governance spec.md/plan.md/decisions.md/statusdocs và calibration-feasibility.md được yêu cầu. Những file này có legacy snapshot hashes;ghi thay đổi được ủy quyền riêng,không claim old81hashes toàn bộ UNCHANGED sau edit. Raw/data/config/source cũ/frozen model+tuning/run/test outputs giữ nguyên. Preserve historical evidence/logs,68requirements/AC/E IDs và original AC text.
- **Rejected:** unlock early để đạt DoD;fake final scores;retune bằng calibration;pool category/horizon làm K;thay statistical gate để đạt CALIBRATED.

## ADR-021 — Category temporal design, final-test lock và aggregate calibration

- **Status:** ACCEPTED_INTERNAL_TASK_202,2026-11-18; riêng split/manifest/feature-level leakage. Không TASK-203+.
- **Spec comparison:** prompt TASK-202 khớp plan hiện tại: H28 tune365/393/421,freeze449,cal449..925 step28 (18),diag871/899/927,test955/983; H56 tune365/421/477,freeze533,cal533..869 step56 (7),diag843/899,test955; reserve1012..1095. Không retune/mở rộng timeline. Origin end-of-day,o+1..o+H; actualtrainlabels<=o, trước firstvalidationtarget; directlabels t+h<=o. Expanding train,embargo0; purge directlabels chưa mature, không randomshuffle.
- **Category scope:**2published-domain aggregate series,7module members làmetadata, không independentreplications. FE-CAT-01 temporal/eligibility adaptation resolved cho TASK-202; oldmacro-course metric vẫn NEEDS_CATEGORY_ADAPTATION_TASK_206, không chọn metric mới. FE-CAT-02 category→course staffing vẫn deferred, khôngstaffpooling.
- **Isolation:** designmanifest chỉ calendar/window/supportcounts, khôngheldoutactuals. Targetcolumn đọc bằng predicate<=927 (lastnon-testorigin); defaulttest outcomes/983trainingprefix locked. Access API chỉ unlock khi có frozenrecipe +calibration/diagnostic receipts đúngprotocol; actualmodelreceipts NOT_RUN. Refit983 chỉ với maturedhistory theo fixedrecipe sau unlock, khôngretune. Calendar schedule dùngoriginalorigin; transforms fit eligibletrainingprefix.
- **Calibration:** scope_type=aggregate_series; K>=12 vàn_effective>=10 vẫn giữ. H28K18 candidates, H56K7failscount; n_effectiveUNKNOWN/residualsNOT_RUN nên CALIBRATION_ELIGIBILITY=NOT_ESTABLISHED cho cảhai. Category/week errors phảiaggregate thực sự, khôngsum marginalbands hoặc áp >=5cross-coursepoolrule cho3/4members. Diagnostic/calibration overlaps côngbố, khôngpool; H28/H56 khôngpool.
- **Access/dependence:** tune→recipefreeze→calibration→diagnostic→testunlock; metadata snapshot không phải evidence model chạy. Diagnostic backdated origins chỉ dùng calibration labels mature<=origin. Finaltest2(H28)/1(H56) blocks: powerNOT_ESTIMATED,coverageCI NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS. Physicallypresent/exposed synthetic history không thành blindedholdout; lock làworkflow/APIguard.
- **Acceptance:** E206/E213 split/design vàE009 feature/transform/stubrecursive invariance phảiactualPASS; modelpredictioninvariance/residualdependence/coverage/intervals NOT_RUN_DEFER_TO_MODEL_TASKS. NFR-009 toàn model chưaPASS; TASK-202DONE chỉboundedtechnicalDoD. M1/TASK201suites khôngrerun; protectedSHA trước/sau; tests tạm/read-onlyinputs.


## ADR-020 — Category-primary features và G6 nội bộ TASK-201

- **Status:** ACCEPTED_INTERNAL_TASK_201 — chủ dự án phê duyệt ngày 2026-11-18; chỉ internal implementation TASK-201.
- **Decision:** 2 category STEM/Social Sciences là forecasting series chính; aggregate 7module synthetic-clean ở `(scenario_id,published_domain,date)` thành `category_enrollments`. Mapping Table1 giữ nguyên; không tạo taxonomy/SIM_CAT mới hoặc thay frozen artifacts. Expected2192rows/62247signups. Module là supplemental heterogeneity analysis, không7independent category-series.
- **Gate/dependency:** G6_INTERNAL_APPROVED_FOR_TASK_201; TASK-107 DONE cho internal review DoD đã sửa. Q-004_RUBRIC_PENDING/AC-NFR-001_SUBMISSION_PENDING vẫn mở cho nghiệm thu; không suy submission-ready. TASK-201 TODO đến actual PASS; TASK-202 TODO/NOT_ALLOWED.
- **Feature contract:** weekday/month/time_index +4scheduled flags OR theo members, chỉ dùng khi schedule/event_known_at<=origin end-of-dayUTC; lag1/7/14/28 và shifted rolling mean7/28 trên category target. Cold-start giữ thiếu/feature_ready=false, không fill future hoặc impute0. Train-only one-hot; unknown known-domain label error hoặc explicit indicator; SIM_CAT bị reject. Standard scaling train-only, population std0→1; identity cho tree. Recursive feature path dùng predictions trước đó cho h>1, không đọc actual sau origin.
- **Lineage:** đọc cleaned synthetic/metadata calendar schedule, không dùng expected_rate/noise/*_factor/profiles/realized future targets làm predictor. Observed relative data chỉ diagnostic riêng, không lịch giả/training join. Category artifact/manifest ghi đường dẫn mới, feature availability/lag-source policy rõ.
- **Downstream issues:** FE-CAT-01 — macro-course metric/eligibility/pooling assumptions trong TASK-202+ cần thiết kế category-aware trước implementation; giữ nguyên splits/formulas lượt này, không coi2categories là7series. FE-CAT-02 — Q-011 baseline/course và khôngstaffpooling: category forecasts không xác định staffing/course; TASK-401 phải có phương án phân rã hợp lệ hoặc báo recommendation unavailable. Không sửa Q-011.
- **Acceptance:** E-201..E-205 actual focused tests (aggregation/count/mapping/calendar/as-of/lag/rolling/recursive perturbation/encoding/scaling/missing), protected SHA256 before/after, links/status consistency. Không M1rerun, model, TASK-202, cloud/publication.
- **Alternatives:** module-primary không đáp ứng quyết định mới; target-derived taxonomy và cộng observed relative runs thành lịch thực bị loại. Không giải quyết thiếu external validity bằng aggregation.


Revision **2026-11-17** theo G1/TASK-101 approval (`historical source unavailable`). Có **19 ADR**: ADR-019 ACCEPTED_FOR_M1_PLANNING_ONLY; ADR-001..018 vẫn PROPOSED đối với implementation, không blanket acceptance. Bounded choices dưới đây được dùng cho planning chỉ trong scope ADR-019; numeric defaults chưa business-verified. Historical conditional spec-refinement approval giữ provenance, không thay instructor consent.

Nguồn: [PDF/requirement/external register](00-understanding.md), [audit](data-audit.md), [plan](plan.md). Sửa spec/tasks/traceability trước implementation; source precedence không đổi. Rejected/deferred alternatives là lý do thiết kế, không quyền agent tự mở scope.

## ADR-001 — Granularity daily vs weekly

- **Status:** PROPOSED cho implementation — historical CONDITIONAL_APPROVAL_FOR_SPEC_REFINEMENT; M1 planning theo ADR-019, không AI coding permission.
- **Context / evidence/data impact:** 22runs167–478d/25–69weeks; no-row44.6984% là recorded zeros trong W dưới A-009, không measured missing rate.
- **Options / proposed selection:** Daily synthetic canonical+weekly report (A-002), observed recorded daily/weekly sensitivity.
- **Rejected/deferred alternative:** Weekly-only giảm sparsity nhưng ít samples và cần disaggregation cho N-day API.
- **Risks:** True-demand coverage chưa biết; zero/mask choices phải ghi estimand, không đánh đồng zero với missing.
- **Q/A và verify:** Q-006/Q-016; TASK-101/105; M-01, ADR-013. [A/Q register](00-understanding.md#assumptions).

## ADR-002 — Target flow vs stock

- **Status:** PROPOSED cho implementation — historical CONDITIONAL_APPROVAL_FOR_SPEC_REFINEMENT; M1 planning theo ADR-019, không AI coding permission.
- **Context / evidence/data impact:** 32548known-date+45undated; student-run keyunique;22521null unregister.
- **Options / proposed selection:** A-003 recorded_known_date_signups; true_enrollment_demand unidentified; staffing chỉ onboarding flow.
- **Rejected/deferred alternative:** Active teaching load cần lifecycle/exposure/capacity metadata; không suy từ cumulative signups.
- **Risks:** 45undated không impute; zero recorded trong W không true demand0.
- **Q/A và verify:** Q-006/Q-011; TASK-102/401; M-01/M-04. [A/Q register](00-understanding.md#assumptions).

## ADR-003 — Course/run/published-domain grain

- **Status:** PROPOSED cho implementation — planning chỉ trong scope ADR-019; G2/G4 chưa clear.
- **Context / evidence/data impact:** CSV không category column; paper Table1 công bố7module→2academic domains; rawrun/day grain giữ nguyên.
- **Options / proposed selection:** Primary grouping observed/synthetic là published_domain; metadata M:1 row/count-preserving. Supplemental module/B-J; SIM_CAT optional scenario only.
- **Rejected/deferred alternative:** SIM_CAT primary hoặc tuyên bố thiếu mọi category metadata bị loại; domain không fine-grained taxonomy.
- **Risks:** Q-004 chỉ rubric equivalence broad domain→course category, không phủ nhận mapping fact.
- **Q/A và verify:** A-004/S-PAPER-T1; TASK-103/105/107/301; M-05; ADR-016. [A/Q register](00-understanding.md#assumptions).

## ADR-004 — Time basis relative vs calendar

- **Status:** PROPOSED cho implementation — planning chỉ trong scope ADR-019; G2/G4 chưa clear.
- **Context / evidence/data impact:** OU official EXTERNAL VERIFIED offsets/duration và B-Feb/J-Oct; exactday chưa có.
- **Options / proposed selection:** A-005 metadata VERIFIED; A-006 syntheticFeb1/Oct1 là assumption riêng; observed relative.
- **Rejected/deferred alternative:** Tạo historic exact start dates từ month-only metadata bị từ chối.
- **Risks:** Không actual weekdays/calendar history; local header mapping length giữ raw immutable.
- **Q/A và verify:** Q-003/Q-005/Q-020; TASK-102/103; I-01. [A/Q register](00-understanding.md#assumptions).

## ADR-005 — Synthetic calibration/realism

- **Status:** PROPOSED cho implementation — planning chỉ trong scope ADR-019; G2/G4 chưa clear.
- **Context / evidence/data impact:** PDFrequired2sources;2013calibration,CCCpooled fallback; same-generator synthetic test.
- **Options / proposed selection:** 2013frozen recipe/config hashes,2014 post-freeze profile/volume sensitivity; synthetic evaluation internal(A-010/023).
- **Rejected/deferred alternative:** Retune2014 rồi gọi holdout hoặc claim real-generalization từ synthetic accuracy bị từ chối.
- **Risks:** Seed/scenario dependence; no causal campaign effect; report2014 mismatch, no parameter edits after access.
- **Q/A và verify:** Q-008/Q-017; TASK-103/206; M-02,ADR-014. [A/Q register](00-understanding.md#assumptions).

## ADR-006 — Split/features/model candidates

- **Status:** PROPOSED cho implementation — planning chỉ trong scope ADR-019; G2/G4 chưa clear.
- **Context / evidence/data impact:** Chronology required; independent-origin support limited;1801sharedstudents.
- **Options / proposed selection:** A-008 H28tuning365/393/421 freeze449, calibration449..925;primary871/899/927 diagnostic;ETS+lagtree+baselines.
- **Rejected/deferred alternative:** Random split/futureactual/selection-on-calibration/test rejected; other classical/ML valid alternatives.
- **Risks:** Primary3origins not independent-calibration evidence; H56cal7 failsmin12; no entity-independence claim.
- **Q/A và verify:** Q-010/Q-015/Q-017; TASK-201..207; M-03. [A/Q register](00-understanding.md#assumptions).

## ADR-007 — Metrics zero/count policy

- **Status:** PROPOSED cho implementation — planning chỉ trong scope ADR-019; G2/G4 chưa clear.
- **Context / evidence/data impact:** PDFMAE/RMSE/MAPE; recorded daily series sparse under fixedW.
- **Options / proposed selection:** A-012MAPEy>0+coverage;A-013nonnegative integer target/floatpoint/orderedbounds; zero-vs-mask denominators disclosed.
- **Rejected/deferred alternative:** Epsilon/substituteMAPE or roundpoint before scoring rejected.
- **Risks:** Allzero undefined; policy selection not based on finaltest; no-row share notmissing rate.
- **Q/A và verify:** Q-006/Q-018; TASK-106/206/301; M-01. [A/Q register](00-understanding.md#assumptions).

## ADR-008 — Intervals tách khỏi point availability

- **Status:** PROPOSED cho implementation — planning chỉ trong scope ADR-019; G2/G4 chưa clear.
- **Context / evidence/data impact:** Calibration evidence còn hạn chế; PDF yêu cầu Nday forecast và uncertainty demo.
- **Options / proposed selection:** prefer_calibrated default200eligiblepoints; CALIBRATED/EXPLORATORY/UNAVAILABLE có evidence; require_calibrated strictopt-in409. Demo>=1actualresidual-based band.
- **Rejected/deferred alternative:** Default calibration409 chặn eligiblepoint, arbitraryband hoặc guaranteed90%claim bị loại.
- **Risks:** A-025 gate chỉ calibration eligibility;2testblocks không robust coverage certification; aggregateerrors phải đúng target.
- **Q/A và verify:** A-014/A-025,Q-010; TASK-207/301/302; M-06; ADR-017. [A/Q register](00-understanding.md#assumptions).

## ADR-009 — API/deployment stack/free-tier

- **Status:** PROPOSED cho implementation — historical CONDITIONAL_APPROVAL_FOR_SPEC_REFINEMENT; M1 planning theo ADR-019, không AI coding permission.
- **Context / evidence/data impact:** PDF FastAPI/Flask,Streamlit,livefree-tier; mapping source external vàpoint/interval support khác nhau.
- **Options / proposed selection:** FastAPI+Streamlit spec refinement; prefer_calibrated default, require_calibratedopt-in; course/published_domain grouping; providerquota deferred.
- **Rejected/deferred alternative:** Flask vẫn hợp lệ; localonly không live-link; no-code/AutoML cấm; không runtime/deployment approval.
- **Risks:** Không deploy/account/costpermission; uncertaintybands demo vẫn mandatory dù default cho point-only fallback.
- **Q/A và verify:** Q-012; TASK-301..303; M-06; ADR-017. [A/Q register](00-understanding.md#assumptions).

## ADR-010 — Monitoring replay vs real stream

- **Status:** PROPOSED cho implementation — planning chỉ trong scope ADR-019; G2/G4 chưa clear.
- **Context / evidence/data impact:** Khôngactualarrivalfeed trong snapshot.
- **Options / proposed selection:** SIMULATED REPLAY saved-before-arrival/as_of/version; rollingMAE/MAPE/triggerA-015/016.
- **Rejected/deferred alternative:** Productionmonitoring cần feed/quyền mới; noauto-retrain/deploy.
- **Risks:** Scenario thresholds; late/revised actuals versioned; replay khôngproduction claims.
- **Q/A và verify:** Q-009; TASK-304. [A/Q register](00-understanding.md#assumptions).

## ADR-011 — Existing capacity, onboarding staffing và marketing heuristic

- **Status:** PROPOSED cho implementation — planning chỉ trong scope ADR-019; G2/G4 chưa clear.
- **Context / evidence/data impact:** ceil(E/40) làm post-staffing slack nhảy0→39 ở40→41, tương tự80→81.
- **Options / proposed selection:** A-017 existing input riêng; required/additional/aftercapacity rõ; primarymarketing dùng existing-slack, floorVNDspend+unallocated conservation.
- **Rejected/deferred alternative:** Dùng roundedrecommendedcapacity như existing driver tạo marketing headroom giả; không active teaching load/ROI optimization.
- **Risks:** Coststaff cóstep hợp lệ, normalization vẫn cózero-total-slack discontinuity; Q-011 cần sign-off; thiếuexisting thì recommendationunavailable.
- **Q/A và verify:** TASK-101/401; I-07; ADR-018. [A/Q register](00-understanding.md#assumptions).

## ADR-012 — Academic/release/governance

- **Status:** PROPOSED cho implementation — planning chỉ trong scope ADR-019; G2/G4 chưa clear.
- **Context / evidence/data impact:** PDFp1,4student-authored;OU/UCI upstreamCCBY4.0 đãverified;localmirrorversion chưaverified.
- **Options / proposed selection:** TASK-101/docs-only M1 planning; attribution/license/change notices+localhashes;AIcoding/cloud/publicupload permission độc lập.
- **Rejected/deferred alternative:** License fact khôngpublicstudentID approval/G1blanketAIpermission; nếu khôngAIphép thìteamtựcode.
- **Risks:** Q-001/Q-002release/Q-019 cònopen; live/GitHub deliverables vẫnbắtbuộc.
- **Q/A và verify:** TASK-004/303/404; I-02/I-05/I-06. [A/Q register](00-understanding.md#assumptions).

## ADR-013 — Recorded estimand, zero và missing

- **Status:** PROPOSED cho implementation — planning chỉ trong scope ADR-019; G2/G4 chưa clear.
- **Context / evidence/data impact:** M-01 phân biệt44.6984% no-row share với45 records thiếu ngày.
- **Options / proposed selection:** Trong defined W của fixed snapshot, recorded_known_date_signups có no-row=0 dưới A-009; true_enrollment_demand chưa biết; so unknown-mask sensitivity.
- **Rejected/deferred alternative:** Không gọi no-row share là missing-data rate hoặc tự suy true demand=0.
- **Risks:** W là retrospective support, không future feature; không zero ngoài W và không impute45 undated rows.
- **Q/A và verify:** A-003/A-009, Q-006; FIX-01..FIX-06; TASK-102/106. [A/Q register](00-understanding.md#assumptions).

## ADR-014 — Internal evaluation và post-freeze OULAD sensitivity

- **Status:** PROPOSED cho implementation — planning chỉ trong scope ADR-019; G2/G4 chưa clear.
- **Context / evidence/data impact:** M-02: train/test synthetic cùng generator không chứng minh external generalization.
- **Options / proposed selection:** Tầng1: synthetic chronological metrics. Tầng2: OULAD2014 profiles/totals sau2013 freeze; optional observed relative baseline khi eligible.
- **Rejected/deferred alternative:** Không retune2014 rồi gọi holdout; không dùng distributional checks để claim live forecast accuracy.
- **Risks:** CCC fallback và shared students phải công bố; Access log ghi descriptive exposure2014 từ2026-11-16; freeze2013 trước2014 sensitivity/parameter use, không gọi blinded holdout; report mismatch.
- **Q/A và verify:** A-010/A-023, Q-008/Q-017; TASK-103/203/206/402. [A/Q register](00-understanding.md#assumptions).

## ADR-015 — Calibration eligibility và test statistical strength

- **Status:** PROPOSED cho implementation — planning chỉ trong scope ADR-019; G2/G4 chưa clear.
- **Context / evidence/data impact:** H28calibration18candidateblocks, H56cal7;3tuning và2final-testblocks. Không nhâncourses/horizons thànhindependentblocks.
- **Options / proposed selection:** Giữ A-025 temporal/sample gates. Aggregate domain/week là1target vớiaggregateerrors, khác cross-course pool(min5courses); defaultpoint không bị chặn, strictcalibratedopt-in409.
- **Rejected/deferred alternative:** n_raw pooling/guaranteed90%/reliableCI từ2testblocks bị loại; không đổi split để đạtgate trong revision này.
- **Risks:** n_effheuristic chưa đo; H56cal khôngmin12; powerNOT_ESTIMATED, testCI NOT_ESTIMABLE; domain3/4constituents không independentreplicates.
- **Q/A và verify:** Q-010/Q-020,A-014/A-025; TASK-202/206/207/301/302; M-06/I-08. [A/Q register](00-understanding.md#assumptions).

## Change log — 2026-11-17

- ADR-001/002/013: M-01 estimands, zeros trong fixed snapshot W, true-demand unknown, fixtures và sensitivity.
- ADR-005/014: M-02 frozen2013→2014 post-freeze sensitivity; synthetic accuracy internal-only.
- ADR-006/008/015: M-03 tách tuning/calibration, more-origin diagnostic, n_effective/minima/confidence limits/fallback; aggregate errors thực.
- ADR-003/011: M-04 observed7module comparisons + SIM_CAT riêng, Q-004/Q-011 scope sign-off; onboarding và marketing heuristic.
- ADR-004/012: I-01/I-02 verified OU metadata/license, Kaggle unreadable; exact calendar/release approvals chưa có.
- I-03: TASK-107 post-clean EDA sauTASK-106; I-04:DQ-009→E-119/E-124/TASK-105/106.
- I-05: TASK-102 audit-ready source/snapshot tests PLANNED sau học thuật/G1; I-06: live-link/GitHub vẫn compulsory, execution BLOCKED.

Disposition và actual-vs-planned evidence: [review report](review-report.md#disposition-m-01m-04-và-i-01i-06). Không đổi56FR/12NFR/68AC IDs; thêmA-025/ADR-013..015/TASK-004, không chạy implementation.

## ADR-016 — Published-domain mapping và provenance

- **Status:** PROPOSED cho implementation — planning chỉ trong scope ADR-019; G2/G4 chưa clear.
- **Context / evidence/data impact:** M-05; nguồn sơ cấp Kuzilek etal.(2017),Table1,DOI10.1038/sdata.2017.171; đã đọc trực tiếp.
- **Options / proposed selection:** AAA/BBB/GGG→Social Sciences; CCC/DDD/EEE/FFF→STEM. Source EXTERNAL_VERIFIED_PAPER_TABLE_1, version OULAD_2017_TABLE_1; primary observed/synthetic grouping.
- **Rejected/deferred alternative:** Không gán mapping cho courses.csv hoặc SIM_CAT; không gọi domain taxonomy chi tiết, không tìm subject từ mã anonymized.
- **Risks:** 7keys unique,unknown/duplicate mapping fail; module→domain1:1/repeatedrows M:1 preserve rows/counts; Q-004 rubric sign-off cònpending.
- **Q/A và verify:** S-PAPER-T1/A-004; FR-022/AC-FR-022; TASK-103/104/105/107/301; M-05. [A/Q register](00-understanding.md#assumptions).

## ADR-017 — Point-first API và interval fallback

- **Status:** PROPOSED cho implementation — planning chỉ trong scope ADR-019; G2/G4 chưa clear.
- **Context / evidence/data impact:** M-06; defaultrequired từng có thể409 dùpoint eligible; calibration H28n_effunknown/H56cal7.
- **Options / proposed selection:** Defaultprefer_calibrated200Npoints; calibratedbounds khi đủ; exploratorylabel khi method đủ; otherwiseUNAVAILABLE/null. require_calibrated làopt-in strict409; pointhistory/horizon validation riêng.
- **Rejected/deferred alternative:** Không default409 vì intervalthiếu, không fakebounds/nominalclaims, không bỏ PDF uncertaintydemo.
- **Risks:** Mixed support có perdaystatus/headerworstcase; runtimefixtures3states+strict;>=1computedresidual-band demo cần actualevidence sauimplementation.
- **Q/A và verify:** A-014/A-013,Q-010/Q-020; FR-042/043/044,NFR-010; TASK-301/302; M-06. [A/Q register](00-understanding.md#assumptions).

## ADR-018 — Boundary-sensitive business heuristic

- **Status:** PROPOSED cho implementation — planning chỉ trong scope ADR-019; G2/G4 chưa clear.
- **Context / evidence/data impact:** I-07;E39/40/41 và79/80/81 bộc lộ roundcapacity artifact; ratios/costs làA-017 scenarios.
- **Options / proposed selection:** Existingstaff scenario input; requiredceil, additionalpositiveonly, afterexisting+additional. Marketing existing-slack primary; spentintegerVND,unallocatedremainder; boundary/cost/sensitivitychecks.
- **Rejected/deferred alternative:** Không dùng capacity afterunapprovedstaffing để tạo marketingbudget, không tự giả existingbaseline từforecast.
- **Risks:** No global smoothness guarantee ởS=0; missingexisting capacity ghiunavailable; ratios/businessscope/Q-011 chưa approved. I-08 không robustmodeldecision từítorigins.
- **Q/A và verify:** TASK-101/401; E-401/E-402; A-017/Q-011; I-07 vàplanboundarytable. [A/Q register](00-understanding.md#assumptions).

## Change log — round2 hẹp

- M-05: sửaA-004/Q-004/FR-022 evidence vàADR-003/016; source Table1 official mapping7/7, groupingprimarypublished_domain, SIM_CAToptional; metadatajoin1:1/M:1 conservegrain.
- M-06: sửaADR-008/009/015/017 vàAPIAC/tasks/trace; defaultprefer_calibrated200point, strictrequire_calibratedopt-in409,3intervalstates/nullbounds,actualbanddemorequired.
- I-07: ADR-011/018 tách existing/required/aftercapacity, primarymarketingexisting-slack;39/40/41/79/80/81 vàbudget/cost cases.
- I-08: thêm3tuning/2testblock limits; powerNOT_ESTIMATED/testCI NOT_ESTIMABLE; không đổitimeline/split/replayreserve.
- M-01..M-04/I-01..I-06 được giữ, chỉ supersede lựa chọncategory/APIdefault ởround1. Khôngchạy lạiP0A–P2. File reviewround1 hiệnabsent, activecitation đổi sanground2, không tạo lại rootfile.

[Round2 disposition/evidence](review-report.md#round-2--disposition). Tất cả runtime/API/model/domainpipeline tests PLANNED; G1 nay mở M1 planning giới hạn, G2/G4 chưa clear.

## ADR-019 — G1 giới hạn và charter TASK-101

- **Status:** ACCEPTED_FOR_M1_PLANNING_ONLY — user yêu cầu thực thi approval2026-11-17 (`historical source unavailable`); không instructor consent.
- **Context / evidence:** trước approval là STOPPED_AT_G1. Round2 source file hiện không có; dùng [dispositions đã lưu](review-report.md#round-2--disposition), không tạo lại hoặc giả đọc nguồn thiếu. PDF p1,4 giữ academic authorship.
- **Accepted scope:** hoàn thành TASK-101/docs và kiểm consistency; tạo [business charter](../reports/business-understanding.md). Dùng daily synthetic course-level + weekly aggregation (ADR-001), signup flow (ADR-002/013), observed relative riêng (ADR-004), paper Table1 domains (ADR-003/016), two-tier evaluation (ADR-005/014), anti-leakage (ADR-006), point-first/honest intervals (ADR-008/017) **chỉ cho M1 planning**.
- **Không blanket accept:** ADR-001..018 vẫn proposed cho implementation; không chốt hosting/stack/numerical q/c/B/tolerances/interval success hoặc mọi lựa chọn phụ. G1 không xác nhận rubric Q-004, business Q-011, AI exception Q-001 hoặc publication/cloud/account rights.
- **Charter decisions:** A-007 N28/max56 có điều kiện point validation; A-011 tuning macro-course MAE<=seasonal-naive cùng keys; A-017 q40/c10triệu/B2triệu là ASSUMED. Forecast-week block7ngày, phần lẻ ghi covered_days, chưa prorate trước Q-011. Existing staff là input độc lập; budget roster cố định, B không nhân lại theo domains. Domain staffing chỉ tổng course-level plans, không giả instructor fungibility.
- **Evidence / task impact:** E-101 charter portion, E-112/E-113/E-114 documentation review và arithmetic đầy đủ tại charter; TASK-101 DONE về tài liệu/review-ready. Q-004/Q-011 vẫn PENDING, implementation TASK-102 trở đi không DONE; không thay splits/raw counts.
- **Risks / alternatives:** technical approval không thay human sign-off; defaults không phải measured business values. STOP_AT_G4 trước AI submission code: A sinh viên tự code và agent review/thiết kế kiểm tra (khuyến nghị); B instructor xác nhận scope AI rõ rồi review gate.
- **Verify:** NFR-005/011/012; refs/links/anchors/task DAG và 8raw/PDF SHA256; future runtime PLANNED, G2/G4/G6 giữ nguyên.

## Change log — G1 limited approval và TASK-101

Ghi nhận APPROVED_FOR_M1_PLANNING; lịch sử STOPPED_AT_G1 vẫn ở round2 review. Charter tài liệu hoàn tất, sign-offs riêng còn PENDING; chỉ TASK-101 chuyển DONE. Không blanket acceptance ADR-001..018, không đổi FR/NFR IDs/split/raw measurements; dừng G4 trước source TASK-102.

## ADR-027 — TASK-303: sửa N1 trong successor UI release, giữ v2 bất biến

- **Status:** ACCEPTED_FOR_LOCAL_PREPARATION, 2026-12-01. Owner yêu cầu “sao ko sửa nốt task 303”; chỉ dẫn hiện hành mở lại sửa lỗi N1, supersede lựa chọn hoãn sửa ngày 2026-11-30 trong phạm vi local. Không coi đây là phép tự push/deploy/login hoặc mở TASK-304/305.
- **Change:** chuẩn bị `build/task303-release-v3/` từ đúng 15 files của v2, chỉ thay `app/dashboard.py` trong bản kế tiếp để thêm point marker và vertical bounds API khi N=1; N>1 giữ chart spec. Tạo manifest/pin v3 với parent v2 và provenance rõ. Giữ root `app/dashboard.py`, original v1/v2 và scientific artifacts nguyên bytes.
- **Verification:** focused tests trên candidate thật, Streamlit AppTest với frozen-serving API, exact point/bounds/null handling, N>1 parity, pin/integrity và v2 before/after. Không fit/score/recalibrate hoặc full M2 rerun. Không giả screenshot khi không chạy browser; owner vẫn tự browser/cloud.
- **Closure:** local fix PASS không thay live v2 trước owner upload/pin update/rebuild và ảnh N1 live. Cold-start request/readiness correlation vẫn NOT_VERIFIED; startup/shutdown logs đã được review riêng. TASK-303 IN_PROGRESS tới đủ scoped evidence; full M3/G6 riêng.
