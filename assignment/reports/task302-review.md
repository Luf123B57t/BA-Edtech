# TASK-302 — Local dashboard implementation review

**TASK-302 DONE / LOCAL_TECHNICAL_PASS (2026-11-20).** Owner cho phép riêng .venv-task302/pip/PyPI/resume;Python3.12.6/Streamlit1.67.0/Altair6.3.0,isolated52runtimepackages,pipcheckPASS,basepackagesUNCHANGED.64/64focusedtestsPASS/exit0/14.69s;actualFastAPI↔Streamlit↔Chrome smokePASS;4real screenshots:EXPLORATORY,UNAVAILABLE,CALIBRATED TEST FIXTURE,strict409. Actualbounds vẫnEXPLORATORY/UNAVAILABLE,no90%guarantee. API-onlyfrozenforecasts,N1..56/domain/exactas_of/90dayboundedhistory/dailyweekly/provenance/errors verified.166protectedinputsMATCH;TASK301semantics/TASK206/207/208/frozenrecipe unchanged;no retrain/score/evaluationrerun. TASK208/TASK301DONE giữ;TASK303BLOCKED/TASK304TODO không mở;fullM3G6/rubric/submission/cloudpublicationgates riêng,Q011ASSUMED. Evidence reports/task302-run/verification.json. STOP_AFTER_TASK302_REVIEW.

[Dashboard source](../app/dashboard.py),[focused tests](../tests/test_dashboard.py),[runbook](../docs/dashboard.md),[ADR025](../specs/adr-025-task302-local-dashboard.md),[environment](task302-run/environment.json),[verification](task302-run/verification.json),[pytest XML](task302-run/pytest.xml),[raw test log](task302-run/pytest.log),[browser smoke](task302-run/browser-smoke.json).

## Environment resolution

Current user instruction explicitly authorized TASK302-only venv/pip/PyPI and continued local implementation. Old blocker records in task302-checks retained byte-identical;not rewritten as pastPASS. New isolated `.venv-task302` created with system_site_packages=false;systemPython3.12.6/dependencies unchanged. Base pipcheck had5unrelated conflicts involvinghuggingface/openai/tensorflow,recorded before installation;not repaired or inherited. Venvpipcheck PASS (exit0),imports Streamlit/FastAPI/pytest verified.52runtimepackages installed,plusvenvbootstrap pip;direct requirements and exactlock provided. No unrelated model/LLM/browser packages installed;websockets comes withStreamlit,existingChrome reused.

Initial sandboxpip attempt failed DNS toPyPI,exit1,recorded in installation.log/installation-receipt.json. Already-authorized network escalation then succeeded,exit0;installation-network.log/pip-install-report.json/installation-network-receipt.json retain actual evidence. No user permission was inferred for system upgrades/cloud. Native sklearn import withoutprocesscaps hung;read-onlyprobe interrupted,then imports PASS with OMP/BLAS/VECLIB/MKL/LOKY=1 (10.99s). No source/modelrecipe changed. Runbook/test/browser runners use those processlimits. Streamlit/pytest/FastAPI localsmoke allusedsamevenv;source/environment hashes andversions inreceipts.

## Functionality và history/provenance

UI calls actualTASK301 GET/metadata andPOST/forecast with expectedversions. Both published domains,7module externalmapping;N<=28 H28primary,N>28H56sensitivity,onlyexacteligibleas_of. Dailyplots/tables andcomplete7day/partialweeklyplots/tables use APIpoint/bounds/sums verbatim;validation only verifieskeys/arithmetic. Nullintervals notdrawnorbridge;partialweeks notpretendfullweekorproratestaffing. Visibleas_of/trainingcutoff/model/data/generator/mapping/provenance,warnings. Strict409 returnsactionableerrorwithoutpointfallback;other409/422/503/connection/empty/nonJSON errorsdo not reuse oldforecast.

History fromauthorized frozenTASK201 category-enrollment.parquet;verifyhashagainstfeaturesmanifest/APIversion beforequery. Selectonly chosen scenario/domain/90day window<=requestedcutoff. Historical mature first-testobservations atorigin983 canappear ashistory,never usedfornewscoring/features;nofutureactuals/replayreserve loaded. No rawstudentdata,calendarfabrication or realdemandclaim.

## Actual tests and DEMO01

