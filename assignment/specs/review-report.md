# TASK-107 — M1 / G6 review

## TASK-303 — Current manual evidence review (2026-12-01)

**TASK-303 IN_PROGRESS / N1_LIVE_VISUAL_PASS_COLDSTART_EVIDENCE_OPEN (2026-12-01).** UI-303-01 đã CLOSED_VISUAL_FIX_VERIFIED qua ảnh owner: điểm camN1 và verticalbounds thấy rõ, data/provenance đúng; exact69.0533/bounds6..132 kế thừa frozenJSON/dailytable/tests. Publiccommit86a89c8/2fileSHA_MATCH và23tests/19scopedhashMATCH giữ inherited, không rerun. Free/Hobby/no-card/quota/startup đãreview. Streamlit panelProcesseddependencies/serverstarted không phải Rendercoldstart; request-to-readiness/recovery correlation vẫn NOT_VERIFIED, E303PARTIAL. Không yêu cầu chụp lạiN1/nhómRender đãPASS. Không source/scientific/provider/Git/browserchanges hoặc TASK304/305. [N1 live visual observation](../reports/task303-ui-fix-2026-12-01/n1-live-owner-observation.json).

Cập nhật public v3: owner đã push commit **86a89c8ee02d6fde9b8630d23db0b6453d152e31**; agent read-only GitHub kiểm5/5checksPASS, đúng2changedfiles/2SHA256MATCH candidate. Streamlit owner báo oven sau cập nhật pin; ảnh mới chưa thấy N1marker, runtimev3 chưa xác minh. Không đổi pin Render hoặc tự deploy/browser. [Public receipt](../reports/task303-ui-fix-2026-12-01/github-v3-public-verification.json).


## TASK-303 — Current closure verification (2026-11-27)

**IN_PROGRESS / CLOSURE_WAITING_OWNER_EVIDENCE.** Agent thực chạy46/46representativepublicchecksPASS/exit0/47requests;15/15remoteSHA256MATCH,210/210protectedpaths freshMATCH. FirstHTTPreadiness200 sau27.8295s;5warmforecastsmedian0.3326s/max0.4642s;không tự gáncoldstart/SLA. Prior153checks inherited,khôngfullrerun;khôngscientificfit/score/data/config/releasechanges. User chỉ cho closureTASK303 và chọn tựbrowser;chờ owner screenshots/providerquota/billing/build-startuplogs,không fakePASS/khôngDONE. [Closure review](../reports/task303-deployment/closure-2026-11-27/review.md),[rawHTTP](../reports/task303-deployment/closure-2026-11-27/http-receipts.jsonl),[JUnit](../reports/task303-deployment/closure-2026-11-27/public-recheck-junit.xml),[freshintegrity](../reports/task303-deployment/closure-2026-11-27/protected-integrity.json). TASK301/302DONE,304/305TODO;không tự quyếtđịnh chuyển304/G6.

## TASK-303 — Public cloud verification (historical, 2026-11-20)

**IN_PROGRESS / CLOUD_API_PASS_PARTIAL_ACCEPTANCE.** Actual publicHTTP smoke153/153checksPASS/exit0,154requests;15/15GitHubpayload+manifestSHA256MATCH;112forecasts N1..56×STEM/SocialSciences match frozen JSON including daily/weekly/interval/version/provenance;strict409/invalid422/asof/version/determinismPASS. Actualrepo `Luf123B57t/BA-Edtech`,branch `task303-release-v2`,commit `f0bd221ffc9426e9d13058f5e7ecb7f4d0ec4794`. UI N35 screenshot supplied by owner;incognito accessibility and RenderFree/no payment/no paidresources OWNER_CONFIRMED, not agent provider/browser verification. E303/E003PARTIAL: independent cloudbrowser evidence,cold-start/restart,accountquota/billing pending. No fitting/scoring/calibration/finaltest/preflight reruns;original scientific integrity210MATCH inherited,not rehashed. Original receipts/releasev1/v2 preserved;frozen NOTICE still names original repo proposal,actual destination documented externally. TASK301/302DONE,304/305TODO;no broader gate approval. [Review and evidence classification](../reports/task303-deployment/public-smoke-2026-11-20/review.md),[actual153checkJUnit](../reports/task303-deployment/public-smoke-2026-11-20/smoke-junit.xml),[rawHTTP](../reports/task303-deployment/public-smoke-2026-11-20/http-receipts.jsonl).

## TASK-303 — Owner manual GitHub handoff (historical)

**TASK-303 BLOCKED / OWNER_MANUAL_GITHUB_UPLOAD_PENDING (2026-11-20).** Owner yêu cầu dừng phần Codex tự đăng nhập/đẩy release; owner sẽ tự đưa release lên GitHub. Không tự login/commit/push hoặc mở lại browser nếu chưa có yêu cầu mới. Chrome automation tạm đã gửi lệnh đóng đúngownedinstance, không tác động Chrome thường; profiletạm giữ đểowner tự xóa. Gói được giao `build/task303-release-v2/`,đúng15files,manifest ed8db8a3c7043c47dae7f24ccab47129f3df2af6b0f2d1017c7368b018b28a7e; không fullworkspace/raw/evidencereports. Chờ publicrepoURL Luf123B57t/ba-enrollment-release để kiểm publiccontents bằngread-only, không cần authsession cho public verification. TASK301/302DONE,303chưaDONE,304/305TODO; cloud/live/costaccountchecksNOT_RUN/NOT_VERIFIED. Khôngrerunpreflight,fit/evaluation/scientificchanges. Evidence reports/task303-deployment/owner-manual-github-handoff.json.

[Actual handoff receipt](../reports/task303-deployment/owner-manual-github-handoff.json). Các browser-approval/login-pending entries bên dưới là lịch sử; không tự tiếp đăng nhập/push.


## TASK-303 — Explicit browser approval / owner sign-in pending

Owner đã cấp quyền tường minh Chrome riêng/profile tạm ngoài repo/loopback127.0.0.1. Actual browser launch PASS, đã thấy official GitHub `/login`, signed-in identity chưa có; owner tự loginLuf123B57t và MFA. [Actual receipt](../reports/task303-deployment/browser-authentication-opened.json). Auto-reviewrejections trước đó giữ là lịch sử; không còn thiếu browser-mechanism approval. TASK303 vẫn BLOCKED_AUTHENTICATION_REQUIRED cho đến owner sign-in/account/cost verification; không commit/push/provision/deploy, không preflight rerun. TASK301/302DONE,304/305TODO. G2/G4 scoped public release approval giữ; không broaderOAuth/paid/submission approval.


## TASK-303 — Scoped public deployment authorization / authentication gate

**TASK-303 BLOCKED / AUTHENTICATION_REQUIRED (2026-11-20).** Owner đã duyệt scoped public deployment: GitHub Luf123B57t/ba-enrollment-release(main),1RenderFreeAPI+1StreamlitCloudUI,costceiling0USD; không paid/additionalresources/private-repoOAuth/organization-widepermissions. Authorization mới supersede local-only/account-access-pending ở lịch sử, nhưng phải STOP khi cần login/MFA/consent hoặc không xác minh cost safety. Supported official browser/session automation được phép trong exactscope; không assume regularChromeaccessible, không read/extractcookies/password/tokens hoặc envcredentials. V1manifest000d4108... giữ nguyên; candidatev2 chỉNOTICE+manifest,15files/13otherpayloadsMATCH,3focusedtestsPASS/exit0. V2manifest ed8db8a3c7043c47dae7f24ccab47129f3df2af6b0f2d1017c7368b018b28a7e. Isolated main Git tree staged15files tại/tmp, chưacommit/push/repo/service creation. Browserconnector/gh/renderCLIunavailable; regularChromeAppleEventsprobeTIMEOUT, accountidentityNOT_VERIFIED. E303/CLOUDSMOKE NOT_RUN; E003accountquota/billingNOT_VERIFIED. TASK301/302DONE;304/305TODO. Evidence reports/task303-deployment/approval-record.md và release-integrity.json. STOP_TASK303_AUTHENTICATION_REQUIRED nếu login cần owner.

[Authorization](../reports/task303-deployment/approval-record.md), [V2 integrity](../reports/task303-deployment/release-integrity.json). Current approval không biến inherited local PASS thành CLOUD PASS. Automatic approval review đã chặn hai lần lệnh mở login browser/profile/control state mới; chưa tạo browser đó và chưa dùng credentials. [Authentication receipt](../reports/task303-deployment/authentication-status.json), [cloud status](../reports/task303-deployment/cloud-verification.json), [actual3-testJUnit](../reports/task303-deployment/pytest.xml). STOP_TASK303_AUTHENTICATION_REQUIRED; chờ explicit auth-mechanism approval và owner sign-in, không re-ask toàn bộ release scope.


## TASK-303 — Local preflight và account-access gate (2026-11-20)

**TASK-303 BLOCKED / ACCOUNT_ACCESS_APPROVAL_REQUIRED (2026-11-20).** Local preparation/testing hoàn tất theo prompt TASK303; chưa đăng nhập/OAuth/upload/commit/push/provision/deploy. Native Python proposal: Render Free API + Streamlit Community Cloud, không Docker/DB/disk. Release15files/4,323,016bytes,66immutable paths/1848exact response variants,1248aggregate history rows/5fields; không raw/student-level data/internal receipts. 124unique focused tests PASS (55initial unaffected +69affected rerun, exit0 cuối);112TCP requests và5real browser screenshots PASS. API minimal staged probe không import ML/scientific libraries. 210protected hashes MATCH; original recipe/data/source/TASK206/207/208/301/302 evidence bất biến. Không train/fit/score/calibrate/evaluate lại. Actual intervals EXPLORATORY/UNAVAILABLE, không90%guarantee. E303live BLOCKED; E003official public-doc component VERIFIED, account quota/billing/Linux build NOT_VERIFIED. G2/G4 account/release/publication PENDING; TASK301/302DONE,304/305TODO, fullM3G6/rubric/submission riêng. Evidence reports/task303-preflight/verification.json. STOP_TASK303_ACCOUNT_ACCESS_APPROVAL_REQUIRED.

[Approval request](../reports/task303-preflight/approval-request.md), [architecture](../reports/task303-preflight/architecture-decision.md), [runbook](../docs/deployment.md), [ADR026](adr-026-task303-release-preflight.md), [manifest](../reports/task303-preflight/release-manifest.json), [security](../reports/task303-preflight/security-audit.json), [test rollup](../reports/task303-preflight/test-rollup.json), [browser](../reports/task303-preflight/browser-smoke.json), [resources](../reports/task303-preflight/resource-usage.json). Local evidence không thay live HTTPS smoke hoặc quyền truy cập tài khoản. GitHub namespace và từng APPROVAL-303-A..F cần owner quyết định; không tìm/dùng credentials đã lưu.


## TASK-302 — Actual local dashboard acceptance (2026-11-20)

**TASK-302 DONE / LOCAL_TECHNICAL_PASS (2026-11-20).** Owner cho phép riêng .venv-task302/pip/PyPI/resume;Python3.12.6/Streamlit1.67.0/Altair6.3.0,isolated52runtimepackages,pipcheckPASS,basepackagesUNCHANGED.64/64focusedtestsPASS/exit0/14.69s;actualFastAPI↔Streamlit↔Chrome smokePASS;4real screenshots:EXPLORATORY,UNAVAILABLE,CALIBRATED TEST FIXTURE,strict409. Actualbounds vẫnEXPLORATORY/UNAVAILABLE,no90%guarantee. API-onlyfrozenforecasts,N1..56/domain/exactas_of/90dayboundedhistory/dailyweekly/provenance/errors verified.166protectedinputsMATCH;TASK301semantics/TASK206/207/208/frozenrecipe unchanged;no retrain/score/evaluationrerun. TASK208/TASK301DONE giữ;TASK303BLOCKED/TASK304TODO không mở;fullM3G6/rubric/submission/cloudpublicationgates riêng,Q011ASSUMED. Evidence reports/task302-run/verification.json. STOP_AFTER_TASK302_REVIEW.

[Review](../reports/task302-review.md),[runbook](../docs/dashboard.md),[ADR025](adr-025-task302-local-dashboard.md),[rawJUnit](../reports/task302-run/pytest.xml),[browser/screenshots](../reports/task302-run/browser-smoke.json),[verification](../reports/task302-run/verification.json).64distinctcasesPASS/exit0;166protectedMATCH;noM2/APItestsrerun.166includesoriginal163and3historicalblockerreceipts;originalblockedJSONsuntouched. Current29tasks21DONE/6TODO/2BLOCKED;68requirements46PASS/6BLOCKED/16PLANNED. HistoricalBLOCKED/IN_PROGRESSstatusesbelowaresupersededonlywithinTASK302scope.

## TASK-302 — Resume local implementation (2026-11-20)

Owner cho phép venv/pip/PyPI riêng TASK302;`.venv-task302` biệt lập đang được kiểm tra,không sửa Python hệ thống. TASK302IN_PROGRESS sau environmentPASS;[ADR025](adr-025-task302-local-dashboard.md) ghi source lịch sử/as_of/API-only forecast/test/screenshots scope trước implementation. Old blocker receipts giữ nguyên tại reports/task302-checks;new evidence reports/task302-run. TASK208/TASK301DONE giữ;TASK303BLOCKED/TASK304TODO không mở;gates khác không tự approved.

## TASK-302 — Dependency preflight blocked (2026-11-19)

**TASK-302 BLOCKED / STREAMLIT_NOT_INSTALLED; STOP_TASK302_BLOCKED.** User cho phép localdashboard TASK302 riêng;PhaseA xác minh TASK208DONE/G6internal vàTASK301DONE,163protectedpathsMATCH/native73APIreceipts khớp. Python3.12.6 tại `/Library/Frameworks/Python.framework/Versions/3.12/bin/python3` thiếu Streamlit distribution/module/executable;không projectvenv. Chưaimplementation/dashboardtests/screenshots/DEMO01;E302/E215dashboardNOT_RUN,0newtests/exitcodeN/A,không tạo pytestXML hoặc screenshot giả. Khônginstall/network,khôngAPI/M2test/evaluation/fit/calibration/finaltest rerun,không sửaAPIsemantics/frozenartifacts. [Review](../reports/task302-review.md),[actual preflight](../reports/task302-checks/preflight.json),[raw log](../reports/task302-checks/preflight.log),[final verification](../reports/task302-checks/verification.json). Nextinput:owner cung cấp environment cóStreamlit hoặcphêduyệt riêng dependencyinstallation/network. TASK303BLOCKED/TASK304TODO không mở;M3G6/rubric/submission giữ riêng,cloud/publicationDEFERRED,Q011ASSUMED. Các status TASK302TODO bên dưới là lịch sử trước preflight.

## TASK-301 — Actual local API acceptance

**TASK-208 DONE / M2_INTERNAL_TECHNICAL_ACCEPTED; G6_INTERNAL_APPROVED_FOR_TASK301; TASK-301 DONE / LOCAL_TECHNICAL_PASS (2026-11-19).** Owner approval chỉ M2internal/localAPI;73/73focusedAPItestsPASS,exit0;66eligible frozenMLpaths,zero fit/predict/evaluation rerun;API01..07/E301/E010/E215 servingcomponentsPASS,actualbandsEXPLORATORY/UNAVAILABLE,CALIBRATED chỉ controlledeligiblefixture. Warm50requests/singleconcurrency/inprocessASGI p95=0.080598s<2s,coldexcluded/notproductionSLA.148protectedinputsMATCH;TASK206/207/208 outputs/recipe/context/source bất biến. Category-onlyserving theoADR020/024,N1..56 tại exacteligibleas_of,khôngarbitrarydate/moduleforecast. Rubric/submissionPENDING,Q011ASSUMED,production/cloud/publication chưaapproved;TASK302/303/304 không mở. Evidence reports/task301-checks/verification.json. STOP_AFTER_TASK301_REVIEW.

[API source](../src/api/app.py),[contract](../docs/api-contract.md),[focused tests](../tests/test_api.py),[ADR-024](adr-024-task301-local-serving.md),[G6 closure](../reports/task301-checks/g6-closure.json),[serving pins](../reports/task301-checks/serving-manifest.json),[actual verification](../reports/task301-checks/verification.json),[raw pytest XML](../reports/task301-checks/pytest.xml),[test log](../reports/task301-checks/pytest.log),[timings](../reports/task301-checks/warm-smoke.json).

| Evidence | Actual outcome | Practical boundary |
|---|---|---|
| E-301 / API-01 |PASS controlled eligible fixture|Real pipeline never asserts independence/credibleCI;actual data not CALIBRATED |
| E-301 / API-02/03 |PASS actual saved ML paths|Default200,Norderedfinitepoints with exploratory residual bounds or unavailable/null;earlyorigin449K0/477K1/505K2 |
| E-301 / API-04/05 |PASS|Strict409 iff requested daily intervals fail;H56points still200 in default,K7,n_effUNKNOWN |
| E-301 / API-06 |PASS|422invalid/schema/grouping;409pointas_of/version;503missing/corrupt/changedmodel;uniform404/405/error/requestidcontract |
| E-301 / API-07 |PASS controlled missing-scope fixture|Mixedper-daystates,boundsnullonlyaffected,headerworstcase;strictall-days |
| E-010 |PASS local demo|73focusedcases includevalidbounds/finitepoints;50warmactualASGIrequests,p95=0.080598s,1concurrency,coldexcluded;noexternalnetwork/productionSLA |
| E-006 |PASS API lineage|Publishedmapping7/7/version/source,4STEM+3SocialSciences;synthetictarget/derivedforecast/assumedcalendar+nominaltarget;noCSVcategoryclaim |
| E-215 serving |PASS technical|Frozenmature non-test aggregate daily/week residual policy,>=2forexploratory,nullunsupportedpartialweeks,strict/default;M2empiricalcoverage/width/CIevidence inherited,notrescored |
| Integrity/leakage |PASS|148protectedpins;66exactasofpaths;trainingcutoff/selectionfreeze<=as_of;future/othercategorypoison unchanged;no fit/model.predict/score/targetreader calls |

Fixture suite actual 2026-11-19T11:12:11.965371+00:00→2026-11-19T11:12:31.746928+00:00,73distinct/73PASS/0FAIL/ERROR/SKIP,exit0,16.29spytest/19.782srunner. No initial failure/rerun. Model/data/mapping expected-version guards,poststartup filetamper,defaultH28/H56prefixedpaths,week sums/partialflag,deterministic scientificresponse andfixedrequestid responses verified. Generatedrequestid istransportmetadata only. GET/live independent from readiness;GET/metadata lists66availablecategory/protocol/originpaths. No arbitrary/backdated/futuretrainedsnapshotfallback;course/SIM_CATunsupported422 underapprovedcategoryprimaryscope.

FR001/FR042/FR043/NFR006/NFR010 technicalscopePASS;deployment/liveURL/dashboard/fullM3/G6 notcompleted. Original68requirements/ACIDs unchanged;45PASS/6BLOCKED/17PLANNED,29tasks20DONE/7TODO/2BLOCKED. Modelcard and allhistorical M2JSON/receipts untouched;currentG6 decision supersedes previous awaitingapproval notes only forinternalTASK301. API guard permissions do not openTASK302/303/304. Localstart: `python3 -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000`;tests: `python3 -m pytest tests/test_api.py -q`.

## G6 M2 — Owner internal acceptance (2026-11-19)

**G6_INTERNAL_APPROVED_FOR_TASK301; TASK-208 DONE / M2_INTERNAL_TECHNICAL_ACCEPTED; TASK-301 IN_PROGRESS.** Project Owner phê duyệt hiện hành sau technical review:49/49tests/final-test evidence giữ PASS,frozen ML selection không đổi;H28hai/H56một testorigin/allEXPLORATORY/no90%guarantee được chấp nhận. [ADR-024](adr-024-task301-local-serving.md),[closure receipt](../reports/task301-checks/g6-closure.json). Phase-A protected148/148MATCH,source/outputchecksums/native49case receipt khớp;không rerun finaltest/evaluation/fit/tuning. Chỉ API local TASK301;rubric/submission PENDING,production/cloud/publication không được duyệt;TASK302/303/304 TODO. Các trạng thái awaitingG6 phía dưới là lịch sử trước owner acceptance.

## TASK-208 — Actual final-test execution review

**TASK-208_TECHNICAL_REVIEW=PASS; M2_TECHNICAL_EVIDENCE=COMPLETE; TASK-208=IN_PROGRESS / AWAITING_G6_APPROVAL (2026-11-19).** APPROVAL-208-A/B đã thực thi đúng một lần: H28 origin955→956..983, origin983→984..1011 (refit riêng history<=983), H56 origin955→956..1011. 896 forecast values/224 keys mỗi model; 6 ETS +6 ML fits thành công, 0 lỗi/fallback; 1424 metrics/56 paired comparisons/384 EXPLORATORY intervals. 49/49 focused fixture tests PASS, exit0; saved-output arithmetic/chronology PASS; 124/124 protected hashes và3/3 source pins MATCH. Test đã CONSUMED, không rerun/reselect/retune; reserve1012..1095 chưa đọc. Original TASK206/207 outputs vẫn nguyên bytes. M2/G6 owner sign-off, rubric/submission PENDING; Q011 ASSUMED, cloud/publication DEFERRED; TASK301 TODO/NOT_OPENED. Evidence reports/task208-run/verification.json và reports/m2-review.md. STOP_TASK208_AWAITING_G6_APPROVAL.

