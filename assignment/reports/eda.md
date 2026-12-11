# TASK-105 — EDA raw/pre-clean

**TASK-105 technical EDA: PASS; STOP_AFTER_TASK_105.** Đây là phân tích **AI-assisted nội bộ** theo quyền user trong [prompt](../CODEX_TASK105_EDA_PROMPT.md), không student-authored, instructor-approved hoặc đủ điều kiện nộp. Q-004/Q-011/G4 PENDING; cloud/publication DEFERRED. Không TASK-106/107.

## Nguồn, grain và policy

- [Observed Parquet](../data/derived/observed-enrollment.parquet):5.951 rows/22 runs,grain(module,presentation,relative_day),target recorded_known_date_signups; **32.548 dated +45 undated quarantine=32.593 registrations**. Quarantine lấy metadata/run totals, không sum undated_count lặp theo daily rows. Không raw student-level/VLE scan.
- W_run=[min_known_day,max_known_day] riêng run:3.291 active+2.660 recorded-zero days. Zero trongW dưới A-009 không là true demand zero; ngoàiW không tạo rows/zero. Unknown-mask giữ NA, không nén timeline hoặc nội suy. Mean zero-complete=5.469333,unknown-mask=9.890003 dated records/eligible run-day; cùng numerator32.548,denominator khác. Đây không là hai ước lượng demand được chứng minh.
- [Synthetic Parquet](../data/derived/synthetic-enrollment.parquet):7.672rows/27source columns,7courses×1.096daily dates2024-01-01..2026-12-31;grain(scenario_id,course_code,date),target enrollments integer≥0,total62.247. Có2111 zero course-days; complete ledger không chứng minh observed completeness.
- [Mapping Table1](../docs/metadata/module-domain.md):AAA/BBB/GGG=Social Sciences;CCC/DDD/EEE/FFF=STEM. EXTERNAL metadata đã xác minh ở vòng trước, không network lại. Observed M:1 enrichment bảo toàn rows/counts; synthetic source/version/mapping7/7 khớp; SIM_CAT disabled/scenario_group=null. [Dictionary](../docs/data-dictionary.md),[contract](../docs/data-contracts.md).
- Relative_day không đổi thành lịch thực; synthetic Feb1/Oct1/holiday/campaign đều ASSUMED. Không gộp22runs thành chronology.2013/2014 chỉ retrospective description; không recalibrate/retune frozen2013 recipe hoặc dùng2014 tune. Full descriptive exposure không phải untouched/blinded holdout.

## Evidence / acceptance

| FR | Evidence | Figure | Status | Scope |
|---|---|---|---|---|
| FR-017 | E-115 | 01_trend.png | PASS | Observed relative profiles / synthetic calendar trend riêng |
| FR-018 | E-116 | 02_seasonality.png | PASS | Synthetic weekday/weekly/spectrum; observed calendar NOT_ESTIMABLE |
| FR-019 | E-117 | 03_acf.png | PASS | Two synthetic domains + one observed run; mask giữ lag |
| FR-020 | E-118 | 04_stl.png | PASS | STL7 synthetic; reconstruction numerically checked |
| FR-021 | E-119 | 05_spikes.png | PASS | MAD0 branches; DQ-009 retained; campaign descriptive |
| FR-022 | E-120 | 06_groups.png / 07_relative_runs.png | PASS kỹ thuật / BLOCKED rubric | 7/7 mapping/conservation; Q-004 PENDING |

**6/6 technical evidence PASS,0FAIL**; INPUT/INTEGRITY/FIGURES có assertions riêng. FR-022 rubric vẫn **BLOCKED/PENDING Q-004**, không suy từ technical E-120PASS. Raw/pre-clean EDA hoàn tất; post-cleaning/reconciliation/plot delta **NOT_RUN — TASK-107 sauTASK-106**. Thống kê/insights mô tả, không forecasting accuracy/causal/external-validity claims.

## E-115 — Trend

![Observed relative profiles and synthetic calendar trend](figures/eda/01_trend.png)

Observed profiles là binned relative offsets, chia eligible run-days trongW; đường masked chỉ active days. Tại các offset, số run còn support khác nhau nên pooled profile có exposure/composition bias; không phải calendar trend. 32,312 /32.548dated (99.275%) có ngày âm hợp lệ; không xóa hoặc chuyển sang calendar.

