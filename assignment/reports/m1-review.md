# M1 / TASK-107 — G6 technical review

**Current internal outcome:** TASK-107 DONE / G6_INTERNAL_APPROVED_FOR_TASK_201; [TASK-201 actual evidence](features.md) DONE. TASK-202 TODO/NOT_ALLOWED. Q-004_RUBRIC_PENDING và AC-NFR-001_SUBMISSION_PENDING vẫn mở. Evidence kỹ thuật M1 dưới đây giữ nguyên; kết luận gate cũ chỉ phản ánh thời điểm trước ADR-020. STOP_AFTER_TASK_201.

## G6 nội bộ — Quyết định 2026-11-18 (ADR-020)

Chủ dự án chấp thuận **G6_INTERNAL_APPROVED_FOR_TASK_201** trên M1_TECHNICALLY_READY/FR027PASS; chỉ internal Feature Engineering TASK-201, không TASK-202+. TASK-107 DONE theo internal DoD đã tách rubric/submission; **Q-004_RUBRIC_PENDING**, **AC-NFR-001_SUBMISSION_PENDING / SUBMISSION_ACCEPTANCE_PENDING** giữ nguyên, không submission-ready. Primaryforecast=2published-domain categories;7modules supplemental; Q-011 ACCEPTED_SCENARIO/ASSUMED. Không sửa numerical evidence M1 hoặc frozen artifacts. Trạng thái G6_PENDING_APPROVAL/TASK107BLOCKED ở lịch sử dưới đây được supersede riêng về internal gate; không xóa yêu cầu nghiệm thu.

Ngày review: **2026-11-18**, workspace hiện tại. Ủy quyền: [TASK-107 prompt](../CODEX_TASK107_M1_G6_REVIEW_PROMPT.md), review/verification AI-assisted nội bộ; không instructor consent hoặc quyền triển khai M2.

**M1_TECHNICALLY_READY; FR-027=PASS đầy đủ; G6_PENDING_APPROVAL.**
Review kỹ thuật đã hoàn tất, nhưng registry **TASK-107=BLOCKED** chờ human approvals của G6; không tự ghi DONE hoặc G6_APPROVED_FOR_M2. TASK-101…106 giữDONE; TASK-201=TODO, **chưa được phép thực hiện**. M2 là milestone PDF Modules4–5: Feature Engineering & Modeling, không phải Module2 EDA.

## Phạm vi và phân loại evidence

- **VERIFIED:** kiểm trực tiếp hiện trạng/Parquet/snapshot, post-clean EDA thực chạy, focused pytest trong môi trường tạm và hash/link checks của lượt này.
- **AGENT_REPORTED / INHERITED:** kết quả runtime/audit/calibration/seed/ablations đã ghi trong các report trước; không giả vừa replay hoặc audit độc lập bên ngoài.
- **NOT_VERIFIED:** bằng chứng lịch sử thiếu baseline trướcTASK-104; không lấy checksum hôm nay để lấp mốc thời gian cũ.
- **BLOCKED / HUMAN_DECISION:** cần reviewer có thẩm quyền, không được thay bằng technical PASS.

Không phục hồi file lịch sử đã xóa; không P0A–P2/full VLE scan, không regenerate/retune/cleaning lại workspace, không ghi data hoặc notebook/7figures/reportTASK-105, không sửa source/tests TASK-106 đãPASS.

## TASK-101…107 và coverage M1

| Task | Evidence hiện có | Registry sau review | Replay trong lượt này / giới hạn |
|---|---|---|---|
| TASK-101 | [Business charter](business-understanding.md),KPI/estimands/q-c-B/partial-week/power | DONE | VERIFIED document availability/scope; arithmetic/runtime lịch sử INHERITED,không tính lại;Q004rubricPENDING/Q011scenarioACCEPTED theo final decisions |
| TASK-102 | [Contract](../docs/data-contracts.md),[manifest](source-manifest.md),original observed Parquet | DONE | VERIFIED derived counts/windows/masks/grain/source lineage;raw2CSV audit và26tests INHERITED,không aggregate/audit runtime |
| TASK-103 | [Reproducibility](../docs/reproducibility.md),[validation](simulation-validation.md),[2014 sensitivity](oulad-2014-sensitivity.md),frozen config/synthetic | DONE | VERIFIED currenthash/frozenpayload/2013labels/CCCfallback;27tests/ablations/seeds/7-of-13sensitivity INHERITED,không generator/refit |
| TASK-104 | [Dictionary](../docs/data-dictionary.md),[limitations](task104-open-issues-resolution.md) | DONE | Current SHA256 VERIFIED;169entries/27cols/142paths coverage kế thừaPASS,không lặp dictionary audit;preTASK104baseline NOT_VERIFIED |
| TASK-105 | [Executed notebook](../notebooks/02_eda.ipynb),[EDA](eda.md),7PNG cũ | DONE | Kế thừa executed outputs;dùng JSON/HTML snapshots làm prebaseline;thực chạy calculation-only code trên cleaneddata,không rerun/ghi notebook/hình cũ |
| TASK-106 | [Cleaner](../src/data/clean.py),[tests](../tests/test_clean.py),[cleaning report](cleaning.md),2cleanedParquets | DONE | VERIFIED actual pre/postvalues +46tests replay trong projecttạm;source/frozen/workspacecleanoutputs giữ nguyên |
| TASK-107 | Báo cáo này,[parity script](../scripts/m1_postclean_verify.py),[new tests](../tests/test_m1_postclean_verify.py),1overlay | BLOCKED — review kỹ thuật COMPLETE | VERIFIED FR027/post-clean EDA;G6_PENDING_APPROVAL doQ004rubric/G4acceptanceevidence;Q011ACCEPTED_SCENARIO,không TASK201 |

