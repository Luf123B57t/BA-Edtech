# TASK-303 — Review ảnh kiểm tra thủ công, 2026-11-30

## Current addendum — 8 lower-page screenshots

[Lower-page review](lower-page-review.md):15/15weeklyrowsMATCH;3dailycharts/4weeklycharts-tables reviewed;4dailytables chưa mở;UI-303-01 N1dailyvisibilityOPEN. UnappliedN1patchproposal đã có6/6in-memorychecksPASS;không sửa source/release. TASK303IN_PROGRESS,khôngDONE. Các phần dưới đây giữ kết quả **đợt5headerimages trước khi nhận8lowerimages**,không đại diện currentmissingcharts.


**TASK-303 IN_PROGRESS / UI_HEADERS_PASS_REMAINING_EVIDENCE.** Đã đọc đủ5ảnh owner gửi và đối chiếu fields/tổngpoint với saved frozen responses.5/5case header/status đạt đúng kỳ vọng;4/4tổngpointkhớp. Đây là **OWNER_EXECUTED / AGENT_REVIEWED**,không browserautomation/HTTPtest mới củaagent. Phần dưới trang chưa có trong ảnh;không tự ghi wholebrowsermatrixPASS.

## Evidence đã nhận và kiểm

| Case / ảnh | Quan sát thực tế | Frozen comparison | Phạm vi PASS |
|---|---|---|---|
| A01 /1 | STEM,N28,as_of2026-08-13,EXPLORATORY,strictoff,tổng2,489.16 | `H28/955/STEM/28.json`:tổng/model/data/status/asof/domain/horizon khớp | Sidebar/header/status/provenance/warnings |
| A02 /2 | SocialSciences,N56,as_of2026-08-13,EXPLORATORY,strictoff,tổng1,968.31 | `H56/955/Social Sciences/56.json`:khớp | Sidebar/header/status/provenance/warnings |
| A03 /3 | SocialSciences,N8,as_of2025-03-25,UNAVAILABLE,strictoff,tổng38.51;UI nêu vẫn cópoints và khôngvẽbandthiếusupport | `H28/449/Social Sciences/8.json`:khớp | Header/UNAVAILABLE message;visualabsenceofbands chưa thấy chart |
| A04 /4 | STEM,N28,as_of2026-08-13,strictON,INSUFFICIENT_CALIBRATION(409),không forecastfallback | Đúng existing strictcontract;wireHTTP409 đã được kiểm trong priorpublicHTTPreceipts | **PASS strict-error UI case**;không cần chụp lại |
| A05 /5 | STEM,N1,as_of2026-08-13,EXPLORATORY,strictoff,tổng69.05 | `H28/955/STEM/1.json`:khớp | Sidebar/header/status/provenance/warnings |

Model/data versions,mapping STEM=CCC/DDD/EEE/FFF vàSocialSciences=AAA/BBB/GGG,snapshotcutoff và synthetic/no90%guarantee warnings hiển thị hợp lệ trong phạm vi ảnh. Không CALIBRATEDactualclaim hoặc TESTFIXTURE trong ảnh. Screenshotmodelversion được đối chiếu goldenJSON;không fit/predict/score lại.

Ảnh đều dừng ở heading **Lịch sử và dự báo daily**. Không có plot,bảngdaily,bảngweekly trong vùng ảnh. Không suy headerN28 thành đã thấy28dailyrows/4weeklyrows trong cloudUI. GoldenJSON cóweeklycoverage A01=[7,7,7,7],A02=8×7,A03=[7,1],A05=[1],nhưng đó là expecteddata,không actualtable screenshot.

Nguồn ảnh là5inlineimages trong currentowner message;không có localoriginalimagepaths/SHA256. Không tạo lại/fabricate PNG để lấp thiếu originalfile. URL app hiện hành theo ownercontext là https://ba-edtech-demo.streamlit.app/;addressbar không nằm trong các croppedimages. [Structured visual observations và actualcomparison](verification.json),[comparison exit0](comparison-exit-code.txt).

## Render confirmation

Owner ghi nguyên văn: **“render check thoả mãn yêu cầu”**. Ghi nhận current**OWNER_CONFIRMED** rằng owner đã kiểm Render và thấy đạt. Không gán thành ảnh account/quotas/billing/buildlogs agent đã nhìn thấy:5ảnh gửi kèm đều là StreamlitUI. Không tự tạo quota/charge/accountvalues hoặc phê duyệt scope khác.

E003 provider-record verification và operationalstartup/coldstart evidence vẫn chưa có rawrecords để agent đối chiếu theo existingclosurechecklist. Ownerconfirmation là evidence có nguồn/ngày riêng,không bị bỏ qua hoặc sửa thành independentaccountaccess.

## Chỉ bổ sung phần còn thiếu

1. **A01/A02/A03/A05:** giữ đúng sidebarparameters,kéo xuống chụp **Lịch sử và dự báo daily**,**Tổng hợp 7 ngày** kèm bảng,rồi mở **Daily forecasts và calibration evidence** chụp bảngdaily. Không yêu cầu chụp lại các header đãPASS. A04 đã đủ scopedstrictcase.
2. **Provider:** nếu có,đưa existingdatedRenderFree/quota/billing/build-startuplogs đã kiểm để đối chiếu;che thôngtin nhạy cảm,không cần chạy lại pipeline/APIchecks hoặc sửa deployment.
3. **Coldstart:** actualproviderstartup/wakelog hoặc ownerobservation trong [checklist](../closure-2026-11-27/manual-checklist.md). Không đổi measuredfirstrequest27.8295s ngày27/11 thành coldstartclaim chỉ vì chậm. Restart chỉ nơi feasible,không ép tạo lỗi/resources mới.

## Evidence kế thừa và giới hạn

46/46publicchecksPASS/exit0,15/15GitHubhashesMATCH,210/210protectedSHA256MATCH ngày27/11 giữ **INHERITED**,không rerun/hash lại khi code/input không đổi.153publicchecks ngày20/11 và các localtests trước đó cũng kếthừa;5screenshots không được cộng như5APItests mới hoặc fullcloudUI suite.

E303 **PARTIAL**: header/status/routingcases reviewed;newcloudcharts/tables/coldstart pending. E003 **PARTIAL**: currentownerconfirmation có thật,providerrecords chưa review. Giữ TASK303IN_PROGRESS,không épDONE/đổiDoD;TASK301/302DONE,TASK304/305TODO và không mở task tiếp theo. Không browser/account/cloud/GitHub mutation,không source/release/data/config/frozenchanges,không UIredesign trong lượt này.

[Current documentation verification](documentation-verification.json),[changed files](changed-files.json),[current checksums](checksums.json).