| published_domain | dated | run_days | active_days | zero_mean | mask_mean | runs |
|---|---|---|---|---|---|---|
| STEM | 21366 | 3757 | 2058 | 5.68698 | 10.3819 | 13 |
| Social Sciences | 11182 | 2194 | 1233 | 5.09663 | 9.06894 | 9 |

Synthetic daily domain totals và trailing28-day mean cho thấy các registration-wave/cohort bursts, khác monotonic trend. Mean năm đầu/cuối lần lượt7.6651/8.5072 signups/course/day; chênh lệch còn confounded bởi boundary/cohort/calendar/noise, không dùng để suy ước lượng trend coefficient.

| year | signups | course_days | mean_per_course_day |
|---|---|---|---|
| 2024 | 19638 | 2562 | 7.66511 |
| 2025 | 20873 | 2555 | 8.16947 |
| 2026 | 21736 | 2555 | 8.50724 |

Giới hạn: mean theo năm tính exposure leap-year đúng course-days; observed vs synthetic không cùng lịch/mẫu và không phải ground-truth forecast comparison.

## E-116 — Seasonality

![Synthetic weekday, full weeks and spectrum](figures/eda/02_seasonality.png)

Weekday means theo domain: signups/course/day; đường hình normalized bởi average7weekday means. Weekly Mon–Sun giữ full7days để so sánh; có156full weeks và1partial edge weeks, weekly sum tất cả=62.247. Không impute phần tuần ngoài ledger.

| published_domain | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| STEM | 9.00318 | 10.2787 | 9.97771 | 8.35828 | 9.59135 | 8.03045 | 9.125 |
| Social Sciences | 6.63694 | 7.4034 | 7.04246 | 6.37367 | 6.72436 | 5.94658 | 6.56197 |

| date | signups | covered_days | partial |
|---|---|---|---|
| 2027-01-03 00:00:00 | 414 | 4 | True |

| domain | nearest_period_days | power_at_week | nearby_median_power | ratio_descriptive |
|---|---|---|---|---|
| STEM | 6.98089 | 1.35518 | 0.234621 | 5.77605 |
| Social Sciences | 6.98089 | 0.205353 | 0.0797587 | 2.57468 |

Frequency nearest1/7 có period6.980892days do Fourier-grid resolution; power/nearby-median chỉ descriptive, chưa có null test hoặc uncertainty adjustment. Weekly factors/calendar được mô phỏng theo frozen assumptions, không real causal weekday effect. **Observed weekday/holiday/calendar seasonality NOT_ESTIMABLE** do thiếu exact start date; B/J chỉ presentation labels.

## E-117 — ACF

![ACF with observed mask sensitivity](figures/eda/03_acf.png)

ACF lag0..28 trên từng regular series. Synthetic n=1.096/domain; observed **chỉFFF/2014B n=346**, zero-complete trongW. Không concat runs. Unknown-mask pairwise correlation giữ index/lag gốc, khác ACF convention chuẩn; chỉ dùng pairs finite, báo n_pairs. Không dropNA rồi coi các ngày còn lại liền nhau.

| series | policy | n | lag | n_pairs | acf_or_pair_corr |
|---|---|---|---|---|---|
| SYNTHETIC STEM | complete | 1096 | 1 | 1095 | 0.63669 |
| SYNTHETIC STEM | complete | 1096 | 7 | 1089 | 0.735937 |
| SYNTHETIC STEM | complete | 1096 | 14 | 1082 | 0.523033 |
| SYNTHETIC STEM | complete | 1096 | 28 | 1068 | 0.281261 |
| SYNTHETIC Social Sciences | complete | 1096 | 1 | 1095 | 0.641579 |
| SYNTHETIC Social Sciences | complete | 1096 | 7 | 1089 | 0.727707 |
| SYNTHETIC Social Sciences | complete | 1096 | 14 | 1082 | 0.530285 |
| SYNTHETIC Social Sciences | complete | 1096 | 28 | 1068 | 0.2658 |
| OBSERVED FFF/2014B | A-009 | 346 | 1 | 345 | 0.450541 |
| OBSERVED FFF/2014B | pairwise unknown-mask | 175 | 1 | 118 | 0.436689 |
| OBSERVED FFF/2014B | A-009 | 346 | 7 | 339 | 0.453983 |
| OBSERVED FFF/2014B | pairwise unknown-mask | 175 | 7 | 128 | 0.492523 |
| OBSERVED FFF/2014B | A-009 | 346 | 14 | 332 | 0.22345 |
| OBSERVED FFF/2014B | pairwise unknown-mask | 175 | 14 | 121 | 0.111608 |
| OBSERVED FFF/2014B | A-009 | 346 | 28 | 318 | 0.269474 |
| OBSERVED FFF/2014B | pairwise unknown-mask | 175 | 28 | 117 | 0.174113 |

