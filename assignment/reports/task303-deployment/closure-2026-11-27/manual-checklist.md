# TASK-303 — Checklist evidence thủ công để khép nghiệm thu

Owner chọn “Tôi sẽ tự thao tác browser” trong lượt closure2026-11-27. Agent không mở Chrome,không login/đọc credential,không commit/push/thay đổi provider. Chỉ khép TASK303;TASK304/305 không được mở.

Lưu screenshot/log vào `manual-evidence/` cạnh file này hoặc gửi trong chat. Không đưa file này/ảnh account lên public release repo. Dùng tên gợi ý để đối chiếu;không cần chỉnh source/config/dependency/data/model.

**Evidence mới 2026-12-01:** đã nhận 4 ảnh bảng daily A01/A02/A03/A05; 29/29 dòng nhìn thấy MATCH. Phần yêu cầu ảnh daily còn thiếu ở các đoạn lịch sử dưới đây đã được đáp ứng trong phạm vi ảnh. Không cần chụp lại. UI-303-01 vẫn OPEN/owner hoãn sửa; tiếp tục mục B/C cho Render. [Daily review](../manual-daily-review-2026-12-01/review.md).

## A. Live dashboard

**Review cập nhật2026-11-30:**5headers/strict409 và8lowerpageimages đã review:15/15weeklyrowsMATCH,3dailycharts/4weeklycharts-tablesPASS. Chỉ cần **nhấn dấu > mở Daily forecasts và calibration evidence** để chụp bảngdailyA01/A02/A03/A05 cònthiếu;không chụp lạiheaders/weeklycharts/tables/A04. UI-303-01:dailyN1point/band chưavisible,proposal chưaápdụng;RenderOWNER_CONFIRMED/providerrecords pending. [Current lower-page review](../manual-review-2026-11-30/lower-page-review.md).

**URL hiện hành: https://ba-edtech-demo.streamlit.app/** — owner đã tạo app thay thế và cung cấp screenshot STEM/N28/EXPLORATORY/as_of2026-09-10. Các case bên dưới dùng as_of2026-08-13 hoặc earlyorigin để đối chiếu cố định. OldURL trong historicalreceipts giữ nguyên. Ảnh mới chỉ bao phủ header/status/provenance,chưa bao phủ charts/daily/weeklytables;không có agentbrowserreplay.

Mở từng link bằng tab mới trong cửa sổ ẩn danh. Kiểm tra sidebar khớp domain/N/as_of của case;chờ API thức dậy nếu cần. Chụp phần warning/status/sidebar/model/data/cutoff và chart/table;ảnh dài hoặc hai ảnh/case nếu cần. Screenshot phải là UI thật,không sửa nội dung forecast hoặc tạo ảnh giả.

