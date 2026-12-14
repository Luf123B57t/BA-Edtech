# TASK-303 — Local release preparation và deployment runbook

## Kiểm tra công khai ngày 14/12/2026

Dashboard hiện hành tại [ba-edtech-demo.streamlit.app](https://ba-edtech-demo.streamlit.app/) trả HTTP 200. URL cũ trong bản README ngày 11/12 trả 404. Render trả READY và ca STEM N=1 đúng snapshot. Sau lượt kiểm tra khi dịch vụ có dấu hiệu ngủ, readiness được quan sát lại sau 52,6 giây rồi forecast trả 200. [Receipt](../reports/cloud-smoke-2026-12-14.json) ghi thời điểm và giới hạn kiểm chứng HTTP. TASK-303 còn phần đối chiếu thời điểm cold start bằng log Render. Xem [review M3](../reports/m3-review.md).

## N1 UI successor v3 — owner live visual PASS, operational evidence pending

**TASK-303 IN_PROGRESS / N1_LIVE_VISUAL_PASS_COLDSTART_EVIDENCE_OPEN (2026-12-01).** UI-303-01 đã CLOSED_VISUAL_FIX_VERIFIED qua ảnh owner: điểm camN1 và verticalbounds thấy rõ, data/provenance đúng; exact69.0533/bounds6..132 kế thừa frozenJSON/dailytable/tests. Publiccommit86a89c8/2fileSHA_MATCH và23tests/19scopedhashMATCH giữ inherited, không rerun. Free/Hobby/no-card/quota/startup đãreview. Streamlit panelProcesseddependencies/serverstarted không phải Rendercoldstart; request-to-readiness/recovery correlation vẫn NOT_VERIFIED, E303PARTIAL. Không yêu cầu chụp lạiN1/nhómRender đãPASS. Không source/scientific/provider/Git/browserchanges hoặc TASK304/305. [Actual N1 observation](../reports/task303-ui-fix-2026-12-01/n1-live-owner-observation.json).


## Current manual evidence review (2026-12-01)

**TASK-303 IN_PROGRESS / PROVIDER_SNAPSHOT_VERIFIED_N1_AND_COLDSTART_OPEN (2026-12-01).** Daily tables: 29/29 dòng nhìn thấy MATCH; weekly tables: 15/15 MATCH, evidence trước đó kế thừa. 5 ảnh Render mới xác nhận service ba-enrollment-api Free/$0 per month, Hobby/No card on file, usage 1.88/750 hours, 0 MB/5 GB, 1/25 services, 0/500 pipeline minutes; startup/graceful shutdown Nov 30 đã review. Đây là OWNER_EXECUTED / AGENT_REVIEWED trong phạm vi ảnh; không cần chụp lại nhóm này. Không xác minh invoice/guarantee future cost hoặc nguyên nhân shutdown/cold-start latency. E-003 current provider snapshot VERIFIED; E-303 PARTIAL do UI-303-01 N1 daily visibility (owner hoãn sửa) và cold-start correlation/recovery chưa xác minh. Không sửa source/release/scientific artifacts hoặc mở TASK-304/305. [Current evidence review](../reports/task303-deployment/manual-daily-review-2026-12-01/review.md).


## Current closure recheck — waiting owner evidence (2026-11-27)

**Current Streamlit replacement:** https://ba-edtech-demo.streamlit.app/ — owner cung cấp URL và screenshot STEM/N28/EXPLORATORY/as_of2026-09-10. Owner tự tạo app thay thế;agent không deploy hoặc sửa GitHub/release. ChecklistA01..05 dùng URL mới. OldURL trong receipts và phần20/11 bên dưới là lịch sử. Header/status screenshot không tự khép fullUI/coldstart/billing acceptance.

Chỉ khépTASK303,không mở304/305. CurrentAPI/publicrelease verification **46/46checksPASS,exit0**:47HTTPrequests,14representativeforecasts N1/7/8/28/29/35/56×2domains exact frozenparity,strict409/validation/version/asof/determinismPASS;15/15GitHubreleaseSHA256MATCH và210/210protectedfiles freshMATCH. Commit/v2pin khôngđổi. Firstreadiness27.8295sHTTP200;warm5forecastmedian0.3326s/max0.4642s;process cold/warm chưa xác nhận bằngproviderlogs,khôngproductionSLA.

Owner sẽ tựbrowser;agent không mởbrowser/login/account hoặccloudmutation. Cần [manualscreenshots/providerobservations](../reports/task303-deployment/closure-2026-11-27/manual-checklist.md) để khép E303/E003;oldownerconfirmation2026-11-20 không tự trở thành freshprovider evidence. [Current closure report](../reports/task303-deployment/closure-2026-11-27/review.md). TASK303IN_PROGRESS,khôngDONE khi criteria cònNOT_VERIFIED. Original153checks inherited,không fullrerun;không thayrelease/scientificpayloads hoặc chạytraining/evaluation.

## Current cloud state — public API verified, acceptance partial (2026-11-20)

Owner tự publish PUBLIC [Luf123B57t/BA-Edtech](https://github.com/Luf123B57t/BA-Edtech), branch `task303-release-v2`, commit `f0bd221ffc9426e9d13058f5e7ecb7f4d0ec4794`, rồi deploy:

- API: https://ba-enrollment-api.onrender.com — `/health/ready` HTTP200/READY, `/docs` hoạt động; `/`404 theo contract.
- Dashboard: https://ba-edtech-5vyfjyfyujf5uexzc2jfya.streamlit.app — owner screenshot hiển thị STEM/N35,history/forecast/intervals/versions;owner xác nhận mở ẩn danh.

Public verification153/153checksPASS,exit0,154requests;15/15remotehashesMATCH pinv2 `ed8db8a3c7043c47dae7f24ccab47129f3df2af6b0f2d1017c7368b018b28a7e`.112N1..56×2domainforecasts exact frozen parity,strict409/errors/determinismPASS. [Current review](../reports/task303-deployment/public-smoke-2026-11-20/review.md). User chọn repo/branch mới trong chat;NOTICE/manifest cố định vẫn nhắc original repo proposal và predeployment trạng thái, không sửa bytes/hash để tạo lịch sử khác.

**TASK303IN_PROGRESS;E303/E003PARTIAL.** RenderFree/no payment/no paidresources là OWNER_CONFIRMED. Quota/billing không được agent kiểm độc lập. Browser cloud scenarios/screenshots và cold-start/restart chưa đủ evidence; không coi một screenshot là full cloudsmokePASS. Không tự mở browser/login/push hoặc tạo/thay đổi cloudresource. TASK304/305TODO,fullM3G6/rubric/submission giữ riêng. Các đoạn pending-upload/login/no-URL bên dưới là lịch sử trước public verification, không phải hiện trạng.

## Current handoff — owner uploads GitHub

Owner tự đăng nhập và publish repo PUBLIC `Luf123B57t/ba-enrollment-release`; Codex đã dừng browser automation và sẽ không tự commit/push. Dùng **nội dung đúng15files** trong `build/task303-release-v2/` làm repository root, gồm cả `.gitignore`, `.python-version`, `.streamlit/config.toml`. Không đưa full workspace/archive/raw/reports/virtualenv lên repo. Manifest v2 pin `ed8db8a3c7043c47dae7f24ccab47129f3df2af6b0f2d1017c7368b018b28a7e` giữ nguyên.

Sau upload, owner gửi public repo URL; Codex có thể kiểm paths/hashes qua public read-only access rồi tiếp phần được giao. Không cần cung cấp credential. Không coi local PASS thành cloud PASS. Temporary profile path được ghi trong [cleanup receipt](../reports/task303-deployment/owner-manual-github-handoff.json); sau khi browser đã đóng, owner có thể xóa thư mục profile/scratch đó bằng Finder, không cần mở hoặc xem file cookies/passwords.


## Current scoped public deployment decision (2026-11-20)

Owner đã phê duyệt PUBLIC repo `Luf123B57t/ba-enrollment-release`, branch `main`,1RenderFree API và1publicStreamlit app; không thêm private-repository OAuth`repo`. [Approval record](../reports/task303-deployment/approval-record.md). Các đoạn private-repo/accountapprovalpending/v1 commands bên dưới giữ làm historical preflight, được supersede chỉ trong scope mới này.

Original `build/task303-release/` v1 bất biến. Conditional NOTICE-only v2 ở `build/task303-release-v2/`,15files/4,323,588bytes. Manifest SHA-256 `ed8db8a3c7043c47dae7f24ccab47129f3df2af6b0f2d1017c7368b018b28a7e`; [diff](../reports/task303-deployment/notice-v1-v2.diff),[integrity](../reports/task303-deployment/release-integrity.json). ChỉNOTICE+manifest đổi,13otherpayloadsMATCH; operator phải dùng pinv2 trong provider env. Schema/runtime version vẫn TASK303-serving-view-v1, release_revisionTASK303-public-notice-v2.

3focusedv2checksPASS/exit0;124originalruntimecases giữ inheritedPASS, khôngrerun. IsolatedGit tree staged15files trênmain, chưacommit/push; remote repo/service/HTTPS URLs NOT_VERIFIED. Local Chrome đang chạy nhưng AppleEventsqueryTIMEOUT, browser connector/gh/renderCLI khôngcó. Chỉ tiếp workflow sau khi xác thực officialsession/accountidentity và cost safety đúngscope; STOP khi interactive login cần owner. Không lấy credentials từ regularbrowserprofile hoặc environment. Hai controlled-login-browser launch requests bị auto-review từ chối trước thực thi; chưa có browser mới để owner login. Cần explicit approval cho fresh temporary profile và loopback-only control trước khi mở official GitHub login. Xem [auth status](../reports/task303-deployment/authentication-status.json) và [cloud verification](../reports/task303-deployment/cloud-verification.json).


**BLOCKED / ACCOUNT_ACCESS_APPROVAL_REQUIRED — chưa deploy.** [Approval request](../reports/task303-preflight/approval-request.md),[architecture](../reports/task303-preflight/architecture-decision.md),[ADR026](../specs/adr-026-task303-release-preflight.md). TASK301/302DONE giữ; chưa có live HTTPS URL, E303BLOCKED, E003official-research component verified/account-specific approval pending. Không TASK304/305 hoặc fullM3G6 approval.

## Release và integrity

Staging duy nhất `build/task303-release/`:15files/4,323,016bytes. [Exact manifest](../reports/task303-preflight/release-manifest.json) liệt kê14payload files; chính `release-manifest.json` là file15, hash pin ngoài manifest để tránh self-reference:

`000d410856da15e231417228083e9623075b87dbfd55f90aedd8f0c60503de8f`

Không upload cả workspace. Không `.venv`, raw/PDF, original scientific reports, tests, credentials hoặc evidence receipts trong staging. `NOTICE.md` chứa attribution/change notices. File patterns trong `.gitignore` chỉ là defense-in-depth; **allowlist manifest mới là release boundary**. Gói chưa được owner phê duyệt publication.

`data/responses.zip`:66immutable source paths,1848exact valid domain/asof/N responses +metadata. Export bằng original verified TASK301 store; không newmodel predictions/scoring/calibration/testevaluation. Remote API chỉ chọn exact JSON response, append request_id; original versions/bounds/eligibility giữ nguyên. Archive không chứa future actual labels. Legacy LOCAL scope fields là source provenance, không access-control hoặc lời hứa future endpoint private.

`data/history.parquet`:1248rows/5fields, union90day eligible windows indices360..983. Hash projection độc lập; originaldata_version vẫnSHA nguồn TASK201. API response versions không bị thay bằng projectionhash. UI verify release pin rồi filter selected category/window<=asof trước đọc label. Không metadata/version giả, không public history/download endpoint.

Original recipe/source/fullcontext-v2 được kiểm **local khi export**. Cloud verify reviewed release manifest/file hashes, **không** claim kiểm full original ancestry khi raw/internalfiles không được ship. Lưu [export log](../reports/task303-preflight/export.log),[security audit](../reports/task303-preflight/security-audit.json),[before](../reports/task303-preflight/protected-before.json)/[after](../reports/task303-preflight/protected-after.json). Expected manifest pin là nonsecret operator config bắt buộc; thiếu/sai/missing/corrupt payload→503 readiness/forecast. Không auto rebuild model/data lúcrestart.

## Local replay bằng environment hiện có

Từ project root, không cài packages mới. Không ghi đè staging đã review. Export chỉ khi cần tạo view mới trong **thư mục mới**, rồi phải review manifest mới:

```bash
.venv-task302/bin/python scripts/prepare_task303_release.py --output /private/tmp/task303-release-replay
```

Focused suite khi source/input thay đổi:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 LOKY_MAX_CPU_COUNT=1 PYTHONDONTWRITEBYTECODE=1 .venv-task302/bin/python -m pytest tests/test_deployment.py -q -p no:cacheprovider
```

Actual receipts:55initial unaffectedPASS +69affected rerunPASS =124distinctPASS; không tuyên bố có một lượt124PASS. [Initial XML](../reports/task303-preflight/initial-tests/pytest.xml),[affected XML](../reports/task303-preflight/pytest.xml),[runner](../reports/task303-preflight/test-run.json). Initial failures chỉ test expectedversion/Streamlit selector, không production code. Actual browser smoke5captures trong [receipt](../reports/task303-preflight/browser-smoke.json),[screenshots](../reports/task303-preflight/screenshots/STEM-H28.png); helper `scripts/task303_local_smoke.py` từ chối overwrite screenshots cũ. Chỉ replay với evidence directory mới hoặc giữ nguyên evidence, không xóa historical receipts để chạy lại.

Local API (Terminal1):

```bash
cd "/Users/minhdt/Desktop/Project BA/build/task303-release"
export TASK303_RELEASE_SHA256=000d410856da15e231417228083e9623075b87dbfd55f90aedd8f0c60503de8f
PYTHONDONTWRITEBYTECODE=1 ../../.venv-task302/bin/python -m uvicorn deploy.task303.api:app --host 127.0.0.1 --port 8001 --workers 1 --no-access-log
```

Local UI (Terminal2):

```bash
cd "/Users/minhdt/Desktop/Project BA/build/task303-release"
export TASK303_RELEASE_SHA256=000d410856da15e231417228083e9623075b87dbfd55f90aedd8f0c60503de8f
export TASK303_LOCAL=1
export TASK303_API_URL=http://127.0.0.1:8001
PYTHONDONTWRITEBYTECODE=1 ../../.venv-task302/bin/python -m streamlit run deploy/task303/dashboard.py --server.address=127.0.0.1 --server.port=8501 --server.headless=true --browser.gatherUsageStats=false
```

Mở dashboard `http://127.0.0.1:8501`; API routes `/health/live`, `/health/ready`, `/metadata`, `/docs`, POST`/forecast`. APIroot`/`404 là contract hiện hữu; dashboard ở port/URL riêng. Dừng từng owned process bằng Ctrl-C.

## Cloud configuration — chỉ thực hiện sau approval cụ thể

CandidateA:1Render Free nativePython API,1Streamlit Community Cloud app, private GitHub release-onlyrepo. KhôngDocker/DB/disk/cron/GitHubActions/paidresources. Chỉ15reviewedfiles, branch `task303-release-v1`, repo đề nghị `OWNER/ba-enrollment-release`; owner phải cung cấp namespace. Không dùng saved sessions trước approval. Xem tài liệu provider/quotas/account risks tại [architecture](../reports/task303-preflight/architecture-decision.md).

| Setting | Value / policy |
|---|---|
| Render build | `pip install -r deploy/task303/requirements-api.lock` —13runtime packages, khôngML |
| Render start | `python -m uvicorn deploy.task303.api:app --host 0.0.0.0 --port $PORT --workers 1 --no-access-log --timeout-keep-alive 5` |
| Python | Render3.12.6; Streamlit select3.12, provider patch NOT_VERIFIED |
| APIhealth | `/health/ready` failclosed503; liveness `/health/live` |
| UI entry | `deploy/task303/dashboard.py`, adjacent `requirements.txt`36verifiedpins +Linux-onlywatchdog6.0.0 |
| Artifact root | Default release root; API `TASK303_ARTIFACT_ROOT` có thể chỉ approved immutable release dir; UI data path cố định `data/history.parquet` để không arbitrary filesystem input |
| Manifest pin | `TASK303_RELEASE_SHA256` giá trị đúng ở cảAPI/UI |
| CloudAPIURL | `TASK303_API_URL=https://<assigned-service>.onrender.com`, exact `TASK303_ALLOWED_API_ORIGINS` cùng origin; **không TASK303_LOCAL** |
| Timeout | `TASK303_API_TIMEOUT=75`seconds (range1..120); coldstart có thểvẫn vượt; không fabricate fallback |
| Threads | OMP/OPENBLAS/VECLIB/MKL/LOKY=1, singleAPIworker; no autoscaling |
| UI | Headless, watcher/staticserving off; localXSRF/CORS on; CommunityCloud có thểoverrideconfig theoofficialdocs |
| Auto deploy | Renderoff; Streamlit tự sync branch nên futurepush cần reviewrelease mới; không repo write tự động |
| Visibility | Private repo; app/API visibility cần approve riêng; APIproposalpublicread-only, noauth/rate limiter; private source không bảo vệURL |
| Logs | Khôngaccesslog/body/cookie/token; no debug filesystem routes; provider accesslogs/analytics phải review sau approval |

Không có credential trong example settings. Owner nhập nonsecret env/pin tại providerUI chính thức; không gửi tokens/passwords vào chat. CommunityCloud OAuth`repo` cho private source là quyền rộng, owner có thể từ chối. Linux build/wheels/watchdog, current quotas, accountfreeeligibility và HTTPS/coldstart thực tế chỉ được xác minh sau gate, chưaPASS. Không install thêm dependency tronglượtpreflight.

## Cost guard, release smoke và rollback

Ceiling **0USD**, chỉ Free compute/Hobby/no payment method; không thêmcard/upgrade/add-ons. Nếuaccount đãcócard/provider yêu cầubilling hoặc permission rộnghơn scope đãduyệt: **STOP**. Quotas làsharedworkspace, cần user/providerUI check sauapproval. Conservative demo assumption100sessions×10requests×≤68KB≈68MB/APIresponses, chưa tínhmetadata/UIlogs/dependencybuild; không phảiusageguarantee. Không keepalivecron néfree-tier sleep. Quota gần hết→pause/dừngdemo, khôngauto-upgrade.

Sau deployment đượcduyệt mới tạo `reports/task303-deployment/` với assignedHTTPSURLs/resourceIDs/runtimeversions/quotaobservations và live smoke. Checkreadiness/metadata,N1..56bothdomains,exactasof,strict409,422/503,versions,historicalcutoff,actualEXP/UNAV,weeklypartial/nullbands,restart/coldstart và screenshots thật. Localpreflight khôngE303livePASS. Kiểm manifest/file hashes tại provider trước phục vụ; mismatchkhôngtựfixartifact.

Rollback: failclosedreadiness→stoptraffic/revertchỉ reviewedrelease+matchingpin ởcảservices; không lấy testoutputs đểreselect. RenderFree chỉ2previousdeploy rollback theoofficialdocs, khôngbackupassurance. Giữ releaseallowlist+manifestlocal; releasepinphảiđồngbộAPI/UI. Nếu không có reviewedpreviousrelease, ownerpause/dừngservices, không restoreraw hoặcdownload dataset. Thu hồiGitprovider/OAuth access theoownerquyền; revoke khôngxóa publiccopies đãđược tải/cache. Khôngpaidbackup/disks. Academic submission/rubric/fullM3G6/publicsourceapproval là gatesriêng.