Dải±1.96/√n chỉ white-noise heuristic reference; envelope/nonstationarity/dependence làm giả định không chắc đúng. Không gọi đây là calibrated confidence interval, causal evidence hoặc inferential significance. n_points/n_pairs không bằng independent effective sample size; **n_effective/power NOT_ESTIMATED**. Lag7 có thể phản ánh weekday lẫn cohort shape, không đủ cô lập effect.

## E-118 — Decomposition

![Synthetic robust STL](figures/eda/04_stl.png)

STL(period7,seasonal13,robust=True) trên hai domain regular; không missing/interpolation. Numeric reconstruction tolerance1e-8:

| domain | n | period | seasonal_window | max_reconstruction_error | trend_std | seasonal_std | residual_std |
|---|---|---|---|---|---|---|---|
| STEM | 1096 | 7 | 13 | 2.84217e-14 | 26.6753 | 14.4939 | 22.4685 |
| Social Sciences | 1096 | 7 | 13 | 1.42109e-14 | 16.2496 | 8.15272 | 12.9657 |

Max error=2.84e-14; trend+seasonal+residual reconstruct target. Residual Std còn lớn hơn seasonal Std ở các series có spikes không tự làm lỗi decomposition; không bằng generator noise và không chứng minh forecasting skill. **Observed calendar-weekday STL NOT_ESTIMABLE**, không ép unknown dates hoặc relative runs vào lịch synthetic.

## E-119 — Spikes / DQ-009

![Retained observed peak and synthetic event association](figures/eda/05_spikes.png)

Detector cố định trước xem kết quả:k6,one-sided value>median+6scale,per observed run/per synthetic course,toàn series retrospective. scale=1.4826MAD; MAD0 dùng IQR/1.349; IQR0 dùng sqrt(max(median,1)). Có assertions cho cả2MAD0 branches. Không random sampling/seed; generator seed42 chỉ provenance. Fallback không là Gaussian/Poisson significance test.

Flagged **428observed run-days/211synthetic course-days**. Những flag có thể là legitimate cohort registration bursts; **không xóa,cap hoặc thay target**. Threshold toàn dữ liệu chỉ EDA, không là cleaning rule hoặc feature biết trước.

**DQ-009 — retained / REVIEW_REQUIRED, cause UNKNOWN:**

| run | relative_day | recorded_known_date_signups | median | mad | scale_method | threshold | flagged |
|---|---|---|---|---|---|---|---|
| FFF/2014B | -22 | 114 | 1 | 1 | MAD | 9.8956 | True |

Peak114 ởFFF/2014B đượcflag; negative relative day hợp lệ. Không gán campaign thật. Disposition cleaning choDQ-009 và8DQ còn lại thuộcTASK-106, chưa thực hiện.

**Synthetic campaign association — denominators explicit:**

| campaign_flag | course_days | flagged_days | target_sum | flag_share | mean_target |
|---|---|---|---|---|---|
| False | 7378 | 169 | 55486 | 0.0229059 | 7.52047 |
| True | 294 | 42 | 6761 | 0.142857 | 22.9966 |

So sánh conditional observed frequencies trong một simulation realization; cùng trend/cohort/semester/holiday có confounding. Không randomized experiment, không causal marketing uplift/ROI. Event flags chỉ mô tả; không dùng future realized target/expected_rate/noise/factors để chọn model hoặc làm predictive features.