| Case | Link | Expected | Evidence gợi ý |
|---|---|---|---|
| A01 STEM H28 | [STEM N28](https://ba-edtech-demo.streamlit.app/?domain=STEM&horizon=28&as_of=2026-08-13&strict=0) | EXPLORATORY;history đến2026-08-13;28forecastdays bắt đầu2026-08-14;4complete7-dayblocks;synthetic/no90%guarantee warning;không TESTFIXTURE | `A01-STEM-N28.png` |
| A02 SocialSciences H56 | [Social Sciences N56](https://ba-edtech-demo.streamlit.app/?domain=Social%20Sciences&horizon=56&as_of=2026-08-13&strict=0) | EXPLORATORY;56days;8complete7-dayblocks;đúng SocialSciences mapping AAA/BBB/GGG và H56sensitivity | `A02-Social-Sciences-N56.png` |
| A03 UNAVAILABLE | [Social Sciences N8 early origin](https://ba-edtech-demo.streamlit.app/?domain=Social%20Sciences&horizon=8&as_of=2025-03-25&strict=0) | UNAVAILABLE;pointforecasts vẫn có;bounds null/không band giả;7+1daypartialblock được ghi rõ | `A03-UNAVAILABLE.png` |
| A04 strict409 | [STEM N28 strict](https://ba-edtech-demo.streamlit.app/?domain=STEM&horizon=28&as_of=2026-08-13&strict=1) | Checkbox strict bật;INSUFFICIENT_CALIBRATION/409;không forecast fallback/không CALIBRATED claim | `A04-strict409.png` |
| A05 minimumN | [STEM N1](https://ba-edtech-demo.streamlit.app/?domain=STEM&horizon=1&as_of=2026-08-13&strict=0) | Một dailyforecast ngày2026-08-14;partialweek covered_days1,không giả đủ7days | `A05-STEM-N1.png` |

API representative parity/date/weekly values được agent kiểm riêng qua realpublicHTTP;không yêu cầu owner tính lại số hoặc chạy training/tests. Nếu case lỗi,chụp đúng lỗi và timestamp,không sửa artifact hoặc bấm deploy lại.

Sau header/status,kéo xuống **Lịch sử và dự báo daily**,**Tổng hợp 7 ngày** và mở **Daily forecasts và calibration evidence** để chụp charts/weeklytable/dailytable. A04strict chỉ cần ảnh lỗi và sidebar,không đòi chart khi request đã409.

## B. Render account/provider observations

**Review mới 2026-12-01 (supersedes missing-field notes below):** đã nhận và review Free/$0 compute, Hobby/No card on file, workspace quotas/usage, startup và graceful shutdown. Không cần chụp lại các mục này. [Actual observations](../manual-daily-review-2026-12-01/render-provider-observations.json). Invoice/future-cost guarantee không được suy từ ảnh. Cold-start correlation/recovery vẫn NOT_VERIFIED; không ép redeploy/restart. UI-303-01 OPEN/owner hoãn sửa, TASK-303 IN_PROGRESS.

**Ảnh nhận 2026-12-01:** deploy summary PASS trong phạm vi nhìn thấy (Deploy succeeded | Live, f0bd221, 49.1s, 2026-11-20 17:10:29 GMT+7). Không cần chụp lại summary. Panel log trống; startup messages và Free/quota/billing còn NOT_VERIFIED. 49.1s không phải cold-start. [Observation](../manual-daily-review-2026-12-01/render-deploy-observation.json).

Chỉ dùng official Render dashboard của owner. Không chụp Secrets/environment toàn bộ,password/token,cookies hoặc thông tin thẻ. Ảnh cần tênservice hoặc context liên quan để biết đúng deployment và timestamp/date của observation.

1. `B01-service-free.png`:service `ba-enrollment-api`,actual HTTPSURL,InstanceType **Free**,branch `task303-release-v2`/commit đangdeploy nếu UI có. Không chọn upgrade.
2. `B02-billing-quota.png` (có thể nhiều ảnh):workspaceplan,monthly usage/remaining quota của freeinstancehours,bandwidth và buildminutes,hiện trạng charges;phần **không có payment method**. Nếu UI tách mục,thêm `B03-no-payment-method.png`. Có thể che tên/email/địa chỉ,giữ nhãn plan/quota/charges cần kiểm. Không gửi fullpaymentdetails.
3. `B04-build-startup-log.txt` hoặc ảnh:buildsuccess,dependencies/runtimeversions nếu có,commit/deploy context và Applicationstartupcomplete/servicelive có timestamp. Không cần copy unrelated request/accountlogs.
4. Xác nhận chỉ1RenderFreeAPI và1StreamlitCommunityapp cho TASK303,không tạo paidresource/database/disk/worker/cron/keepalive. Priorownerconfirmation2026-11-20 giữhistorical;currentprovider observations phân loại riêng.

Freequota/budgetguard:officialRenderdoc kiểm2026-11-27 tại https://render.com/docs/free:750freeinstancehours/workspace/month,15minidle sleep;không paymentmethod thì quotaexhaustion suspend/disablebuild thay overagebilling. Không suy account-specific remainingquota từ publicdocs. Nếu account có paymentmethod hoặc usage/charges rủi ro vượt0USD:báo lại,dừng thao tác làm phát sinh phí;không tự upgrade.

## C. Cold-start/readiness observation, không thay release

Trước khi chờ lại,có thể dùng log của lần agent đã đo:requestreadiness bắt đầu **2026-11-27T16:30:37.937425UTC** (23:30:37giờViệtNam),HTTP200READY sau **27.8295giây**. Nếu Renderlog quanh thời điểm này có actualstartup,wake hoặc processrestart,lưu log để đối chiếu với [public-recheck.json](public-recheck.json). Một request chậm tự nó không chứng minh coldstart. Nếu logs đã đủ evidence về startup/readiness,không cần cố lặp lại để tạo cùng bằng chứng.

Sau các UIcases,đóng tab dashboard/API và không gọi service ít nhất16phút để cho Freeinstance idle;không cần đóng ứng dụng không liên quan. Không dùng timer/cron/keepalive gọi API. Sau đó:

1. Mở A01 lại,ghi giờ bắt đầu và khoảng thời gian đến khi forecast xuất hiện. Nếu hiện màn hình waking/loading hoặc API_UNAVAILABLE trong lúc thức dậy,chụp trạng thái thật và một ảnh khi đã hồi phục;không invent forecastfallback.
2. Mở [readiness](https://ba-enrollment-api.onrender.com/health/ready),kiểm READY sau khi thức dậy.
3. Lưu đoạn Renderlog quanh thời gian đó nếu có startup/shutdown records. Cần phân biệt thực sự coldstart với một request chậm;không xác nhận instance đã ngủ chỉ từ việc chờ16phút nếu logs không chứng minh.

Chỉ ghi observation và giới hạn thực tế. Không bắt buộc pause/redeploy/restart service để tạo lỗi;restartbehavior riêng chỉ kiểm nơi feasible và được owner thực hiện. Không sửa frozenrelease để ép503;localfaultchecks được kế thừa. Không productionSLA/no90%coverage claim.

## Evidence classification và closure

Raw screenshots/providerlogs do owner thực hiện sẽ ghi **OWNER_EXECUTED / AGENT_REVIEWED** khi agent thực sự đọc/đối chiếu. Owner chỉ xác nhận bằng lời ghi **OWNER_CONFIRMED**,không giả thành independently observed provider verification. Missing evidence vẫn NOT_VERIFIED/NOT_RUN. Không thay DoD để épDONE.

Sau đủ E303/E003 và scopedacceptance evidence,agent mới cập nhật TASK303DONE/CLOUD_TECHNICAL_PASS. TASK304/305 vẫnTODO;fullM3G6/rubric/submission không tựapproved.
