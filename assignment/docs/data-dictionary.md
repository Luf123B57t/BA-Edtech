# TASK-104 — Data dictionary

Trạng thái **REVIEW_READY — dictionary hiện trạng**, chỉ tài liệu theo yêu cầu user sau independent review/APPROVED TASK-103. Nguồn: [synthetic Parquet](../data/derived/synthetic-enrollment.parquet), [config/freeze](../config/simulation.yaml), [reproducibility](reproducibility.md), [published-domain mapping](metadata/module-domain.md) và [AC-FR-013/AC-FR-054](../specs/spec.md#acceptance-criteria). Không regenerate, retune hoặc chạy lại tests generator/P0A–P2.

Snapshot: **7.672 rows, 27 columns**,7courses×1.096days từ2024-01-01 đến2026-12-31; grain=(scenario_id,course_code,date), unique(course_code,date) ở main scenario. SHA256 synthetic **e719f15b07eb432f4bd329c061f733e2051f5e87b136b75429500cc38262c6f0**; config **0024978d06d977e11fd540103aa68defd7f7f52609ec374509c0c3e1323c6b27**; frozen payload **403548e1bcdbee354d0632c47d72545a1f78b50792f24a76b05ba119f8671037**.

## Cách đọc và ranh giới nguồn

- **OBSERVED** chỉ raw/catalog facts; course codes tái dùng làm synthetic labels không biến target thành observed demand.
- **DERIVED** là counts/identifiers/PMF/hash/metadata hoặc calculations từ source đã nêu; **SYNTHETIC** là generated calendar/events/target; **ASSUMED** là knobs/schedules/numeric choices. Synthetic accuracy hoặc generator diagnostics không chứng minh external validity.
- **EXTERNAL_VERIFIED_PAPER_TABLE_1** là published academic-domain metadata từ [Kuzilek et al.(2017), Table1](https://pmc.ncbi.nlm.nih.gov/articles/PMC5704676/), DOI10.1038/sdata.2017.171, đã verify vòng trước. AAA/BBB/GGG=Social Sciences; CCC/DDD/EEE/FFF=STEM. Không từ CSV column, không detailed subject taxonomy. SIM_CAT/scenario_group là lựa chọn mô phỏng riêng, hiện tắt.
- Ngày01/02 và01/10, duration250days/holiday/campaign/weekday/trend/noise là **ASSUMED**, không historical OU start dates hoặc PDF mandates. Q-004 rubric equivalence và Q-011 business scope/ratios vẫn **PENDING**.
- Main table dưới đây có **đúng27field names theo schema order**, không thêm event/config fields làm cột giả. Arrow dtype ghi nguyên văn; `double` tương ứng pandas float64. Tất cả27Arrow fields có physical nullable=true do serialization, nhưng business contract chỉ scenario_group cho null;26fields còn lại không null. `date` là timestamp[ns] không timezone nhưng độ hạt day; `event_known_at` là UTC nanosecond.
- Các bảng sau dùng qualified path: `config`=simulation.yaml; `manifest`=JSON metadata key oulad_task103; `pandas`=serialization metadata key pandas. `[]` là mỗi record trong array; `{course}` là mỗi AAA..GGG; `{column}` là mỗi27column names; `{path}` là2raw source path keys. Array type áp dụng cho **mọi** phần tử, không chỉ phần tử đầu. Empty library objects/arrays vẫn được liệt kê.

## Synthetic Parquet — 27 cột

| Name | Data type (Arrow) | Unit | Valid range/domain | Generation logic/assumptions | Provenance |
|---|---|---|---|---|---|
| `scenario_id` | `string` | scenario identifier | SIM_42_MAIN trong artifact hiện tại; SIM_43_STRESS/SIM_44_STRESS chỉ in-memory stress | Tạo từ seed và nhãn MAIN/STRESS; seed variants không phải independent histories | SYNTHETIC từ ASSUMED |
| `series_id` | `string` | series identifier | SIM_42_MAIN:AAA..GGG; một series/course | scenario_id + ':' + course_code; không student ID | DERIVED từ SYNTHETIC |
| `course_code` | `string` | module label | AAA, BBB, CCC, DDD, EEE, FFF, GGG | Tái dùng mã catalog OULAD làm course labels; không suy title/subject | OBSERVED_CATALOG_CODE; DERIVED label trong synthetic product |
| `date` | `timestamp[ns]` | synthetic calendar day | 2024-01-01..2026-12-31 inclusive; daily midnight; không null | Lưới ngày giả lập từ config.start_date đến end_date; timezone-naive, không historic OU dates | SYNTHETIC |
| `time_index` | `int64` | days since synthetic anchor | 0..1095; không null | date − config.start_date tính bằng ngày | DERIVED từ SYNTHETIC |
| `enrollments` | `int64` | new signups/course/day | integer ≥0; không null; không fixed upper bound | Poisson(expected_rate) với SeedSequence([seed,sorted_course_index]); realized target, không active student stock | SYNTHETIC |
| `coverage_status` | `string` | ledger status | COMPLETE duy nhất trong artifact | Generator sinh đủ ngày; không thể suy completeness của OULAD từ trạng thái này | DERIVED từ SYNTHETIC ledger |
| `scenario_group` | `string` | optional scenario label | null trên cả 7672rows; nếu mở version sau mới SIM_CAT_01..03 | scenario_group_enabled=false; không primary grouping hoặc observed category | SYNTHETIC optional; hiện disabled |
| `event_known_at` | `timestamp[ns, tz=UTC]` | scenario schedule publication timestamp | 2023-01-01T00:00:00+00:00; ≤ forecast origin khi dùng flags | Gán config.schedule_known_at; UTC nanosecond để Parquet roundtrip ổn định; không actual OU announcement timestamp | ASSUMED schedule, SYNTHETIC timestamp |
| `provenance` | `string` | row label | SYNTHETIC | Nhãn target row; field-level lineage vẫn phải phân biệt code/domain/calibration | DERIVED metadata |
| `calibration_partition` | `string` | prior partition | 2013_only với AAA/BBB/DDD/EEE/FFF/GGG; 2013_only_pooled_fallback với CCC | Theo frozen parameters.{course}.partition; chỉ 2013 dated records, không dùng 2014 tuning | DERIVED từ OBSERVED 2013 |
| `generator_version` | `string` | recipe version | TASK103-v1 | Pin config.generator_version; code hash riêng trong manifest | DERIVED version metadata từ ASSUMED config |
| `seed` | `int64` | RNG seed | 42 trong artifact; stress seeds43/44 không persist ở đây | Config.seed; RNG độc lập theo sorted course index, không tạo independent real histories | ASSUMED |
| `trend_factor` | `double` | dimensionless multiplier | finite trong config.trend_bounds=[0.5,2.0] | clip(1+0.06×elapsed_years,[0.5,2.0]); elapsed=(date−start_date)/365.25; diagnostic only | SYNTHETIC diagnostic từ ASSUMED |
| `weekday_factor` | `double` | dimensionless multiplier | finite >0; tập weekday_weights_mon_sun/mean(weights) | Chọn normalized weight theo synthetic date.dayofweek; không learned observed weekday; diagnostic only | SYNTHETIC diagnostic từ ASSUMED |
| `semester_factor` | `double` | dimensionless multiplier | {0.8,1.0,1.25} ở main config; finite >0 | (start_flag?1.25:1)×(end_flag?0.8:1); cả hai flag true cho product1.0; diagnostic only | SYNTHETIC diagnostic từ ASSUMED |
| `holiday_factor` | `double` | dimensionless multiplier | {0.65,1.0} | holiday_flag?config.holiday_multiplier:1; diagnostic only | SYNTHETIC diagnostic từ ASSUMED |
| `campaign_factor` | `double` | dimensionless multiplier | {1.0,1.6} | campaign_flag?config.campaign_multiplier:1; diagnostic only, không causal uplift | SYNTHETIC diagnostic từ ASSUMED |
| `expected_rate` | `double` | expected signups/course/day | finite ≥0; không null hoặc fixed upper bound | Sum cohort V×PMF×trend×weekly×semester×holiday×campaign/Z; Z seasonal normalization trên full support, không gồm trend; latent diagnostic | DERIVED từ SYNTHETIC recipe và prior2013 |
| `noise_component` | `double` | signups/course/day residual | finite signed float; có thể âm,0,dương | enrollments−expected_rate; main là Poisson residual, off-noise ablation còn rounding residual; realized diagnostic | DERIVED từ SYNTHETIC target/rate |
| `semester_start_flag` | `bool` | calendar indicator | true/false; không null | true trong [-14,+7]days inclusive quanh Feb1/Oct1 giả lập mỗi năm | SYNTHETIC |
| `semester_end_flag` | `bool` | calendar indicator | true/false; không null | true trong [-7,+7]days quanh synthetic term start+250days; global calendar, không observed course lifecycle | SYNTHETIC |
| `holiday_flag` | `bool` | calendar indicator | true/false; không null | Synthetic month-day thuộc01-01,05-01,12-25 theo config | SYNTHETIC |
| `campaign_flag` | `bool` | calendar indicator | true/false; không null | 7days từ Jan10 hoặc Sep10 inclusive đầu, exclusive ngày+7; scheduled trước origin theo giả định | SYNTHETIC |
| `published_domain` | `string` | published broad academic domain | STEM hoặc Social Sciences; không null | Table1:AAA/BBB/GGG→Social Sciences;CCC/DDD/EEE/FFF→STEM; M:1 join theo module, không CSV category | EXTERNAL_VERIFIED_PAPER_TABLE_1 |
| `published_domain_source` | `string` | external source tag | EXTERNAL_VERIFIED_PAPER_TABLE_1 | OULAD2017 paper Table1, DOI10.1038/sdata.2017.171; source verified vòng trước | EXTERNAL_VERIFIED_PAPER_TABLE_1 |
| `module_domain_mapping_version` | `string` | mapping version | OULAD_2017_TABLE_1 | Version metadata mapping7/7; không fitted từ enrollments | DERIVED_EXTERNAL_METADATA_VERSION |

## Config và frozen calibration

58field-path definitions, gồm container records, arrays vàwildcard per-course. Numeric/default domains là **version hiện có**, không phải cho phép tự đổi frozen config; thay assumptions/prior/source phải qua version/evaluation mới. Chỉ2013fit:9runs/13511dated; support−310..167. CCCpooled fallback là derived2013prior, không imported2014information.

| Name | Data type (JSON) | Unit | Valid range/domain | Generation logic/assumptions | Provenance |
|---|---|---|---|---|---|
| `config` | `object` | simulation configuration | JSON-compatible YAML1.2 object; keys đúng version hiện tại | Source config/simulation.yaml giữ nguyên, gồm settings và frozen_calibration | ASSUMED settings + DERIVED freeze |
| `config.generator_version` | `string` | recipe version | TASK103-v1 | Pin recipe, đồng bộ cột generator_version | ASSUMED |
| `config.start_date` | `string` | ISO synthetic date | 2024-01-01 | Inclusive exported calendar start | ASSUMED |
| `config.end_date` | `string` | ISO synthetic date | 2026-12-31 | Inclusive exported calendar end; tổng1096days | ASSUMED |
| `config.seed` | `int` | RNG seed | 42 | Main Poisson draw seed; không historical parameter | ASSUMED |
| `config.stress_seeds` | `array<int>` | RNG seeds | [43,44] | Stress experiments, không output main hoặc independent histories | ASSUMED |
| `config.calendar_padding_days` | `int` | days | 322 hiện tại; ≥322 trong contract | Mở cohort-start range hai phía; full-profile contribution tính trước clip output | ASSUMED |
| `config.schedule_known_at` | `string` | ISO UTC scenario timestamp | 2023-01-01T00:00:00+00:00 | Assumed schedule publication time trước exported history; origin availability guard | ASSUMED |
| `config.term_start_month_days` | `array<string>` | MM-DD calendar anchors | ['02-01','10-01'] | Ngày01 synthetic assumption; OU chỉ xác nhận thángB/J, không exact historical day | ASSUMED |
| `config.semester_duration_days` | `int` | days | 250; positive | Synthetic term end=start+duration; không suy actual lifecycle hoặc demand window | ASSUMED |
| `config.semester_start_window` | `array<int>` | relative days around term start | [-14,7], length2 ordered inclusive | Khoảng tạo start_flag | ASSUMED |
| `config.semester_end_window` | `array<int>` | relative days around term end | [-7,7], length2 ordered inclusive | Khoảng tạo end_flag | ASSUMED |
| `config.holiday_month_days` | `array<string>` | MM-DD | ['01-01','05-01','12-25'] | Scenario-only holiday dates, không OU calendar facts | ASSUMED |
| `config.campaign_month_days` | `array<string>` | MM-DD campaign starts | ['01-10','09-10'] | Scenario-only campaign schedule, không inferred campaign records | ASSUMED |
| `config.campaign_duration_days` | `int` | days/campaign | 7; positive | Campaign flag true khi0≤date−start<duration | ASSUMED |
| `config.annual_trend_rate` | `float` | multiplier change/year | 0.06 main | Linear trend slope, strength experiments scale slope; không estimated annual trend | ASSUMED |
| `config.trend_bounds` | `array<float>` | multiplier bounds | [0.5,2.0]; length2 positive ordered | Clamp trend over full cohorts, cả ngoài exported dates | ASSUMED |
| `config.weekday_weights_mon_sun` | `array<float>` | dimensionless weekday weights | [1.05,1.10,1.08,1.02,0.98,0.80,0.97],7positive values | Normalize mean1 rồi index Monday..Sunday | ASSUMED |
| `config.semester_start_multiplier` | `float` | dimensionless multiplier | 1.25 main; positive | Start-calendar factor khi flag true; ablation đặt1 | ASSUMED |
| `config.semester_end_multiplier` | `float` | dimensionless multiplier | 0.8 main; positive | End-calendar factor khi flag true; ablation đặt1 | ASSUMED |
| `config.holiday_multiplier` | `float` | dimensionless multiplier | 0.65 main; positive | Holiday-calendar factor khi flag true; ablation đặt1 | ASSUMED |
| `config.campaign_multiplier` | `float` | dimensionless multiplier | 1.6 main; ≥1 | Campaign-calendar factor khi flag true; ablation đặt1, không causal ROI | ASSUMED |
| `config.noise_distribution` | `string` | count process | Poisson | Assumed parsimonious count draw; không empirical dispersion identification | ASSUMED |
| `config.volume_tolerance_fraction` | `float` | fraction | 0.20 | Diagnostic expected full-cohort volume/2014volume difference; không forecast accuracy guarantee | ASSUMED |
| `config.scenario_group_enabled` | `bool` | switch | false | Disable SIM_CAT; published_domain luôn primary grouping | ASSUMED |
| `config.feature_allowlist` | `array<string>` | permitted feature field names | 8names:course_code,published_domain,date,time_index và4calendar flags | Chỉ scheduled fields với knowledge cutoff; không gồm target/expected_rate/noise/factors | ASSUMED |
| `config.assumption_status` | `string` | assumption label | ASSUMED_SCENARIO_NOT_PDF_MANDATES_NOT_CAUSAL | Gắn rõ numeric/schedule choices không PDF mandates/business facts | ASSUMED |
| `config.yaml_format` | `string` | serialization description | JSON-compatible YAML 1.2; parsed with stdlib json | Format parse bằng stdlib; không dependency ngầm | DERIVED serialization metadata |
| `config.frozen_calibration` | `object` | freeze record | Persisted immutable record cho version này | Chứa payload/source hashes/UTC timestamp; không overwrite/retune sau2014 | DERIVED |
| `config.frozen_calibration.creator_role` | `string` | authoring role | AI implementation authorized by user, not student-authorship claim | Record quyền user; không instructor consent hoặc nhận sinh viên là tác giả | DERIVED governance record |
| `config.frozen_calibration.frozen_at` | `string` | ISO UTC actual freeze timestamp | 2026-11-17T09:49:43.327959+00:00 | Thời điểm ghi freeze thật, khác event_known_at synthetic timestamp | DERIVED execution record |
| `config.frozen_calibration.prior_2014_exposure` | `string` | exposure disclosure | descriptive audit2026-11-16 and TASK-102; not a blinded holdout | Không giả2014 chưa từng được xem; freeze áp dụng fitting/tuning2013 trước sensitivity | DERIVED governance record |
| `config.frozen_calibration.sha256` | `string` | SHA256hex | 64lowercase hex;403548e1… | Hash canonical JSON payload, không gồm timestamp/creator/own hash | DERIVED integrity |
| `config.frozen_calibration.payload` | `object` | frozen prior payload | keys calibration,assumptions_sha256,sources | Binding prior2013 với assumptions và sources | DERIVED |
| `config.frozen_calibration.payload.assumptions_sha256` | `string` | SHA256hex | 64lowercase hex | Canonical hash config bỏ frozen_calibration, không dùng2014 để đổi assumptions | DERIVED integrity |
| `config.frozen_calibration.payload.calibration` | `object` | fitted2013 prior | support/grid/training totals/parameters | Chỉ dated2013 rows; không allocate undated hoặc fit2014 | DERIVED từ OBSERVED2013 |
| `config.frozen_calibration.payload.calibration.support_start` | `int` | relative day | −310 | Min relative_day trong partition2013, không Gregorian date | DERIVED từ OBSERVED2013 |
| `config.frozen_calibration.payload.calibration.support_end` | `int` | relative day | 167 | Max relative_day partition2013; support inclusive478days | DERIVED từ OBSERVED2013 |
| `config.frozen_calibration.payload.calibration.training_dated_total` | `int` | recorded signups | 13511 | Sum dated target2013; exclude45undated global quarantine | DERIVED từ OBSERVED2013 |
| `config.frozen_calibration.payload.calibration.training_run_count` | `int` | module/presentation runs | 9 | Số composite module/run2013, không student count | DERIVED từ OBSERVED2013 |
| `config.frozen_calibration.payload.calibration.parameters` | `object` | course-keyed prior map | exact7keys AAA..GGG | 6course priors2013 vàCCCpooled fallback | DERIVED |
| `config.frozen_calibration.payload.calibration.parameters.{course}` | `object` | per-course calibration record | {course}∈AAA..GGG;9properties | Một parameter block/course; CCC block fit pooled2013 | DERIVED từ OBSERVED2013 |
| `config.frozen_calibration.payload.calibration.parameters.{course}.volume` | `float` | expected recorded signups/cohort | finite >0;AAA383,BBB2000.5,CCC13511/9,DDD1616,EEE1050,FFF1946.5,GGG952 | Mean dated run totals2013; CCC pooled mean9runs | DERIVED từ OBSERVED2013 |
| `config.frozen_calibration.payload.calibration.parameters.{course}.profile` | `array<float>` | probability mass by relative day | 478finite values≥0,≤1,sum≈1; indexi→−310+i | Count-weighted empirical PMF; CCC pooled event PMF; out-of-run no events không chứng minh true-demand zero | DERIVED từ OBSERVED2013 dưới A-009 |
| `config.frozen_calibration.payload.calibration.parameters.{course}.fallback` | `bool` | pooled-prior indicator | true chỉCCC;false các course khác | Course thiếu2013 dùng pooled; không mượn2014 | DERIVED |
| `config.frozen_calibration.payload.calibration.parameters.{course}.partition` | `string` | calibration partition tag | 2013_only hoặc 2013_only_pooled_fallback | Tag dùng cho output calibration_partition | DERIVED |
| `config.frozen_calibration.payload.calibration.parameters.{course}.training_runs` | `array<string>` | module/run codes | Nonempty unique module/2013B hoặc module/2013J;CCC9runs | Source run membership của prior, không student IDs | DERIVED từ OBSERVED2013 |
| `config.frozen_calibration.payload.calibration.parameters.{course}.training_window_days` | `int` | summed run-days | positive;CCCpooled2551 | Sum W_run lengths2013, không số distinct relative-day labels | DERIVED từ OBSERVED2013 |
| `config.frozen_calibration.payload.calibration.parameters.{course}.training_active_days` | `int` | summed active run-days | 0<active≤training_window_days;CCC1417 | Run-days có dated records, không true-demand coverage | DERIVED từ OBSERVED2013 |
| `config.frozen_calibration.payload.calibration.parameters.{course}.zero_policy_daily_rate` | `float` | signups/run-day | finite >0 | Training counts / training_window_days dưới A-009 | DERIVED từ OBSERVED2013 |
| `config.frozen_calibration.payload.calibration.parameters.{course}.unknown_mask_daily_rate` | `float` | signups/active run-day | finite ≥ zero_policy_daily_rate | Training counts / training_active_days, sensitivity denominator khác; không true demand rate | DERIVED từ OBSERVED2013 |
| `config.frozen_calibration.payload.sources` | `object` | source provenance record | keys dated_count,undated_count,observed_sha256,source_hashes,task102_manifest_sha256 | Pin TASK-102 immutable source contract | DERIVED |
| `config.frozen_calibration.payload.sources.dated_count` | `int` | known-date registrations | 32548 | Reconciled count TASK-102; không chỉ training count2013 | DERIVED từ OBSERVED snapshot |
| `config.frozen_calibration.payload.sources.undated_count` | `int` | undated registrations | 45 | Quarantine metadata run totals; không sum daily undated_count | DERIVED từ OBSERVED snapshot |
| `config.frozen_calibration.payload.sources.observed_sha256` | `string` | SHA256hex | 2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c | Hash observed Parquet; khác hash synthetic output | DERIVED integrity |
| `config.frozen_calibration.payload.sources.source_hashes` | `object` | raw source hash map | exactarchive/courses.csv vàarchive/studentRegistration.csv | Không parse VLE/studentInfo để dictionary; pin inputs | DERIVED integrity |
| `config.frozen_calibration.payload.sources.source_hashes.{path}` | `string` | SHA256hex | 64lowercase hex; {path} là một trong2sourcepaths | SHA256 raw CSV bytes, không hash/student IDs | DERIVED integrity |
| `config.frozen_calibration.payload.sources.task102_manifest_sha256` | `string` | SHA256hex | 0b6d1562a27d00856e93755cddb7b525c53309baa7e5ca0b183aacc707057769 | Pin reports/source-manifest.md | DERIVED integrity |

## Event, provenance và diagnostic manifests

69field-path definitions cho **toàn bộ application manifest**. Metadata calendar_config mirror config; events là63cohorts chứ không63student rows. Validation metrics là evidence generator đã ghi ởTASK-103; kiểm dictionary không tái chạy generation/ablation/modeling. JSON `number` cho l1_change bao gồm float effects và integer noiseL1; không silently yêu cầu mọi JSONnumber là float. Những field float khác được ghi theo actual JSON.

| Name | Data type (JSON) | Unit | Valid range/domain | Generation logic/assumptions | Provenance |
|---|---|---|---|---|---|
| `manifest` | `object` | application metadata | Parquet schema key oulad_task103 JSON | Application manifest; tách pandas transport metadata | DERIVED |
| `manifest.provenance` | `string` | dataset label | SYNTHETIC | Target product provenance; không thay field-level external/observed lineage | DERIVED metadata |
| `manifest.time_basis` | `string` | time basis | ASSUMED_CALENDAR | Export dates là giả lập, không observed historical calendar | ASSUMED |
| `manifest.sources` | `object` | source provenance record | keys dated_count,undated_count,observed_sha256,source_hashes,task102_manifest_sha256 | Pin TASK-102 immutable source contract | DERIVED |
| `manifest.sources.dated_count` | `int` | known-date registrations | 32548 | Reconciled count TASK-102; không chỉ training count2013 | DERIVED từ OBSERVED snapshot |
| `manifest.sources.undated_count` | `int` | undated registrations | 45 | Quarantine metadata run totals; không sum daily undated_count | DERIVED từ OBSERVED snapshot |
| `manifest.sources.observed_sha256` | `string` | SHA256hex | 2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c | Hash observed Parquet; khác hash synthetic output | DERIVED integrity |
| `manifest.sources.source_hashes` | `object` | raw source hash map | exactarchive/courses.csv vàarchive/studentRegistration.csv | Không parse VLE/studentInfo để dictionary; pin inputs | DERIVED integrity |
| `manifest.sources.source_hashes.{path}` | `string` | SHA256hex | 64lowercase hex; {path} là một trong2sourcepaths | SHA256 raw CSV bytes, không hash/student IDs | DERIVED integrity |
| `manifest.sources.task102_manifest_sha256` | `string` | SHA256hex | 0b6d1562a27d00856e93755cddb7b525c53309baa7e5ca0b183aacc707057769 | Pin reports/source-manifest.md | DERIVED integrity |
| `manifest.config_sha256` | `string` | SHA256hex | 64lowercase hex | SHA256 exact frozen simulation.yaml bytes;0024978d… | DERIVED integrity |
| `manifest.frozen_calibration_sha256` | `string` | SHA256hex | 64lowercase hex | Equal config.frozen_calibration.sha256;403548e1… | DERIVED integrity |
| `manifest.generator_sha256` | `string` | SHA256hex | 64lowercase hex | Hash src/data/simulate.py lúc generate;d258c890… | DERIVED integrity |
| `manifest.frozen_at` | `string` | ISO UTC actual timestamp | Equal config.frozen_calibration.frozen_at | Actual freeze time, không synthetic event publication date | DERIVED execution record |
| `manifest.runtime_versions` | `object` | environment versions | keys python,numpy,pandas,pyarrow | Pin runtime tạo output; không live/latest version claim | DERIVED |
| `manifest.runtime_versions.python` | `string` | version | 3.12.6 | Recorded generating environment; không tự install/change | DERIVED environment record |
| `manifest.runtime_versions.numpy` | `string` | version | 1.26.4 | Recorded generating environment; không tự install/change | DERIVED environment record |
| `manifest.runtime_versions.pandas` | `string` | version | 2.3.3 | Recorded generating environment; không tự install/change | DERIVED environment record |
| `manifest.runtime_versions.pyarrow` | `string` | version | 25.0.1 | Recorded generating environment; không tự install/change | DERIVED environment record |
| `manifest.feature_allowlist` | `array<string>` | feature field names | Equal config.feature_allowlist,8unique fields | Guard availability; không code/model feature implementation | ASSUMED |
| `manifest.diagnostic_only_fields` | `array<string>` | diagnostic field names | 7unique:expected_rate,noise_component,trend/weekday/semester/holiday/campaign_factor | Không đưa các latent/realized diagnostics vào predictive features | DERIVED feature policy |
| `manifest.domain_source` | `string` | metadata source tag | EXTERNAL_VERIFIED_PAPER_TABLE_1 | Source Table1 independent với simulated scenario_group | EXTERNAL_VERIFIED_PAPER_TABLE_1 |
| `manifest.mapping_version` | `string` | metadata version | OULAD_2017_TABLE_1 | Equal module_domain_mapping_version trong rows | DERIVED external metadata version |
| `manifest.field_provenance` | `object` | field-lineage map | keys đúng27synthetic columns | Stored coarse lineage labels, dictionary giải thích semantic chi tiết hơn nhưng không sửa file | DERIVED |
| `manifest.field_provenance.{column}` | `string` | stored lineage label | {column} đúng27columns; labels OBSERVED_CATALOG_CODE/EXTERNAL_VERIFIED_PAPER_TABLE_1/DERIVED_EXTERNAL_METADATA_VERSION/DERIVED_FROM_SYNTHETIC/SYNTHETIC_OR_ASSUMED_CONFIG | Pin label hiện có; nhãn coarse không biến published_domain thành synthetic hoặc course_code thành actual demand | DERIVED |
| `manifest.calendar_config` | `object` | calendar settings mirror | 8calendar fields đúng config | Snapshot calendar assumptions cho event manifest | ASSUMED |
| `manifest.calendar_config.schedule_known_at` | `string` | ISO UTC scenario timestamp | 2023-01-01T00:00:00+00:00 | Equal config.schedule_known_at; Assumed schedule publication time trước exported history; origin availability guard | ASSUMED |
| `manifest.calendar_config.term_start_month_days` | `array<string>` | MM-DD calendar anchors | ['02-01','10-01'] | Equal config.term_start_month_days; Ngày01 synthetic assumption; OU chỉ xác nhận thángB/J, không exact historical day | ASSUMED |
| `manifest.calendar_config.semester_duration_days` | `int` | days | 250; positive | Equal config.semester_duration_days; Synthetic term end=start+duration; không suy actual lifecycle hoặc demand window | ASSUMED |
| `manifest.calendar_config.semester_start_window` | `array<int>` | relative days around term start | [-14,7], length2 ordered inclusive | Equal config.semester_start_window; Khoảng tạo start_flag | ASSUMED |
| `manifest.calendar_config.semester_end_window` | `array<int>` | relative days around term end | [-7,7], length2 ordered inclusive | Equal config.semester_end_window; Khoảng tạo end_flag | ASSUMED |
| `manifest.calendar_config.holiday_month_days` | `array<string>` | MM-DD | ['01-01','05-01','12-25'] | Equal config.holiday_month_days; Scenario-only holiday dates, không OU calendar facts | ASSUMED |
| `manifest.calendar_config.campaign_month_days` | `array<string>` | MM-DD campaign starts | ['01-10','09-10'] | Equal config.campaign_month_days; Scenario-only campaign schedule, không inferred campaign records | ASSUMED |
| `manifest.calendar_config.campaign_duration_days` | `int` | days/campaign | 7; positive | Equal config.campaign_duration_days; Campaign flag true khi0≤date−start<duration | ASSUMED |
| `manifest.events` | `array<object>` | cohort event records | 63records,unique(course_code,cohort_start);21full/42partial | Extended synthetic start schedule; không registration rows | SYNTHETIC calendar + DERIVED diagnostics |
| `manifest.events[].course_code` | `string` | course label | AAA..GGG | Cohort belongs to course, observed catalog label reused | OBSERVED_CATALOG_CODE |
| `manifest.events[].cohort_start` | `string` | ISO synthetic date | Feb1/Oct1 trong extended start range; starts2023-10-01..2027-10-01 | Cohort/calendar start giả lập; không actual OULAD start | SYNTHETIC |
| `manifest.events[].semester_end` | `string` | ISO synthetic date | cohort_start+250days | Assumed course duration, khác profile_end | SYNTHETIC từ ASSUMED |
| `manifest.events[].profile_start` | `string` | ISO synthetic date | cohort_start−310days | Full empirical support start, có thể trước exported window | DERIVED từ SYNTHETIC calendar/prior |
| `manifest.events[].profile_end` | `string` | ISO synthetic date | cohort_start+167days | Full empirical support end, không term-end hoặc observed historical date | DERIVED từ SYNTHETIC calendar/prior |
| `manifest.events[].partial` | `bool` | export-boundary indicator | true/false;42true/21false | True nếu không toàn bộ support dates nằm trong2024..2026; không chỉ xét nonzero mass | DERIVED |
| `manifest.events[].base_volume` | `float` | expected signups/cohort | finite >0, equal frozen course volume | V trước seasonal/trend factors; không observed demand forecast | DERIVED từ OBSERVED2013 prior |
| `manifest.events[].full_expected_volume` | `float` | expected signups/cohort | finite ≥0 | Sum full relative-support contribution sau factors/Z, trước export clip | DERIVED từ SYNTHETIC |
| `manifest.events[].in_window_expected_volume` | `float` | expected signups/cohort within export | 0≤value≤full_expected_volume (numeric tolerance) | Sum contribution chỉ dates trong export; không renormalize partial lênfullV | DERIVED từ SYNTHETIC |
| `manifest.events[].seasonal_normalizer` | `float` | dimensionless | finite >0 | Z=ΣPMF×weekly×semester×holiday×campaign trên full support; không gồm trend | DERIVED từ ASSUMED factors/prior |
| `manifest.events[].known_at` | `string` | ISO UTC scenario timestamp | Equal config.schedule_known_at | Giả định lịch biết trước, không actual OU release time | ASSUMED |
| `manifest.events[].provenance` | `string` | event label | SYNTHETIC_CALENDAR_ASSUMED_NOT_HISTORICAL | Nhãn riêng calendar event | DERIVED metadata |
| `manifest.validation` | `object` | generator diagnostics | ablations/strength_sensitivity/per_course vàcohort summaries | Đã tính trongTASK-103, TASK-104 chỉ kiểm kiểu/coverage hiện trạng, không recompute ablation | DERIVED |
| `manifest.validation.ablations` | `array<object>` | effect ablation records | 7records:trend,weekly,semester_start,semester_end,holiday,campaign,noise | Mỗi record bỏ1effect, giữ frozen prior | DERIVED từ SYNTHETIC experiments |
| `manifest.validation.ablations[].effect` | `string` | effect name | 7names kể ởparent,unique | Noise so integer target; các effectkhác so expected_rate | DERIVED |
| `manifest.validation.ablations[].changed_rows` | `int` | course-day pairs | 0..7672; hiện >0 ởmọi effect | Count \|delta\|>1e-10; không independent observations | DERIVED |
| `manifest.validation.ablations[].l1_change` | `number` | signups (noise) hoặc expected signups (effects khác), summed course-days | finite ≥0 | Σabs(delta) giữa main vàablation; noiseJSON hiện int13531 nhưng semantic numeric metric | DERIVED từ SYNTHETIC |
| `manifest.validation.strength_sensitivity` | `array<object>` | scenario strength records | 2records strength0.5,2.0 | Scale deviation-from1 vàtrend slope; không retune/data-fit | DERIVED từ ASSUMED experiments |
| `manifest.validation.strength_sensitivity[].strength` | `float` | dimensionless | 0.5 hoặc2.0; JSON2.0 được ghi2.0 | Assumed effect strength | ASSUMED |
| `manifest.validation.strength_sensitivity[].sum_expected` | `float` | expected signups over export | finite ≥0 | Sum expected_rate trong scenario strength | DERIVED |
| `manifest.validation.strength_sensitivity[].l1_change` | `float` | expected signups, summed absolute delta | finite ≥0 | L1 difference vs main expected rates | DERIVED |
| `manifest.validation.strength_sensitivity[].nonnegative_integer` | `bool` | validation indicator | true trên cả2records | Check enrollments ≥0 trong generation; không prediction metric | DERIVED |
| `manifest.validation.fully_covered_cohort_count` | `int` | cohorts | 21 | Count event.partial=false, không forecast sample size | DERIVED |
| `manifest.validation.partial_cohort_count` | `int` | cohorts | 42 | Count event.partial=true | DERIVED |
| `manifest.validation.max_fully_covered_expected_volume_difference` | `float` | absolute fraction | finite ≥0; main≈0.11525223323907507≤config0.20 | Max abs(full_expected/base_volume−1) over full cohorts; expected not realized attribution | DERIVED |
| `manifest.validation.per_course` | `array<object>` | per-course summary | 7records unique AAA..GGG | Generator export totals/prior diagnostics, không independent model validation | DERIVED |
| `manifest.validation.per_course[].course_code` | `string` | course label | AAA..GGG | Lookup frozen parameters/course grouping | OBSERVED_CATALOG_CODE |
| `manifest.validation.per_course[].volume` | `float` | expected signups/cohort | finite >0,equal frozen course volume | Mean2013run totals orCCCpool | DERIVED từ OBSERVED2013 |
| `manifest.validation.per_course[].fallback` | `bool` | pooled-prior indicator | true chỉCCC | Mirror frozen prior.fallback | DERIVED |
| `manifest.validation.per_course[].profile_sum` | `float` | probability mass | finite ≈1 | Sum priorPMF, by-construction không external realism | DERIVED |
| `manifest.validation.per_course[].realized_total` | `int` | synthetic signups/exported course history | integer ≥0;total across7=62247 | Sum enrollments theo course, không observed totals | DERIVED từ SYNTHETIC |
| `manifest.validation.per_course[].expected_total` | `float` | expected signups/exported course history | finite >0 | Sum expected_rate theo course | DERIVED từ SYNTHETIC |
| `manifest.validation.per_course[].realized_vs_expected_fraction` | `float` | signed fraction | finite ≥−1; upper không fixed | realized_total/expected_total−1; không model error hoặc real accuracy | DERIVED từ SYNTHETIC |
| `manifest.limitations` | `string` | scope disclosure | simulation-internal mechanisms only; no model accuracy/external validity/causal effects | Nêu limitations của generator evidence; không loại trừ Q-004/Q-011 | DERIVED governance metadata |

## Pandas transport metadata

15field-path definitions; đây là serializer bookkeeping, không business columns/manifests cho features. Không diễn giải pandas timestamp metadata thành calendar thật.

| Name | Data type (JSON) | Unit | Valid range/domain | Generation logic/assumptions | Provenance |
|---|---|---|---|---|---|
| `pandas` | `object` | Parquet transport metadata | Library-owned serialization metadata | Không synthetic business column hoặc predictive feature | DERIVED serialization |
| `pandas.index_columns` | `array<string>` | index column names | [] | preserve_index=false nên không persist DataFrame index | DERIVED serialization |
| `pandas.column_indexes` | `array<object>` | column-index metadata | [] | Không MultiIndex column metadata ởartifact | DERIVED serialization |
| `pandas.columns` | `array<object>` | column serialization records | 27items theo schema order | Arrow/pandas type interchange bookkeeping | DERIVED serialization |
| `pandas.columns[].name` | `string` | column name | 27names đúngmain table | Tênbusiness field đang serialize | DERIVED serialization |
| `pandas.columns[].field_name` | `string` | Arrow field name | Equal name | TêncộtParquet | DERIVED serialization |
| `pandas.columns[].pandas_type` | `string` | pandas logical family | unicode/datetime/datetimetz/int64/float64/bool | Family từactual schema; không rename logical type | DERIVED serialization |
| `pandas.columns[].numpy_type` | `string` | pandas/numpy dtype string | string/datetime64[ns]/int64/float64/bool | Datetime timezone ởmetadata.timezone; Arrow double↔float64 | DERIVED serialization |
| `pandas.columns[].metadata` | `object\|null` | column transport options | null hoặcobject{timezone} | Timezone object chỉevent_known_at | DERIVED serialization |
| `pandas.columns[].metadata.timezone` | `string` | timezone | UTC | Chỉpresent khievent_known_at transport metadata làobject | DERIVED serialization |
| `pandas.attributes` | `object` | DataFrame attributes | {} | Emptytransport attrs, không appmanifest | DERIVED serialization |
| `pandas.creator` | `object` | serializer description | keys library,version | Pin serializer version | DERIVED serialization |
| `pandas.creator.library` | `string` | serializer library | pyarrow | Arrow writer | DERIVED serialization |
| `pandas.creator.version` | `string` | library version | 25.0.1 | Version tạigenerate, không latest recommendation | DERIVED serialization |
| `pandas.pandas_version` | `string` | library version | 2.3.3 | pandas version tạigenerate | DERIVED serialization |

## Predictive feature policy và integrity

**Cấm đưa expected_rate, noise_component, trend_factor, weekday_factor, semester_factor, holiday_factor, campaign_factor và realized future enrollments vào predictive features.** expected_rate là simulator latent intensity, không forecast biết trước; noise_component dùng realized future target. Diagnostic factors dù được tính từ knobs/calendar vẫn bị loại theo allowlist đã freeze. enrollments chỉ là target; nếu sau này tạo lag/rolling phải dùng actual đã biết tại origin và shift/known-history rules, không dùng future actual. TASK-104 không tạo features/model.

Allowlist hiện tại đúng8names: course_code,published_domain,date,time_index,semester_start_flag,semester_end_flag,holiday_flag,campaign_flag. event_known_at là availability guard, không tự thêm vào feature allowlist; flags chỉ được dùng nếu schedule_known_at≤origin. Freeze/seed/config/version/validation/hash/provenance records là bookkeeping, không model input mặc định.

Population boundary:observedTASK-102=32548dated+45undated quarantine, recorded-signup estimand khác true demandUNKNOWN; synthetic target mới không impute/assign dates cho45undated rows. Quarantine count lấy metadata/run totals, không sum daily undated_count lặp. Event full/in-window expected volumes là expectations, không realized cohort attribution.

Kiểm chứng **E-111/E-406**: equality/order27schema fields + Arrow dtype + semantic null/range/domain; coverage mọi application/config/transport paths bằng wildcard definitions, kiểm array members/types; metadata field_provenance keys đúng27; config/calendar/mapping/feature guard/freeze hashes đồng bộ. Không dùng proposed schema trong spec thay actual artifact. Kết quả thực chạy và trạng tháiTASK-104 tại [review](../specs/review-report.md#task-104--kết-quả-kiểm-tra). Tài liệu này hoàn tất dictionary artifact, không thay thế independent business/rubric/instructor approvals.

**STOP sau TASK-104; không TASK-105/EDA/modeling/deploy/commit/push.**