64distinctfocusedtests/64PASS/0FAIL/0ERROR/0SKIP,exit0,14.69s pytest/16.202s runner. Runtime 2026-11-20T06:57:15.621749+00:00→2026-11-20T06:57:31.823839+00:00. Initialinvocation63PASS/1FAIL due AppTestoldprotobuf name arrow_vega_lite_chart;installedStreamlit1.67 usesvega_lite_chart. Only assertionselector corrected;dashboardcode unchanged,finalfullfocused suitePASS. Initialreceipts preserved in initial-tests;notcounted as extraunique cases. Two dependency deprecationwarnings (httpx TestClient/Anyio alias) are non-failing;no unneeded packages installed to silence them.

LocalTCP FastAPI↔Streamlit↔existingChrome headless smokePASS,exit0. Independentports/profiles/processes,allownedprocesses cleanedup;did not touch user's existingAPIprocess. Browserexternal DNS/backgroundnetwork disabled,telemetrydisabled. 4genuinePNGcaptures +visibletext receipts;noimagegeneration/mockUI/imageediting. Screenshots manually inspected forhistory/forecastboundary,residualbandvsnull,version/provenance andfixturewarning.

| Screenshot | Evidence |
|---|---|
| [EXPLORATORY actual](task302-run/screenshots/exploratory.png) |STEM/as_of2026-08-13/H28/N28,actualMLpoints andresidualbounds;clearno90%guarantee |
| [UNAVAILABLE actual](task302-run/screenshots/unavailable.png) |STEM/as_of2025-03-25/H28/N28;pointsvisible,nullbounds/no bands |
| [CALIBRATED — TEST FIXTURE](task302-run/screenshots/calibrated-TEST-FIXTURE.png) |Separate controlledeligible APIstore/200syntheticfixture residuals;existingrealMLpointpath,fixturebands only;prominent TEST FIXTURE,notactualcalibration |
| [Strict409](task302-run/screenshots/strict-409.png) |ActualAPIrequire_calibrated failure;no fake/oldforecastdisplay |

| Criterion | Actual status | Evidence / limitation |
|---|---|---|
| Environment |PASS|Python3.12.6/Streamlit1.67.0/Altair6.3.0/FastAPI0.141.1/pytest9.1.1 cùng isolatedvenv;52packages exactlock,pipcheck0;systempackage map unchanged |
| E302 / metadata/selectors |PASS|Two domains/mapping7of7;eligible dates từAPI,strictN1..56/H28H56 protocol/version guards;no arbitrarysnapshot/module-substitution |
| E302 / historical boundary |PASS|90days filtered scenario/domain/time_index<=as_of,sourceSHA ties API version;no future labels/hidden fields/student rows |
| E302 / charts/tables |PASS|NorderedAPIpoints,dailyline/actualprovidedbounds,historycutoffrule;weekly API sums/bands/covered_days/partial reconcile;no arbitrarybands/nullbridge |
| E215 / states |PASS technical|Actual EXPLORATORY +UNAVAILABLE/null;controlled CALIBRATED fixture only and TEST FIXTURE visible;defaultpointfirst/strict409 preserved |
| Errors/provenance |PASS|409/422/503/unavailable/nonJSON/empty/drift handled;no oldforecastfallback;visible synthetic/model/data/generator/mapping/as_of/cutoff |
| DEMO01 |PASS local|Actual renderedStreamlit/Chrome screenshot with computed residual-based EXPLORATORY band;UNAVAILABLE no bands;CALIBRATED markedTESTFIXTURE;strict409 screenshot |
| Frozen/source integrity |PASS|166predecessor/API/blockerreceipts unchanged;source hashes match finaltestedcopies;historical model/evaluation suites NOT_RERUN |


## Acceptance và limits

TASK302 DONE/LOCAL_TECHNICAL_PASS afterallscopedtechnicalcriteriaactualPASS. ActualintervalsremainEXPLORATORYorUNAVAILABLE;CALIBRATEDUIfixture isnotproductcertification. H28two/H56onetestorigins;nominal90%guarantee/crediblecoverageCI notestablished. APIonlyserves frozeneligibleorigins/categories,N1..56,noarbitrarydate/moduleforecast. Localwarm/performance doesnotcertifyproduction. Screenshots arelocalbrowser evidence,notpublished deployment links. FullM3/G6/livefree-tierURL/monitoring/task303/304 remainunfulfilled,separategates;rubric/submissionpending,Q011assumed,cloud/publicationdeferred.