| Requirements / evidence | Technical finding | Acceptance / gate |
|---|---|---|
| FR-017…021 / E-115…119 | PreEDAđãPASS;post-clean6branches tái tính đạt | PASS đầy đủ raw/postclean scope;không forecast/causal claim |
| FR-022 / E-120 | Mapping7/7M:1/domain-module-BJ parity đạt | **BLOCKED/PENDING Q-004** cho categoryrubric;không nângPASS |
| FR-023…026 / E-121…124 | 46focusedclean tests replayPASS;allvalues/no-op/dispositions đúng | PASS kỹ thuật;DQngoàitarget không được coi repaired |
| FR-027 / E-125 + E-115…120 | Key-aligned fullvaluecomparison +actual postEDA +documented unchanged plotdelta | **PASS đầy đủ**;không cần thay7hình cũ khi data/EDA không đổi |
| FR-001/FR-012 và NFR-006/008 runtime tương lai | Charter/generator/lineage parts có evidenceM1 | Forecast/API/modelaccuracy/reproducibility phầnM2/M3 vẫnPLANNED |
| NFR-004 / G6 | Evidencebundle M1 kỹ thuật đủ,issues và humanquestions được capture | Whole-project/final delivery cònPLANNED;M1 G6không tựAPPROVED |

## FR-027 — Đối chiếu actual values theo business key

Đọc cả4Parquet. Align bằng observed(code_module,code_presentation,relative_day) vàsynthetic(scenario_id,course_code,date),assertuniqueness/samekeysets,sameschema/names/order/Arrowtypes/physicalnullability;sortkeys chỉ đểalign,không phụ thuộc storageorder. Mỗi cột so exact values với null-aware equality,không suy dữ liệu bằng nhau từ rows/sums/hash.

**36/36columns,260.703cellvalues được so;0different values,0null transitions.** Expectednullable masks giữ nguyên. Filehashpre/postkhác vì metadata/serialization cleaning;đây không là datadelta. Originalapplication/pandasmetadata giữbytes;cleanmetadata đọc riêng.

| dataset | column | rows | pre_nulls | post_nulls | null_transitions | different_values |
|---|---|---|---|---|---|---|
| observed | code_module | 5951 | 0 | 0 | 0 | 0 |
| observed | code_presentation | 5951 | 0 | 0 | 0 | 0 |
| observed | relative_day | 5951 | 0 | 0 | 0 | 0 |
| observed | recorded_known_date_signups | 5951 | 0 | 0 | 0 | 0 |
| observed | observation_window_start | 5951 | 0 | 0 | 0 | 0 |
| observed | observation_window_end | 5951 | 0 | 0 | 0 | 0 |
| observed | missing_day_mask | 5951 | 0 | 0 | 0 | 0 |
| observed | unknown_mask_signups | 5951 | 2660 | 2660 | 0 | 0 |
| observed | undated_count | 5951 | 0 | 0 | 0 | 0 |
| synthetic | scenario_id | 7672 | 0 | 0 | 0 | 0 |
| synthetic | series_id | 7672 | 0 | 0 | 0 | 0 |
| synthetic | course_code | 7672 | 0 | 0 | 0 | 0 |
| synthetic | date | 7672 | 0 | 0 | 0 | 0 |
| synthetic | time_index | 7672 | 0 | 0 | 0 | 0 |
| synthetic | enrollments | 7672 | 0 | 0 | 0 | 0 |
| synthetic | coverage_status | 7672 | 0 | 0 | 0 | 0 |
| synthetic | scenario_group | 7672 | 7672 | 7672 | 0 | 0 |
| synthetic | event_known_at | 7672 | 0 | 0 | 0 | 0 |
| synthetic | provenance | 7672 | 0 | 0 | 0 | 0 |
| synthetic | calibration_partition | 7672 | 0 | 0 | 0 | 0 |
| synthetic | generator_version | 7672 | 0 | 0 | 0 | 0 |
| synthetic | seed | 7672 | 0 | 0 | 0 | 0 |
| synthetic | trend_factor | 7672 | 0 | 0 | 0 | 0 |
| synthetic | weekday_factor | 7672 | 0 | 0 | 0 | 0 |
| synthetic | semester_factor | 7672 | 0 | 0 | 0 | 0 |
| synthetic | holiday_factor | 7672 | 0 | 0 | 0 | 0 |
| synthetic | campaign_factor | 7672 | 0 | 0 | 0 | 0 |
| synthetic | expected_rate | 7672 | 0 | 0 | 0 | 0 |
| synthetic | noise_component | 7672 | 0 | 0 | 0 | 0 |
| synthetic | semester_start_flag | 7672 | 0 | 0 | 0 | 0 |
| synthetic | semester_end_flag | 7672 | 0 | 0 | 0 | 0 |
| synthetic | holiday_flag | 7672 | 0 | 0 | 0 | 0 |
| synthetic | campaign_flag | 7672 | 0 | 0 | 0 | 0 |
| synthetic | published_domain | 7672 | 0 | 0 | 0 | 0 |
| synthetic | published_domain_source | 7672 | 0 | 0 | 0 | 0 |
| synthetic | module_domain_mapping_version | 7672 | 0 | 0 | 0 | 0 |

| Source | Rows pre→post | Totals pre→post | Coverage/null policy verified |
|---|---|---|---|
| Observed |5951→5951,22runs |32548→32548dated;45→45undated,15affectedruns |3291active+2660recordedzero/maskedNA;22W_run giữ;relative[-322,167];negative dated32312 |
| Synthetic |7672→7672,27cols |62247→62247 |7×1096dates2024-01-01..2026-12-31;scenario_groupNULL7672;2111realizedzeros;nogaps |

45undated lấy từ run-level metadata,không cộng undated_count lặp theo dailyrows. Observed0trongW là recorded-zero dướiA009,không true-demandzero;ngoàiW UNKNOWN/OUT_OF_WINDOW. Không convert negative relative dates thành calendar hoặc concat22runs. Observeddomain totalsSTEM21366/SocialSciences11182;synthetic40314/21933;không coi chúng cùngtime/exposure hoặc groundtruth forecasts.

