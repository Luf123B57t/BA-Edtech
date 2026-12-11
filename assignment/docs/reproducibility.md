# TASK-103 — Reproducibility và simulation contract

Scope chỉ TASK-103 theo user authorization; AI-generated source, không instructor approval/student-authored claim. Không thực hiện TASK-104 data-dictionary deliverable, forecasting/model/EDA hoặc deploy. [TASK-102 contract](data-contracts.md) và [source manifest](../reports/source-manifest.md) giữ nguyên.

## Inputs, calibration và freeze

`verify_observed` so SHA256 Parquet với manifest **trước khi đọc**, kiểm exact9columns/dtypes/grain/windows, metadata lineage/zero-policy,32548dated counts và45undated quarantine từ **metadata** (không sum daily undated_count). Source hashes2CSV phải match manifest/bytes; không parse student records hoặc VLE. Input lỗi → fail, không synthetic fallback cho dữ liệu lỗi.

Calibration chỉ rows có code_presentation2013B/J; mixed partition bị reject. Volume/course=mean dated run totals2013; PMF/course=count-weighted empirical relative-day events trên union support2013, không weekday/calendar inference. CCC không có2013 dùng pooled mean run totals của9runs và count-weighted pooled PMF; training run identifiers là module/run codes, không student IDs. Zero-vs-mask giữ volume/PMF khi count weighting, nhưng daily rate/window-day khác rate/active-day; cả mẫu số được pin trong frozen parameters. Không impute45undated records.

[config/simulation.yaml](../config/simulation.yaml) là JSON-compatible YAML1.2, dùng stdlib json. File chứa assumptions/config và frozen_calibration: actual UTC frozen_at, creator role, source hashes, full profiles/volumes, assumptions hash và freeze payload SHA256. Persist/readback trước tính sensitivity2014. First load/validation snapshot có2014 aggregate exposure, audit2026-11-16/TASK-102 đã xem2014; **không gọi blinded holdout**. Full-source hash pin input, không cho phép dùng2014 để fit prior.

Rerun tính lại fit từ2013 và so với freeze; assumptions/source/parameters khác → fail, không overwrite freeze hoặc tune từ2014. Config không thay sau sensitivity trong cùng evaluation. Sensitivity report ghi actual start timestamp sau freeze, prior exposure và mismatches; cần version/evaluation mới nếu sau này đổi prior. Hashes trong [simulation report](../reports/simulation-validation.md), [2014 sensitivity](../reports/oulad-2014-sensitivity.md) và metadata output. Generator code/runtime versions được pin ở metadata; code correction không được dùng để retune frozen prior.

## Logic và assumptions

Calendar giả lập2024-01-01..2026-12-31; Feb1/Oct1 là ASSUMED exact day, không actual historic start dates. Semester duration250days và toàn bộ factor/schedule dưới đây cũng ASSUMED, không PDF/OULAD mandates hoặc business-verified numbers.

| Config | Unit / bounds / default | Logic |
|---|---|---|
| calendar_padding_days | days≥322; default322 | Mở cohort-start schedule trước/sau export; full profile contributions được tính trước cắt window |
| term_start_month_days; semester_duration_days | MM-DD:02-01/10-01; duration250positive days | Start/end calendar event dates cho mọi course |
| semester_start_window / end_window | relative days[-14,7]/[-7,7] inclusive | Flags quanh term start hoặc term start+250; global calendar nên có thể tác động registrations trước cohort kế tiếp |
| annual_trend_rate; trend_bounds | multiplier/year0.06; clamp[0.5,2.0] | 1+rate×elapsed_years từ synthetic anchor |
| weekday_weights_mon_sun | positive7weights, normalize mean1 | [1.05,1.10,1.08,1.02,0.98,0.80,0.97], không learned real weekday |
| semester_start/end_multiplier | positive1.25/0.8 | Nhân khi flag; ablation từng effect riêng |
| holiday_month_days/multiplier |01-01/05-01/12-25;factor0.65 | Scenario holidays; không real institution holiday evidence |
| campaign_month_days/duration/multiplier |01-10/09-10;7days;factor1.6 | Scheduled spikes giả định; không conversion/causal ROI |
| schedule_known_at | scenario UTC2023-01-01, trước exported history | Biết lịch trước forecast origins là giả định, không timestamp phát hành lịch OU thật |
| noise_distribution; seeds | Poisson;42main/43,44stress | Poisson parsimonious assumed count process; không claim empirical dispersion identified. RNG PCG64/SeedSequence([seed,sorted_course_index]) |
| volume_tolerance_fraction |0.20 ASSUMED diagnostic | Expected full-cohort volume và realized/expected course export ratios; không model accuracy threshold |

