# TASK-303 — Review 8 ảnh lower-page, 2026-11-30

**TASK-303 IN_PROGRESS / WEEKLY_PASS_DAILY_TABLES_AND_N1_ISSUE_OPEN.** Đã đọc đủ8ảnh mới,ghép với5headerimages đã review. Có4case weeklycharts/tables và3dailycharts đạt trong phạm vi nhìn thấy;**15/15weeklyrows khớp frozenJSON**,comparisonexit0. Chưa có ảnhdailytable vì expanderđóng/không nằm trong crop. Phát hiện UI-303-01 ở dailychartN1;không épDONE hoặc thay scientific data/source/release.

## Actual visual và numeric evidence

| Case | Ảnh trong lượt này | Review |
|---|---|---|
| A01 STEM N28 |1dailychart/2weeklytable |Historyblue,forecastorange,cutoff và shadedbounds thấy rõ;4weeklybars/4rows,covered_days7,partialfalse,EXPLORATORY;4/4rowsMATCH |
| A02 SocialSciences N56 |3dailychart/4weeklytable |History/forecast/cutoff/bands và8weeklybars/8rows;8/8rowsMATCH;window2026-08-14..2026-10-08 |
| A03 SocialSciences N8 |5dailychart/6weeklytable |Dailyforecast cóline vàkhông fabricatedband;weekly2bars/rows,coverage7+1,partialfalse/true,nullbounds vàUNAVAILABLE;2/2rowsMATCH |
| A05 STEM N1 |7dailychart/8weeklytable |Weeklybar/table point69.0533,date2026-08-14,covered_days1,partialtrue,nullbounds,UNAVAILABLE;1/1rowMATCH. Dailychart chỉ thấyhistory vàcutoff,không clearlyvisibleforecastpoint/band: **UI-303-01 OPEN** |

Các point_sum hiển thị tối đa4decimals,đối chiếu tolerance0.00005;dates,covered_days,partial,lower,upper vàinterval_status phải bằngexactfrozenfields. Daily/weeklystatus củaN1 khác nhau là hợp lệ:dailyEXPLORATORY cóbounds6..132 nhưngpartialweek1day không cóaggregateintervalsupport,weeklyUNAVAILABLE/null. Không đổi dữliệu để hai status giống nhau,không sum marginalbounds.

[Structured screenshot transcription và15row comparisons](lower-page-verification.json),[actualcomparisonexit0](comparison-lower-exit-code.txt). Đây là OWNER_EXECUTED / AGENT_REVIEWED;originalimages chỉ trong chat,không có localimagepaths/SHA256,không tạo lạiPNG giả. Case association dựa vào priorheaders vàuniqueweeklyrows;browseraddressbar/sidebar không có trong lowercrops.

## UI-303-01 — N1 daily forecast chưa có mark nhìn thấy

Actualownerimage7 cho thấy lịch sử vàcutoff nhưng không thấy clearlyvisibleorangeforecast. Sourceinspection tại `app/dashboard.py::daily_chart` dùng `mark_line` và`mark_area`;khôngsingle-pointmarker. Một singleton series không có line segment;singletonarea không có timewidth. Dữ liệu69.05330468011229/date2026-08-14 vàdailybounds6..132 vẫn đúng trongfrozenJSON/header/weeklypresentation. Không phải forecasting/data mismatch.

Chưa xác nhậnPASS cho dailyN1visual. [Unappliedpatchproposal](UI-303-01-proposed.patch) chỉ thêmmark_point vàverticalintervalrule khi `len(daily)==1`,dùng đúngpoint/boundsAPI;nullbounds không được vẽ,không tựtạoconfidencebands. N>1 giữchart unchanged. [Proposal metadata](UI-303-01-proposal.json),[actualcandidatechecks](UI-303-01-candidate-checks.json):**6/6PASS,exit0**,chỉ chạy AST-extractedchartfunction trongmemory trên frozenaggregateprojection. N28entirechartJSON unchanged,N1marker/bounds dùngexactAPIvalues,nullbounds absent. Browserrender củacandidate NOT_RUN. PyArrow ghi nonfatalCPUcache sysctl warnings trongsandbox;process hoàn tấtexit0.

Proposal **chưa áp dụng**;root app/source và reviewedreleasev2 giữnguyên,không tạoreleasev3/commit/push/deploy. Muốn sửa servingUI cần owner xem và cho phép successorUIrelease riêng,vì frozenbytes/hashpin phải giữ như evidence hiện tại. Không tự mở TASK304 hoặc triểnkhai redesign.

## Phần còn thiếu và giới hạn acceptance

- Dailytable củaA01/A02/A03/A05:nhấn dấu **>** ở **Daily forecasts và calibration evidence** cho bảng hiện ra rồi chụp. Không cần chụp lạiheaders/charts/weeklytables đãđược review;A04strictcase đãđủ.
- Quyết định xử lý UI-303-01 trước khi chốt dailyN1visual:boundedpatch ở trên sẵn để review,hoặc owner phải có quyết định nghiệm thu limitation có phạm vi rõ;agent không tự miễn criterion.
- Renderownerstatement “render check thoả mãn yêu cầu” vẫn OWNER_CONFIRMED;chưa có actualFree/quota/billing/build-startuplogs để independentlyreview. Không lặp lại lời xác nhận hoặc tựtạoproviderrecords.
- Startup/coldstart/restart theoexistingclosurechecklist còn thiếu actualoperationalobservations/providerlogs. Độtrễ27.8295s ngày27/11 không tự chứng minhcoldstart.

API/hashreceipts ngày27/11 và153checks ngày20/11 kếthừa,không rerun;không fit/predict/score/calibrate/evaluate/retune/regenerate hoặc sửadata/config/recipe. E303/E003PARTIAL,TASK303IN_PROGRESS,TASK301/302DONE,TASK304/305TODO;không tựphêduyệtbroaderG6/rubric/submission.

## Quyết định owner sau review

Owner trả lời **“Chưa sửa, tiếp tục thu evidence”** ngày 2026-11-30 ([decision receipt](owner-decision.json)). Hoãn thay đổi UI; patch giữ UNAPPLIED, không chuẩn bị successor release/push/deploy. UI-303-01 vẫn OPEN; quyết định này không miễn acceptance criterion. Tiếp tục thu các bảng daily và provider evidence còn thiếu; TASK-303 IN_PROGRESS, TASK-304 chưa mở.