## FR-027 — Actual post-clean EDA replay

[Script ngắn theo chức năng parity](../scripts/m1_postclean_verify.py) tái dùng đúng7computationcells (load+6EDAbranches) của notebook đãexecute. AST filter bỏsetup/finalreport cell,plot/display/filewrites và old detector-fixture checks;redirect **đúng2inputpaths** sangprocessedParquet,không sửa notebook. Không copy thành pipelineEDA lớn hoặc thay parameters. Các tính toán post-clean chạy thực:groupby/window,periodogram,ACF/pairwise-mask,STLfit,robust flags vàgroups.

Prebaseline là **TASK-105 executed JSON summary +8complete HTMLtables**,không chạy lạipreEDA/generator để tạo historical evidence. OriginalBQ/BJrelativeprofile table bị display-truncated nên không nhận là fullsnapshot;so đủ4B/Jaggregate groups và7modules. Các relativeprofile/complete calculations postclean vẫn được thực thi;key-aligned full data equality vàsourcecalculation giữ nguyên hỗtrợ unchangedcurves.

| evidence | post_replay | numeric_metrics | scope |
|---|---|---|---|
| E-115 | PASS | 11 | Year means/totals, observed domain exposure/zero-mask means |
| E-116 | PASS | 17 | Synthetic weekdays, weekly totals, spectrum; observed weekday NOT_ESTIMABLE |
| E-117 | PASS | 32 | ACF lag1/7/14/28, n/pairs, observed mask without compressed time |
| E-118 | PASS | 8 | STL7/seasonal13/robust: reconstruction and component std |
| E-119 | PASS | 5 | 428/211 full flag sets; DQ009 day−22/count114/threshold9.8956 |
| E-120 | PASS | 20 | 2domains/7modules/B-J4groups; row/signup conservation; Q004PENDING |

**93numeric comparisons PASS**. Với JSON summary:ACF atol/rtol1e-9,STL1e-10,integers/counts exact;với HTMLsnapshot hiển thị6decimals:atol/rtol1e-6. Maxscalarparitydelta=4.20382165e-7,maxHTMLnumericdelta=4.49310624e-7. Đây là **precision của snapshot đã làm tròn**,không là cleaneddata thay đổi;actualParquetvalues so exact códelta0. Không tăng tolerance để che thay đổi dữ liệu.

### Metric | pre | post | delta | verdict