**Top20 flags từng nguồn**; notebook chứa bảng aggregate flags đầy đủ (428/211),gồmdate/relative_day,series,value,threshold,scale_method và synthetic event flags. Không student IDs.

| run | relative_day | recorded_known_date_signups | threshold | scale_method |
|---|---|---|---|---|
| FFF/2014B | -22 | 114 | 9.8956 | MAD |
| CCC/2014B | -22 | 110 | 19.7912 | MAD |
| CCC/2014B | -29 | 101 | 19.7912 | MAD |
| BBB/2013J | -29 | 100 | 49.478 | MAD |
| BBB/2014B | -29 | 93 | 14.4552 | IQR_FALLBACK_MAD0 |
| CCC/2014J | -23 | 92 | 79.1648 | MAD |
| FFF/2013J | -32 | 88 | 69.2692 | MAD |
| FFF/2014J | -23 | 87 | 71.1638 | IQR_FALLBACK_MAD0 |
| BBB/2014J | -30 | 84 | 69.2692 | MAD |
| DDD/2014J | -30 | 81 | 79.1648 | MAD |
| FFF/2013B | -22 | 80 | 9.8956 | MAD |
| FFF/2013J | -29 | 78 | 69.2692 | MAD |
| CCC/2014B | -25 | 75 | 19.7912 | MAD |
| DDD/2014B | -22 | 71 | 13.3432 | IQR_FALLBACK_MAD0 |
| CCC/2014B | -24 | 70 | 19.7912 | MAD |
| BBB/2014B | -32 | 70 | 14.4552 | IQR_FALLBACK_MAD0 |
| BBB/2014B | -24 | 68 | 14.4552 | IQR_FALLBACK_MAD0 |
| BBB/2013B | -24 | 67 | 21.1268 | IQR_FALLBACK_MAD0 |
| BBB/2013B | -30 | 66 | 21.1268 | IQR_FALLBACK_MAD0 |
| BBB/2014B | -52 | 65 | 14.4552 | IQR_FALLBACK_MAD0 |

| course_code | date | enrollments | threshold | campaign_flag |
|---|---|---|---|---|
| BBB | 2024-01-10 00:00:00 | 99 | 69.2692 | True |
| BBB | 2026-09-10 00:00:00 | 97 | 69.2692 | True |
| FFF | 2024-01-10 00:00:00 | 95 | 60.3736 | True |
| BBB | 2025-01-10 00:00:00 | 92 | 69.2692 | True |
| GGG | 2024-01-10 00:00:00 | 91 | 19.7912 | True |
| BBB | 2026-09-15 00:00:00 | 90 | 69.2692 | True |
| FFF | 2024-09-10 00:00:00 | 89 | 60.3736 | True |
| FFF | 2025-09-02 00:00:00 | 84 | 60.3736 | False |
| FFF | 2025-09-10 00:00:00 | 82 | 60.3736 | True |
| FFF | 2025-09-09 00:00:00 | 82 | 60.3736 | False |
| BBB | 2025-09-09 00:00:00 | 82 | 69.2692 | False |
| FFF | 2025-01-10 00:00:00 | 81 | 60.3736 | True |
| FFF | 2026-09-10 00:00:00 | 81 | 60.3736 | True |
| BBB | 2026-01-10 00:00:00 | 79 | 69.2692 | True |
| BBB | 2026-01-16 00:00:00 | 78 | 69.2692 | True |
| BBB | 2025-09-10 00:00:00 | 78 | 69.2692 | True |
| BBB | 2026-09-09 00:00:00 | 78 | 69.2692 | False |
| BBB | 2024-09-10 00:00:00 | 77 | 69.2692 | True |
| GGG | 2026-01-10 00:00:00 | 75 | 19.7912 | True |
| FFF | 2026-01-10 00:00:00 | 75 | 60.3736 | True |

## E-120 — Primary domain và supplemental modules/B-J

![Domains and modules, separate exposure](figures/eda/06_groups.png)

![Observed B-J profiles and mask sensitivity](figures/eda/07_relative_runs.png)

Primary domain comparisons ở từng dataset/time basis; báo totals và denominator. Synthetic STEM có4courses,Social Sciences3, nên total khác không tự là domain preference/demand effect. Observed sốruns/W/active days cũng khác; no inference từ domain totals sang propensity.