[Full M2 review](../reports/m2-review.md),[manifest](../reports/task208-run/manifest.json),[verification](../reports/task208-run/verification.json),[actual pytest](../reports/task208-run/pytest.xml).49distinct focused fixture cases PASS/exit0/25.99s;initial assertion-count correction before final-label access preserved in initial-fixture-tests. One actualfinalrun 2026-11-19T10:14:39.879262+00:00→2026-11-19T10:14:48.549461+00:00;27chronological events/12 bounded targetI/O receipts;no reserve read/no historical evidence fabrication/no test-driven tuning. New source/test/runner only,old model/metric/interval source untouched. Independent saved-output arithmetic verification PASS;no evaluation replay or retrain.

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

ML H28pooled ΔMAE=-27.108389 vsseasonal,origin95536.784273>35.107143,only1/2origin wins;STEM95553.191801>40.642857. H56pooled Δ=-9.302471,1/1origin;no power/superiorityclaim. All384bandsEXPLORATORY;0unavailable;daily H28STEM83.93%/SocialSciences85.71%,H56STEM69.64%/SocialSciences83.93%;weeklyH56STEM50%. H28K18/neff4.389..16.827,H56K7UNKNOWN;CI NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS. Exact widths/distributions/support inJSON/review.

| Evidence | Actual status | Bằng chứng / giới hạn |
|---|---|---|
| E-209 | PASS final-test technical | 4 approaches,224 exact keys/model,896 values; không support shrink; H28/H56 tách riêng; paired origin/category support đầy đủ |
| E-210 | PASS final-test | MAE và1424 metric rows đối chiếu saved forecasts bằng arithmetic độc lập; micro/equal-category macro |
| E-211 | PASS final-test | RMSE từ squared losses; macro sqrt(mean category MSE), không meanRMSE |
| E-212 | PASS final-test | MAPE positive-only;112pairs/112positive/0zero mỗi H/model; fixture mixed/all-zero/undefined PASS; no imputation |
| E-213 | PASS inherited + final fit-state checks | Train-only preprocessing/chronological dependency giữ; actual training states<=origin, feature as-of<origin; future-poison fixture PASS; không rerun TASK202 |
| E-214 | PASS retained + final comparison | ML vẫn chọn bằng H28 tuning, original recipe không đổi; final outcomes chỉ descriptive, không chọn lại |
| E-215 | PASS pre-final + final-test technical components | 384 actual frozen-policy EXPLORATORY intervals; coverage/width/support/CI limits checked; CALIBRATED/nominal90% NOT_ESTABLISHED. Production API behavior vẫn TASK301/NOT_RUN, không tuyên bố global FR042 hoàn tất |

124protected+3newsourceSHA256MATCH;original frozen receipts/data/config untouched. TASK208IN_PROGRESS/AWAITING_G6_APPROVAL,notDONE;technicalevidenceCOMPLETE. M2G6/rubric/submissionPENDING,Q011ASSUMED,cloud/publicationDEFERRED,TASK301TODO.29tasks18DONE/8TODO/2BLOCKED/1IN_PROGRESS;68requirements40PASS/6BLOCKED/22PLANNED,IDs/ACsunchanged. No further tasks executed.

STOP_TASK208_AWAITING_G6_APPROVAL.

## TASK-207 closure và TASK-208 pre-final-test review

**TASK207DONE/SCOPED_PRE_FINAL_TEST_ACCEPTED;TASK208IN_PROGRESS/PRE_FINAL_TEST_REVIEW_COMPLETE.** [Verification](../reports/task207-closure/verification.json),[contextv2](../reports/task207-closure/context-v2.json),[newchronologicaloutput](../reports/task207-closure/intervals-chronological.json),[replaychecksums](../reports/task207-closure/replay-checksums.json),[fullfocusedJUnit](../reports/task207-closure/pytest.xml),[testlog](../reports/task207-closure/pytest.log),[executionreceipt](../reports/task207-closure/test-run.json),[M2review](../reports/m2-review.md).

E214PASS;E215_PRE_FINAL_TESTPASS;E215_FINAL_TESTDEFERRED/fullscopeE215notPASS. ADR023createdbeforeimplementation;68originalACtexts/IDsretained,DAGacyclic beforeacceptance. Task206row/artifacts keptunchanged;no63tests/evaluationrerun/modeltraining. Task207acceptedonlyafterall15scopedtechnicalchecksPASS andfreshcomplete58case-suite.

IssueA RESOLVED: originalrecipe/result hashesmatchv1verification;6exactSHAfreeze snapshots(4governance+2originalsources) recoveredwithoutrestoringoldrootdocs. Firstinverse-stripcandidatehadextra newline,hashmismatch rejected;correctinverse yieldedexactverifiedhashes,not guessedhistory.4priorauthorizedmetadataafterhashesmatched recordedreceipt. Contextv2 explicitlypins82scientificinputs,6frozensnapshots,2currentimplementationfiles,4newapprovedgovernancerevisions andoriginalrecipe/verificationancestry. ScientificfunctionASTfingerprintsunchanged;source/data/model/selection/method driftFAILSCLOSED. No blankethashexemptionoroverwritefrozenrecipe.

IssueB RESOLVED: v1retrospectiveread-all-cal-before-diag patternreplacedwithjointH28/H56monotoniclogicalasofclock. CaloutcomeI/Oatfullwindowmaturity;diagbandconstructionatoriginbeforeownoutcomesread,thenlabels/scoringat origin+H.69events(60labelaccesses/5construction/2freeze/2calcompletion),clock449..955;no956+labels. Latercalresidualsnotavailableduringearlierbands;futurelabelpoisoningprovesearlierquantiles/neff/status/selection unchanged. Thisis currentofflineasofreplay,not ahistoricalblindedholdoutorOS-levelisolationclaim.

IssueC PASS:actual3072residualsindependentlyreconciledtofrozenMLpointsandfilterednon-testlabels450..955;category/weekbeforeabsquantile,K/blockcounts,finite-rank/rounding/clamping/coverage/neff/3state/defaultstrictchecksPASS. TwoactualreplaysintemporaryisolatedpathsbyteidenticalandscientificprojectionEXACTv1;onlyversion/provenance/accessledger/timestampmetadataandsortchanged. Originalv1recipe/result/verificationJSONpreserved. H28K18/neff4.389..16.827,H56K7UNKNOWN;3/2diagblocks,CIunknown,288actualscopesEXPLORATORYunchanged. NoCALIBRATED/90%coverageclaim.

Freshfullsuite58distinct/58PASS/0FAIL/ERROR/SKIP,exit0,pytest25.979s in one cleaninvocation;old38resultsnotcountedasnew. Start2026-11-19T07:53:53.912870+00:00→finish2026-11-19T07:54:25.645514+00:00;subprocessperf-counter29.075s separatefromwalltimestamps/JUnittiming. DurableXML/log/exit/duration/sourcepins/prepostchecksums saved.82scientificpins+6snapshotsverifiedbyruntimecontext;102predecessorimmutablepinsMATCH,115testinputartifactsbefore/afterMATCH. Newsourcepins `e7c145cbb0a8e735c781e476b7d416b085a494cd6f51cee2bf5b3ba5f9c69973` / `8cb8120ca29b906ba392b52b52d5efd79039a1c3f846f3055fdd3f5cb7be2b3f`;contextsha `7897b71e7877ac2995901406ccfe46b1cd68b8faa5c894ac1cdc648029f73ffe`;originalrecipeSHA `77645712b7cdbb4beba55ea3b396dbf8e709c315a4d2453b3593afbf8bd69dd4` unchanged. PyArrowCPUcachewarningsnonfatal,tests0warnings/skipclaimsboundedbyactualXML/log.

ScopedDoDacceptedunderexplicitprompt/ADR023withoutweakeningA025:knownindependence/CIlimitationyieldsEXPLORATORY,notimplementationfailure. FullE215final-testobligationsremainTASK208underADR022;separateapprovalneededforunlock/read/newprediction/fits/scoringand983refit. TASK208pretestreviewcovers10areasandplannedprotocol955/983H28/955H56,notexecuted;TASK208notDONE,M2G6notapproved,TASK301TODO. Original68requirementsremain40PASS/6BLOCKED/22PLANNED;FR042fullscopePLANNED,pre-finalcomponentPASS.29tasks18DONE/8TODO/2BLOCKED/1IN_PROGRESS. No unresolvedcriticaltechnicaldefect;knownstatistics/approvalgatesexplicit. STOP_TASK208_AWAITING_FINAL_TEST_APPROVAL.

**Final closure verification PASS** `2026-11-19T08:01:05.480423+00:00`: currentload_recipe/contextreplayguardPASSafterallfinaldocs;102/102predecessorimmutablepinsMATCH,115/115pre/posttestartifactsMATCH,2/2currentexecutionsourcepinsMATCH. OriginalrecipeSHAunchanged/68ACrowsverbatim/23uniqueADRs/DAGacyclic;29tasks18DONE/8TODO/2BLOCKED/1IN_PROGRESS,68requirements40PASS/6BLOCKED/22PLANNED.36activeMarkdown/611local links/0broken;compile/whitespace/no-indexdiffcheckPASS;nativeGitdiff/statNOT_AVAILABLE_NO_GIT_WORKTREE,noGitmutation.11modifiedfiles(2code/test+9docs),17newversionedprovenance/test/replay/reviewartifacts,0deletions;noTASK206artifactchanges.58/58freshfocusedtestsPASS;2actualreplaysbyteMATCH/scientificprojectionv1EXACT. TASK207DONEscoped,TASK208IN_PROGRESS/pre-finalreviewcomplete,finaltestLOCKED/TASK301TODO. STOP_TASK208_AWAITING_FINAL_TEST_APPROVAL.

### Historical evidence before closure

**TASK-207 DONE — SCOPED_PRE_FINAL_TEST_ACCEPTED; TASK-208 IN_PROGRESS / PRE_FINAL_TEST_REVIEW_COMPLETE (2026-11-19).** ADR023scopedclosure:58/58freshfocusedtestsPASS/0fail-error-skip/exit0;2actualchronologicalreplaysbyteMATCH,scientificprojectionexactv1. Provenancecontextv2 verifiesoriginalrecipe/6snapshots/82scientificpins/2newsourcepins/4approvedgovernancerevisions;no historicalhashreplacement. E214PASS,E215_PRE_FINAL_TESTPASS,E215_FINAL_TESTDEFERRED(fullE215notPASS).3072residuals/288scopes/672intervals;allEXPLORATORY.69chronologicalevents/60labelreads/5originconstructionreceipts,maxlabel955;no final956+access. Original207JSONs andTASK206frozenoutputs unchanged;no retrain/evaluationrerun. TASK208onlypre-testreviewdone;M2G6/rubric/submissionPENDING,Q011ASSUMED,cloud/publicationDEFERRED;TASK301TODO. Separateexplicitapprovalrequiredforfinal-testunlock/read/predict/fit/refit/score,983refitseparate. Evidence reports/task207-closure/verification.json and reports/m2-review.md. STOP_TASK208_AWAITING_FINAL_TEST_APPROVAL.

## TASK-207 — Scoped implementation

**TASK206DONE/SCOPED_TUNING_ONLY_ACCEPTED;TASK207PARTIAL/PRE_TEST_TECHNICAL_PACKAGE_COMPLETE;E214PASS/E215PARTIAL.** [Modelcard](../reports/model-card.md),[recipe](../reports/task207-recipe.json),[actual output](../reports/task207-intervals.json),[durableverification](../reports/task207-verification.json),[feasibility](../reports/calibration-feasibility.md).

PhaseA repeated only read-only existing-evidence verification at `2026-11-19T07:02:45.929397+00:00`;noTASK206productionevaluation/training/forecastregeneration. Independent conditions:

| Condition | Status | Evidence |
|---|---|---|
| Native TASK206tests |PASS|63/63 XML distinct,0failure/error/skip,exit0,3sourcepinsMATCH|
| Productionevaluation |PASS|Recordedexit0,not rerun|
| Common geometry |PASS|504keys/model=168H28+336H56;2016values/4models,keydigestMATCH|
| Output rowcounts |PASS|1472metrics/80paired/1472coverage,JSON/CSV/embedded arrays exact|
| Protected/source/output hashes |PASS|81/81+3/3+8/8MATCH before authorizedmetadataedits|
| Metric policy |PASS|Sufficient-statistic MAE/RMSE/MAPE/coverage/parent sums/macro category weights reconcile,no meanRMSE|
| Paired/reference policy |PASS|Same-key source guard;seasonalreference,deltaMAE,win/tie/losscounts/reference metrics reconcile|
| Scope/isolation |PASS|12tuningselectionevents,H28freeze449/H56freeze533separate;testLOCKED,nullforecast/params/runtime,frozen source/guards/tests reviewed|
| E209…212 |PASS scoped|category/tuning only;course tolerance not verified,powerNOT_ESTIMATED|
| TASK205 |PASS retained|DONE,old artifacts unchanged|

PhaseB/C ADR022created ACCEPTED_FOR_INTERNAL_SCOPED_WORKFLOW under explicit project decision in current prompt. InternalDoD/owner/dependency/final-test obligation synchronized beforecode;68ACtexts/IDs retained;taskDAGacyclic. TASK206DONE only after acceptance gate. Final-test metrics deferred to separately approved downstream step,not deleted or fakePASS. TASK208entryusesTASK207pre-testtechnical readiness,not final metrics it must later produce;no circular waiting,stillNOT_OPENED.

PhaseD:new source/tests,modelcard,recipe/result/verificationJSON and actual calibrationfeasibility. MLselected byH28tuning macroMAE only,params unchanged;H56/category weaknesses/runtimes/power disclosed. Recipe saved `2026-11-19T07:09:50.592475+00:00` with0calibrationlabels read;physicalfiletimestamp andledger order verified beforecalibration. Recipehash `77645712b7cdbb4beba55ea3b396dbf8e709c315a4d2453b3593afbf8bd69dd4`. Cal/diagforecasts fromfrozenMLartifact;50cal+10diagnosticlabelwindows/max955;no test956+/retrain/oldpipeline. Newpipeline actualrun once;allcalresiduals/diagnosticbands/rounding/maturity checked from saved sufficientdata afterward.

Actual3072signedresiduals/288scopes/672diagnostic intervals;H28K18/96scopes/neff4.388947..16.826704(48scopes>=10);H56K7/192scopes/neffUNKNOWN. AllEXPLORATORY,interval_levelnull. E214PASS;E215non-testtechnicalcomponentsPASS,wholeE215PARTIAL/final componentsDEFERRED. CoverageCI3/2diagnosticblocksNOT_ESTIMABLE/null;noindependenceor90%guarantee. Cal/diagshared82daysperH,separateHprotocols,mature residuals15/16/17and5/6only. Actualcategory-sum anddaily-to-week error sums verified beforequantiles. Defaultpoint-first/strictmode/pureAPIcontract fixtures tested;no API deployed.

Focusedtests:36initialPASS/1.159s,3affectedPASS/2.795s including2new afterrecipeprovenancevalidation strengthening;38distinct latestPASS,0unresolvedFAIL. Toypipeline2fullrunsMATCH;no38case singlefinalsuite rerun or actualpipeline secondreplayclaim. No fixturecalled model.fit/old evaluation/testunlock. Static compile/import/actualCLI successful. PyArrow sandboxCPUcachewarningsnonfatal,not modelerrors. TestcaseIDs/source hashes/XMLhashes/actual checks durably inverificationJSON;temp executionreceipts `/private/tmp/task207.zq7fRe` are ephemeral,not invented historical evidence.

Old81hashesbeforePASS;4explicitlyauthorizedgovernance/report changes(spec,plan,decisions,calfeasibility)must beauditedseparatelyafter.77other legacyprotected+3evaluation sources+19TASK206run/testreceipts remain byte-identical. TASK207source/tests/recipe/result pinned afterfreeze. Frozen recipe metadata pins intentionally describe pre-report context;strict replay against later edited governance snapshots failsclosed;no provenancebypass or silent claim of current81MATCH. Limitationdocumented,not hidden asnumeric determinism proof. Freeze/output remain originalbytes.

FullTASK207PARTIAL,notDONEbecause wholeE215held-out/final evidence incomplete. Non-testtechnical package complete withvalidexploratoryfallback. Awaitapprovalbeforeexact final-test unlock/read/refit/score;noTASK208/M2G6/rubric/submission/cloud/publicationapproval. Q011ASSUMED.29tasks17DONE/9TODO/2BLOCKED/1PARTIAL;68requirements40PASS/6BLOCKED/22PLANNED. STOP_BEFORE_FINAL_TEST_UNLOCK.

**Final scoped verification PASS** `2026-11-19T07:18:59.353565+00:00`:99/99immutable inputsMATCH(77legacyprotected+3evaluation sources+19TASK206run/testreceipts);TASK207source2/2andrecipe/output2/2MATCH.4authorizedmetadatahashchanges explicitlyrecorded in durableverificationJSON,not false81/81UNCHANGED claim afteredit.35activeMarkdown/584local links/0broken;68originalACrowsverbatim/22uniqueADR/DAGacyclic;29tasks17DONE/9TODO/2BLOCKED/1PARTIAL;68requirements40PASS/6BLOCKED/22PLANNED.6newfiles/9modifieddocs/0deletions;compile/whitespace/no-indexdiffcheckPASS. NativeGitdiff/stat NOT_AVAILABLE_NO_GIT_WORKTREE,noGitmutation.38focusedcase latestPASS;actualTASK207pipelineoneexecution;nooldtraining/evaluation/testreplays. TASK206DONEscoped,TASK207PARTIAL/pre-testtechnicalpackagecomplete,TASK208TODO/finaltestLOCKED. STOP_BEFORE_FINAL_TEST_UNLOCK.

### Historical review before TASK-207

**TASK-206 DONE — SCOPED_TUNING_ONLY_ACCEPTED; TASK-207 PARTIAL / PRE_TEST_TECHNICAL_PACKAGE_COMPLETE (2026-11-19).** ADR-022 chuyển final-test metrics sang gated downstream TASK-208,không bỏ nghĩa vụ project. E214PASS:ML chọn duy nhất từH28tuning/recipe persisted trướccalibration;E215PARTIAL:actual non-test residual/diagnostic/fallback checksPASS,independence/credible held-out CI chưa đủ,final-test componentsDEFERRED.38unique focused cases latestPASS;3072residuals/288scopes/672diagnostic intervals,allEXPLORATORY. H28K18,n_eff4.389..16.827;H56K7,n_effUNKNOWN. FinaltestLOCKED/no read/score/unlock,khôngretrain/TASK208.81/81legacyhashesMATCH trước sửa metadata;4authorizedmetadatachanges tách riêng,77scientific/protected+3evaluation-source+19run/testreceipts unchanged. TASK208 chỉ được mở bằngapproval riêng sau pre-test readiness,không đợi deferred final-test metrics để tránh DoD cycle. M2/G6/rubric/submissionPENDING,Q011ASSUMED,cloud/publicationDEFERRED. STOP_BEFORE_FINAL_TEST_UNLOCK. Evidence reports/model-card.md và specs/review-report.md#task-207--scoped-implementation.

**TASK-206 DONE — SCOPED_TUNING_ONLY_ACCEPTED; TASK-207 IN_PROGRESS (2026-11-19).** ADR-022 accepted internal scoped workflow by project decision;independent63/63test receipts/metrics/integrity verified,81protected+3source+8outputhashesMATCH before authorized governance edits. Final-test obligation retained downstream TASK-208/approval gate;DEFERRED_FINAL_TEST_LOCKED. TASK-207 only selection/freeze/calibration/diagnostics/fallback under unchanged A025;no final-test labels/scores/unlock,refit or TASK-208. Original raw/data/config/oldsource/frozen model+tuning/run outputs immutable. Historical statuses below superseded only within this authorized scope. M2/G6/rubric/submission PENDING,Q011ASSUMED,cloud/publicationDEFERRED. Evidence specs/decisions.md ADR-022 and specs/review-report.md.

## ADR-022 — TASK-206 scoped acceptance và TASK-207 dependency

