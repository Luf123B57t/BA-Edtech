# TASK-303 — Verification closure, 2026-11-27

**TASK-303 IN_PROGRESS / CLOSURE_WAITING_OWNER_EVIDENCE.** Agent đã hoàn tất phần recheck publicHTTP/integrity có thể thực hiện;chưa đủ E303/E003 để chuyểnDONE. User chỉ giao khépTASK303,không quyếtđịnh/chạyTASK304. Owner trả lời “Tôi sẽ tự thao tác browser”;không có browser/account/login/cloudmutation doagent thực hiện.

## Streamlit replacement — owner supplied new URL

CurrentURL: https://ba-edtech-demo.streamlit.app/. Owner báo app cũ inactive,đã tự tạo app thay thế và gửi screenshot header STEM/N28/as_of2026-09-10/EXPLORATORY,totalpoint1802.89,synthetic/no90%guarantee warning,model/data/mappingprovenance. Đây là OWNER_EXECUTED / AGENT_REVIEWED screenshot,không actualagentbrowserreplay;charts/weekly/dailytables chưa hiển thị trong ảnh. [ChecklistA01..05](manual-checklist.md) đã đổi sang URL mới;oldHTTPreceipts ghi URL cũ giữ nguyên. Webtool không truy cập được newURL,không giả thành livebrowserPASS. CurrentTASK303 vẫnIN_PROGRESS;không có account/browser/GitHub/resource mutation doagent.

## Actual results

| Check | Actual evidence | Result |
|---|---|---|
| Representative publicHTTP |46/46checks,47requests,exit0 | VERIFIED / PASS |
| Daily/weekly/version/provenance parity |14forecasts:N1/7/8/28/29/35/56×STEM/SocialSciences tại exacteligibleas_of;JSON khớp reviewed frozenarchive | VERIFIED / PASS |
| Error/availability guards |Readiness/live/docs/metadata;earlyUNAVAILABLE/nullbounds;strict409,horizon422,asof409,dataversion409 | VERIFIED / PASS |
| Determinism |5warmforecasts fixedrequestid identical | VERIFIED / PASS |
| GitHub exactrelease |PUBLIC `Luf123B57t/BA-Edtech`,branch `task303-release-v2`,commit `f0bd221ffc9426e9d13058f5e7ecb7f4d0ec4794`;exact15files,15/15SHA256MATCH | VERIFIED / PASS |
| Manifest |`ed8db8a3c7043c47dae7f24ccab47129f3df2af6b0f2d1017c7368b018b28a7e` | VERIFIED / MATCH |
| Protected scientific/source evidence |210/210SHA256MATCH thực chạy so baseline `../scientific-protected-after.json`;streambytehash,noCSVparse/noVLEaudit | VERIFIED / MATCH |
| Firstobservedreadiness |2026-11-27T16:30:37.937425UTC;HTTP200READY sau27.829507s | VERIFIED measurement;process cold/warm NOT_VERIFIED |
| Warmresponse |5requests,median0.332628s,max0.464168s | VERIFIED descriptive,không productionSLA/p95claim |
| Browser cloudscenarios |Owner chọn tựbrowser;[checklist](manual-checklist.md) có5directcaseURLs | WAITING_OWNER_EVIDENCE |
| RenderFree/quota/billing |2026-11-20ownerconfirmation kếthừa,chưa có currentprovider screenshots/logs | NOT_VERIFIED independently |
| Build/startup/restart/coldstart |Cần actualproviderlogs/observation;không ép restart/deploy để tạo lỗi | WAITING_OWNER_EVIDENCE / NOT_RUN where infeasible |

Full153publicchecks ngày20/11,124localruntimechecks và3NOTICEchecks kếthừa;không chạy lại các suite không đổi.46checks là representative currentavailability/parity verification,theo yêu cầu kiểm lại;không gọi đây là153-case replay hoặc model evaluation. Không thay dữ liệu/config/dependencies/recipe/generator/model/APIsemantics/releasebytes;khôngfit/score/calibrate/finaltest rerun.

## Evidence receipts

- [Actual recheck summary](public-recheck.json),[raw HTTP](http-receipts.jsonl),[raw log](public-recheck.log),[JUnit](public-recheck-junit.xml),[exit code](public-recheck-exit-code.txt),[runner](recheck-public.py).
- [Fresh210hash integrity](protected-integrity.json),[owner browser choice](owner-browser-choice.json).
- [Manual checklist and cloud URLs](manual-checklist.md). Đặt rawscreenshots/logs tại `manual-evidence/` hoặc gửi trong chat;không publicaccountimages trongGitHubrelease.
- [Documentation checks](documentation-verification.json),[changed files](changed-files.json),[checksums](checksums.json).

Agent dùng existingPythonenvironment/httpx. Publicnetworkescalation đã được reviewchấp thuận;không dùng sessionaccount/token/credentialenvironment,không followauthenticationredirect. PublicUIfrontdoorHTTP303 không tự chứng minh private/publicrendering. Noagentbrowserlaunch/accountsettings/publication/commit/push/resourcechanges;không installdependency.

## Closure conditions still open

1. **E303 browser/UI:** owner chạyA01..05 và cung cấp actualscreenshots;agent phải đọc/đối chiếu thật với forecast/date/weekly/status/provenance trước PASS. Evidence phân loại OWNER_EXECUTED / AGENT_REVIEWED,không giả thành browser doagent chạy.
2. **E003 provider:** actualserviceFree và accountquota/budgetguard/khôngpaymentmethod/khôngpaidresource cần datedproviderobservations;prior lời xác nhận vẫnOWNER_CONFIRMED. Không yêu cầu đọc credentials/paymentdetails hoặcaccount không liên quan.
3. **Coldstart/operational:** đối chiếu providerstartup/wakelogs với request20027.8295s;hoặc owner thực hiện observation trongchecklist. Request chậm không đủ tự chứng minh coldstart. Restart riêng chỉ nơifeasible,không ép resource mutation để đạtPASS.

Sau khi đủ evidence mới chuyểnTASK303DONE/CLOUD_TECHNICAL_PASS,đồng bộ registry/traceability/review/AGENTS. Nếu phát hiện lỗi thực chất,dừng/nêu bằng chứng;không sửa frozenartifact hoặc DoD để épPASS. TASK301/302DONE giữ;TASK304/305TODO không mở,không broaderG6/rubric/submission/productionapproval.