Với mỗi cohort, rate=V×PMF×trend×weekday×semester×holiday×campaign / Z. Z=Σ(PMF×weekday×semester×holiday×campaign) trên **full relative support**, không gồm trend; trend giữ biến thiên volume chậm. Tính contributions đầy đủ trước clip export window; không renormalize partial cohort thành fullV. Sum cohort rates/day → Poisson target integer≥0. Off-noise ablation dùng nearest-integer expected rate; noise_component vẫn target−rate (có rounding residual), không giả latent response là features. Fully-covered cohort volume check là **expected**, không pretend realized cohort attribution từ daily aggregate.

Mỗi effect ablation giữ frozen prior và bỏ factor tương ứng; L1 difference/changed rows report riêng, noise so target. Effect-strength0.5×/2× scale deviation-from1 (và trend slope), seasonal normalizer recompute; không tuning hoặc real causal evidence. Profile reconstruction2013 là by-construction, report không gọi independent validation. Stress seeds không independent histories.

## Output schema và lineage

[synthetic-enrollment.parquet](../data/derived/synthetic-enrollment.parquet):7672rows=7×1096, unique scenario/course/date và course/date trong main scenario; coverage COMPLETE, nonnegative int64 enrollments. [Domain mapping](metadata/module-domain.md) source/version external; SIM_CAT tắt. Những field mô phỏng luôn SYNTHETIC hoặc ASSUMED config, không observed demand.

| Field(s) | Type / unit / range | Logic / provenance |
|---|---|---|
| scenario_id; series_id | string; SIM_42_MAIN và scenario:course | Seed/scenario-derived identity, không student ID |
| course_code | stringAAA..GGG | OBSERVED catalog codes tái dùng làm labels |
| published_domain/source/mapping_version | strings; STEM/Social Sciences/EXTERNAL_VERIFIED_PAPER_TABLE_1/OULAD_2017_TABLE_1 | Metadata Table1, không CSV category |
| scenario_group | nullable string, null | Optional simulation-only grouping disabled |
| date; time_index | datetime64ns day; int64days0..1095 | SYNTHETIC calendar và derived offset |
| enrollments | int64signups/day≥0 | SYNTHETIC Poisson(sum expected contributions), target |
| coverage_status; provenance | string COMPLETE/SYNTHETIC | Generator complete ledger, không raw-history claim |
| semester_start_flag/end_flag/holiday_flag/campaign_flag |4bool flags | Synthetic configured schedule, known-at-origin constraint |
| event_known_at | UTC timestamp2023-01-01 | ASSUMED scenario schedule publication time |
| calibration_partition | string2013_only/2013_only_pooled_fallback | CCC fallback explicit |
| generator_version; seed | stringTASK103-v1;int64=42 | Frozen recipe/version, scenario config |
| trend_factor/weekday_factor/semester_factor/holiday_factor/campaign_factor |5positive floats, config bounds/strength | Synthetic mechanism diagnostics; semester factor=start×end |
| expected_rate; noise_component | float signups/day≥0; float signed signups/day | Latent scenario intensity; realized target−rate; **diagnostic only** |

Actual output field names published_domain_source/module_domain_mapping_version theo spec; grouped schema ở đây chỉ là contract TASK-103, chưa hoàn tất dictionary TASK-104. Metadata `oulad_task103` chứa field_provenance đủ27fields, raw/observed/manifest/config/freeze/code hashes, runtime_versions, full cohort event manifest, calendar config, validation mechanisms và limits. Event records gồm course/cohort_start/semester_end/profile_start/end/partial/base_volume/full/in-window expected_volume/normalizer/known_at/provenance; counts là signup expectations, dates là synthetic, không actual institution facts.

Feature allowlist chỉ course_code/published_domain/date/time_index và4scheduled flags. expected_rate/noise_component/all5factor diagnostics không được đưa vào forecasting features; future enrollments không feature, chỉ lag/shifted history sau này. Không tạo feature/model implementation ở TASK-103. Domain/week forecast accuracy/intervals chưa đo; Q-004/Q-011 PENDING.

## Lệnh chạy

```sh
python3 -B -m src.data.simulate --root .
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -B -m pytest -q -p no:cacheprovider tests/test_simulation.py
```

Tests focused có tamper rejection,2013-only/freeze/2014 mutation,shape/grain/date/nonnegative/provenance,mapping,7ablations,seed replay/stress,padding/partialcohorts/realism và14protected input hashes (7CSV+PDF+6TASK-102artifacts) trước/sau. Raw khác chỉ byte-hash, không full-scan10.9Mrows; không rerun TASK-102 tests. Cùng seed/frozen prior/environment tái lập data frame; output code/runtime/hash metadata pin version. Access timestamps ở sensitivity report có thể khác khi rerun, không yêu cầu report bytes identical.

Tầng forecasting synthetic chronological holdout/model metrics vẫn PLANNED ở TASK-202..207; TASK-103 chỉ generator mechanisms và2014 post-freeze distribution sensitivity. [Review/state](../specs/review-report.md#task-103--kết-quả-thực-chạy). Không install/download/network/cloud/deploy/Git, không sửa raw/PDF/TASK-102. **STOP sau TASK-103, không TASK-104.**