Independent verification2026-11-19 trên JSON/CSV sufficient statistics và recorded native tests PASS:63/63,exit0,504commonkeys/model(168H28/336H56),2016values,1472metrics/80paired/1472coverage,81/81protected+3/3source+8/8outputchecksumsMATCH. Không full evaluation/retrain/regenerate;full real-data two-run replay NOT_REQUIRED_BY_SCOPED_DOD/NOT_RUN. [ADR-022](decisions.md#adr-022--scoped-task-206-acceptance-và-hậu-freeze-final-test-gate) giải quyết DoD trước implementation. Final-test metrics chuyển sang downstream TASK-208 gated review,owner Evaluation/Technical Lead;explicit user approval riêng cho unlock/read/fit/score,frozen recipe+calibration/diagnostic evidence vàintegrity trước đó. Nghĩa vụtest/E209…212/E214…215 giữ lại,không fakePASS hoặc autoapproveM2. TASK-208 TODO/NOT_OPENED.

## TASK-206 — User-run output review

**TUNING_ONLY_TECHNICAL_PASS; TASK-206 PARTIAL; STOP_AFTER_TASK206_REVIEW.** Review `2026-11-19T00:00:20.973455+07:00` theo Phase D của [prompt](../CODEX_TASK205_CLOSURE_TASK206_MANUAL_EVALUATION.md). User đã tự chạy; reviewer chỉ đọc evidence, validate transport/aggregate arithmetic/provenance/access geometry. Không full evaluation rerun,không target actuals read/recompute forecast/retrain hoặc TASK-207.

[Summary](../reports/task206-run/summary.json),[machine result](../reports/task206-run/model-comparison.json),[native tests](../reports/task206-checks/pytest.xml),[checksums](../reports/task206-run/checksums.json),[console](../reports/task206-checks/evaluation-console.log),[comparison overview](../reports/model-comparison.md). Các labels RUN_COMPLETED_PENDING_REVIEW/NOT_VERIFIED_PENDING_REVIEW trong immutable execution outputs giữ nguyên; kết luận review bên dưới không sửa evidence gốc.

### Actual execution và acceptance evidence

Native tests63distinct/63PASS/0FAIL/ERROR/SKIP,exit0,4.642s; source receipt/current/run3/3SHA256MATCH. Test start2026-11-18T23:55:55.602399+07:00 và finish trước productionrun. User dry-run DRY_RUN_PASS_NO_SCORING/0targetreads/81protected. Productionrun `2026-11-18T16:56:09.802328+00:00`→`16:56:15.588018+00:00`,exit0,5.785690s wall /5.203280s scoring;0ERROR/CRITICAL/traceback trong run.log. Console final JSON matches summary.

12tuningfold-categoryorigins=3perprotocol×2categories;24baseline paths/12ETS/12ML;504commonkeys/model(168H28+336H56)/2016forecastvalues/4models. Common-key geometry/hash MATCH.1472unique metric rows/9scopes;80paired rows(48category-origin);1472coverage rows. Source guards require exact support/no shrink/no imputation before scoring. Reviewer không rescore raw actuals; checked saved sufficient-statistics arithmetic and hierarchical consistency against completed,source-pinned run.

| Evidence | Status | Actual verification |
|---|---|---|
| E-209 / FR-036 | PASS — tuning/category only | 4models samekeys/counts/units;12access events selection-only;48per-category-origin paired rows,ΔMAE/reference/win/tie/loss reconcile;24frozen runtime entries exactly match models,24baseline recompute runtime scopes distinct;3origin blocks,power NOT_ESTIMATED |
| E-210 / FR-037 | PASS — tuning/category only | MAE=sumAE/n;percategory/origin/day/protocol micro and equal-category macro/counts reconcile;63native tests include hand metrics/invalid keys/invariance |
| E-211 / FR-038 | PASS — tuning/category only | RMSE=sqrt(sumSE/n);macro sqrt(mean categoryMSE),never meanRMSE;units/counts and rollups correct |
| E-212 / FR-039 | PASS — tuning/category only | MAPE positive-only/100×sumAPE/npositive;zero/coverage/counts crossmodel agree;1464VALID/8UNDEFINED;4all-zero H56 STEM hday50 slices plus4macro undefined-category;fixture LOW_COVERAGE<20% and allzero PASS |

Reviewer completed11read-only validation groups PASS in temporary receipt `/private/tmp/task206-review.WuNYbD/review-actual.json` (ephemeral,not historical approval). No code defect found,no patch required. PyArrow import emitted3sandbox CPU-cache sysctl warnings;validation exit0,not user-run model/evaluation errors.

### Integrity, leakage và reproducibility

81/81 protected before/after/current SHA256MATCH;includes7rawCSV/PDF,frozen data/config/features/splits/models/reports.3/3evaluation source/test/runner current hashes match tested source and run provenance.8/8 checksummed output artifacts MATCH,checksum-manifest SHA matches summary;standalone JSON/CSV arrays match embedded rows exactly. Root comparison overview is review documentation,not one of frozen run outputs.

- Run artifact SHA256 `0760d534f7af454947e5491082847983033912f51860f39621c49e43eacad042`.
- Semantic SHA256 `579d92f814e71b6814e24de899b16c84d3b5e8ccc2146abe9372d207b6f1ec22` recomputed from saved JSON and matches summary;only runtime/start/finish volatile fields excluded.
- Common-key SHA256 `370c15fce8b095e52dd25e313ed76bf281cb10af4a3568f5e797ac1839e9ada3` matches approved tuning geometry.

12accessauthorizationevents reference only tuning folds/purpose selection;H28freeze449,H56freeze533. Actual label read predicates/code inspected and covered by source-pinned stage-before-I/O/maturity/category-isolation tests. Frozen ETS/ML504keys each match expected geometry;their6testfolds each retain nullforecast/params/runtime. Frozen baseline24transport receipts present and successful source-pinned run enforced hash equality;reviewer did not regenerate them. No test/calibration/diagnostic scoring/unlock/finalselection. H56 dates can overlap H28 calibration dates only under its own H56 tuning protocol;outputs never pool protocols.

Determinism: native fixture shuffle/serialization/future-poisoning checks PASS;single-run semantic digest MATCH. **Full real-data two-run replay NOT_RUN**,do not equate hash consistency with independent replay. No replay/training/evaluation rerun requested or launched. Runtime ledger cannot be used as a same-environment family speed benchmark because baseline recomputation and inherited model fit+forecast have distinct scopes. Historical pre-task integrity gaps remain NOT_VERIFIED.

### Findings, quyết định và DoD còn mở

ML has lowest tuning micro MAE H28=13.161633 vs seasonal14.630952 (Δ−1.469319),H56=19.169288 vs19.491071 (Δ−0.321783). H28ML wins on pooled mean loss at3/3origins;H56 at2/3. H56SocialSciences ML MAE14.700551 exceeds seasonal13.220238 and ETS12.854144;H56ETS overallRMSE31.001797 lower than ML31.570415. Do not infer one model dominates every group/metric. MAPE remains large (micro H28ML212.611635%,H56ML398.999142%);positive-only metric excludes zero actuals,so MAE/RMSE and zero coverage must accompany it. Synthetic conditional descriptive evidence only,no real OU accuracy or statisticalsuperiority;power NOT_ESTIMATED,n_effectiveUNKNOWN.

Legacy A-011 course-level tolerance NOT_VERIFIED_NOT_APPLICABLE_TO_CATEGORY_ARTIFACTS;2014sensitivity NOT_RUN_OPTIONAL. **TASK-206 PARTIAL / whole acceptance NOT_VERIFIED** because current registry retains final-test metric DoD and scoped tuning-only closure has not replaced it. Finaltest metrics DEFERRED_FINAL_TEST_LOCKED;not a failed tuning implementation. Next input needed only for full-task closure: project decision allowing scoped tuning-only acceptance while retaining explicit final-test deferral,or a separately authorized future final-test protocol after its gates. Do not auto-waive DoD/unlock;no rerun needed to fix these completed tuning results.

TASK-205 DONE giữ;TASK-207TODO/NOT_RUN;no M2/G6 or finalmodelpromotion. Q-004rubric/submissionPENDING,Q-011ACCEPTED_SCENARIO/ASSUMED,cloud/publicationDEFERRED. Primary68requirements35PASS/6BLOCKED/27PLANNED (FR036…039 technicalcomponents PASS,wholeacceptance PLANNED);29tasks16DONE/10TODO/2BLOCKED/1PARTIAL. Only5documentationfiles updated;code/tests/config/raw/frozen/run/testreceipts unchanged.

**Final review-document verification PASS** `2026-11-18T17:03:14.899268+00:00`:103/103 immutable review pins MATCH(81protected+3evaluation sources+19user run/test receipts);34activeMarkdown/557local links/0broken;8overview table rows match measured outputs;DAG ACYCLIC;whitespace/no-index diffcheck PASS.5documentationfiles modified,0code/data/config/run/testevidence changes. Git diff --check/--stat NOT_AVAILABLE_NO_GIT_WORKTREE;no gitinit/mutation.63native user tests/11read-only validation groups PASS;no tests/evaluation/retraining rerun. TASK-206 PARTIAL,tuning E-209…212PASS,wholeDoDNOT_VERIFIED/finaltestLOCKED;TASK-207TODO.

### Lịch sử trước user-run review

## TASK-206 — Preparation và TASK-205 closure

**TASK-205 closure PASS; TASK-206 IMPLEMENTED_PENDING_USER_RUN; E-209…E-212 NOT_VERIFIED. STOP_BEFORE_TASK206_USER_RUN.** Phạm vi theo [prompt](../CODEX_TASK205_CLOSURE_TASK206_MANUAL_EVALUATION.md); [new metric code](../src/evaluation/metrics.py), [new tests](../tests/test_metrics.py), [manual runner](../scripts/run_task206_evaluation.py), [prepared report](../reports/model-comparison.md).

### Phase A — TASK-205 closure

Preflight `2026-11-18T16:05:18.210239+00:00`: current workspace kiểm được 66/66 protected hashes khớp original before/after receipts, 3/3 ML source/test/runner pins khớp test-run receipt và current bytes, existing native pytest XML 39 distinct/39PASS/0FAIL/ERROR/SKIP và exit0. Manifest/summary/logs đối chiếu 78 rows, 72 successful fits, 2688 predictions, 6 final-test rows LOCKED không forecast/params/runtime; 72 success log entries/6 locked/0errors. Không retrain, không replay 39 tests hoặc làm lại deterministic training đã PASS. Những kết quả semantic replay ở review TASK-205 được kế thừa, không nhận là freshly executed.

Closure PASS cho current-workspace evidence; historical pre-TASK-205 integrity chưa có authentic baseline vẫn NOT_VERIFIED. Không tìm thấy lỗi TASK-205 cần sửa. ML manifest và reviewed report/run/test outputs giữ bytes. Full ML artifact SHA-256 `dff301ee821274f2839cb8d4c49ff868210dee8a68d8303c3cfebd21ae4d2189`; inherited semantic `80d0bec13fb343111b6c985e45972fd20550d96199b9a9e23574bbf22bab7434`.

### Phase B — Implementation và lightweight verification

- 4 models trên cùng exact tuning keys: naive, seasonal_naive_7 reference, fixed ETS alpha0.2 và fixed-seed HistGradientBoosting. ETS/ML chỉ đọc frozen forecasts, không import fit APIs. 24 baseline paths chỉ recompute công thức từ own-category origin prefixes và verify transport SHA với TASK-203 report. Missing/extra/duplicate model keys hoặc checksum mismatch FAIL_CLOSED; không inner-join shrink, zero fill hay fallback.
- H28 primary origins365/393/421, mature cutoff449; H56 sensitivity origins365/421/477, cutoff533, không pool. Expected 12fold-category origins/504keys per model/2016forecast values là kế hoạch. Stage guard/AccessLedger selection authorization trước label I/O, exact category/window predicates. Prefix và scored labels tách đường đọc. No calibration/diagnostic/test scoring, không unlock/freeze/calibration receipts giả.
- MAE/RMSE registrations/category/day; MAPE percent trên positive actuals, n_pairs/n_positive/n_zero/coverage; all-zero null+reason, <20% LOW_COVERAGE. Micro all keys, macro equal category mean loss; macro RMSE từ mean category MSE, không average RMSE. Per category/origin/horizon-day/protocol; paired ΔMAE, point and origin win/tie/loss với tolerance1e-12; power NOT_ESTIMATED, n_effective UNKNOWN, no superiority claim/final promotion. Legacy A-011 course metric NOT_VERIFIED_NOT_APPLICABLE_TO_CATEGORY_ARTIFACTS; không dùng category score chứng nhận course tolerance.
- New CLI --dry-run hash/schema/frozen forecast validation, 0 target-column reads/0 scores/0 outputs; --run chỉ user khởi chạy, new directory required, existing directory rejected. Summary/error log và JSON/CSV metrics/paired-loss/coverage/checksums/provenance. Semantic output loại riêng runtime/start/finish; no training. Root prepared report không bị overwrite; measured report và model-comparison.json chỉ sinh trong new output directory.

Actual unit runs dùng isolated temporary project copies chmod0444, toy fixture data; không copy raw dataset/model outputs hoặc chạy full real-data evaluator. Initial run `2026-11-18T16:17:56.202366+00:00`→`16:18:09.831907+00:00`: 59 distinct/58PASS/1FAIL, exit1 (pytest10.85s). Fail tái hiện ở new TASK-206 validator: pandas UTC ISO JSON hiển thị origin EOD .999999999 thành .999999000. Patch chỉ new validator cho phép sub-microsecond display truncation trong đúng final microsecond UTC; true protocol/label cutoff không đổi. Four regressions chấp nhận ns/us và reject prior microsecond/next day; không sửa frozen serializer/artifact.

Affected run `2026-11-18T16:20:53.581685+00:00`→`16:21:02.676428+00:00`: 9/9PASS, exit0 (pytest5.11s), gồm failed case + affected frozen/paired/serialization checks +4added regressions. **63 distinct cases latest PASS, 0 unresolved FAIL; không claim một full final 63-case run**, không cộng 68 executions thành 68 distinct. Hand metrics, macro denominator, invalid vectors/keys/dates/category/support, shuffle invariance, future/category poisoning, stage-before-I/O, maturity, checksum/recipe, no fit/overwrite, dry-run fixture, failure exit và deterministic serialization đã kiểm.

Static compile3files/import path/CLI --help PASS; collect-only63cases PASS tại `2026-11-18T16:22:21.906067+00:00`. Real-data --dry-run và --run đều NOT_RUN_USER_ONLY; no model fitting, no calibration/residual/interval/promotion. No measured output/count/accuracy claim. Temporary execution receipts/XML/source copies tại `/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task206-c0v3lklx` (ephemeral, không coi là archived historical approval).

| New artifact | SHA-256 after checks |
|---|---|
| src/evaluation/metrics.py | `666d029bc8683885b3202fa05215c2b6e43dde059f2c9a34061cf0bb70d84762` |
| tests/test_metrics.py | `af5e29bc5a87d088ce4c1d645b6464b43ee5c64e1474f1868f30c53fd532ef5d` |
| scripts/run_task206_evaluation.py | `3cbe0bb398a8814af2f476d90cacfc1cd1b77721803a8c4bb174a7d4a64b62fd` |
| reports/model-comparison.md (PREPARED) | `cdb62763bc0734b322da75ac71f53e72d4a596d6cb246792263f1faea727713f` |

Protected baseline cho preparation gồm 66 prior pins +15 model/run/test/source/review evidence pins =81 paths; bắt đầu đo trước sửa code/docs. Hash guards bảo vệ raw CSV/PDF, data/config/features/splits/frozen model artifacts/reports. Current checksum result được ghi ở final preparation check bên dưới; thiếu historical baseline không chuyển thành UNCHANGED giả.

FR-036…039 primary vẫn PLANNED, E-209…E-212 NOT_VERIFIED. TASK-206 IMPLEMENTED_PENDING_USER_RUN; TASK-205 DONE/E-208 PASS giữ; TASK-207 TODO/NOT_RUN. 29tasks=16DONE/10TODO/2BLOCKED/1IMPLEMENTED_PENDING_USER_RUN; 68requirements=35PASS/6BLOCKED/27PLANNED. Existing final-test metric DoD còn DEFERRED_FINAL_TEST_LOCKED, không tự waiver hay unlock; tuning-only output review không tự đủ whole task DONE nếu chưa được phép scoped acceptance. M2/G6/rubric/submission PENDING, Q-011 ACCEPTED_SCENARIO/ASSUMED, cloud/publication DEFERRED.

### TASK-206 — Chính xác ba lệnh Terminal

Các block được kiểm cú pháp bằng zsh -n, không chạy. Chạy lần lượt và dừng nếu lệnh trước lỗi. Dùng packages/interpreter hiện có; không cần cài hoặc retrain ETS/ML. Hai baseline chỉ recompute deterministic formulas. reports/task206-run phải chưa tồn tại; không xóa/overwrite run cũ để rerun. CLI không tự thay task/gate status.

1. Dry-run — no scoring/no runner outputs

```sh
(
  set -e
  set -o pipefail
  cd "/Users/minhdt/Desktop/Project BA"
  mkdir -p reports/task206-checks
  /Library/Frameworks/Python.framework/Versions/3.12/bin/python3 -u -B scripts/run_task206_evaluation.py --root . --dry-run --output-dir reports/task206-run 2>&1 | tee reports/task206-checks/dry-run.log
)
```

2. Focused unit tests — only fixture tests/test_metrics.py

```sh
(
  set +e
  set -o pipefail
  cd "/Users/minhdt/Desktop/Project BA" || exit 1
  mkdir -p reports/task206-checks || exit 1
  task206_python="/Library/Frameworks/Python.framework/Versions/3.12/bin/python3"
  task206_test_tmp="$(mktemp -d "${TMPDIR:-/tmp}/task206-tests.XXXXXX")" || exit 1
  printf '%s\n' "$task206_test_tmp" > reports/task206-checks/pytest-temp-dir.txt
  "$task206_python" -B -c 'import hashlib,json; from pathlib import Path; paths=["src/evaluation/metrics.py","tests/test_metrics.py","scripts/run_task206_evaluation.py"]; print(json.dumps({p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths},indent=2))' > reports/task206-checks/pytest-source-hashes.json || exit 1
  "$task206_python" -B -m pytest -q -p no:cacheprovider tests/test_metrics.py --basetemp "$task206_test_tmp/pytest" --junitxml reports/task206-checks/pytest.xml 2>&1 | tee reports/task206-checks/pytest.log
  task206_test_exit=$?
  printf '%s\n' "$task206_test_exit" > reports/task206-checks/pytest-exit-code.txt
  exit "$task206_test_exit"
)
```

3. User evaluation — tuning only, no model training

```sh
(
  set +e
  set -o pipefail
  cd "/Users/minhdt/Desktop/Project BA" || exit 1
  task206_python="/Library/Frameworks/Python.framework/Versions/3.12/bin/python3"
  [ "$(cat reports/task206-checks/pytest-exit-code.txt 2>/dev/null)" = "0" ] || { echo "STOP: unit tests must PASS first"; exit 1; }
  "$task206_python" -u -B scripts/run_task206_evaluation.py --root . --run --output-dir reports/task206-run 2>&1 | tee reports/task206-checks/evaluation-console.log
  task206_run_exit=$?
  printf '%s\n' "$task206_run_exit" > reports/task206-checks/evaluation-exit-code.txt
  if [ -f reports/task206-run/summary.json ]; then
    "$task206_python" -B -m json.tool reports/task206-run/summary.json
  fi
  exit "$task206_run_exit"
)
```

Sau user-run, review các file dưới reports/task206-run: summary.json, model-comparison.json, metrics.json/csv, paired-loss.json/csv, coverage.json/csv, checksums.json, model-comparison.md, run.log. Console riêng reports/task206-checks/evaluation-console.log; kèm dry-run.log, pytest.xml/log/exit-code/source-hashes/temp-dir và evaluation-exit-code.txt. Chỉ cần thông báo đã chạy trong workspace; không gửi dataset. Không polling, rerun evaluation hoặc retrain khi chưa có yêu cầu review mới.

**Final preparation verification — scoped PASS** `2026-11-18T16:30:07.625852+00:00`: 81/81 protected SHA-256 MATCH, 3/3 new source/test/runner hashes MATCH tested copies; prepared report SHA matches source template. 33 active Markdown / 532 local links / 0 broken; task DAG ACYCLIC; whitespace/no-index diff check PASS. Exactly 4 new files +4 status documents modified, no deletions or real-data evaluation output directory/JSON. Native Git diff --check/--stat NOT_AVAILABLE_NO_GIT_WORKTREE; no Git initialization or mutation. 63 distinct fixture cases latest PASS as documented above; no additional test/training/evaluation reruns. TASK-206 IMPLEMENTED_PENDING_USER_RUN; E-209…E-212 NOT_VERIFIED; final test LOCKED; TASK-207 TODO.

### Lịch sử trước TASK-206 preparation

## TASK-205 — User-run output verification

**TASK-205 DONE / FR-035 / AC-FR-035 / E-208 PASS. STOP_AFTER_TASK_205_REVIEW.** [ML report](../reports/ml.md),[model manifest](../reports/ml-models.json),[run summary](../reports/task205-run/summary.json),[pytest XML](../reports/task205-checks/pytest.xml),[training log](../reports/task205-run/train.log). Review `2026-11-18T14:28:32.478544+00:00` only read existing evidence;no training/tests/replays rerun,no code/model/data/config edits.

Actual user tests:39distinctcollected/39PASS/0FAIL/0ERROR/0SKIP,exit0,110.20s. Tests complete before production run;pytest source pins/current source/run source hashes3/3MATCH. Actual production run `2026-11-18T14:21:01.736291+00:00`→`2026-11-18T14:22:02.702598+00:00`,60.965s,exit0.78fold entries=72real ML fits(48H28/24H56,36/category),2688predictions(672/horizon/category),0failed/0fallback/0ineligible;6final-testfoldsLOCKED with no fit/params/predictions/timing.0modelwarnings/0clamps.

Verified all78 IDs/stages/scenario/categories/origin/horizon/window geometry against approved manifest;2688unique prediction keys/date offsets/finite nonnegative float values;seed42,early_stoppingFalse,80iterations/14predictors. Per-fold train cutoff/feature-as-of,28cold-start exclusions,own-category train-only identity/one-hot manifests/source/recipe hashes MATCH. Native39tests include recursive previous predictions,shifted lags/rolling,future target/category/order mutations,known-at-origin schedule,bad inputs/failures and test guard.

Both existing full-test temp manifests reloaded from recorded pytest temp path and compared directly with main:EXACT non-timing params/predictions/schema/provenance/source/protected-state equality. Only runtime/start/finish fields excluded. Semantic SHA `80d0bec13fb343111b6c985e45972fd20550d96199b9a9e23574bbf22bab7434`;raw main JSON SHA `dff301ee821274f2839cb8d4c49ff868210dee8a68d8303c3cfebd21ae4d2189`.66/66protected hashes current MATCH recorded pre/post training,plus3/3sourcepins MATCH. Historical pre-task uncertainty retained;no invented baseline. Runtime/JSON bytes across runs are not claimed identical.

Runner summary/manifest retain original NOT_VERIFIED_PENDING_REVIEW/RUN_COMPLETED_PENDING_REVIEW execution-stage labels and bytes;this independent documentation review establishes E-208 PASS. Logs confirm72ML_FIT_SUCCESS/6FINAL_TEST_LOCKED,0ERROR/CRITICAL/fitting failures;no outcome/scoring/unlock methods in executed protocol. TASK-206 comparisons/metrics/final selection,interval calibration,n_effective and M2-wide G6 remain NOT_RUN/DEFERRED. FR-036/NFR-008/NFR-009 whole acceptance not auto-promoted. Rubric/submission PENDING,Q-011 ASSUMED,cloud/publication DEFERRED.

**Final user-run review checks PASS** `2026-11-18T14:31:03.251173+00:00`:66/66protected hashes,3/3source pins,5/5immutable run/test evidence hashes MATCH;32active Markdown/514local links/0broken,whitespace PASS.29tasks16DONE/11TODO/2BLOCKED;68requirements35PASS/6BLOCKED/27PLANNED (chỉ FR-035 nâng PASS).5documentation files modified;source/data/config/manifest/summary/logs/pytest outputs unchanged. Git diff/check/stat NOT_AVAILABLE_NO_GIT_WORKTREE. No retraining/test rerun/polling. TASK-205 DONE/E-208 PASS;TASK-206 TODO/NOT_RUN. **STOP_AFTER_TASK_205_REVIEW.**

### Lịch sử preparation trước user-run

## TASK-205 — Preparation only và TASK-204 closure

**TASK-204 DONE/E-207 PASS;TASK-205 TODO/PREPARED;E-208 NOT_RUN/NOT_VERIFIED. STOP_BEFORE_TASK205_TRAINING.** [Closure](../reports/task204-verification-closure.md),[ML source](../src/models/ml.py),[tests](../tests/test_ml.py),[manual runner](../scripts/run_task205_ml.py),[prepared report](../reports/ml.md).

Phase A full native74unique cases/74PASS/0FAIL/ERROR/SKIP,exit0,pytest13.98s;exact78fold entries=72fits(48H28/24H56)/6testLOCKED,2688predictions,alpha0.2;semantic temp replay MATCH approved source/params/schema/predictions.65protected before/after hashes MATCH;0TASK-204 product changes. New closure then pinned separately for preparation integrity. Historical immutability NOT_VERIFIED without authentic prior baseline;Git diff NOT_AVAILABLE_NO_GIT_WORKTREE.

Phase B implementation only:HistGradientBoostingRegressor fixed seed42,early_stoppingFalse,80iterations;per-category prefix labels,lag1/7/14/28,shifted rolling7/28,known-at-origin calendar/events,train-only identity/one-hot and recursive own predictions. Explicit fit failures,no fake ML success/fallback. User CLI --dry-run nofit/nowrite;--run plans72non-test fits/2688predictions and keeps6testrowsLOCKED. Existing outputs rejected;only exact prepared ml.md may be replaced by user-run report. Separate train.log file handler and external console tee path avoid conflict. No task registry/gate promotion by runner.

Executed static compile/import/source-path/CLI-help PASS;39full cases collected only.12distinct tiny unit/smoke cases latestPASS across targeted affected reruns,not a full-suite PASS:initial8PASS/3FAIL (toy event timestamp seconds vs required UTCns),fixture fixed→5PASS/1FAIL (first-fit joblib physical-core warning changed warning ledger),temporary LOKY_MAX_CPU_COUNT1+threadpool1 policy with environment restoration→3affected cases PASS. Model/source changes limited to new TASK-205 files;frozen data/config/features/splits/baseline/ETS unchanged. Tiny native fits use32synthetic rows/3steps only;no fixed-fold ML training.

Full39case suite (including real data/two temporary complete replays),real-data --dry-run,full --run,real ML fit coverage/leakage/determinism/runtime/integrity and E-208 acceptance **NOT_RUN/NOT_VERIFIED,USER_ONLY**. No reports/ml-models.json or reports/task205-run outputs created. Prepared report remains PREPARED_NOT_TRAINED;TASK-205 TODO,TASK-206 TODO. Rubric/submission PENDING,Q-011 ASSUMED,cloud/publication DEFERRED;no automatic training/polling/metrics/final model selection.

**Final preparation verification — scoped PASS** `2026-11-18T13:55:47.900376+00:00`:66/66protected SHA-256 MATCH (65initial+newclosure),32active Markdown/497local links/0broken,whitespace PASS,DAG ACYCLIC.29tasks15DONE/12TODO/2BLOCKED;68requirements34PASS/6BLOCKED/28PLANNED. Full ML tests/training/real-data dry-run NOT_RUN_USER_ONLY;E-208 NOT_VERIFIED. Git diff --check/--stat NOT_AVAILABLE_NO_GIT_WORKTREE.5newfiles+4modified statusdocs,no deletions;no ml-models/run directory/log/summary. New source SHA `dfed310956bb7fd53527b9e6d53e72c97fc49e99b61d128e4bee8beb93db3363`;tests `5f22524b150c4ecbf42720e99dc6c6f8f6c860421a11aafa2c50b1fc61d1303a`;runner `7398075ad6792414bf447936367d00d5cf0a4c2a8126ef4e98dc8f2389b35017`;prepared report `3c3ceabb64dbb20266896561442b0b8ac76ea6b5e20ca62da1d5c60e33d32a84`. Source/tests unchanged after targeted checks.

### TASK-205 — Manual Terminal commands

Các block sau được kiểm cú pháp bằng zsh -n,không thực thi. Dùng đúng interpreter hiện có. Chạy lần lượt;full39tests gồm2complete temporary replays,nên có training trong thư mục tạm khi người dùng khởi chạy. Codex không chạy fullsuite hoặc --run trong preparation. Test temp path/source hashes/exit code được lưu để review sau,không cần rerun chỉ để tìm evidence.

1. Dependency check +dry-run (no fits/no runner outputs)

```sh
(
  set -e
  set -o pipefail
  cd "/Users/minhdt/Desktop/Project BA"
  mkdir -p reports/task205-checks
  task205_python="/Library/Frameworks/Python.framework/Versions/3.12/bin/python3"
  (
    "$task205_python" -B -c 'import sys, pytest, numpy, pandas, pyarrow, sklearn, threadpoolctl; print("Python", sys.version.split()[0], "sklearn", sklearn.__version__, "PyArrow", pyarrow.__version__)'
    "$task205_python" -u -B scripts/run_task205_ml.py --root . --dry-run
  ) 2>&1 | tee reports/task205-checks/dry-run.log
)
```

2. Full TASK-205 tests (user only)

```sh
(
  set +e
  set -o pipefail
  cd "/Users/minhdt/Desktop/Project BA" || exit 1
  mkdir -p reports/task205-checks || exit 1
  task205_python="/Library/Frameworks/Python.framework/Versions/3.12/bin/python3"
  task205_test_tmp="$(mktemp -d "${TMPDIR:-/tmp}/task205-tests.XXXXXX")" || exit 1
  printf '%s\n' "$task205_test_tmp" > reports/task205-checks/pytest-temp-dir.txt
  "$task205_python" -B -c 'import hashlib,json; from pathlib import Path; paths=["src/models/ml.py","tests/test_ml.py","scripts/run_task205_ml.py"]; print(json.dumps({p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths},indent=2))' > reports/task205-checks/pytest-source-hashes.json || exit 1
  "$task205_python" -B -m pytest -q -p no:cacheprovider tests/test_ml.py --basetemp "$task205_test_tmp/pytest" --junitxml reports/task205-checks/pytest.xml 2>&1 | tee reports/task205-checks/pytest.log
  task205_test_exit=$?
  printf '%s\n' "$task205_test_exit" > reports/task205-checks/pytest-exit-code.txt
  exit "$task205_test_exit"
)
```

3. Full training/backtest (user only;requires test exit0)

```sh
(
  set +e
  set -o pipefail
  cd "/Users/minhdt/Desktop/Project BA" || exit 1
  mkdir -p reports/task205-checks || exit 1
  task205_python="/Library/Frameworks/Python.framework/Versions/3.12/bin/python3"
  "$task205_python" -B -c 'from pathlib import Path; assert Path("reports/task205-checks/pytest-exit-code.txt").read_text().strip()=="0", "Full TASK-205 tests must PASS first"' || exit 1
  "$task205_python" -u -B scripts/run_task205_ml.py --root . --output-dir reports --run 2>&1 | tee reports/task205-checks/training-console.log
  task205_train_exit=$?
  if [ -f reports/task205-run/summary.json ]; then
    "$task205_python" -B -m json.tool reports/task205-run/summary.json
  fi
  if [ "$task205_train_exit" -ne 0 ]; then
    tail -n 30 reports/task205-checks/training-console.log
  fi
  exit "$task205_train_exit"
)
```

Outputs mặc định sau RUN:reports/ml-models.json,reports/ml.md,reports/task205-run/summary.json và train.log. External tee ghi reports/task205-checks/training-console.log,khác runner train.log. Summary nhỏ in cuối block3;lỗi hiển thị30lines cuối console log,không log-watch/poll. Existing outputs không overwrite;fresh replay dùng --output-dir một directory mới. Rubric/submission PENDING,cloud/publication DEFERRED;TASK-206 NOT_RUN. **STOP_BEFORE_TASK205_TRAINING.**

### Lịch sử trước TASK-205 preparation

## TASK-204 — E-207 và TASK-203 verification closure

**TASK-204 DONE / E-207 PASS; TASK-205/206 TODO/NOT_RUN; STOP_AFTER_TASK_204.** [Classical report](../reports/classical.md),[machine artifact](../reports/classical-models.json),[source](../src/models/classical.py),[tests](../tests/test_classical.py). Phase A precedes B:95/95 native baseline cases PASS,exit0;replay generated-body bytes MATCH,61protected pins MATCH,0TASK-203 artifact changes.59/59TASK-202 inherited,not rerun. Historical pre-task immutability NOT_VERIFIED absent valid baseline;no reconstruction.

Actual fixed-recipe statsmodels ETS(A,N,N)/SES alpha0.2,known initial level=first prefix observation,optimized=False.72/72 eligible non-test fits successful:48H28/24H56,36per category;2688predictions (672per horizon/category),0failures/0fallbacks,6testfoldsLOCKED. State fit uses own category prefix0..origin;no future outcomes/events/latent factors. Parameters/runtime/warnings/error-fallback ledger/typed forecasts/provenance persisted. All forecasts unscored;calibration/diagnostic fixed-recipe candidates only,no selection or AccessLedger unlock/receipts.

74distinctcollected/74PASS/0FAIL/ERROR/SKIP,exit0,pytest13.34s/runner16.013s at `2026-11-18T10:11:16.470399+00:00`→`2026-11-18T10:11:32.483980+00:00`. Hand-series states,H28/H56 schema/units,poisoned future/other category,row order,invalid history,fit-failure/fallback and final-test guards PASS. Two temp reruns and main projection MATCH excluding only3measured timing fields;semantic SHA `d99a5dad6150371e347af3da2345a4adac6808b41d636a184194cc14bc60ea88`. JSON includes actual runtime,so full byte-identical replay not claimed.61/61protected hashes MATCH;source/tests unchanged afterfullPASS. No frozen/M1/TASK201–203 changes.

FR-034/AC-FR-034/E-207 PASS. FR-036 comparison E-209..212 and ML/task205 remain PLANNED. NFR-008 classical replay component PASS;ML reproducibility DEFERRED. NFR-009 baseline/classical invariance components PASS;whole NFR remains PLANNED with ML/end-to-end/residual checks DEFERRED. H28K18/H56K7,n_effective UNKNOWN,calibration NOT_ESTABLISHED;no intervals/coverage/superiority claim. Rubric/submission PENDING,Q-011 ASSUMED,cloud/publication DEFERRED. Git diff/check/stat NOT_AVAILABLE_NO_GIT_WORKTREE.

**Final TASK-204 verification PASS** `2026-11-18T10:14:30.928735+00:00`:61/61protected SHA-256 MATCH;30active Markdown/487local links/0broken;whitespace PASS;DAG ACYCLIC.29tasks=15DONE/12TODO/2BLOCKED;68requirements=34PASS/6BLOCKED/28PLANNED (chỉ FR-034 nâng PASS).4new artifacts:src/models/classical.py,tests/test_classical.py,reports/classical.md,reports/classical-models.json;4modified status docs:AGENTS.md,specs/tasks.md,specs/traceability.md,specs/review-report.md;no deletions. Machine artifact SHA-256 `162ec9a1f38b02ca4378d3f5160c86cc92a12950b76109a182edcfc952ca58ee`;final report SHA-256 `2d232feb7ba96b70c93a9f279ab39f7ca73696e2806c294a5125cf2f564b07b7`. Git diff --check/--stat NOT_AVAILABLE_NO_GIT_WORKTREE. Không rerun các tests đãPASS/source unchanged. **STOP_AFTER_TASK_204.**

### Lịch sử trước TASK-204

## TASK-203 — Baselines và TASK-202 closure

**TASK-202 DONE; TASK-203 DONE; TASK-204+ TODO/NOT_RUN; STOP_AFTER_TASK_203.** [Closure](../reports/task202-verification-closure.md), [baseline report](../reports/baselines.md), [source](../src/models/baselines.py), [focused tests](../tests/test_baselines.py). Giai đoạn A hoàn thành trước B:59/59 distinct cases PASS,exit0,approved manifest semantics/bytes MATCH,57/57 current protected hashes MATCH;historical evidence không tái tạo.

Giai đoạn B:95/95 distinct cases PASS,0FAIL/ERROR/SKIP,exit0,pytest10.19s/runner11.971s (2026-11-18T09:38:01.103327+00:00→2026-11-18T09:38:13.074885+00:00). Actual workspace CLI exit0;156 fold/model metadata rows trên78 fixed category folds/39origin-protocol IDs:144 eligible non-test/0 ineligible/12 final-test LOCKED.24 tuning paths/1008prediction rows;10-column typed transport +provenance. Không chấm điểm bất kỳ stage;calibration/diagnostic chỉ metadata/eligibility. Optional observed NOT_RUN_OPTIONAL.

Hand H1/7/8/28/56/weekly/boundary,future+other-category poisoning,missing/invalid/gap/duplicate/cross-scenario/access negatives PASS;whole future actuals never consumed by prediction logic. Two temporary reruns MATCH prediction values/schema/provenance/hashes/report bytes,main generated report MATCH trước execution appendix.58/58 protected paths MATCH (57baseline+closure),no frozen/source/config/data changes. Source SHA `5fb2fcab87a55f22425d501fe50206662f464d24186139eb2c03a9af4ea80a3a`;test SHA `0975cd2a42de53dd47bf57e920cf04ed747760787d1211d365ddf90b756a75e2`.

FR-036 baseline component PASS;classical/ML common-metrics E-209..212 remain TASK-204..206. NFR-008 baseline reproducibility component PASS;whole model-family acceptance remains PLANNED. NFR-009 baseline-specific invariance PASS;full model-level DEFERRED. H28K18/H56K7,n_effective UNKNOWN,eligibility NOT_ESTABLISHED;no interval/coverage/robust superiority claims. Q-004 rubric/submission PENDING,Q-011 ASSUMED,cloud/publication DEFERRED. Git diff NOT_AVAILABLE;HISTORICAL_NOT_VERIFIED retained.


**Final TASK-203 verification PASS** `2026-11-18T09:41:39.740519+00:00`:58/58 protected SHA-256 MATCH,29 active Markdown/478 local links/0 broken,whitespace PASS,DAG ACYCLIC. Registry29tasks=14DONE/13TODO/2BLOCKED;68requirements=33PASS/6BLOCKED/29PLANNED. FR-036/NFR-008/NFR-009 whole acceptance không tự nâng PASS từ baseline components. Git diff --check/--stat NOT_AVAILABLE_NO_GIT_WORKTREE.4newfiles +4modified status docs;no deletions. Final baseline report SHA-256 `22a7e6684985977dd0ba39c8be04b953fed9bc7dd0d9a987edcc1a8dcfe8fb3f`. Source/test không đổi sau95/95PASS;không rerun checks đãPASS. **STOP_AFTER_TASK_203.**

### Lịch sử TASK-202 (trước closure/TASK-203)

**Final TASK-202 check PASS** 2026-11-18T09:06:33.374568+00:00:469local links0broken/27docs,whitespacePASS,DAGacyclic,51protectedSHA256MATCH;6newfiles+5allowedstatusdocsmodified. NoGitworktree→gitdiffcheckNOT_AVAILABLE. Source/testunchangedsince59PASS;TASK203TODO/NOT_RUN. STOP_AFTER_TASK_202.

## TASK-202 — Actual temporal design evidence

**TASK-202 DONE;TASK-203 TODO/NOT_RUN/NOT_ALLOWED;STOP_AFTER_TASK_202.** [Backtestmanifest](../reports/backtest-manifest.md),[machineJSON](../reports/backtest-manifest.json),[calibrationfeasibility](../reports/calibration-feasibility.md),[leakageaudit](../reports/leakage-audit.md),[splits](../src/evaluation/splits.py),[focusedtests](../tests/test_splits.py). Scope/internalDoD/ADR-021 cậpnhật trướccode; user giao riêngTASK202 sauTASK201closurePASS. Không ghi lại hoặc sửa evidence/artifactsM1/TASK201.

Actual **59distinctcollected/59PASS/0FAIL/0ERROR/0SKIP**,pytest37.82s/runner43.692s,exit0,2026-11-18T08:57:08.183544+00:00→2026-11-18T08:57:51.878301+00:00;temporaryproject/inputcopieschmod0444,outputstemp. E20621/E21327/E00910+1deterministicpipelinecase. Chỉnewtests,khôngrerunold40cases. Finalsourcehash `e1df01894b929c2ccc864d7b05306002124036696bd91953a2607e454434e918`,testhash `f777ca2e6ac90a4eb0ec0378699974992c74aa153a4dda94c672d01bd17190ff`;machineJSONhash `6c5c0631c348ef7687b2799e9ae754c815c447a2abcc809418d74218f9291409`.

78category-foldrows (H28:6tune/36cal/6diag/4lockedtest;H56:6/14/4/2);39originprotocolIDs,không39independentreplicates;72eligiblefeatureprefix/6testLOCKED. ExactcurrentplanMATCH/noSPEC_CONFLICT,negativesmutatingplan3casesrejectSPEC_CONFLICT. ActualsemanticlabelI/O<=927;design khôngdump/test-selectheldoutlabels. Directlabelpurge,per-foldtrainonly,originaloriginschedule/futurepoisoning/stubpathsPASStaskscope.51/51protectedSHA256MATCHbefore/after; nofrozen/TASK201edits.

Aggregate-seriesK18H28candidateonly/K7H56failsminimum12; n_effectiveUNKNOWN,realresidualsNOT_RUN,CALIBRATION_ELIGIBILITY=NOT_ESTABLISHED. E009**feature/transform/stubPASS**;actualmodelpredictioninvariance/residualdependence/coverage/intervals **NOT_RUN_DEFER_TO_MODEL_TASKS**,NFR009wholePLANNED. Calibration/diagnosticshared82days mỗiH;H28/H56testshared56days,khôngpool.3tuning/2H28testblocks/1H56testblock:powerNOT_ESTIMATED,CI NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS.

FE-CAT-01 temporal/eligibilitypolicyresolvedTASK202,metricsTASK206 **NEEDS_CATEGORY_ADAPTATION**;FE-CAT-02staffingdeferred. HistoricalNOT_VERIFIEDfromclosurekhôngđổithànhverified;rubric/submissionPENDING,Q011ASSUMED,cloud/publicationDEFERRED. GitdiffcheckNOT_AVAILABLE,nogitinit. Registry29tasks13DONE/14TODO/2BLOCKED;68requirements33PASS/6BLOCKED/29PLANNED.

**TASK-202 internal scope — 2026-11-18:** chủ dự án giao riêng temporal split/backtest design sau TASK-201 closure40/40PASS; chỉ FR-033/FR-040/NFR-009 components E-206/E-213/E-009.2categoryseries; lịch H28/H56 nguyên specs/plan.md. TASK-202 DONE (59tests/E206/E213/E009scopePASS,51SHA256MATCH); TASK-203+TODO/NOT_ALLOWED. Không model/residual/interval/scorefinaltest; Q-004_RUBRIC_PENDING/AC-NFR-001_SUBMISSION_PENDING, Q-011ASSUMED, cloud/publicationDEFERRED. ADR-021 phân tách designeligibility với model/residual readiness; không sửa frozen/TASK201artifacts.

## TASK-201 — Evidence thực chạy và trạng thái hiện hành

**TASK-201 DONE; TASK-107 DONE cho internal G6; TASK-202 TODO/NOT_RUN/NOT_ALLOWED.** [Feature report](../reports/features.md), [manifest](../reports/features-manifest.json), [builder](../src/features/build.py), [tests](../tests/test_features.py), [category artifact](../data/features/category-enrollment.parquet). 40unique cases hiệnPASS: initial39PASS/7.04s (runner7.9s,2026-11-18T06:32:02.716651+00:00→06:32:10.616884+00:00); review sửa atomicfit và thêm1regression, chỉ9affectedPASS/31deselected/3.02s (runner3.674s,2026-11-18T06:37:20.169405+00:00→06:37:23.843238+00:00), cả2exit0. E20116/E20212/E2032/E2042/E2056cases +2pipelinecontractcases; không cộng lượt chạy thành48unique tests. Snapshot2192×14/sum62247(STEM40314,SocialSciences21933), no gaps/duplicate/categorymix;676eligible×15predictors trên cutoff smoke2024-12-31. Cutoff này chỉ availability fixture, không tạo fold/evaluation TASK-202.

Recursive actual-prefix-only features invariant với futuretarget sốlớn/NaN/text; shiftedrolling/tính tay, latestpublication/originalorigin guard, train-only onehot/unseenpolicy vàstandard/identityscaling đều thực chạyPASS. Latent expected_rate/noise/*_factor/current-futurelabel không predictor. ActualCLI tạo mới category artifact/manifest; deterministic integration chỉ ghi temp. **41/41 protectedSHA256MATCH** before/after, numeric/test evidence M1 giữ nguyên. Không source/code/data/config/notebook/figures M1 edits hoặc M1rerun.

G6_INTERNAL_APPROVED_FOR_TASK_201 khác SUBMISSION_ACCEPTANCE_PENDING: Q-004_RUBRIC_PENDING/FR022BLOCKED, AC-NFR-001_SUBMISSION_PENDING/NFR001BLOCKED; cloud/publicationDEFERRED. Q-011ACCEPTED_SCENARIO/ASSUMED không đổi. FE-CAT-01 category-aware metrics/eligibility/API design và FE-CAT-02 category→course staffing dependency được ghi tại ADR-020/featuresreport; chưa giải quyết bằng sửa TASK-202+.

Registry29tasks=12DONE/15TODO/2BLOCKED; primary68requirements=31PASS/6BLOCKED/31PLANNED. Scope/gate/ADR/internalDoD cập nhật trướccode khiTASK201TODO; chỉ đổiDONE sauactualPASS. STOP_AFTER_TASK_201.

**Final TASK-201 documentation check PASS** 2026-11-18T06:41:59.276111+00:00:373local links/anchors0broken;git diff --no-index --check PASS/diff-stat reviewed;DAGacyclic;9scope/statusdocs modified+5new artifacts. Protected41SHA256MATCH và M1numerical/testsectionsUNCHANGED;40unique featurecasesPASS. TASK-201DONE/TASK-202TODO/NOT_RUN;STOP_AFTER_TASK_201.

## G6 nội bộ — Quyết định 2026-11-18 (ADR-020)

Chủ dự án chấp thuận **G6_INTERNAL_APPROVED_FOR_TASK_201** trên M1_TECHNICALLY_READY/FR027PASS; chỉ internal Feature Engineering TASK-201, không TASK-202+. TASK-107 DONE theo internal DoD đã tách rubric/submission; **Q-004_RUBRIC_PENDING**, **AC-NFR-001_SUBMISSION_PENDING / SUBMISSION_ACCEPTANCE_PENDING** giữ nguyên, không submission-ready. Primaryforecast=2published-domain categories;7modules supplemental; Q-011 ACCEPTED_SCENARIO/ASSUMED. Không sửa numerical evidence M1 hoặc frozen artifacts. Trạng thái G6_PENDING_APPROVAL/TASK107BLOCKED ở lịch sử dưới đây được supersede riêng về internal gate; không xóa yêu cầu nghiệm thu.

**M1_TECHNICALLY_READY; FR-027 PASS đầy đủ; G6_PENDING_APPROVAL — STOP_AFTER_TASK_107_G6_REVIEW.** [M1 review](../reports/m1-review.md) trình actual pre/post parity,wholeM1evidence vàhumanchecklist. TASK-101…106DONEgiữ;TASK-107 **BLOCKED** (technicalreviewCOMPLETE,DoD/G6sign-offs chưađủ),TASK-201TODO/NOT_STARTED. Không tựapproveG6 hoặc triểnkhaiM2(PDFModules4–5).

## M1 — Final decisions và G6 review 2026-11-18

Quyết định từ yêu cầu “M1 — Final Decisions & G6 Review”, ngày 2026-11-18; phạm vi chỉ lựa chọn nghiệp vụ và trạng thái nghiệm thu, không thay artifacts đã PASS.

| Mục | Quyết định / bằng chứng hiện hành | Trạng thái |
|---|---|---|
| Q-004 — design selection | Chọn A: dự báo theo 7 course/module; tổng hợp STEM/Social Sciences theo published mapping; không tạo taxonomy hoặc thay dữ liệu. | SELECTION_ACCEPTED; RUBRIC_APPROVAL_PENDING |
| Q-011 — business scenario | User chấp nhận onboarding-only; capacity40 registrations/person-week; staff cost10 triệu VND/person-week; marketing2 triệu VND/week cho toàn scenario. Existing staff là input độc lập; marketing dựa trên existing capacity; không tự prorate partial weeks hoặc giả định điều chuyển nhân sự. | ACCEPTED_SCENARIO; các tham số vẫn ASSUMED |
| Q-011 — runtime inputs | Existing staff theo course/week và roster phải được khai báo khi chạy scenario; thiếu input không được suy từ staffing recommendation. Chưa thực hiện khuyến nghị TASK-401. | REQUIRED_AT_RUNTIME, không phải số liệu thực đã xác minh |
| M1 / FR-027 | Giữ M1_TECHNICALLY_READY; FR-027 PASS đầy đủ; kế thừa 61 isolated tests PASS và evidence TASK-101…107, không chạy lại. | TECHNICAL_PASS_INHERITED |
| Q-004 / FR-022 | Chọn cách phân nhóm chưa phải evidence xác nhận đáp ứng rubric; giữ yêu cầu nghiệm thu hiện có. | PENDING / BLOCKED requirement |
| G4 / Q-001 / AC-NFR-001 | Hồ sơ hiện có chưa đủ evidence nghiệm thu authorship/submission theo acceptance criterion; không tự đánh PASS hoặc tạo xác nhận. | PENDING_ACCEPTANCE_EVIDENCE |
| G6 / TASK-107 | Rubric approval và evidence nghiệm thu bắt buộc còn thiếu; chưa có quyết định nghiệm thu G6 đáp ứng đầy đủ điều kiện. | G6_PENDING_APPROVAL; TASK-107 BLOCKED, technical review COMPLETE |
| TASK-201 / cloud / publication | Không mở hoặc triển khai TASK-201 trong lượt này; cloud/publication giữ DEFERRED. | TASK-201 TODO/NOT_ALLOWED; STOP_AFTER_G6_DECISION |

Các quyết định hiện hành trên thay thế trạng thái Q-004 design-selection/Q-011 chưa chốt trong các đoạn lịch sử. Không đổi tiêu chí nghiệm thu hoặc tự miễn blocker. Không regenerate, retune, thay frozen data/config/source/tests/notebook; các kiểm thử kỹ thuật đã PASS được kế thừa. Chỉ kiểm consistency/liên kết của tài liệu vừa sửa.

## TASK-107 — Evidence thực chạy

Ủy quyền [TASK-107 prompt](../CODEX_TASK107_M1_G6_REVIEW_PROMPT.md),AI-assisted internalreview,khônginstructor/submission/student-authorshipapproval. Tạo1[parityscript](../scripts/m1_postclean_verify.py),1[newtestfile](../tests/test_m1_postclean_verify.py),[m1-review.md](../reports/m1-review.md),1[overlay](../reports/figures/m1-review/pre-post-overlay.png). Không sửa/rerun frozenpipeline,notebook/7oldPNGs/EDAreport/cleaningartifacts;không historyrestore.

- Key-aligned/null-aware4Parquetcomparison:observed5951×9,synthetic7672×27;**36columns/260703values,0differentvalues/0nulltransitions**. Unique/samekeysets/schema/types,originalappmetadata vàquarantine45/W22/sourcehashesverified;filehashkhácpre/postđượcphânbiệtmetadata.
- ActualpostcleanEDA táidùng7computationcells(load+6branches) củaexecutedTASK105notebook quaASTfilterbỏplot/display/write/setup/finalreport;chỉredirect2Parquetpathstosourcescleaned. Không chạy lạipreEDA hoặc7hình cũ.
- **93numericmetric comparisons và8completeHTMLsnapshot comparisonsPASS**:trend11,seasonality17,ACF32,STL8,spikes5,groups20. JSONsnapshotfloat tol1e-9/1e-10;HTML6decimal tol1e-6;maxfloatdelta4.493106e-7 dohistoricdisplayrounding,rawvaluecompareexact0.
- Full639spikeflagrows(428observed/211synthetic) keys/values/thresholds/eventflagsmatch;FFF2014B−22/count114threshold9.8956 giữREVIEW_REQUIRED. B/J4aggregate groups/7modules/2domainsmatch;truncatedoriginalBJprofilekhôngđượcnhậnlàfullsnapshot.
- Currentfrozenpayload/configcanonicalhash,2013labels9runs13511dated/CCCfallback và8featureallowlistguardVERIFIED;fit/ablation/seed/2014sensitivity7-of-13mismatch làINHERITED/AGENT_REPORTED,khôngrefit/retune. SourceTable1externalfact kếthừa,kỹthuậtmapping7/7PASSkhôngthayQ004rubric.
- Đãxem1overlayPNG1820×560(pre/posttrùngnhau). FR027đạtactualpostcleanEDA+documentedunchangeddelta;khôngchỉdựavàosums/hash.
- HistoricalpreTASK10422filebaseline vẫnNOT_VERIFIED;32sourcepins trongTASK106review đượcđốichiếucurrentpreflight,khôngtáitạolịchsử.

## TASK-107 — Test execution

**61collected/executed /61PASS /0FAIL /0SKIP/DESELECTED**,pytest16.79s/runnerwall17.842s,exit0;2026-11-18T02:55:16.276436+00:00→2026-11-18T02:55:34.118064+00:00.
46existingclean tests+15newparitytests;khôngcộng93metricassertions thànhpytestcases. Chỉselectedtestfiles,khôngTASK102/103oldtests/full-audit.

Đãđọctesteffects:tests/test_clean.py sessionfixtureghiprocessedoutputs/report. Runnercopyonlyneededsource/tests/aggregateinputs thành**read-onlytemporaryproject**;pipelinechỉghifiletemp. NewparitytestsđọcactualworkspacequaTASK107_REVIEW_ROOT;outputJSONtempđãxóa. Khôngoverwritederived/processed/oldreports gốc. SauPASS chỉsửamộtnhãnsnapshotcount trongscriptmới,khôngthaynumericlogic,khôngrerunPASScases.

Lệnhisolated thựcđãdùng (chỉchạylạikhicần):

```sh
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -B - <<'PY'
from pathlib import Path
import tempfile,shutil,os,subprocess,sys,time,datetime,json
root=Path.cwd()
copies=["src/data/aggregate.py","src/data/audit.py","src/data/clean.py","tests/test_clean.py",
        "tests/test_m1_postclean_verify.py","scripts/m1_postclean_verify.py",
        "data/derived/observed-enrollment.parquet","data/derived/synthetic-enrollment.parquet",
        "config/simulation.yaml","docs/metadata/module-domain.md","docs/data-dictionary.md",
        "reports/source-manifest.md","reports/eda.md","notebooks/02_eda.ipynb"]
with tempfile.TemporaryDirectory(prefix="task107-isolated-") as scratch:
    isolated=Path(scratch)/"project"
    for relative in copies:
        target=isolated/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(root/relative,target)
        target.chmod(0o444)
    env=os.environ.copy()
    env.update({"PYTHONDONTWRITEBYTECODE":"1","PYTEST_DISABLE_PLUGIN_AUTOLOAD":"1",
                "TASK107_REVIEW_ROOT":str(root),"TASK107_RESULT_PATH":str(Path(scratch)/"parity.json"),
                "MPLCONFIGDIR":str(Path(scratch)/"mpl"),"XDG_CACHE_HOME":str(Path(scratch)/"cache")})
    started=datetime.datetime.now(datetime.timezone.utc).isoformat()
    timer=time.perf_counter()
    command=[sys.executable,"-B","-m","pytest","-q","-p","no:cacheprovider",
             "tests/test_clean.py","tests/test_m1_postclean_verify.py"]
    execution=subprocess.run(command,cwd=isolated,env=env,text=True,capture_output=True)
    print(execution.stdout)
    if execution.stderr: print(execution.stderr)
    print("TASK107_RUN="+json.dumps({"started_utc":started,
        "finished_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "wall_seconds":round(time.perf_counter()-timer,3),"exit_code":execution.returncode,
        "isolation":"temporary project; copied inputs/source/tests read-only; clean outputs temp only",
        "command":command[2:]},ensure_ascii=False))
    result_path=Path(env["TASK107_RESULT_PATH"])
    if result_path.exists():
        print("TASK107_RESULT="+result_path.read_text())
    raise SystemExit(execution.returncode)
PY
```

## TASK-107 — Registry và giới hạn G6

[Report](../reports/m1-review.md) cóTASK101..107coverage,FR017..027/E115..125,replayvsinherited,data/metricparitytables,DQ001..009triage,G6checklist/M2inputreadiness/humanquestions. **FR027PASS**;FR022vẫn**BLOCKEDQ004rubric**. Current68primaryrows=**26PASS/6BLOCKED/36PLANNED**. TASK107BLOCKED vì Q-004 rubric approval/G4 acceptance evidence/G6 còn thiếu; Q-004 selection A và Q-011 scenario đã chốt theo final decisions2026-11-18;29tasks=**10DONE/16TODO/3BLOCKED**. CácDONEcũkhôngmởlại,TASK201TODOgiữ.

M1technicalbundleREADY khôngphảitoàn bộrubric/submissionM1đượcaccept. Q-004 design selection được chấp nhận nhưng rubric approval PENDING; Q-011 business scenario ACCEPTED_SCENARIO, tham số ASSUMED. Hồ sơ evidence nghiệm thu G4/AC-NFR-001 và quyết định G6 đủ điều kiện vẫn thiếu; không tự miễn tiêu chí. Cloud/publicationDEFERRED;khônglàapproval đểgọiAPI/cloud. M2lag/rolling/train-only/asof/recursive/backtest/coverageimplementation **NOT_RUN**.

**Final TASK-107 verification: PASS**, UTC 2026-11-18T03:04:30.021016+00:00,exit0;37/37protectedhashesMATCH/432local links-anchors0broken/DAGacyclic/syntax-whitespacePASS. Chỉ4filesmới(report/script/test/1overlay),4statusdocsmodified,0removed/0frozenchanges. TASK101..106DONEgiữ,TASK107BLOCKEDchờG6/TASK201TODO;FR027PASS/FR022BLOCKED. **STOP_AFTER_TASK_107_G6_REVIEW.**

---

# TASK-106 — Cleaning thực thi

**TASK-106 DONE — STOP_AFTER_TASK_106.** User cho phép AI-assisted nội bộ theo [TASK-106 prompt](../CODEX_TASK106_DATA_CLEANING_PROMPT.md), không instructor consent/student-authored/submission approval. TASK-105 giữDONE/ACCEPTED_WITH_LIMITATIONS; bỏ qua presentation noteSTL,không sửa/rerun notebook. TASK-107TODO,không postcleaningEDA/TASK-201.

## TASK-106 — Evidence thực chạy

Tạo [clean.py](../src/data/clean.py),[focused tests](../tests/test_clean.py),[cleaning report](../reports/cleaning.md),[observed clean](../data/processed/observed-enrollment-clean.parquet),[synthetic clean](../data/processed/synthetic-enrollment-clean.parquet). Không ghi archive/data-derived/config/generator/dictionary/TASK-105outputs.

Preflight UTC **2026-11-18T01:54:24.974847+00:00**: sourcehashes/schema/metadata/counters khớp;TASK-105DONE/106TODO/107TODO. Packages hiệncó:Python3.12.6,NumPy1.26.4,pandas2.3.3,pyarrow25.0.1,pytest. Không install/network/rawrow-scan hoặc aggregate/simulate runtime. Nội dung hai input **đã hợp lệ** nên **no-op có chứng minh**:0removed/0imputed/0relabeled/0capped;schema/data content bằnginput,thêmmetadata `oulad_task106` vàghiParquetmới.

| Evidence / FR | Status | Actual evidence | Giới hạn |
|---|---|---|---|
| E-121 / FR-023 | PASS | FIX-01..06;W[-2,2]→[1,0,2,0,1];unknown-mask3vszero5;outsideWNone;32548+45=32593 | Recorded-zero không truedemand0;quarantine khônggándate |
| E-122 / FR-024 | PASS | Exactduplicatesfixture2datasets dedup vàtargetdeltareconcile;conflictingkeysfail;actual0full/keyduplicates | VLEduplicates không sửa/scan |
| E-123 / FR-025 | PASS kỹ thuật | Missing/colliding/wrong/nullmappingfail;7/7M:1/conservedrows/sums;B/Jgiữnguyên | Published domain external khôngSIM_CAT;Q-004rubricPENDING |
| E-124 / FR-026 | PASS — dispositions | ĐủDQ001..009evidence/action/effect/status/limitations;DQ009FFF2014Bday-22count114retained;32312negative datedgiữ | DQ002/006/007outofscope,DQ008TASK202deferred,DQ009REVIEW_REQUIRED |
| E-125 / FR-027 | PASS component TASK-106 | Before/after/run/course/domain/null/window;readbackschema/grain/lineage/content;idempotence/deterministicbytes | FullFR027/postcleanplots TASK-107vẫnPLANNED/NOT_RUN |

**5/5 scoped evidence PASS,0 unresolved FAIL**. FR-023..026primaryPASS;FR-027primary **PLANNED** vìACgồmTASK-107post-cleanEDA;không tựđánhđạttoànbộAC khichỉcleanreconciliation xong.

### Test executions và correction

1. Full focused `tests/test_clean.py`: **45PASS/1FAIL trong4.43s**. ChỉFIX05assertno-rowshare dùngdecimal .446983699 lệch giátrịđúng2660/5951=0.4469837002184507. Counts/reconciliation/pipeline khácđãPASS,không lỗi dữ liệu/cleaner.
2. Sửa **chỉ assertion test**:kiểm2660rows vàfraction2660/5951 thayroundedconstant. Rerun **duy nhất test_fix05_real_reconciliation:1PASS trong2.20s**.45unaffectedchecks giữevidence lượtđầu,không cộng lượtchạy thành47cases.
3. **46unique focused cases hiệnPASS**,0unresolvedFAIL. CoversFIX01..06,exactduplicates/conflicts,label/collision/null/targetdtype,masks/windows/gaps,roundtrip/originalmetadata,lineage,per-groupconservation,idempotence/deterministicserialization,tamperedinput/config fail-before-write.
4. Integration sessionfixture gọi đúngcleanpipeline đểtạo2newParquets+report;affectedcase cầnfixture lại,outputs deterministic. Không gọiCLI thêm hoặc rerun oldtests/notebook/EDA/generator. Fixtureguard chặnpd.read_csv/audit.load_sources/aggregate.run_pipeline.
5. Đọc lại2cleanParquets:5951×9/sum32548 và7672×27/sum62247,originalapp/pandasmetadata giữbytes,cleanmetadata/TASK106version/sourcepins/dispositions đủ. Report cóbảngnulls,toàn22runs và7courses/2domains trước/sau.

Lệnh fullfocused đã chạy:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -B -m pytest -q -p no:cacheprovider tests/test_clean.py
```

Lệnh affected duy nhất đã chạy:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -B -m pytest -q -p no:cacheprovider tests/test_clean.py::test_fix05_real_reconciliation
```

### Before / after và output hashes

| Dataset | Rows before→after | Sum before→after | Policy / effect |
|---|---|---|---|
| Observed |5951→5951,22runs |32548→32548;45quarantine→45 |3291active/2660recorded-zero/2660unknownmaskNULL,W[-322..167]acrossruns,negative dated32312giữ |
| Synthetic |7672→7672,27cols |62247→62247 |7×1096dates2024-01-01..2026-12-31,nogaps,2111zeros/scenario_groupNULL7672giữ |

Observedclean SHA256 **d645ee849b9b11ec4691e1d49d83f7e354dad51749b8b4682446972aceec521d** (65185bytes);syntheticclean SHA256 **9f56ee6ce4e0cc39ae0c276ad304c89be89c5c2b2a59a848dac1cab331a724e6** (262260bytes). Input/output bytehashkhácvìmetadata/serialization;data table equality đượcassert trực tiếp,khôngsuytừsums.
cleanerSHA256 **b8d8927858f12fe29fd132310437de248862e3b30bf86d7bafaa906f9b7ea61f**;lineage pin input/config/mappinghash/runtime,khôngtimestamp/seedrandomđểgiữsame-runtimedeterminism.

## TASK-106 — Protected SHA-256

Chụp từ **đầu TASK-106 2026-11-18T01:54:24.974847+00:00**,so32paths:22protectedtheoreportTASK104 +dictionary +9TASK105outputs. Khôngsuyđây làbaseline trướcTASK104. Kết quảguard sau tests/cleaning: **2026-11-18T02:08:13.892130+00:00**;32/32MATCH,khôngfrozen/TASK105bytesđổi. CSV/PDF chỉbytehash,khôngcontentscan.

| Protected path | SHA-256 đầu TASK-106 | Sau cleaning/tests |
|---|---|---|
| `EdTech_Enrollment_Forecasting_Project_Announcement (1).pdf` | `2532aa88f3a781a79db684a7cf672d33d08c98fcf892538b77c27d0802f164f5` | MATCH riêng TASK-106 |
| `archive/assessments.csv` | `8cc738fb88ad760571d6f2a23059bfee0ffcae3bcd830514c9cbd5c6d5a046f1` | MATCH riêng TASK-106 |
| `archive/courses.csv` | `4f16eee7454b15e109b0a21a0e43be820e6846ed6f9301bb7feb5ab5ad737a75` | MATCH riêng TASK-106 |
| `archive/studentAssessment.csv` | `fd5320786328d05af841ee7dd4b5871b9dada3b9fe9d6a3642b2f42635510a6e` | MATCH riêng TASK-106 |
| `archive/studentInfo.csv` | `7e6f3e474a5eee00639d2a414a6c7e928745823c2d2c2563ca1780145f99b0d6` | MATCH riêng TASK-106 |
| `archive/studentRegistration.csv` | `0d32676285372aaf2e7a80304e5b274b4fba24313e2ca4c04317225e1ec90170` | MATCH riêng TASK-106 |
| `archive/studentVle.csv` | `52668253d876c5becbcb72185977152700cecab2942aca807fecc3dd54b937f0` | MATCH riêng TASK-106 |
| `archive/vle.csv` | `d1b28303dea802ad87b4484e1196e878e06824850b9a4fe8aa34693439fe87e9` | MATCH riêng TASK-106 |
| `config/simulation.yaml` | `0024978d06d977e11fd540103aa68defd7f7f52609ec374509c0c3e1323c6b27` | MATCH riêng TASK-106 |
| `data/derived/observed-enrollment.parquet` | `2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c` | MATCH riêng TASK-106 |
| `data/derived/synthetic-enrollment.parquet` | `e719f15b07eb432f4bd329c061f733e2051f5e87b136b75429500cc38262c6f0` | MATCH riêng TASK-106 |
| `docs/data-contracts.md` | `5bc03621ab8c1504534c36df47646a354ecd9d0ccf4434e13d80ce467d1f1d0b` | MATCH riêng TASK-106 |
| `docs/metadata/module-domain.md` | `073cf3aeda534b7e45588d6832b8157d8e9bc22767bca3ba96333ae80117ad14` | MATCH riêng TASK-106 |
| `docs/reproducibility.md` | `d82ad9a890fbb55c3ccdc75ae6d544019e9bd8efc39ae6695ff66432c98ac2bd` | MATCH riêng TASK-106 |
| `reports/oulad-2014-sensitivity.md` | `38c2a619e85ff4433153102a7469603b8d5893b632eff40f62780cc3c850dce3` | MATCH riêng TASK-106 |
| `reports/simulation-validation.md` | `1dad96674353c2180795bd8bacf3e7fcdad59c9c676f384b0c57554125f2636a` | MATCH riêng TASK-106 |
| `reports/source-manifest.md` | `0b6d1562a27d00856e93755cddb7b525c53309baa7e5ca0b183aacc707057769` | MATCH riêng TASK-106 |
| `src/data/aggregate.py` | `c60017e97163fad9890e8ce656f15a691041d25ea10e2a84ea37f2303e534075` | MATCH riêng TASK-106 |
| `src/data/audit.py` | `077fda76ccc68517c0ec79e26274491700c53f8a4b5cb7b6ac4e05945f638777` | MATCH riêng TASK-106 |
| `src/data/simulate.py` | `d258c8900478ca08e919c4cc31a936940d76d293c8176bc190b75fad5d62c81a` | MATCH riêng TASK-106 |
| `tests/test_audit_snapshots.py` | `c634e4ef2a187e058c0cdc069a7c392d0c3aef6c5c80b2eff8bac755fab0cd2d` | MATCH riêng TASK-106 |
| `tests/test_simulation.py` | `e6ab0ad81c29543550bef8c651d79b1bceb21982cd7f116c6c30e67d938db595` | MATCH riêng TASK-106 |
| `docs/data-dictionary.md` | `46c822c388a24d883104b1c4b11522fe9cf1814beabb5ef30c5a8db4eb7bb4a6` | MATCH riêng TASK-106 |
| `notebooks/02_eda.ipynb` | `9e57e7d655c1864fe5ed1e00561de3106b08065304732e278567b80d909602c2` | MATCH riêng TASK-106 |
| `reports/eda.md` | `8b27137e8d1df09f7ad3047b5d687d1ca1b6ac8e8c373ab05380a46f907eae04` | MATCH riêng TASK-106 |
| `reports/figures/eda/01_trend.png` | `f8b7f87c3b0d27439d9d5f273464e16bfabc980267b706336d612d90089bcd89` | MATCH riêng TASK-106 |
| `reports/figures/eda/02_seasonality.png` | `2ff2759c1b6ae353f149ed258661945008b2f023ff6410d5c79d297040d66d15` | MATCH riêng TASK-106 |
| `reports/figures/eda/03_acf.png` | `ed45b5f547945e3c7c7566bd80ef12e7623c7555936f568ca5d1435ab28f0ce2` | MATCH riêng TASK-106 |
| `reports/figures/eda/04_stl.png` | `d18634bf3ecfb8e8db923a8190b24d171bd2a2ce357920acc7a3fbf2c362730e` | MATCH riêng TASK-106 |
| `reports/figures/eda/05_spikes.png` | `20fae43ccac8b4981c874dbb69999d8064b6d3ce202d31fd461fab41b3853c2c` | MATCH riêng TASK-106 |
| `reports/figures/eda/06_groups.png` | `cc25e0b64bd34364e3181c650f713df6964110917d0165353bc718616bfb0408` | MATCH riêng TASK-106 |
| `reports/figures/eda/07_relative_runs.png` | `3fb259279c1279ef81a65c46960ce4851e005c324375f9b5b8f72f7e559d90ed` | MATCH riêng TASK-106 |

## TASK-106 — State và blockers

29tasks=**10DONE/17TODO/2BLOCKED**,chỉTASK-106TODO→DONE;TASK-105DONEgiữnguyên/TASK-107TODO.68primaryrequirements=**25PASS/6BLOCKED/37PLANNED**;chỉFR023..026nângPASS;FR027componentPASSnhưngprimaryPLANNED. KhôngđổiAC/requirements/specgốc/dataaudit/dictionary.

Q-004rubric/Q-011business/G4instructor submissionconsent **PENDING**;cloud/publication **DEFERRED**. DQ-001dateunknown/DQ-003calendarunknown/DQ-005true-demandunidentified/DQ-009causeunknown giữnguyên. Không pendingtechnicalblockerchoTASK-106;khôngtựkýhumanapproval hoặcclaimđãsửaauxiliaryVLE/demographics/overlap.

TASK-107 **technical inputs READY** (2cleanoutputs+reconciliation/flagscontext),nhưngTODO/chưađượcgiao,G6gatesgiữnguyên. KhôngpostcleaningEDA/plotdelta. **Final scoped documentation check: PASS**, UTC 2026-11-18T02:09:15.402620+00:00,exit0:398local links/anchors/0broken,68primaryrows=25PASS/6BLOCKED/37PLANNED,29tasks=10DONE/17TODO/2BLOCKED;TASK-105DONE/TASK-106DONE/TASK-107TODO. Chỉ5filesmới(code/test/report/2cleanParquets),4statusdocsđổi,0removed;syntax/whitespacePASS,cleanoutputlineage/hashpinsđúng. Full32protectedguard đãPASS sauprocessing (2026-11-18T02:08:13.892130+00:00);khôngrereadraw/testEDAđãPASSđểlặpbằngchứng. TASK-107postcleaningEDA NOT_RUN;inputsREADYnhưngchưađượcgiao. **STOP_AFTER_TASK_106.**

---

# TASK-105 — EDA raw/pre-clean thực chạy

**TASK-105 DONE — STOP_AFTER_TASK_105.** Quyền theo [TASK-105 prompt](../CODEX_TASK105_EDA_PROMPT.md): AI-assisted nội bộ; không instructor consent/student-authored/submission-ready. TASK-103/104 giữDONE; TASK-106/107 giữTODO. Q-004/Q-011/G4PENDING; cloud/publicationDEFERRED.

## TASK-105 — Evidence thực chạy

Tạo [executed notebook](../notebooks/02_eda.ipynb), [EDA report](../reports/eda.md) và7PNG tại reports/figures/eda/. Chỉ đọc2Parquet/metadata/config/mapping; không parse student-level/VLE, không chạy generator/calibration/tests cũ hoặc TASK-104audit.

Preflight UTC 2026-11-18T01:05:05.718523+00:00: observed5951rows/22runs/32548dated+45metadata-quarantine; synthetic7672rows/27columns/62247signups; source/config hash pins khớp. Baseline23SHA256=22protected files theo reportTASK-104 +dictionary, đo đầuTASK-105; không phải baseline lịch sử trướcTASK-104.

| Evidence / FR | Status | Actual result / figure | Limitation |
|---|---|---|---|
| E-115 / FR-017 | PASS — raw/pre-clean | [Trend](../reports/figures/eda/01_trend.png); 2domains,synthetic daily/28daymean vàobserved relative profiles/mask; năm2024/25/26=19638/20873/21736 | Relative offset không calendar; annual means còn cohort/boundary confounding |
| E-116 / FR-018 | PASS — raw/pre-clean | [Seasonality](../reports/figures/eda/02_seasonality.png); synthetic weekday/full156weeks/1partialweek,periodogram near1/7 | Observed historic weekday/holiday NOT_ESTIMABLE |
| E-117 / FR-019 | PASS — raw/pre-clean | [ACF](../reports/figures/eda/03_acf.png); lags0..28,synthetic n1096/domain;FFF2014B n346 vs175active;maskedlag7=128pairs | Không concat/dropNA-compress; white-noise band heuristic,n_eff/powerNOT_ESTIMATED |
| E-118 / FR-020 | PASS — raw/pre-clean | [STL](../reports/figures/eda/04_stl.png); period7/seasonal13/robust,two1096pointseries;maxreconstructionerror2.84e-14<1e-8 | Residual không generatornoise;observed calendarSTL NOT_ESTIMABLE |
| E-119 / FR-021 | PASS — flag/review | [Spikes](../reports/figures/eda/05_spikes.png); k6,MAD/IQR/sqrtfloor branches checked;428observed/211syntheticflags;FFF2014B day-22 count114>threshold9.8956 | Không xóa/winsorize;observedcauseUNKNOWN;campaign association khôngcausal |
| E-120 / FR-022 | PASS kỹ thuật; FR-022 BLOCKED/Q-004 | [Domains/modules](../reports/figures/eda/06_groups.png),[B/J/masks](../reports/figures/eda/07_relative_runs.png);mapping7/7,M:1,row/signupconservation | Rubric sign-offPENDING;B/J không real calendar;unequalexposure/truncation disclosed |

**6/6 technical evidence PASS,0FAIL**, không phải6pytestcases. Có9assertiongroups INPUT/E-115..120/INTEGRITY/FIGURES. Notebook **19cells/9code cells**, executioncounts1..9, **0error outputs**,32outputs/7embeddedPNGs; exportedPNGhashes khớp inline outputs7/7. nbformat schema/syntax validationPASS; đã xemcontactsheet đủ7figures, labels/axes/legends/source phù hợp. Không chạy lại EDA đãPASS khi chỉ sửa trạng thái tài liệu.

### Runner và giới hạn môi trường

1. Jupyter/nbclient thử từproject root: **NOT_RUN_ENV**, exit1, PermissionError bind socket trướccellđầu;0cell được chạy ở lần này. Không install/escalate/network.
2. Fallback **IPython InteractiveShell.run_cell in-process** theo thứ tự trong cùngnamespace;capturestdout/stderr/richoutputs,saveexecutednotebook. **Exit0**,2026-11-18T01:11:58.235293+00:00→2026-11-18T01:12:37.178284+00:00,wall38.943s; phầnEDA sau imports 12.84s. Thực chạy assertions,charts,tables,report,conclusions; không chỉ compile hoặc giả execution counts.
3. Arrow CPU-cache probes/fontconfig cache warnings không chặn render. Sau khi savednotebook, IPython history-cleanup phát warning readonlytempdatabase (exit0,không cellerror). Đã sửa hướng dẫn runner bằng history-disabled +singlecleanup/unregister và smoke-test cleanupPASS, không rerun EDA. Firstcleanup smoke gặp duplicateatexit warning rồi corrected smoke exit0 khôngwarning; không coi các smoke là E-115..120tests.
4. Chỉ fallback đã thực chạy; không gọi notebook là đã được nbclient/kernel execute thành công. Có thể chạy cùngnotebook bằngkernel khác nếu môi trường cho phép,không cần để đạt technicalEDA theo prompt.

### Lệnh tái lập khi cần

Chạy từproject root với packages hiện có. Runner cùngcơchế đã thực chạy; phần temporaryhistory cleanup được sửa và smoke-tested như trên,không rerun9EDA cells chỉ vì cleanup đổi. Không tạo helper/test file mới:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B - <<'PY'
from pathlib import Path
import tempfile,os,time,datetime,json,traceback,atexit
root=Path.cwd()
with tempfile.TemporaryDirectory(prefix="task105-inprocess-") as runtime:
    os.environ.update({"MPLCONFIGDIR":runtime+"/matplotlib","IPYTHONDIR":runtime+"/ipython",
                       "JUPYTER_RUNTIME_DIR":runtime+"/jupyter","PYTHONDONTWRITEBYTECODE":"1",
                       "MPLBACKEND":"Agg","XDG_CACHE_HOME":runtime+"/cache"})
    import nbformat
    from IPython.core.interactiveshell import InteractiveShell
    from IPython.utils.capture import capture_output
    from traitlets.config import Config
    path=root/"notebooks/02_eda.ipynb"
    notebook=nbformat.read(path,as_version=4)
    config=Config(); config.HistoryManager.enabled=False
    shell=InteractiveShell.instance(config=config)
    atexit.unregister(shell.atexit_operations)
    started=datetime.datetime.now(datetime.timezone.utc).isoformat()
    timer=time.perf_counter()
    executed=0
    failure=None
    for cell in notebook.cells:
        if cell.cell_type!="code":
            continue
        cell.outputs=[]
        cell_start=datetime.datetime.now(datetime.timezone.utc).isoformat()
        count=shell.execution_count
        with capture_output(stdout=True,stderr=True,display=True) as captured:
            result=shell.run_cell(cell.source,store_history=True,silent=False)
        cell.execution_count=count
        if captured.stdout:
            cell.outputs.append(nbformat.v4.new_output("stream",name="stdout",text=captured.stdout))
        if captured.stderr:
            cell.outputs.append(nbformat.v4.new_output("stream",name="stderr",text=captured.stderr))
        for rich in captured.outputs:
            cell.outputs.append(nbformat.v4.new_output("display_data",data=rich.data,metadata=rich.metadata))
        cell.metadata["execution"]={"started_utc":cell_start,
            "finished_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
        executed+=1
        if not result.success:
            error=result.error_before_exec or result.error_in_exec
            cell.outputs.append(nbformat.v4.new_output("error",ename=type(error).__name__,
                evalue=str(error),traceback=traceback.format_exception(type(error),error,error.__traceback__)))
            failure={"cell":cell.id,"error":str(error)}
            break
    notebook.metadata["task105"].update({"execution_status":"FAIL" if failure else "PASS",
        "runner":"IPython InteractiveShell.run_cell in-process; capture_output",
        "cwd":str(root),"started_utc":started,
        "finished_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "wall_seconds":round(time.perf_counter()-timer,3),
        "jupyter_socket_runner":"NOT_RUN_ENV: PermissionError bind before first cell",
        "code_cells_executed":executed})
    nbformat.validate(notebook)
    nbformat.write(notebook,path)
    print(json.dumps({"runner":notebook.metadata["task105"],"failure":failure,
        "outputs":sum(len(c.get("outputs",[])) for c in notebook.cells)},ensure_ascii=False))
    if failure:
        for cell in notebook.cells:
            for out in cell.get("outputs",[]):
                if out.output_type=="error":
                    print("\n".join(out.traceback))
        raise SystemExit(1)
    for cell in notebook.cells:
        for out in cell.get("outputs",[]):
            if out.output_type=="stream" and "TASK105_SUMMARY=" in out.text:
                print(out.text)
    shell.atexit_operations()
    shell.clear_instance()
PY
```

## TASK-105 — Integrity, status và gates

Notebook so **22/22protected +dictionary SHA256MATCH trước/sauTASK-105**; raw/PDF/Parquet/config/source/tests/priorreports giữbytes. Baseline này được đo ởTASK-105, không sửa kết luận trướcTASK-104 NOT_VERIFIED. Trước/sau hashes có trong [EDA report](../reports/eda.md#thực-chạy-và-integrity); kiểmscope cuối saudocumentation được ghi bên dưới.

Registry **29tasks=9DONE/18TODO/2BLOCKED**, chỉTASK-105TODO→DONE. Primaryrequirements **21PASS/6BLOCKED/41PLANNED**;FR-017..021PASS chỉraw/preclean;TASK-107post-cleaning evidence vẫnPLANNED;FR-022vẫnBLOCKED vìQ-004. Không hoàn tấtM1/G6 hoặc nâng model/API/externalvalidity evidence.

Observed zeros dướiA-009chỉrecorded snapshot,unknownmaskmean9.890003 vszeromean5.469333;quarantine45khônggándate. Ngàyâm32312datedgiữnguyên. PublishedTable1 domains khácSIM_CATdisabled;7/7technicalmapping khôngthayrubric. FullEDAretrospective,2014khôngretune,expected_rate/noise/diagnosticfactors/futuretarget khôngpredictivefeatures. Q-011business vàG4instructorconsentPENDING;AI-assisted internal permission khôngphải quyền nộp/cloud/publication.

**Final documentation/scope verification: PASS**, UTC 2026-11-18T01:16:47.310439+00:00,exit0. 379local links/anchors,0broken;68primaryrows=21PASS/6BLOCKED/41PLANNED;29tasks=9DONE/18TODO/2BLOCKED vàchỉTASK-105đổiDONE. Notebook schema/syntax/9executioncounts/0cellerrors,7PNGvsinlinehashesMATCH;22protected+dictionarySHA256so với đầuTASK-105MATCH. Chỉthêm9files (notebook/report/7PNG),sửa4docs (AGENTS/tasks/traceability/review),0removed/0outside-scopewrites trongworkspace. NotebookSHA256 `9e57e7d655c1864fe5ed1e00561de3106b08065304732e278567b80d909602c2`;reportSHA256 `8b27137e8d1df09f7ad3047b5d687d1ca1b6ac8e8c373ab05380a46f907eae04`. Không cóGit repo nênkhôngclaimGitdiffPASS;khônginit/commit/push. TASK-106 technicalinputready (notebook/flags) nhưngchưađượcgiao;TASK-106/107TODO,cleaning/postcleaningNOT_RUN. **STOP_AFTER_TASK_105.**

---

# TASK-104 — Báo cáo data dictionary

**TASK-104 DONE — STOP_AFTER_TASK_104.** User xác nhận TASK-103 independent review/APPROVED và chỉ định tạo dictionary. Chỉ tạo [docs/data-dictionary.md](../docs/data-dictionary.md), cập nhật AGENTS.md/tasks/traceability/review;không đổi schema/config/generator/output hoặc tựTASK-105. Q-004/Q-011PENDING.

## TASK-104 — Kết quả kiểm tra

Đã đọc TASK-104/dictionary/AC-FR-013/AC-FR-054,docs/reproducibility.md,docs/metadata/module-domain.md vàactualParquetschema/metadata;chỉ đọc thêmconfig vàstatusfiles cần consistency. Kiểm bằng Python read-only in-memory từroot,không lưuscript/test/cache,không import/callgenerator/calibration hoặc rerunP0A–P2. Đây là dictionary/static artifact validation,không numericmodeltest hoặcEDA.

**Coverage thực đo:**

- **27/27synthetic columns (100%)**,theođúngorder vàArrowdtype;26fieldsnonnull,scenario_groupnull. Arrowphysicalnullable=true được giải thích riêng,không nhầm business-nullability.
- **142/142qualified paths (100%)**:config58,application/event/diagnostic manifest69,pandastransport15. Wildcards phủmọicourse/column/sourcekey/arrayrecord,không chỉ phần tửđầu.63cohort events;1168concretefieldinstances và3346PMFfloats đã kiểmtypes/domain/constraints.
- **169dictionary entries**,mỗi entry đủname,type,unit,range/domain,generation logic/assumptions vàprovenance;0missing/extra/duplicatefield definitions,0dtype/typeerrors.
- Published mapping7/7 đúngpaperTable1,source/version matchesrows/metadata/doc;SIM_CATdisabled. Config/calendar mirrors,fieldlineage27keys,featureallowlist8 vàfrozenhashes khớp.

| Check | Status | Actual evidence | Scope / giới hạn |
|---|---|---|---|
| D104-01 | PASS | Actualschema27columns/7672rows;syntheticSHA256e719f15b…khớpapprovedartifact | Chỉđọc,khôngregenerate hoặc reruntestTASK-103 |
| D104-02 | PASS | Main dictionary equality/order27/27;Arrowtype27/27;6attributes/entry,semanticnull/range/domain valid | Timestampns/timezone vàint64/double/bool/string theoactualschema |
| D104-03 | PASS | Config58+application69+transport15=142/142paths;1168instances/3346PMFfloats/63events typed | Primitivearrays kiểmmọiitem;number/int/float vànullabletransport giải thíchđúng |
| D104-04 | PASS | Configbyteshash,canonicalfrozenpayload/assumptionshashes vàmetadata mirrors khớp;2013partition/fallback fields unchanged | Không recalibrate/retune,tune2014 hoặcre-evaluate sensitivity |
| D104-05 | PASS | PaperTable1 mapping7/7;course/domain/source/version valuesconsistent với docs vàParquet | EXTERNAL metadata khácSYNTHETICscenario_group;Q-004rubric vàQ-011businesspending |
| D104-06 | PASS | Featurepolicy cấmexpected_rate/noise/5factors/futuretarget;8fieldallowlist vàschedule-cutoff rõ | Chỉpolicy/metadata review,khôngtạofeatures/model |
| D104-07 | PASS | IDs/AC/evidence/68primarytrace/taskDAG/Markdowntables vàdirectlinks/anchors củaTASK-104 hợp lệ | ChỉTASK-104 chuyểnDONE;TASK-105TODO;8historical links thiếu nguồn G1 cũ ghi riêng bên dưới,không claim global0brokenlinks |
| D104-08 | AGENT_REPORTED_PASS; historical NOT_VERIFIED |22protected source/data/config/code/priorreportfiles SHA256before/afterunchanged;agent tạo1Markdown/cậpnhật4Markdown | Raw/PDF/TASK-102/TASK-103outputs giữbytes;3rootfiles ngoài protected scope hiệnabsent được ghi riêng,agent không xóa files |

**AGENT_REPORTED: 8PASS /0FAIL /0BLOCKED** trongscopedTASK-104checks lịch sử;D104-08 chưa có baseline độc lập, xem addendum hiện trạng;nhiềuassertions hỗtrợmỗicheck,không phải8pytestcases. Nhữnghumanapprovalspendingkhôngcảnhoànthànhdictionary vàkhôngđượcselfapprove.

**Workspace/source availability ngoài TASK-104:** baseline đầu lượt có `G1_APPROVED_TASK101_CODEX_2026-11-17.md`, `TASK101_G4_Review.zip`, `TASK103_Review.zip`; ở lần kiểm tra cuối cả3 không còn. Agent không thực hiện move/delete/unzip hoặc tái tạo các nguồn này. Vì file approval cũ thiếu, validator toàn bộ docs ghi **8 liên kết lịch sử thiếu đích** tại AGENTS.md, understanding, constitution, decisions(2), review-report(2), business-understanding. Không gán việc mất file cho một người cụ thể; giữ provenance và ghi rõ ngoại lệ, không mở rộng TASK-104 để sửa các hồ sơ đã duyệt không liên quan. Direct links của dictionary/TASK-104 và toàn bộ22protected files vẫn hợp lệ/nguyên bytes. Đây là source-availability issue lịch sử, không blocker cho yêu cầu dictionary được user cấp trực tiếp trong chat; không báo global link audit sạch.

Input SHA256synthetic **e719f15b07eb432f4bd329c061f733e2051f5e87b136b75429500cc38262c6f0**;simulation.yaml **0024978d06d977e11fd540103aa68defd7f7f52609ec374509c0c3e1323c6b27**;frozenpayload **403548e1bcdbee354d0632c47d72545a1f78b50792f24a76b05ba119f8671037**.Không hash/PDF/CSVcontentauditmới;chỉbyteintegrity trước/sau. Parquet/pandas/pyarrow schema đọc bằngpackages hiệncó.

## TASK-104 — State và giới hạn

29tasks=**8DONE/19TODO/2BLOCKED**,effort28.75person-days giữ;chỉTASK-104từTODO→DONE. Primaryrequirements **16PASS/6BLOCKED/46PLANNED**,FR-013/FR-054 cóE-111/E-406dictionaryPASSmới;68FR/NFR/68AC/68trace,A25/Q20/DQ9/ADR19giữIDs. NFR-006/NFR-008/FR-012futureAPI/model/evaluationchecks không bị nângPASStoànbộ. Independentreview/APPROVEDTASK-103 do userxácnhận,không giả đãđọc mộtreviewfilemới hoặc instructorconsent.

Không blocker/deviation đối với dictionary TASK-104;8historical missing-source links là ngoại lệ riêng đã nêu. Expected_rate/noise/diagnosticfactors/realizedfuturetarget luôn bịcấmfeatures;fieldprovenance labelcoarseđượcgiải thíchsemantic,khôngsửametadata. SourceTable1/domain không giảlập;scenario_group optionaltắt.Ngày01/02,01/10 vàmọiKNOBS vẫnASSUMED,Q-004/Q-011PENDING.Không sinhdata,retune,P0A–P2,EDA,model,deploy,commit/push. **STOP sauTASK-104;TASK-105chưa thực hiện.**

---

## TASK-104 — Addendum review hiện trạng 2026-11-18

**TASK-104 ACCEPTED WITH VERIFICATION LIMITATIONS — STOP_AFTER_TASK_104_REVIEW.** Theo chỉ dẫn mới, user đã chủ động xóa nguồn lịch sử; không khôi phục/tái tạo, không dùng ZIP cũ làm chuẩn. Đã thay 8 hyperlinks thiếu nguồn bằng `historical source unavailable`; nội dung quyết định lịch sử không được tạo mới.

[Resolution report](../reports/task104-open-issues-resolution.md) ghi replay hiện trạng **10 nhóm PASS/0 FAIL**, exit 0, 1.897s:169 entries/27 columns/142 paths, provenance/feature policy, record-level synthetic7672rows/62247signups, observed5951rows/32548dated+45quarantine và current hash chain. Đây là read-only assertions, không pytest hoặc independent review bên ngoài; không replay generator/retune. D104-07 chỉ kiểm bổ sung registry/links, không tuyên bố replay mọi historical assertion. **D104-08: AGENT_REPORTED_PASS; INDEPENDENT_VERIFICATION=NOT_VERIFIED — historical baseline unavailable**. Checksum hiện tại không chứng minh bất biến từ trước TASK-104.

TASK-104=DONE, TASK-105=TODO;29tasks=8DONE/19TODO/2BLOCKED. Q-004/Q-011/G4 vẫn PENDING; cloud/publication DEFERRED. Không phát hiện lỗi thực chất của dictionary; không thay dictionary/data/config/code/tests.

---

# Lịch sử — TASK-103 implementation

**TASK-103 DONE — STOP_AFTER_TASK_103.** User review/APPROVED TASK-102 và yêu cầu implementation riêng TASK-103. Ghi quyền ở AGENTS; không instructor approval/student-authored claim. Q-004/Q-011 PENDING, không hoàn tất M1/G6 hoặc tự tiếp TASK-104.

## TASK-103 — Kết quả thực chạy

Tạo đúng6artifacts gốc TASK-103: [simulate.py](../src/data/simulate.py), [simulation.yaml](../config/simulation.yaml), [module-domain.md](../docs/metadata/module-domain.md), [simulation-validation.md](../reports/simulation-validation.md), [oulad-2014-sensitivity.md](../reports/oulad-2014-sensitivity.md), [reproducibility.md](../docs/reproducibility.md); thêm [synthetic-enrollment.parquet](../data/derived/synthetic-enrollment.parquet) và đúng1[test file cần thiết](../tests/test_simulation.py). Event manifest vàfield provenance nằm trong Parquet metadata, frozen parameters/config/source hashes trong simulation.yaml; không thêm outputlogs/dictionary/model/EDA.

Input Parquet TASK-102 được so SHA256 với source-manifest **trước read**, rồi verify metadata/schema/estimand/relative W/counts:32548dated+45quarantine (metadata/run totals, không sum daily undated_count). Nguồn raw2CSV chỉbytehash; không parse student-level/VLE. Các14protected files (7CSV+PDF+6artifacts TASK-102) so trước/sau với baseline/P0A:unchanged.

| Kết quả | Evidence thực tế | Giới hạn |
|---|---|---|
| Main output |7672rows=7courses×1096days,27columns;2024-01-01..2026-12-31;unique course/date,nogaps,countinteger≥0,total62247 | SYNTHETIC/ASSUMED_CALENDAR, không historical Gregorian mapping |
| Calibration |2013-only9runs/13511dated;meanrunvolume vàcount-weightedPMF;CCCvolume1501.222222 từpooled9runs/profile | Chỉ recorded event prior;45undated không impute,zero/mask denominators tách |
| Freeze |persisted 2026-11-17T09:49:43.327959+00:00;assumptions/fullparameters/source hashes pin trước2014sensitivity | Audit2026-11-16/TASK-102 đãexpose2014; không blinded holdout |
| Volume/profile realism |Full21cohortsexpectedvolume maxdeviation11.525% vs proposed20%;courseexport realized/expected−1 từ−0.891% đến+2.638%;profilePMF reconstruct2013 | Reconstruction by-construction;expectedcohort khác realized daily mixture;không independent validation/modelaccuracy |
| Boundary |322dayscohort-startpadding;21full/42partial;widen700days không đổiexpectedoutput;partialcohort khôngrenormalizefullvolume | Calendar/termstart/end/holiday/campaign đều scenario |
| Mechanisms |7ablations thay đổi output/expectedrate;effectstrength0.5×/2×;seed42replayexact,43/44validvariation | Không causal effects,stressseeds không independenthistories |
| Published domains |7/7mapping;M:1row/signup countconservation;metadata source/version official Table1;SIM_CAToff | Q-004rubric equivalence vẫnPENDING,không actualEDAplots |
| 2014 sensitivity |13runs/19037dated;7/13volume mismatches ngoài±20%;profileTV0.3043..0.5593;giữ2014massngoàisupport | Không retune/nới ngưỡng;CCC2runs đều mismatch;không externalgeneralization claim |
| Provenance/features |27fieldlineage,63cohortevents/calendarconfig/source/config/freeze/code/runtimehashes;featureallowlist8fields | expected_rate/noise/all5factors chỉdiagnostic;futuretargets khôngfeatures;không feature/modelimplementation |

**Hashes phiên bản cuối:**

| Artifact | SHA256 |
|---|---|
| TASK-102 observed Parquet, unchanged | 2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c |
| TASK-103 synthetic Parquet (248934bytes) | e719f15b07eb432f4bd329c061f733e2051f5e87b136b75429500cc38262c6f0 |
| simulation.yaml, frozen vàunchanged qua dtypefix/sensitivity | 0024978d06d977e11fd540103aa68defd7f7f52609ec374509c0c3e1323c6b27 |
| Frozen payload (2013parameters+assumptions+sources) | 403548e1bcdbee354d0632c47d72545a1f78b50792f24a76b05ba119f8671037 |
| simulate.py | d258c8900478ca08e919c4cc31a936940d76d293c8176bc190b75fad5d62c81a |

Raw2sourcehashes/source-manifesthash giữ ở frozen payload vàoutputmetadata;7rawCSV/PDF hashes gốc tại P0A không đổi. Runtime:Python3.12.6,NumPy1.26.4,pandas2.3.3,pyarrow25.0.1;packages có sẵn, không install/network.

## TASK-103 — Tests và correction log

**27unique test cases hiện PASS,0unresolvedFAIL**; phân biệt hai execution scopes, không cộng lượt chạy thành số testcases:

1. Full focused suite: **26PASS/1FAIL**,113.20s. Lỗi test_same_seed_replays_output_exactly: event_known_at generated datetime64[s,UTC] nhưngParquetroundtrip thành datetime64[ms,UTC]. Các tests shape/count/freeze/calibration/mapping/ablation/noise/boundary/integrity khác đãPASS.
2. Sửa duy nhất normalization event_known_at thành datetime64[ns,UTC] và thêm assertion dtype. **4affectedPASS/23deselected**,86.08s:shape/schema/provenance,replayexact,freeze/sensitivity,metadata/config/codehash.23unaffected cases giữevidence lầnđầu;không rerunTASK-102 hoặc P0A–P2.
3. Đối chiếu persisted artifacts sau fix:config/freeze hashes vàtoàn bộnumericvalidation/per-course counts/62247targettotal giống phiên bản trướcfix;chỉ timestamp resolution/code/outputhash đổi. Không sửa prior/calibration/assumptions sau2014. Sensitivity đã chạy ởlượtđầu;timestamp trong report hiện tại là lượtregeneration sau dtypefix, không initial2014access timestamp hoặc blinded claim.
4. Documentation-only checks sau update:IDs/AC/evidence/DAG/local links/anchors/Markdowntable/taskstate vàfile-scope hợp lệ;không rerun numeric tests đãPASS.

Lệnh full focused đã chạy:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -B -m pytest -q -p no:cacheprovider tests/test_simulation.py
```

Lệnh rerun đúng affected scope đã chạy:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -B -m pytest -q -p no:cacheprovider tests/test_simulation.py -k 'same_seed_replays_output_exactly or shape_dates_target_schema_and_provenance or metadata_hashes_and_settings_remain_frozen or freeze_persisted_before_2014_and_no_retune'
```

Pipeline được integration fixture chạy để tạo artifact;không chạyCLI riêng thêm lần. Tái lập khi cần:python3 -B -m src.data.simulate --root .;existingfreeze mismatches fail,không reset/retune.

## TASK-103 — State và blockers

29tasks giữIDs/effort28.75person-days: **7DONE/20TODO/2BLOCKED**;chỉTASK-103 chuyểnDONE. Requirement primary statuses **14PASS/6BLOCKED/48PLANNED** trên68FR/NFR/68AC/68trace;A25/Q20/DQ9/ADR19 không đổi. FR-005..FR-011PASS chỉgenerator. FR-012có generation/sensitivity evidence nhưngTier1forecastmodelmetrics cònPLANNED;NFR-006/NFR-008 códomainlineage/seedreplay evidence nhưngAPI/modelchecks cònPLANNED.

Không dependency blocker/output-contract deviation;dtypebug đãsửa vàtarget/parameters khôngđổi.7/13mismatches là disclosed empirical sensitivity,không che thànhPASSreal-platformrealism. Q-004/Q-011 human sign-off PENDING;userAIpermission không instructor consent/publication/cloud authority. Không sửa14protectedinputs,không synth fallback khiinput lỗi,không full-scan10.9Mrows/install/download/cloud/API/deploy/commit/push. **STOP sauTASK-103;TASK-104 vàdata-dictionary deliverable chưathực hiện.**

---

# Lịch sử — TASK-102 implementation

**TASK-102 DONE — STOP_AFTER_TASK_102.** User phê duyệt G1/TASK-101 và cho phép AI source/tests/derived outputs riêng TASK-102 trong yêu cầu chat ngày2026-11-17. Ghi nhận ở [AGENTS](../AGENTS.md); không suy instructor approval hoặc tuyên bố student-authored. Lịch sử G4/approval chỉ docs trước đây được giữ bên dưới và supersede cho phạm vi local TASK-102 theo chỉ dẫn mới của user. Không tự chuyển TASK-103.

## TASK-102 — Kết quả thực chạy

Đã tạo đúng6artifact: [aggregate.py](../src/data/aggregate.py), [audit.py](../src/data/audit.py), [tests](../tests/test_audit_snapshots.py), [Parquet](../data/derived/observed-enrollment.parquet), [data contract](../docs/data-contracts.md), [source manifest](../reports/source-manifest.md). Cập nhật tasks/traceability/review và AGENTS để ghi quyền/evidence; chỉ sửa hẹp AC-NFR-005 “authorized artifacts” thay giới hạn Markdown cũ và bỏ chữ planned khỏi E-102 đã chạy, đồng bộ requirement register, không đổi IDs hoặc data contract thiết kế. Các labels STOP_AT_G4/docs-only trong hồ sơ TASK-101/ADR-019 là lịch sử, không phủ nhận quyền local TASK-102 mới.

**Lệnh đã thực chạy một lần:**

```sh
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -B -m pytest -q -p no:cacheprovider tests/test_audit_snapshots.py
```

**26 passed in 8.51s; 0 FAIL, 0 SKIP.** Integration fixture chạy pipeline một lần để tạo artifact, rồi đúng một rerun nhằm kiểm determinism, không rerun full audit hoặc kiểm lại test đã PASS. Sau đó chỉ cập nhật/kiểm liên kết tài liệu; source/tests/input giữ nguyên. Không chạy lại P0A–P2 hoặc standalone audit/CLI thêm lần nữa.

| Verification đã chạy | Evidence / kết quả | Scope |
|---|---|---|
| FIX-01..FIX-04 | W[-2,2]→[1,0,2,0,1], undated quarantine riêng; unknown mask3eligible vs5; ngoàiW trảNone | Unit fixtures dữ liệu giả, không original student rows |
| FIX-05 |32593=32548dated+45undated,15affected runs;5951window days=3291active+2660no-record;44.698370%no-row share | Measured2sources, không gọi missing-demand rate |
| FIX-06 |32312negative/2day0/234positive;relative range−322..167;peak114FFF giữ nguyên | Diagnostic REVIEW_DQ-009, không campaign claim/drop/actual-calendar mapping |
| Schema/key/join snapshots | Registration32593rows/5cols vàcourses22rows/3cols; key uniqueness, null0, M:1join32593→32593/orphan0 | Đối chiếu inventory/schema/null/distinct với P0A; no ID values exported |
|22run snapshots | Known/undated/min/max/span/active/no-record/longestgap/weeks/peak khớp từng row coverageP0A | Không calibration/model hoặc synthetic statistics |
| Failure paths |9invalid-source cases và5strict-parser cases bị reject, không silent repair/coercion/fallback | Duplicate key/catalog, orphan/null, invalid/float/overflowdate, length/schema/header/width/NUL/UTF8/CSV |
| Grain/window/mask | Unique module/run/day,integernonnegative counts,continuousđúngW;run only-undated không fabricateW | Recorded estimator/mask sensitivity, true demandUNKNOWN |
| Parquet/metadata/privacy | Roundtrip frame equality;9columns không student IDs/demographics/calendar; field lineage/2sourcehashes/windows/45quarantine totals | Snapshot-level aggregate outputs; published-domain enrichment chưa implement |
| Deterministic rerun | Parquet vàmanifest byte-identical, code/environment hashes pinned trongmanifest | Không hứa cross-version binary identity, không model/seed evidence |
| Raw integrity | Sessionguard so7CSV+PDF SHA256 trước/sau với P0A:8/8unchanged | Ngoài2sourcecontent, chỉ byte hashing, không parse10.6MVLErows |
| Documentation sync | IDs/AC/evidence/taskstates/local links/anchors/DAG/scope kiểm không lỗi | Sau update docs, không rerun source/audit/tests đã PASS |

**Output** data/derived/observed-enrollment.parquet: **32,728bytes**, SHA256 **2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c**. Source hashes/quarantine15run/codehashes và Python3.12.6/pandas2.3.3/pyarrow25.0.1 tại manifest; pytest9.1.1. Không install: Parquet engine có sẵn. Quarantine45records chỉ run-level totals trong metadata/manifest; undated_count lặp theo daily rows không additive. OutsideW không tạo row/zero. W là retrospective support, không future feature hoặc true-demand coverage claim.

**Tái lập pipeline khi cần** (không chạy thêm trong lượt này ngoài integration):

```sh
python3 -B -m src.data.aggregate --root .
python3 -B -m src.data.audit --root .
```

Lệnh aggregate tạo đúng Parquet+manifest; audit read-only in aggregateJSON2nguồn. Đọc source manifest/contract để biết dữ liệu/quyền trước khi dùng; không xem manifest generated là chứng chỉ tests PASS.

## TASK-102 — Trace và phạm vi còn lại

Historical counts TASK-102:29tasks giữIDs/effort28.75person-days: **6DONE /21TODO /2BLOCKED**. Chỉ TASK-102 chuyển từTODO sangDONE. Requirement primary statuses **7PASS /6BLOCKED /55PLANNED** trên68requirements/68AC/68trace; FR-004 có PASS thực thi mới. FR-023/NFR-006/NFR-008 component observed pipeline PASS nhưng global scope vẫn PLANNED cho cleaning/domain/synthetic/model sau này. E-102/E-005/E-006/E-008/E-121 actual evidence nối tasks và trace; NFR-007 release vàNFR-001 instructor/submission vẫn BLOCKED. A25/Q20/DQ9/ADR19 không đổi.

**Đã remeasure:** schemas/counts/profile cần cho registration/courses; composite keys/M:1join; registrations/dates/null/relativewindows/22run coverage/peak; target/mask/quarantine; hashes và reproducibility. **Chỉ kế thừa P0A:** studentVle counts/duplicates/clicks,5bảng khác, mọijoin trừregistration→courses, cross-year entity overlap, external license/source verification. Không dùng 2014 outcomes để calibrate/tune; TASK-102 chỉ aggregate snapshot, không thực hiện TASK-103.

**Không dependency blocker hoặc output-contract deviation.** CSV/PDF không đổi; không network/download/install/cloud/API/deploy/Git. Q-004/Q-011 business/rubric sign-offs vẫn PENDING; quyền AI của user không giải quyết instructor academic authorship hoặc cấp public sharing. Không có model/EDA/API/dashboard/finaldeliverables. **STOP sau TASK-102**, TASK-103 chưa thực hiện.

---

# Lịch sử — TASK-101 review và G4

Ngày **2026-11-17**. **G1 APPROVED_FOR_M1_PLANNING; TASK-101 DONE về tài liệu; STOP_AT_G4 trước AI-generated submission code TASK-102.** Quyền theo yêu cầu user thực thi G1/TASK-101 approval (`historical source unavailable`), ghi tại [ADR-019](decisions.md#adr-019--g1-giới-hạn-và-charter-task-101). Đây không phải instructor consent, rubric equivalence sign-off hoặc business acceptance.

## Phạm vi và kết quả tại thời điểm TASK-101

Đã đọc lại PDF gốc đủ4trang bằng PDFKit text và toàn bộ prompt/spec/approval hiện có; đọc audit lưu sẵn, không content-reaudit P0A–P2. File review round2 không còn local: chỉ kế thừa [disposition lịch sử](#round-2--disposition), không tái tạo source hoặc giả đọc lại. Nguồn external đã verify vòng trước được kế thừa với nhãn/thời điểm, không network mới.

Tạo [reports/business-understanding.md](../reports/business-understanding.md); cập nhật AGENTS.md và9Markdown trong specs/ để đồng bộ quyền/gate/charter/evidence. Data-audit chỉ đổi trạng thái planning ở introduction, không đổi138measurement-bearing table rows. Prompt gốc và file approval giữ bytes.

G1 chấp thuận giới hạn M1 planning: daily synthetic course-level + weekly aggregation, observed relative riêng, Table1 published domains, two-tier evaluation, anti-leakage và point-first API có uncertainty state trung thực. Không blanket ACCEPTED cả18ADRs hoặc các numerical/business assumptions. Q-004/Q-011 OPEN/PENDING; G2/G4/G6 giữ nguyên.

**Historical counts khi kết thúc TASK-101:**56FR+12NFR=68requirements,68AC/68primarytrace; A25/Q20/DQ9; ADR19 (18proposed cho implementation + ADR-019 accepted chỉ M1 planning);29tasks = **5DONE documentation /22TODO /2BLOCKED**, effort28.75person-days proposed giữ nguyên. Requirement scopes **6PASS documentation/audit /6BLOCKED /56PLANNED**; 3PASS mới chỉ FR-014/015/016 documentation, không model/performance hoặc human sign-off. FR-001 charter portion có evidence nhưng forecast requirement vẫn PLANNED.

## TASK-101 — Kiểm tra hiện tại

**8 PASS /0 FAIL /4 BLOCKED** cho scoped documentation checks dưới đây; không cộng historical round2/P2 checks hoặc gọi đây là runtime test results.

| Check | Status | Evidence thực tế | Giới hạn / còn chờ |
|---|---|---|---|
| T101-01 | PASS | Approval/AGENTS/constitution/ADR-019/tasks thống nhất APPROVED_FOR_M1_PLANNING; lịch sử STOPPED_AT_G1 được giữ | Chỉ TASK-101/docs; không blanket ADR/instructor/business/cloud approval |
| T101-02 | PASS | Charter đủ6nhóm nội dung, FR-001p1/FR-014..016p2 + AC/E-101/E-112/E-113/E-114; A/Q/source/provenance rõ | Documentation review không phát sinh forecast/model evidence |
| T101-03 | PASS | Partition arithmetic N1..56: đủNdays, không overlap, N28=4tuần/N56=8tuần/N30=4tuần+2ngày; grouping/daily-weekly metric units reviewed | Partial không prorate capacity/cost/B khi Q-011 chưa rõ; actual output reconciliations PLANNED |
| T101-04 | PASS | Exact-rational read-only arithmetic:6boundaries, q/c/B0.5×–2×, E0/existing2 và existing0/E41; floor rounding/zero-slack conservation; under/overactual41 | Illustrative DERIVED_FROM_ASSUMPTIONS, không runtime implementation test/business validation |
| T101-05 | PASS | MAE/RMSE/MAPE positive-only/zero/coverage, tuning macro-course tolerance vs seasonal-naive, nominal90% conditional;3tuning/2H28testblocks limitations | Power NOT_ESTIMATED; testcoverageCI NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS; metrics/n_eff chưa đo |
| T101-06 | PASS | Validator:56FR/12NFR/68AC/68trace;25A/20Q/9DQ/19ADR/29TASK;0undefinedIDs/0evidence mismatches/0DAGcycles; only TASK-101 changes DONE | Student-authored/runtime tasks giữ TODO/BLOCKED; TASK-102 AI execution blocked G4 |
| T101-07 | PASS | Local links/anchors trên AGENTS+specs+charter:0broken/0emptycells/0table-width errors; missing review sources chuyển plaintext provenance | Không recreate absent review hoặc kiểm live external URLs |
| T101-08 | PASS | Before/after SHA2568/8CSV+PDF và2/2inputMarkdown khớp;138measuredrows giữ; chỉ1new charter +10authorizedMarkdown changed,0removed files | Không source/cache/notebook/test/model/data output; không download/install/cloud/Git |
| T101-09 | BLOCKED | Q-004 cần instructor/rubric reviewer quyết broad domains đáp ứng category rubric; Q-011 cần ops/marketing/business reviewer chấp thuận scope/baseline/q/c/B/partial weeks | Charter đầy đủ proposal, reviewer roles và quyết định cần ký; người/date/approval chưa có |
| T101-10 | BLOCKED | Q-001/G4; PDFp1,4 yêu cầu code do team members viết, approval không có instructor AI exception | Dừng trước AI submission source TASK-102; A team tự code (khuyến nghị), B instructor xác nhận scope AI rõ |
| T101-11 | BLOCKED | Q-012/G2/G4 cloud/free-tier/account/quota chưa duyệt | Không deploy/pay/credentials; live-link requirement vẫn giữ |
| T101-12 | BLOCKED | Q-002/Q-019/G2/G4 privacy/repo/publication; upstream CC BY4.0 không cấp quyền release | Không Git init/add/commit/push hoặc public upload |

## TASK-101 — Disposition và handoff

E-112/E-113/E-114 đã có documentation completeness review và số học theo [charter DoD](../reports/business-understanding.md#definition-of-done-và-evidence). AC-FR-014/015 dùng “duyệt” để review proposal completeness; Q-004/Q-011 sign-off độc lập chưa đạt, không tự biến thành approved. AC-FR-016 cost implications được giải thích bằng units/boundaries/0.5×–2×/under-over scenarios, không claim business optimum. E-101 mới phần charter; E-301/FR-001 forecasting và mọi model/runtime evidence PLANNED.

N28/default, max56 có điều kiện point support; q40signups/instructor-week/c10triệuVND/instructor-week/B2triệuVND/tuần, tolerance và nominal90% vẫn scenario assumptions. Existing staff cần input độc lập; marketing dùng existing slack, chi phí staff/capacity sau kế hoạch riêng; B tính một lần theo declared roster, S0 để toàn bộ unallocated. Chưa có causal conversion/ROI, active teaching workload hoặc parameter business verification.

**STOP_AT_G4** theo PDFp1,4/approval (`historical source unavailable`)/[AGENTS](../AGENTS.md). Hai phương án: **A khuyến nghị** sinh viên tự viết source, agent review/giải thích/thiết kế kiểm tra trong scope được giao; **B** giảng viên xác nhận rõ phạm vi AI coding được phép rồi review gate lại. Không hỏi duyệt lại G1, không tự tiếp TASK-102 source; Q-004/Q-011 tiếp tục chờ reviewer quyết định. Công việc độc lập được phép: review charter/contracts hoặc hướng dẫn cách nhóm tự thực hiện; không implementation tests hoặc code nộp bài.

---

# Lịch sử — G1 review round2: sửa hẹp M-05/M-06

Ngày **2026-11-17**. Thực hiện review round2 (file G1_Independent_Review_Round2_2026-11-17.md hiện không có; disposition lưu bên dưới): sửa M-05/M-06, rà I-07/I-08 và đồng bộ các file liên quan. **Không chạy lại toàn bộ P0A–P2**, không viết code sản phẩm, notebook hoặc test implementation. Điểm85/100 của reviewer là nhận định tài liệu, không model score.

**Lịch sử trước approval: STOPPED_AT_G1 — WAITING_FOR_HUMAN_APPROVAL.** Conditional approval chỉ cho sửa spec; chưa APPROVED_FOR_IMPLEMENTATION_PLANNING/AIcoding/cloud/publication.

## Round 2 — disposition

| Item | Status tài liệu | Evidence / thay đổi | Test hoặc approval còn thiếu |
|---|---|---|---|
| M-05 | ADDRESSED_IN_SPEC | S-PAPER-T1/ADR-016/A-004/Q-004; published-domain mapping7/7 vàfield dictionary/source/version; primaryobserved/synthetic grouping STEM/Social Sciences | Mappingpipeline/runtime/plotsPLANNED; Q-004 chỉ rubric equivalence broad-domain→coursecategory |
| M-06 | ADDRESSED_IN_SPEC | ADR-017/A-014; defaultprefer_calibrated200point,3intervalstates/nullbounds,strictopt-in409; API-01..07/DEMO-01 | ActualAPI/dashboard/model/uncertaintyband demoPLANNED; no90%guarantee |
| I-07 | ADDRESSED_IN_SPEC; ARITHMETIC_CHECK_EXECUTED | ADR-018/A-017; existing/required/additional/aftercapacity riêng; primarymarketingexisting-slack,6boundarycases vàVNDremainder | Runtime/sensitivity0.5x/2x/businessapproval Q-011 PLANNED/PENDING |
| I-08 | ADDRESSED_IN_SPEC | A-008/A-011/A-025; plan statistical-strength section;3tuning/2test temporalblocks, no pseudo-replication, seasonal-naive priority | PowerNOT_ESTIMATED, meaningful testcoverageCI NOT_ESTIMABLE; no model superiority/coveragevalidation claim |

## Diff summary

| File | Thay đổi hẹp |
|---|---|
| [understanding](00-understanding.md) | Thêm S-PAPER-T1/mapping contract; A-004/Q-004 sửa metadatafact/rubricquestion; A-014defaultmode/A-017existingcapacity/A-025aggregatescope; ACevidence đồng bộ |
| [data-audit](data-audit.md) | Chỉ semantic: CSV thiếucategorycolumn nhưng paper códomainmetadata; DQ-004recommendation/provenance bổ sung; mọi số đo giữ nguyên |
| [spec](spec.md) | Published-domain/source/version dictionary, optional scenario_group; point-firstAPI/3states/strictopt-in, actualbanddemo; business/statisticalstrengthAC |
| [plan](plan.md) | Domainjoincontract/grouping; intervalfailure khôngdefaultblockpoint; I-07boundary/cost/budget formula; I-08limitations giữsplit |
| [tasks](tasks.md) | TASK-103/104/105/107/301/302 vàrelatedDoD/evidence; TASK-101/401boundary vàstatisticallimits; giữ29tasks/status/effort |
| [decisions](decisions.md) | UpdateADR-003/008/009/011/015; thêmADR-016/017/018, change log round2 |
| [traceability](traceability.md) | Giữ68primaryrows,14ACevidence sync; traceM-05/M-06/I-07/I-08; Q-004rubric-onlyblock |
| [constitution](constitution.md), [AGENTS](../AGENTS.md) | Active reviewround2, metadata source/pointavailability/existingcapacity/statisticallimits; không vượtgates |
| review-report.md | Chỉ targeted review mới; historical audit/P2results không tự rerun hoặc chứng minh implementation |

## Counts và evidence scopes — lịch sử round2

56FR +12NFR = **68requirements**, **68AC/68primarytrace rows**. A25,Q20,DQ9 giữIDs; **ADR18**,**TASK29**(4DONEdocumentation,23TODO,2BLOCKED). Requirement verification dự kiến **3PASScurrentdocs /6BLOCKED /59PLANNED**, không phải model/test results. FR-022block chỉ Q-004rubric sign-off; metadata mappingfact đã EXTERNAL_VERIFIED.

Historical round2 targeted checks: **10 PASS / 0 FAIL / 4 BLOCKED** sau khi chạy scoped validator. Đếm theocheckscope, không cộng với requirementstatuses. Prior review33PASS/4BLOCKED là history, không cộng hoặc claim đã chạy lại P2.

## Targeted checks — lịch sử round2

| ID | Status | Scope | Evidence thực tế / review | Giới hạn / action |
|---|---|---|---|---|
| R2-01 | PASS | Nguồn sơ cấp M-05 | Đã đọc trực tiếp paper Table1 qua PMC; mapping AAA/BBB/GGG=Social Sciences, CCC/DDD/EEE/FFF=STEM. | EXTERNAL_VERIFIED_PAPER_TABLE_1, không từ courses.csv; broad domains không subject taxonomy. |
| R2-02 | PASS | Metadata contract hẹp | Read-only courses.csv:7modules,22rows→22rows,0unknown/unused mapping modules; domain run counts9Social Sciences/13STEM. | Kiểm catalog/domain alignment, không rerun enrollment/VLE joins hoặc full P0A. |
| R2-03 | PASS | M-06 contract review | Spec defaultprefer_calibrated trả eligiblepoints với CALIBRATED/EXPLORATORY/UNAVAILABLE; strictrequire_calibratedopt-in409; mixed/null fields vàpoint-supported horizon riêng. | API-01..07/DEMO-01 mới chỉ fixture specs; chưa có server/API tests. |
| R2-04 | PASS | I-07 số học scenario | Đã tính6boundarycases39/40/41/79/80/81; primarydriver existing-slack,staffcost/capacity riêng; all6spend+unallocated=B. | Đây là temporary arithmetic verification, không runtime test implementation hoặc business optimum. |
| R2-05 | PASS | I-08 thống kê | Giữ3tuning/18H28calibration/2final-test origins; explicitpowerNOT_ESTIMATED/coverageCI NOT_ESTIMABLE; seasonal-naive/per-origincomparison ưu tiên. | Không model fit, empiricalcoverage, power analysis thực nghiệm hoặc splitchange. |
| R2-06 | PASS | Domain/uncertainty scope consistency | Observed/synthetic grouping primarypublished_domain; SIM_CAToptional; aggregate-domain error calibration khác cross-coursepool5rule; no nominalclaims khi exploratory/unavailable. | Q-004 chỉ broad-domain/categoryrubric; Q-011scenario ratios vẫnpending. |
| R2-07 | PASS | IDs/trace/evidence | Executedvalidator:56FR/12NFR/68AC/68trace,0undefinedIDs,0evidencemismatches; source/evidence sync đúng. | Chỉ structural/docs validation; API/model/pipeline tests vẫn PLANNED. |
| R2-08 | PASS | Dependency/task states | 29tasks:4DONEdocs/23TODO/2BLOCKED,0unknownrefs/0cycles; effort28.75estimate giữ. A-008register/H28primarysplit exactmatch baseline. | Không thêm task/code hoặc đổi timeline/split/replayreserve. |
| R2-09 | PASS | Markdown links/cells | 0broken local files/anchors,0emptycells/table-widtherrors; active reviewround2 links hợp lệ. | Historicalround1reviewfilename giữplaintext vì absent, không dựng lại source. |
| R2-10 | PASS | Integrity/phạm vi sửa | 8/8raw/PDFhashes và2inputMarkdownhashes khớp;138measuredtablerows unchanged;0new/removed files. | Chỉ10authorizedMarkdown modified; không full P0A–P2rerun/source/runtime artifacts. |
| R2-11 | BLOCKED | G1 business/rubric sign-off | Q-004: broad academic domain có được coi course category; Q-011: existingcapacity/ratios/marketingpolicy được chấp nhận? | Metadata facts đã verified; user/instructor sign-off chưa có, không self-approve. |
| R2-12 | BLOCKED | G4 academic AI coding | Q-001/PDFp1,4 quy định source do team viết. | G1 không tự cấpAIcoding; sinh viên tự viết nếu chưa có instructorpermission. |
| R2-13 | BLOCKED | G2/G4 cloud | Q-012 providerquota/cost/accountcredentials chưa duyệt. | Live API/Streamlit vẫn required; chưadeploy hoặc phát sinh phí. |
| R2-14 | BLOCKED | G2/G4 public release | Q-019/Q-002 publication/privacy/repo ownership; upstreamlicense verified khôngreleaseapproval. | GitHub vẫndeliverable; khônginit/commit/push/publicupload. |

## Evidence đã kiểm trong vòng round2 trước

**Source:** [Kuzilek, Hlosta, Zdrahal(2017), Table1](https://pmc.ncbi.nlm.nih.gov/articles/PMC5704676/), DOI10.1038/sdata.2017.171, đọc trực tiếp2026-11-17. Metadata source `EXTERNAL_VERIFIED_PAPER_TABLE_1`, version `OULAD_2017_TABLE_1`; mapping7/7 ở [understanding](00-understanding.md#published-domain-metadata-contract--m-05). Không lấy domain từ CSV; subjecttaxonomy chi tiết không được suy ra.

**Narrow catalog check:** read-only22courses rows,7module codes, mappingcoverage7/7;22→22rows,0unknown/unusedkeys;9Social Sciences runs/13STEMruns. Đây không phải full raw-enrollment/VLEjoin audit.

**Boundary arithmetic:** existing1 quanh40 vàexisting2 quanh80; post-staffslack1/0/39, existing-slack1/0/0 ởmỗi bộ. Primarymarketingweight1/11/0/0 vớiotherslack10. Positiveweightcase: spend181818+referencespend1818181+unallocated1=2000000VND; zeroownslack/reference10→0+2000000+0; allzero-slack→0spent+2000000unallocated. Tính số học6cases đã chạy trong memory, không lưu source. Không claim runtime tests hoặc global stability: normalize-to-zero vẫn discontinuous, staffingcost vẫnstep.

**Statistical review:**3tuning origins và2testorigins ít;18calibrationcandidates/n_effgate không bổ sung độc lập cho test. Grouping7courses/2domains/28horizonsteps không thêm temporalreplicates. Không meaningful coverageCI từ2blocks; report empiricaldescriptive/samplecounts/conditionaluncertainty, powerNOT_ESTIMATED. Giữ timeline/split/replayreserve; thay phải ADR/G1.

**FINAL_SCOPED_CHECK_PASS:** executed validator cho68/68requirements/AC/trace;29tasks/18ADRs;0undefinedIDs/evidencemismatches/DAGcycles/brokenlinks/emptycells/tablewidtherrors. Mapping7/7 và6boundaryrows khớp source/formulas,7API fixture definitions chỉ specs. 8raw/PDF+2inputMarkdown hashes giữ nguyên,138measuredrows không đổi,0new/removedfiles. **Runtime tests NOT_RUN**: không model/API/dashboard/generator/metrics/coverage implementation, không full P0A–P2rerun.

## Disposition M-01..M-04 và I-01..I-06

Historical round1 actions giữ ADDRESSED_IN_SPEC; không rerun toàn bộP2. Round2 supersede publishedcategory grouping vàAPIdefault nơi policy cũ khác. Firstreviewfile `G1_Independent_Review_EdTech_2026-11-17.md` không còn trong workspace đầu vòng này: giữ provenance lịch sử bằng text, không tạo lại hoặc giả đã đọc file hiện không có. Ở round2 nguồn active là reviewround2; nay file reviewround2 cũng absent, TASK-101 chỉ kế thừa disposition đã lưu và dùng approval hiện có. PDF/raw vàoldmeasurement evidence vẫn tồn tại.

## Unresolved risks và gates

- Q-004: metadatafact đã rõ, chỉ broad academic domains có đủ categoryrubric cần sign-off. Không còn claim hoàn toàn thiếucategory/domainmetadata.
- Q-011: existingcapacity baseline/ratio/cost/heuristicboundary vàonboarding-only scope chưa được businessapprove. Không active teachingload/ROIoptimization, không dùng roundedstaffcapacity làmexistinginput.
- Q-010: calibration/n_eff/runtimecoverage chưa đo; CALIBRATED là eligibility theo method, không guarantee hoặc robust testcoverage certification; defaultpoints không phụ thuộc gate này.
- Q-001(G4)AIcoding,Q-012(G2/G4)cloud,Q-019/Q-002(G2/G4)publication/privacy/accountownership cònBLOCKED. License/source verification không cấp các quyền trên.
- No actual startday/calendarhistory mới; all source/config assumptions còn trong A/Qregister. Không biến synthetic internal accuracy hay2014sensitivity đãexposed thànhlive-demandgeneralization.

## Trình duyệt lại G1 — lịch sử trước approval

Khuyến nghị chấp thuận **spec refinement M-05/M-06** với primarypublished-domain mapping vàpoint-firstAPI, giữ business/statisticallimitations I-07/I-08. Alternative strictcalibrated cho caller opt-in; không dùng làmdefault. Chưa tự chuyển sang APPROVED_FOR_IMPLEMENTATION_PLANNING.

Nếu được duyệt: TASK-101 chốtcharter/rubric/businessbaseline; kiểm G4academic trướccode ởTASK-102. Khi chờ chỉreview/điềuchỉnhtàiliệu, khôngcode/deploy/rawmutation/commit/push.