Reproduction commands in docs/dashboard.md. Current protected166paths and source versions verifiedafterimplementation;no modeltraining/scoring/calibration/final-test/TASK206/207/208 rerun. Systempackagesunchanged. RequirementIDs/ACs unchanged,FR044 localtechnicalPASS;remainingcloud/publication obligations notwaived.

STOP_AFTER_TASK302_REVIEW.

## Historical blocked preflight — preserved statement at original time

# TASK-302 — Local Streamlit preflight

**TASK-302 BLOCKED — STREAMLIT_NOT_INSTALLED. STOP_TASK302_BLOCKED.** Owner đã cho phép local implementation/testing riêng TASK302. Phase A chưa đạt dependency gate;không triển khai dashboard khi runtime bắt buộc chưa có,không tự cài package/network hoặc thay bằng framework khác.

[Actual preflight JSON](task302-checks/preflight.json),[raw preflight log](task302-checks/preflight.log),[final checks](task302-checks/verification.json).

| Check | Evidence | Status |
|---|---|---|
| TASK208/G6 |Current registry DONE/M2_INTERNAL_TECHNICAL_ACCEPTED/G6_INTERNAL_APPROVED_FOR_TASK301;owner TASK302 authorization riêng trong yêu cầu hiện hành |VERIFIED |
| TASK301 |DONE_LOCAL_TECHNICAL_PASS;73native test receipts/exit0/source+contract+XML hashes khớp;không chạy lại API suite |VERIFIED inherited evidence |
| API behavior |Source/contract cùng phiên bản đã73/73PASS;không sửa semantics/endpoints;fresh runtime API calls không thực hiện |VERIFIED unchanged provenance; runtime NOT_RUN |
| Scientific/API integrity |163/163 protected paths MATCH gồm148 predecessor pins và TASK301 sources/contract/ADR/serving manifest/receipts |VERIFIED |
| Python |`/Library/Frameworks/Python.framework/Versions/3.12/bin/python3`,Python3.12.6 |VERIFIED |
| Streamlit |`importlib.metadata.version('streamlit')` không có distribution;`importlib.util.find_spec('streamlit')`=None;không streamlit executable/PATH hoặc project pyvenv.cfg |FAIL dependency gate |
| Other existing packages |pandas2.3.3,pyarrow25.0.1,httpx0.28.1,requests2.32.5,matplotlib3.10.8,pillow11.3.0,pytest9.1.1 |VERIFIED installed metadata/modules |
| Dashboard implementation/tests |0new tests;exitcode=null,không pytestXML giả hoặc nhận inherited API tests là dashboard tests |NOT_RUN |
| Screenshots/DEMO01/E302 |Chưa chạy Streamlit/rendered UI;không dựng mock screenshot thay execution evidence |NOT_RUN / NOT_VERIFIED |
| E215 dashboard |M2/TASK301 evidence giữ nguyên;dashboard interval display chưa thực chạy |NOT_RUN |

Blocker location: Python interpreter ở trên thiếu `streamlit`. Impact: không thể thực chạy Streamlit/dashboard integration và genuine three-state screenshots bắt buộc của TASK302/DEMO01. Plotly/Altair không có trong environment đã probe nhưng chưa được chọn là dashboard dependencies;không suy chúng thành blocker riêng. Matplotlib đã có,sau khi runtime được cung cấp có thể dùng plotting dependency hiện hữu phù hợp.

Next input: Project Owner cung cấp đúng Python environment đã có Streamlit,hoặc phê duyệt riêng việc cài Streamlit/dependencies và network cần thiết. Chưa có quyền install trong lượt này;không thực hiện package installation. Sau khi dependency được đáp ứng,resume Phase A rồi triển khai/testing/screenshots Phase B–D;không cần rerun M2/API portions đãPASS và unchanged.

TASK208/TASK301 DONE giữ nguyên. FR044/E302 chưa nghiệm thu;TASK302 BLOCKED,không DONE/PARTIAL implementation claim. TASK303 BLOCKED/TASK304 TODO không được mở. FullM3/G6,rubric/submission vẫn riêng;cloud/publication DEFERRED;Q011ASSUMED. Không fitting/scoring/calibration/final-test rerun hoặc đọc historical targets. Không source API/config/data/recipe/frozen output changes.