| branch | metric | pre | post | delta | verdict |
|---|---|---|---|---|---|
| E-115 | year2024/signups | 19638.0000000 | 19638.0000000 | 0.0000e+0 | PASS |
| E-115 | year2024/course_days | 2562.00000000 | 2562.00000000 | 0.0000e+0 | PASS |
| E-115 | year2024/mean_per_course_day | 7.66510538640 | 7.66510538642 | 1.6862e-11 | PASS |
| E-115 | year2025/signups | 20873.0000000 | 20873.0000000 | 0.0000e+0 | PASS |
| E-115 | year2025/course_days | 2555.00000000 | 2555.00000000 | 0.0000e+0 | PASS |
| E-115 | year2025/mean_per_course_day | 8.16947162430 | 8.16947162427 | -3.3856e-11 | PASS |
| E-115 | year2026/signups | 21736.0000000 | 21736.0000000 | 0.0000e+0 | PASS |
| E-115 | year2026/course_days | 2555.00000000 | 2555.00000000 | 0.0000e+0 | PASS |
| E-115 | year2026/mean_per_course_day | 8.50724070450 | 8.50724070450 | 9.7877e-13 | PASS |
| E-115 | observed/zero_mean | 5.46933288523 | 5.46933288523 | 0.0000e+0 | PASS |
| E-115 | observed/mask_mean | 9.89000303859 | 9.89000303859 | 0.0000e+0 | PASS |
| E-116 | STEM/weekday0 | 9.00318500000 | 9.00318471338 | -2.8662e-7 | PASS |
| E-116 | STEM/weekday1 | 10.2786620000 | 10.2786624204 | 4.2038e-7 | PASS |
| E-116 | STEM/weekday2 | 9.97770700000 | 9.97770700637 | 6.3694e-9 | PASS |
| E-116 | STEM/weekday3 | 8.35828000000 | 8.35828025478 | 2.5478e-7 | PASS |
| E-116 | STEM/weekday4 | 9.59134600000 | 9.59134615385 | 1.5385e-7 | PASS |
| E-116 | STEM/weekday5 | 8.03044900000 | 8.03044871795 | -2.8205e-7 | PASS |
| E-116 | STEM/weekday6 | 9.12500000000 | 9.12500000000 | 0.0000e+0 | PASS |
| E-116 | Social Sciences/weekday0 | 6.63694300000 | 6.63694267516 | -3.2484e-7 | PASS |
| E-116 | Social Sciences/weekday1 | 7.40339700000 | 7.40339702760 | 2.7601e-8 | PASS |
| E-116 | Social Sciences/weekday2 | 7.04246300000 | 7.04246284501 | -1.5499e-7 | PASS |
| E-116 | Social Sciences/weekday3 | 6.37367300000 | 6.37367303609 | 3.6093e-8 | PASS |
| E-116 | Social Sciences/weekday4 | 6.72435900000 | 6.72435897436 | -2.5641e-8 | PASS |
| E-116 | Social Sciences/weekday5 | 5.94658100000 | 5.94658119658 | 1.9658e-7 | PASS |
| E-116 | Social Sciences/weekday6 | 6.56196600000 | 6.56196581197 | -1.8803e-7 | PASS |
| E-116 | full weeks | 156.000000000 | 156.000000000 | 0.0000e+0 | PASS |
| E-116 | partial weeks | 1.00000000000 | 1.00000000000 | 0.0000e+0 | PASS |
| E-116 | weekly total | 62247.0000000 | 62247.0000000 | 0.0000e+0 | PASS |
| E-117 | SYNTHETIC STEM/complete/lag1 | 0.636690250400 | 0.636690250414 | 1.4298e-11 | PASS |
| E-117 | SYNTHETIC STEM/complete/pairs1 | 1095.00000000 | 1095.00000000 | 0.0000e+0 | PASS |
| E-117 | SYNTHETIC STEM/complete/lag7 | 0.735936989100 | 0.735936989129 | 2.9455e-11 | PASS |
| E-117 | SYNTHETIC STEM/complete/pairs7 | 1089.00000000 | 1089.00000000 | 0.0000e+0 | PASS |
| E-117 | SYNTHETIC STEM/complete/lag14 | 0.523032809000 | 0.523032809017 | 1.7090e-11 | PASS |
| E-117 | SYNTHETIC STEM/complete/pairs14 | 1082.00000000 | 1082.00000000 | 0.0000e+0 | PASS |
| E-117 | SYNTHETIC STEM/complete/lag28 | 0.281261460400 | 0.281261460382 | -1.7518e-11 | PASS |
| E-117 | SYNTHETIC STEM/complete/pairs28 | 1068.00000000 | 1068.00000000 | 0.0000e+0 | PASS |
| E-117 | SYNTHETIC Social Sciences/complete/lag1 | 0.641578882200 | 0.641578882183 | -1.6937e-11 | PASS |
| E-117 | SYNTHETIC Social Sciences/complete/pairs1 | 1095.00000000 | 1095.00000000 | 0.0000e+0 | PASS |
| E-117 | SYNTHETIC Social Sciences/complete/lag7 | 0.727707075200 | 0.727707075195 | -5.4250e-12 | PASS |
| E-117 | SYNTHETIC Social Sciences/complete/pairs7 | 1089.00000000 | 1089.00000000 | 0.0000e+0 | PASS |
| E-117 | SYNTHETIC Social Sciences/complete/lag14 | 0.530285026500 | 0.530285026487 | -1.3008e-11 | PASS |
| E-117 | SYNTHETIC Social Sciences/complete/pairs14 | 1082.00000000 | 1082.00000000 | 0.0000e+0 | PASS |
| E-117 | SYNTHETIC Social Sciences/complete/lag28 | 0.265800368400 | 0.265800368361 | -3.9346e-11 | PASS |
| E-117 | SYNTHETIC Social Sciences/complete/pairs28 | 1068.00000000 | 1068.00000000 | 0.0000e+0 | PASS |
| E-117 | OBSERVED FFF/2014B/A-009/lag1 | 0.450541141500 | 0.450541141527 | 2.6639e-11 | PASS |
| E-117 | OBSERVED FFF/2014B/A-009/pairs1 | 345.000000000 | 345.000000000 | 0.0000e+0 | PASS |
| E-117 | OBSERVED FFF/2014B/pairwise unknown-mask/lag1 | 0.436689294400 | 0.436689294399 | -1.2040e-12 | PASS |
| E-117 | OBSERVED FFF/2014B/pairwise unknown-mask/pairs1 | 118.000000000 | 118.000000000 | 0.0000e+0 | PASS |
| E-117 | OBSERVED FFF/2014B/A-009/lag7 | 0.453982842500 | 0.453982842525 | 2.4747e-11 | PASS |
| E-117 | OBSERVED FFF/2014B/A-009/pairs7 | 339.000000000 | 339.000000000 | 0.0000e+0 | PASS |
| E-117 | OBSERVED FFF/2014B/pairwise unknown-mask/lag7 | 0.492523309400 | 0.492523309409 | 9.1461e-12 | PASS |
| E-117 | OBSERVED FFF/2014B/pairwise unknown-mask/pairs7 | 128.000000000 | 128.000000000 | 0.0000e+0 | PASS |
| E-117 | OBSERVED FFF/2014B/A-009/lag14 | 0.223449907400 | 0.223449907356 | -4.3573e-11 | PASS |
| E-117 | OBSERVED FFF/2014B/A-009/pairs14 | 332.000000000 | 332.000000000 | 0.0000e+0 | PASS |
| E-117 | OBSERVED FFF/2014B/pairwise unknown-mask/lag14 | 0.111607560500 | 0.111607560511 | 1.1474e-11 | PASS |
| E-117 | OBSERVED FFF/2014B/pairwise unknown-mask/pairs14 | 121.000000000 | 121.000000000 | 0.0000e+0 | PASS |
| E-117 | OBSERVED FFF/2014B/A-009/lag28 | 0.269473834100 | 0.269473834106 | 6.4797e-12 | PASS |
| E-117 | OBSERVED FFF/2014B/A-009/pairs28 | 318.000000000 | 318.000000000 | 0.0000e+0 | PASS |
| E-117 | OBSERVED FFF/2014B/pairwise unknown-mask/lag28 | 0.174112957500 | 0.174112957467 | -3.3202e-11 | PASS |
| E-117 | OBSERVED FFF/2014B/pairwise unknown-mask/pairs28 | 117.000000000 | 117.000000000 | 0.0000e+0 | PASS |
| E-118 | STEM/max_reconstruction_error | 2.80000000000e-14 | 2.84217094304e-14 | 4.2171e-16 | PASS |
| E-118 | STEM/trend_std | 26.6753415892 | 26.6753415892 | 0.0000e+0 | PASS |
| E-118 | STEM/seasonal_std | 14.4938782352 | 14.4938782352 | 0.0000e+0 | PASS |
| E-118 | STEM/residual_std | 22.4684643944 | 22.4684643944 | 0.0000e+0 | PASS |
| E-118 | Social Sciences/max_reconstruction_error | 1.40000000000e-14 | 1.42108547152e-14 | 2.1085e-16 | PASS |
| E-118 | Social Sciences/trend_std | 16.2495655595 | 16.2495655595 | 0.0000e+0 | PASS |
| E-118 | Social Sciences/seasonal_std | 8.15271738304 | 8.15271738304 | 0.0000e+0 | PASS |
| E-118 | Social Sciences/residual_std | 12.9657473742 | 12.9657473742 | 0.0000e+0 | PASS |
| E-119 | observed flagged rows | 428.000000000 | 428.000000000 | 0.0000e+0 | PASS |
| E-119 | synthetic flagged rows | 211.000000000 | 211.000000000 | 0.0000e+0 | PASS |
| E-119 | DQ009/day | -22.0000000000 | -22.0000000000 | 0.0000e+0 | PASS |
| E-119 | DQ009/count | 114.000000000 | 114.000000000 | 0.0000e+0 | PASS |
| E-119 | DQ009/threshold | 9.89560000000 | 9.89560000000 | 0.0000e+0 | PASS |
| E-120 | STEM/total | 40314.0000000 | 40314.0000000 | 0.0000e+0 | PASS |
| E-120 | Social Sciences/total | 21933.0000000 | 21933.0000000 | 0.0000e+0 | PASS |
| E-120 | AAA/observed_dated | 748.000000000 | 748.000000000 | 0.0000e+0 | PASS |
| E-120 | AAA/synthetic_total | 2548.00000000 | 2548.00000000 | 0.0000e+0 | PASS |
| E-120 | BBB/observed_dated | 7900.00000000 | 7900.00000000 | 0.0000e+0 | PASS |
| E-120 | BBB/synthetic_total | 13157.0000000 | 13157.0000000 | 0.0000e+0 | PASS |
| E-120 | CCC/observed_dated | 4426.00000000 | 4426.00000000 | 0.0000e+0 | PASS |
| E-120 | CCC/synthetic_total | 9788.00000000 | 9788.00000000 | 0.0000e+0 | PASS |
| E-120 | DDD/observed_dated | 6257.00000000 | 6257.00000000 | 0.0000e+0 | PASS |
| E-120 | DDD/synthetic_total | 10716.0000000 | 10716.0000000 | 0.0000e+0 | PASS |
| E-120 | EEE/observed_dated | 2932.00000000 | 2932.00000000 | 0.0000e+0 | PASS |
| E-120 | EEE/synthetic_total | 7090.00000000 | 7090.00000000 | 0.0000e+0 | PASS |
| E-120 | FFF/observed_dated | 7751.00000000 | 7751.00000000 | 0.0000e+0 | PASS |
| E-120 | FFF/synthetic_total | 12720.0000000 | 12720.0000000 | 0.0000e+0 | PASS |
| E-120 | GGG/observed_dated | 2534.00000000 | 2534.00000000 | 0.0000e+0 | PASS |
| E-120 | GGG/synthetic_total | 6228.00000000 | 6228.00000000 | 0.0000e+0 | PASS |
| E-120 | STEM/B/dated | 8255.00000000 | 8255.00000000 | 0.0000e+0 | PASS |
| E-120 | STEM/J/dated | 13111.0000000 | 13111.0000000 | 0.0000e+0 | PASS |
| E-120 | Social Sciences/B/dated | 4207.00000000 | 4207.00000000 | 0.0000e+0 | PASS |
| E-120 | Social Sciences/J/dated | 6975.00000000 | 6975.00000000 | 0.0000e+0 | PASS |

