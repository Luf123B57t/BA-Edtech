# TASK-303 — Public cloud verification, 2026-11-20

**TASK-303 = IN_PROGRESS / CLOUD_API_PASS_PARTIAL_ACCEPTANCE.** Actual public HTTP/release verification: **153/153 checks PASS, exit code 0**. Có154requests tổng cộng:18GitHub,135RenderAPI,1Streamlitfrontdoor. Đây là cloud serving smoke, không training/backtesting/scoring hoặc chạy lại TASK206/207/208. Original124localtests và3NOTICEchecks kế thừa, không chạy lại và không cộng thành số test mới.

## URLs và release

| Component | Actual value | Evidence |
|---|---|---|
| Public GitHub | https://github.com/Luf123B57t/BA-Edtech | VERIFIED public API, exact owner/repository |
| Branch | `task303-release-v2` | VERIFIED public GitHub API |
| Commit | `f0bd221ffc9426e9d13058f5e7ecb7f4d0ec4794` | VERIFIED public GitHub API |
| Render API | https://ba-enrollment-api.onrender.com | VERIFIED HTTP200 readiness/docs/metadata/forecasts |
| Streamlit | https://ba-edtech-5vyfjyfyujf5uexzc2jfya.streamlit.app | User screenshot observed; incognito OWNER_CONFIRMED |
| Manifest SHA-256 | `ed8db8a3c7043c47dae7f24ccab47129f3df2af6b0f2d1017c7368b018b28a7e` | VERIFIED remote bytes match reviewed local v2 |

GitHub gồm đúng15files,14payloads+manifest;15/15SHA256MATCH. Download chỉ approved public release bytes để hash, không raw dataset download. `data/responses.zip` và `data/history.parquet` khớp release. V1/v2 bytes không bị sửa. NOTICE/manifest vẫn mang original repo proposal `ba-enrollment-release` và historical predeployment fields; actual owner-selected destination `BA-Edtech` được ghi bên ngoài frozen release. Không re-pin hoặc sửa frozen metadata để giả thành lịch sử deployment mới.

## Verification classification

| Check | Result | Boundary |
|---|---|---|
| Exact15-file allowlist và SHA256 | VERIFIED / PASS | Public branch pinned to actual commit |
| `/health/live`, `/health/ready`, `/docs` | VERIFIED / PASS | Readiness200/READY, đúng serviceversion |
| `/metadata` | VERIFIED / PASS | Exact frozen JSON,66snapshots,mapping7modules→2domains |
| STEM/SocialSciences, N1..56 | VERIFIED / PASS |112HTTPforecasts tại as_of2026-08-13;exact frozen parity including ordered dates,Npoints,weekly values,bounds,status,provenance,versions |
| EXPLORATORY/default và UNAVAILABLE/nullbounds | VERIFIED / PASS | Default trả points; earlySS2025-03-25 N8 có nullbounds |
| Strict mode | VERIFIED / PASS | EXPLORATORY/UNAVAILABLE đều409INSUFFICIENT_CALIBRATION |
| Validation/asof/future/group/version guards | VERIFIED / PASS |422invalid,409ineligible/futureasof/version mismatch;không arbitraryfutureactual access |
| `/`404 và GET`/forecast`405 | VERIFIED / PASS | Expected API error contract, không deployment failure |
| Deterministic response/security headers | VERIFIED / PASS | Fixedrequestid hai lần identical;no-store/nosniff |
| Live dashboard N35 | USER_PROVIDED_SCREENSHOT / observed | STEM/as_of2026-08-13,H56,history≤cutoff,forecastchart/bands,versions và syntheticprovenance visible;original image supplied inline,not stored as fabricated screenshot file |
| Incognito public dashboard | OWNER_CONFIRMED | User chọn “Có, hiển thị dashboard”;independent browser replay NOT_VERIFIED |
| RenderFree/no payment method/no paidresource | OWNER_CONFIRMED | User chọn “Đúng, tôi đã kiểm tra cả ba”;không agent account/billing verification |
| Full cloud browser scenarios/screenshots | NOT_RUN | Không mở lại browser sau owner manual handoff;old5screenshots là local evidence |
| CloudAPI503/sourcecorruption | NOT_RUN | Không sửa deployment/artifacts để ép lỗi;localfaultchecks kế thừa |
| Cloud cold-start/restart | NOT_RUN | Không pause/restart/resource changes trong publicHTTPverification |
| Accountquota/billing/actualcost | NOT_VERIFIED independently | Không accountsession/APIcredentials access;không giả provider output hoặc tính phí thực |
| Original210protectedpaths | INHERITED VERIFIED / historical210MATCH | Không hash lại trong lượt này;không ghi claim current210-file replay |

Public Streamlit GET trả303 qua `share.streamlit.io` anonymous frontdoor. Runner dừng trước authentication flow, không đọc/xuất cookies/tokens hoặc đăng nhập.303đơn lẻ không chứng minh app private. Owner đã kiểm incognito thành công;agent không gán xác nhận đó thành actual browser smoke của agent.

## Actual receipts

- [Verification JSON](verification.json),[raw HTTP receipts](http-receipts.jsonl),[actual smoke JUnit](smoke-junit.xml),[exit code](exit-code.txt).
- [GitHub hashes](github-verification.json),[dashboard observation](dashboard-observation.json),[owner confirmations](owner-confirmations.json).
- [Runner actually executed](verification-runner.py),[evidence/document checksums](checksums.json),[documentation verification](documentation-verification.json).

Runner dùng existing `.venv-task302`/httpx và direct public HTTPS,`trust_env=False`,không credentialenvironment/login/browser/packageinstall. Normal sandbox không resolveDNS;scoped network escalation đã được automatic review chấp thuận và thực chạy thành công. Không bypass authentication,không cloud resource mutation hoặc commit/push.

`git diff --check` và `git diff --stat` đã thử nhưng đều exit129 vì workspace gốc không có Gitworktree;không tự gitinit. Không ghi GitPASS. Localdocument checks kiểm target của Markdown links và trailingwhitespace;không thay thế nativeGitdiff. Localrelease15hashes kiểm trực tiếp trong publicsmoke,scientific210hashes giữ inherited status.

## Acceptance

E303 **PARTIAL**: public API/releasePASS;full livebrowser/evidence matrix và cold-start/restart còn thiếu. E003 **PARTIAL**: scoped0USDapproval,official research và owner-confirmedFree/no payment/no paidresource có thật;account-specific quota/billing chưa được kiểm độc lập. Không ép DONE hoặc đổi DoD. Cần bổ sung realcloudbrowser screenshots/scenarios và datedproviderquota/billing observations;ghi đúng người kiểm và nguồn. Không yêu cầu hoặc lưu credentials/payment details.

TASK301/302DONE giữ nguyên;TASK304/305TODO. FullM3G6/rubric/submission/production và các gate khác không được tự phê duyệt. Actualintervals vẫn EXPLORATORY/UNAVAILABLE,không nominal90%guarantee,không model reselection/fit/scoring/calibration/finaltest rerun.