| published_domain | total | courses | course_days | mean_per_course_day |
|---|---|---|---|---|
| STEM | 40314 | 4 | 4384 | 9.19571 |
| Social Sciences | 21933 | 3 | 3288 | 6.67062 |

| code_module | runs | observed_dated | mean_dated_per_run | median_run_total | synthetic_total | published_domain |
|---|---|---|---|---|---|---|
| AAA | 2 | 748 | 374 | 374 | 2548 | Social Sciences |
| BBB | 4 | 7900 | 1975 | 2000.5 | 13157 | Social Sciences |
| CCC | 2 | 4426 | 2213 | 2213 | 9788 | STEM |
| DDD | 4 | 6257 | 1564.25 | 1549.5 | 10716 | STEM |
| EEE | 3 | 2932 | 977.333 | 1050 | 7090 | STEM |
| FFF | 4 | 7751 | 1937.75 | 1946.5 | 12720 | STEM |
| GGG | 3 | 2534 | 844.667 | 833 | 6228 | Social Sciences |

| published_domain | presentation_type | runs | dated | mean_run_total | window_days | active_days | zero_mean | mask_mean |
|---|---|---|---|---|---|---|---|---|
| STEM | B | 6 | 8255 | 1375.83 | 2147 | 1052 | 3.8449 | 7.84696 |
| STEM | J | 7 | 13111 | 1873 | 1610 | 1006 | 8.14348 | 13.0328 |
| Social Sciences | B | 3 | 4207 | 1402.33 | 971 | 452 | 4.33265 | 9.30752 |
| Social Sciences | J | 6 | 6975 | 1162.5 | 1223 | 781 | 5.70319 | 8.93086 |

B/J profiles được normalize dated mass **trong mỗi run**,rồi average chỉ runs cóW tại offset; không coi out-of-W là0. Boundary bins có thể<7covered days; notebook lưu/display eligible_runs vàrun_days mỗi domain/BJ/relative-week. So sánh này descriptive và chịu cohort/window truncation, không exact Gregorian seasonality.

Mapping/conservation7/7PASS:observed5951rows/32548dated,synthetic7672rows/62247signups bảo toàn. Q-004=PENDING dù kỹ thuật đúng; Q-011business/PDFcategory rubric không tự được phê duyệt.

## Thực chạy và integrity

[Executed notebook](../notebooks/02_eda.ipynb), từproject root; outputs gồm charts/tables/assertions/conclusions. Python execution bắt đầu2026-11-18T01:12:24.301558+00:00,hoàn tất2026-11-18T01:12:37.141505+00:00,elapsed12.840s (không kểkhởi động kernel). Tham số detector/STL/ACF và versions nằm trong notebook; versions={"Python": "3.12.6", "NumPy": "1.26.4", "pandas": "2.3.3", "pyarrow": "25.0.1", "matplotlib": "3.10.8", "statsmodels": "0.15.0"}.

Runner thực tế: `IPython InteractiveShell.run_cell` in-process theo thứ tự9code cells, cwd=project root; capture stdout/stderr/rich outputs, lưu executed notebook bằng `nbformat.write`. Jupyter/nbclient bị sandbox chặn socket trướccellđầu, không phải lỗi dữ liệu; không bypass sandbox. Transcript thực chạy, số code cells và validation cuối ở review-report. Khi cần chạy lại, dùng Python snippet trong review-report; không chạy lại nếu inputs/code không đổi. Không dùng kernel/cloud service bên ngoài.

**22/22 protected files+dictionary match SHA256 trước/sau riêngTASK-105**; đây không là historical baseline trướcTASK-104. Bảng baseline lấy đầu lượtTASK-105,không khôi phục/tái tạo nguồn lịch sử.