### So complete snapshot tables

| snapshot | rows | fields | numeric_cells | max_abs_rounding_delta | atol | rtol | verdict |
|---|---|---|---|---|---|---|---|
| observed domain trend/exposure | 2 | 7 | 12 | 4.493106242620115e-7 | 0.000001 | 0.000001 | PASS |
| weekday means | 2 | 8 | 14 | 4.203821646342476e-7 | 0.000001 | 0.000001 | PASS |
| weekly spectrum | 2 | 5 | 8 | 3.8085653519814855e-7 | 0.000001 | 0.000001 | PASS |
| complete ospikes flag set | 428 | 5 | 1284 | 4.3661971460551285e-7 | 0.000001 | 0.000001 | PASS |
| complete sspikes flag set | 211 | 9 | 422 | 7.105427357601002e-15 | 0.000001 | 0.000001 | PASS |
| synthetic_groups | 2 | 5 | 8 | 4.379562037470919e-7 | 0.000001 | 0.000001 | PASS |
| module_summary | 7 | 7 | 35 | 3.3333333249174757e-7 | 0.000001 | 0.000001 | PASS |
| bj_summary | 4 | 9 | 28 | 3.3333321880490985e-7 | 0.000001 | 0.000001 | PASS |

So **full flag keysets428observed+211synthetic=639rows** cùngtarget/threshold/scale_method/eventflags,không chỉ so count. Published-domain mapping/source/version7/7 vàM:1conservationđúng;SIM_CATnullkhông thay grouping. ACF không concat/chèn ngày;lag7observedmasked có128pairs,không nénNA. STLperiod7/seasonal13/robust reconstructerror≤2.84e-14;residualkhông generatornoise.

### Plot delta / overlay

![Pre/post overlay — one new figure; old figures preserved](figures/m1-review/pre-post-overlay.png)

Đã tạo/xem **1overlay mới**:syntheticSTEMtrailing28-daymean vàobservedFFF/2014Brelativecounts,posttrùngpre. Không tái tạo7hình cũ;không ápcalendar choobserved. PeakFFF/2014B,day−22,count114 đượcgiữ/flag **REVIEW_REQUIRED**;threshold9.8956theoTASK105k6,MAD/IQR/sqrtfallback giữ nguyên;khôngcap/drop hoặc gán campaign thật.

Observed calendarweekday/holiday vàcalendarSTL tiếp tục **NOT_ESTIMABLE**;không ép thànhPASS nhận diện lịch thật. White-noiseACFband chỉheuristic;power/n_effective chưa ước lượng. Synthetic campaignassociation mô tả,không causalROI/modelaccuracy/externalvalidity.