| path | before_SHA256 | after_vs_before_TASK105 |
|---|---|---|
| EdTech_Enrollment_Forecasting_Project_Announcement (1).pdf | 2532aa88f3a781a79db684a7cf672d33d08c98fcf892538b77c27d0802f164f5 | MATCH |
| archive/assessments.csv | 8cc738fb88ad760571d6f2a23059bfee0ffcae3bcd830514c9cbd5c6d5a046f1 | MATCH |
| archive/courses.csv | 4f16eee7454b15e109b0a21a0e43be820e6846ed6f9301bb7feb5ab5ad737a75 | MATCH |
| archive/studentAssessment.csv | fd5320786328d05af841ee7dd4b5871b9dada3b9fe9d6a3642b2f42635510a6e | MATCH |
| archive/studentInfo.csv | 7e6f3e474a5eee00639d2a414a6c7e928745823c2d2c2563ca1780145f99b0d6 | MATCH |
| archive/studentRegistration.csv | 0d32676285372aaf2e7a80304e5b274b4fba24313e2ca4c04317225e1ec90170 | MATCH |
| archive/studentVle.csv | 52668253d876c5becbcb72185977152700cecab2942aca807fecc3dd54b937f0 | MATCH |
| archive/vle.csv | d1b28303dea802ad87b4484e1196e878e06824850b9a4fe8aa34693439fe87e9 | MATCH |
| config/simulation.yaml | 0024978d06d977e11fd540103aa68defd7f7f52609ec374509c0c3e1323c6b27 | MATCH |
| data/derived/observed-enrollment.parquet | 2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c | MATCH |
| data/derived/synthetic-enrollment.parquet | e719f15b07eb432f4bd329c061f733e2051f5e87b136b75429500cc38262c6f0 | MATCH |
| docs/data-contracts.md | 5bc03621ab8c1504534c36df47646a354ecd9d0ccf4434e13d80ce467d1f1d0b | MATCH |
| docs/metadata/module-domain.md | 073cf3aeda534b7e45588d6832b8157d8e9bc22767bca3ba96333ae80117ad14 | MATCH |
| docs/reproducibility.md | d82ad9a890fbb55c3ccdc75ae6d544019e9bd8efc39ae6695ff66432c98ac2bd | MATCH |
| reports/oulad-2014-sensitivity.md | 38c2a619e85ff4433153102a7469603b8d5893b632eff40f62780cc3c850dce3 | MATCH |
| reports/simulation-validation.md | 1dad96674353c2180795bd8bacf3e7fcdad59c9c676f384b0c57554125f2636a | MATCH |
| reports/source-manifest.md | 0b6d1562a27d00856e93755cddb7b525c53309baa7e5ca0b183aacc707057769 | MATCH |
| src/data/aggregate.py | c60017e97163fad9890e8ce656f15a691041d25ea10e2a84ea37f2303e534075 | MATCH |
| src/data/audit.py | 077fda76ccc68517c0ec79e26274491700c53f8a4b5cb7b6ac4e05945f638777 | MATCH |
| src/data/simulate.py | d258c8900478ca08e919c4cc31a936940d76d293c8176bc190b75fad5d62c81a | MATCH |
| tests/test_audit_snapshots.py | c634e4ef2a187e058c0cdc069a7c392d0c3aef6c5c80b2eff8bac755fab0cd2d | MATCH |
| tests/test_simulation.py | e6ab0ad81c29543550bef8c651d79b1bceb21982cd7f116c6c30e67d938db595 | MATCH |
| docs/data-dictionary.md | 46c822c388a24d883104b1c4b11522fe9cf1814beabb5ef30c5a8db4eb7bb4a6 | MATCH |

## Giới hạn, gates và bước kế tiếp

- Q-004rubric/Q-011business/G4instructor-consent **PENDING**;user chỉ cho AI-assisted internal EDA,không submission/student authorship approval.
- Cloud/publication **DEFERRED**;không deploy/publish/API/network/install/Git action.
- Không post-cleaning delta,model/features/metrics/backtest/forecast;expected_rate/noise/diagnosticfactors vàfuturetarget cấm predictive features;calendar/eventavailability guard giữnguyên.
- TASK-106/TASK-107 **TODO**. TASK-106 technical input readiness có notebook+flags đểreview;chưa được giao thực hiện và G4academic vẫn chưa mở. Chỉ tiếp theo yêu cầu task riêng;TASK-107 post-cleaning plots cầnđợiTASK-106.
- Không integrity/schema/count deviation. External validity/causal findings/power chưa được chứng minh.

**STOP_AFTER_TASK_105.**