## Selective tests và reproducibility

**Pytest61collected/executed,61PASS,0FAIL,0SKIP/DESELECTED**:46existingclean cases+15newparity cases. 2026-11-18T02:55:16.276436+00:00→2026-11-18T02:55:34.118064+00:00,pytest16.79s,runnerwall17.842s,exit0. Đây là61cases,không cộng93metrics/36columns thànhpytestcases.

Đã đọc effects của tests/test_clean.py trước khi chạy:fixture `completed` ghi2processedParquets+report. Vì vậy copy source/tests và các inputs cần thiết **read-only vào temporary project**;chỉoutputs tạm đượcghi. Newparitytests đọc **workspacegốc** bằngTASK107_REVIEW_ROOT;JSONkếtquả nằmtemporaryfile vàđãxóa sau runner. Không clean pipeline vào workspace gốc,không đổi4Parquet.

Original TASK102/103test suites,calibration/seed/ablation/P0A/P0B/P1/P2 **NOT_RUN** tronglượtnày. Matplotlib/PyArrowlocalfont/sysctl warnings không chặn61tests hoặcPNG. Sau tests chỉsửa nhãn mô tả sốsnapshot trong scriptmới;không đổi numeric logic/parameters hoặc rerunPASSsuite.

Tái lập khi cần, từprojectroot;không cài thưviện hoặc gọi service. ParityCLI chỉ đọc4Parquet/notebook/mapping/config,stdoutJSON; `--figure` chỉ ghi overlay mới. Không chạy lại khiinputs/codenumeric không đổi:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m scripts.m1_postclean_verify --root .
```

Full isolated pytest runner thực dùng được ghi trong [review-report](../specs/review-report.md#task-107--test-execution). Không chạy trực tiếp clean pytest từworkspacegốc để vô tình overwrite processed outputs.

## DQ và issue triage

Disposition đầy đủ kế thừa [TASK-106](cleaning.md#rule-và-dq-dispositions);tronglượtnàyverify content/metadata/policy liênquan,chỉ bytehashraw,noreadVLE/demographics/IDs.

| Issue | Evidence / disposition | Classification | Status / residual |
|---|---|---|---|
| DQ-001 |45metadataquarantine giữ,khônggán ngày | NON_BLOCKING | QUARANTINED;timingunknown |
| DQ-002 |VLEduplicates từP0A,không targetjoin/rescan | NON_BLOCKING | OUT_OF_SCOPE/DEFERRED |
| DQ-003 |Relative W vàoffsets giữ;khôngexacthistoricstartdate | NON_BLOCKING | RETAINED_LIMITATION |
| DQ-004 |ExternalTable1mapping7/7đúng;CSVkhôngcategory theoP0A | HUMAN_DECISION | Q-004PENDING rubric |
| DQ-005 |Recordedzeros/unknownmaskgiữ,no-rowshare≠missing-demandrate | NON_BLOCKING | PRESERVED_SENSITIVITY;truedemandunknown |
| DQ-006 |Auxiliarynulls inherited,khôngglobaldrop/impute | NON_BLOCKING | OUT_OF_SCOPE/DEFERRED |
| DQ-007 |imdlabel inherited,khôngdemographicprocessing | NON_BLOCKING | OUT_OF_SCOPE/DEFERRED |
| DQ-008 |Cross-year/entityoverlap inherited,khôngIDfeatures | NON_BLOCKING ởM1; M2risk | DEFERRED_TASK202;khôngclaimentityindependent |
| DQ-009 |FFF2014B−22/114flaggiữ,causeUNKNOWN | NON_BLOCKING | REVIEW_REQUIRED;khôngcap/causalclaim |
| TASK-105STLlabel “Observed synthetic target” | Figure title/contextSYNTHETIC rõ;khôngsainumbers | NON_BLOCKING | Giữ nguyên theo prompt |
| Historical approval/review bịuserxóa | Sourceunavailable,khôngrestore/reconstruct | NON_BLOCKING về currentreview | PreTASK104baseline NOT_VERIFIED |
| G4/G6 acceptance | Rubric và evidence nghiệm thu chưa đủ; Q-011 scenario đã được chấp nhận | HUMAN_DECISION | G6_PENDING_APPROVAL;không selfapprove |
| Data/parity/reproducibility actual failures | Không có0value/null differences;61testsPASS | CRITICAL_FIX | NONE_REQUIRED |

## G6 checklist và đầu vào M2

**Quyết định hiện hành 2026-11-18:** [M1 final decisions](../specs/review-report.md#m1--final-decisions-và-g6-review-2026-11-18): Q-004 chọn A, dự báo 7course/module và tổng hợp published STEM/Social Sciences; rubric approval PENDING. Q-011 ACCEPTED_SCENARIO, tham số ASSUMED. G6_PENDING_APPROVAL; TASK-107 BLOCKED, TASK-201 TODO/NOT_ALLOWED; STOP_AFTER_G6_DECISION. Các evidence kỹ thuật dưới đây giữ nguyên và được kế thừa, không replay.

| Check | Current evidence | Technical status | Authorization / limitation |
|---|---|---|---|
| M1 completeness |Tasks101..106DONE;raw+postcleanEDA/report/dictionary/dispositions | VERIFIED technical bundle | Q004rubricPENDING;Q011ACCEPTED_SCENARIO |
| Data lineage |4Parquetmetadata/source/config/cleaner/mappingSHA;fullvalueparity | VERIFIED | Metadata khôngthay rawselection/truedemandlimitations |
| Reproducibility |Executed notebook snapshot +calculation-onlypostreplay+61isolatedtests | VERIFIED trong currentruntime | Khôngrerunwholegenerator hoặcindependentexternalreview |
| Zero/missing |FIX01..06/22W/masks/quarantine45 | VERIFIED | A009 snapshotassumption;khônglive-demandcoverageproof |
| 2013freeze |Currentconfigcanonicalpayloadhash,9runs/13511dated,CCCpooledfallback | VERIFIED currentmetadata | Fitprocess27tests inherited,khôngrefit |
| 2014sensitivity |Existing13runs/19037dated,7/13volumemismatches,TVdisclosed | INHERITED/AGENT_REPORTED | ĐãexposedP0A,khôngblindedholdout;khôngretune |
| Leakage risks choM2 |8allowedfields,expected_rate/noise/5factors/futuretargetbanned | VERIFIED policy;implementationNOT_RUN | Train-onlytransforms,shiftedlags/rolling,recursivefutureactualguard cầnTASK201/202tests |
| Split/evaluationdesign |Tuneorigins365/393/421;freeze449;cal18H28/H56only7;test955/983 | INHERITED planningcontract | Chưa chạybacktests;2testblocks/powerNOT_ESTIMATED,khôngrobustcoverageclaim |
| Rubriccoursecategory |7course/module và published-domain aggregation đã chọn; mapping đúng | HUMAN_DECISION | Q004selectionACCEPTED;rubricPENDING |
| Businessscope/capacity/marketing |Onboardingonly/existingstaff/q40/c10m/B2m ASSUMED; existingcapacity marketing; không prorate/điều chuyển | SCENARIO_ACCEPTED | Q011ACCEPTED_SCENARIO;runtime inputs vẫn bắt buộc |
| AI scope/authorship |UserchoAIinternal101..107theophạmvi,source/testsAIđãxảyra | HUMAN_DECISION | G4/Q001scopePENDING user decision;khôngstudent-authoredclaim |
| Cloud/publication |Không thao tácservice/credentials/Git | DEFERRED | FutureG2/G4;khôngtựchốt account/quota/release |
| G6 decision |Report/bundle đãtrình;chưa có namedreviewer/date/decision | G6_PENDING_APPROVAL | TASK107BLOCKED,TASK201TODO |

**Hai cleaned datasets, Table1mapping, source/featurepolicies vàchronologicaldesign đãREADY về kỹ thuật choM2.** Đây không cho phép bắt đầu Feature Engineering/Modeling. M2 vẫn cầnthực hiện/testtrain-only/as-of/recursive semantics theo taskriêng saugate;không có codeM2/trainedmodel/accuracy/intervalresults trongreviewnày.

### Những quyết định phải do người có thẩm quyền xác nhận

| Question | Evidence / choice cần quyết định | Required reviewer | Decision/date/scope | Status |
|---|---|---|---|---|
| Q-004 |Chọn A: dự báo7course/module; tổng hợp publishedSTEM/SocialSciences; không taxonomy mới | User — quyết định thiết kế; rubric theo tiêu chí nghiệm thu hiện có | 2026-11-18: selection accepted; rubric chưa có xác nhận chính thức | SELECTION_ACCEPTED; RUBRIC_PENDING |
| Q-011 |Onboarding-only; q40/c10triệu/B2triệu toàn scenario; existingstaff độc lập; marketing existingcapacity; không prorate/điều chuyển | User — quyết định business scenario | 2026-11-18: chấp nhận scenario; tham số ASSUMED; baseline/roster cần input khi chạy | ACCEPTED_SCENARIO |
| G4/Q-001 |Hồ sơ nghiệm thu authorship/submission theo AC-NFR-001 | Theo tiêu chí nghiệm thu hiện có | Chưa đủ bằng chứng để đánh PASS; không tạo xác nhận thay thế | PENDING_ACCEPTANCE_EVIDENCE |
| G6→M2 |Nghiệm thu bundle/phạm vi/limitations sau khi đủ điều kiện bắt buộc | Người phê duyệt G6 | Chưa đủ rubric/acceptance evidence; không mở TASK-201 trong lượt này | G6_PENDING_APPROVAL |

## SHA-256 và scope

Baseline có nguồn:32hashes có trong [TASK-106 review](../specs/review-report.md#task-106--protected-sha-256) với mốcđầu/sauTASK106;currentpreflight **2026-11-18T02:50:31.153984+00:00** matches32/32. Thêm5TASK106artifacts đượcpinđầuTASK107:cleaner/test/report/2processedoutputs;processed/code/config/mappingpins đượccross-checkmetadata. **37paths đượcgiữ** xuyênreview. Không gọiđây là baseline trướcTASK104;historicalD10408vẫnNOT_VERIFIED.

| path | SHA256 |
|---|---|
| `EdTech_Enrollment_Forecasting_Project_Announcement (1).pdf` | `2532aa88f3a781a79db684a7cf672d33d08c98fcf892538b77c27d0802f164f5` |
| `archive/assessments.csv` | `8cc738fb88ad760571d6f2a23059bfee0ffcae3bcd830514c9cbd5c6d5a046f1` |
| `archive/courses.csv` | `4f16eee7454b15e109b0a21a0e43be820e6846ed6f9301bb7feb5ab5ad737a75` |
| `archive/studentAssessment.csv` | `fd5320786328d05af841ee7dd4b5871b9dada3b9fe9d6a3642b2f42635510a6e` |
| `archive/studentInfo.csv` | `7e6f3e474a5eee00639d2a414a6c7e928745823c2d2c2563ca1780145f99b0d6` |
| `archive/studentRegistration.csv` | `0d32676285372aaf2e7a80304e5b274b4fba24313e2ca4c04317225e1ec90170` |
| `archive/studentVle.csv` | `52668253d876c5becbcb72185977152700cecab2942aca807fecc3dd54b937f0` |
| `archive/vle.csv` | `d1b28303dea802ad87b4484e1196e878e06824850b9a4fe8aa34693439fe87e9` |
| `config/simulation.yaml` | `0024978d06d977e11fd540103aa68defd7f7f52609ec374509c0c3e1323c6b27` |
| `data/derived/observed-enrollment.parquet` | `2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c` |
| `data/derived/synthetic-enrollment.parquet` | `e719f15b07eb432f4bd329c061f733e2051f5e87b136b75429500cc38262c6f0` |
| `docs/data-contracts.md` | `5bc03621ab8c1504534c36df47646a354ecd9d0ccf4434e13d80ce467d1f1d0b` |
| `docs/metadata/module-domain.md` | `073cf3aeda534b7e45588d6832b8157d8e9bc22767bca3ba96333ae80117ad14` |
| `docs/reproducibility.md` | `d82ad9a890fbb55c3ccdc75ae6d544019e9bd8efc39ae6695ff66432c98ac2bd` |
| `reports/oulad-2014-sensitivity.md` | `38c2a619e85ff4433153102a7469603b8d5893b632eff40f62780cc3c850dce3` |
| `reports/simulation-validation.md` | `1dad96674353c2180795bd8bacf3e7fcdad59c9c676f384b0c57554125f2636a` |
| `reports/source-manifest.md` | `0b6d1562a27d00856e93755cddb7b525c53309baa7e5ca0b183aacc707057769` |
| `src/data/aggregate.py` | `c60017e97163fad9890e8ce656f15a691041d25ea10e2a84ea37f2303e534075` |
| `src/data/audit.py` | `077fda76ccc68517c0ec79e26274491700c53f8a4b5cb7b6ac4e05945f638777` |
| `src/data/simulate.py` | `d258c8900478ca08e919c4cc31a936940d76d293c8176bc190b75fad5d62c81a` |
| `tests/test_audit_snapshots.py` | `c634e4ef2a187e058c0cdc069a7c392d0c3aef6c5c80b2eff8bac755fab0cd2d` |
| `tests/test_simulation.py` | `e6ab0ad81c29543550bef8c651d79b1bceb21982cd7f116c6c30e67d938db595` |
| `docs/data-dictionary.md` | `46c822c388a24d883104b1c4b11522fe9cf1814beabb5ef30c5a8db4eb7bb4a6` |
| `notebooks/02_eda.ipynb` | `9e57e7d655c1864fe5ed1e00561de3106b08065304732e278567b80d909602c2` |
| `reports/eda.md` | `8b27137e8d1df09f7ad3047b5d687d1ca1b6ac8e8c373ab05380a46f907eae04` |
| `reports/figures/eda/01_trend.png` | `f8b7f87c3b0d27439d9d5f273464e16bfabc980267b706336d612d90089bcd89` |
| `reports/figures/eda/02_seasonality.png` | `2ff2759c1b6ae353f149ed258661945008b2f023ff6410d5c79d297040d66d15` |
| `reports/figures/eda/03_acf.png` | `ed45b5f547945e3c7c7566bd80ef12e7623c7555936f568ca5d1435ab28f0ce2` |
| `reports/figures/eda/04_stl.png` | `d18634bf3ecfb8e8db923a8190b24d171bd2a2ce357920acc7a3fbf2c362730e` |
| `reports/figures/eda/05_spikes.png` | `20fae43ccac8b4981c874dbb69999d8064b6d3ce202d31fd461fab41b3853c2c` |
| `reports/figures/eda/06_groups.png` | `cc25e0b64bd34364e3181c650f713df6964110917d0165353bc718616bfb0408` |
| `reports/figures/eda/07_relative_runs.png` | `3fb259279c1279ef81a65c46960ce4851e005c324375f9b5b8f72f7e559d90ed` |
| `src/data/clean.py` | `b8d8927858f12fe29fd132310437de248862e3b30bf86d7bafaa906f9b7ea61f` |
| `tests/test_clean.py` | `1c3d3bbae500f7e560d87bcb657e9f353cd6ef277aecb5079600ab59d8a595e2` |
| `reports/cleaning.md` | `58f1930d744cf4da196e613061b8c1164f3252cc75f986a4ab8540a44c024c5f` |
| `data/processed/observed-enrollment-clean.parquet` | `d645ee849b9b11ec4691e1d49d83f7e354dad51749b8b4682446972aceec521d` |
| `data/processed/synthetic-enrollment-clean.parquet` | `9f56ee6ce4e0cc39ae0c276ad304c89be89c5c2b2a59a848dac1cab331a724e6` |

**Final protected/link/status check: PASS**, UTC 2026-11-18T03:04:30.021016+00:00,exit0:37/37SHA256MATCH (32existingprotectedpaths+5TASK106artifacts);432local links/anchors,0broken;DAGacyclic,29tasks10DONE/16TODO/3BLOCKED,68primaryrows26PASS/6BLOCKED/36PLANNED. Chỉ4artifactsreviewmới/4statusdocsmodified,0removed/0data-or-frozenchanges. TASK107BLOCKED/G6_PENDING_APPROVAL;TASK201TODO/NOT_ALLOWED. HistoricalpreTASK104baselineNOT_VERIFIEDgiữ.

## Kết luận và phạm vi dừng

1. **M1 đạt technical readiness:** M1_TECHNICALLY_READY,không lỗi dữ liệu/reproducibility nghiêm trọng.
2. **FR-027 PASS đầy đủ:** actualkey/null-awareparity +sixactualpost-EDAbranches +numerical/completeflagtablecomparisons +1unchangedoverlay.
3. **G6 chưa được phê duyệt:** Q-004 design selection và Q-011 scenario đã chốt; Q-004 rubric approval và evidence nghiệm thu G4/AC-NFR-001 vẫn thiếu. Không nâng G6 thành APPROVED.
4. **Chưa được chuyển sang triển khai M2/TASK-201.** TASK107BLOCKED dùtechnicalreviewCOMPLETE;TASK201TODO/NOT_STARTED. Cần quyếtđịnh G6hợplệ vàyêucầutaskriêng,khôngsuytừtechnicalPASS.

**STOP_AFTER_TASK_107_G6_REVIEW.**

