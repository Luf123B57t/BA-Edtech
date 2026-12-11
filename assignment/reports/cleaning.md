# TASK-106 — Data cleaning / reconciliation

**Technical cleaning PASS — STOP_AFTER_TASK_106.** AI-assisted nội bộ theo [prompt](../CODEX_TASK106_DATA_CLEANING_PROMPT.md); không instructor consent/student-authored/submission approval.
TASK-105 giữ DONE/ACCEPTED_WITH_LIMITATIONS. TASK-107 TODO; không post-cleaning EDA hoặc sửa notebook/figures.
Q-004/Q-011/G4 PENDING; cloud/publication DEFERRED.

## Nguồn và thay đổi thực tế

Chỉ đọc hai frozen Parquet; không raw/student-level/VLE/demographic scan, không generator/calibration/2014 retune.
Cả hai inputs hợp lệ: **no-op về nội dung**; exact duplicates0, conflicting keys0, không null/value/label sửa.
Hai cleaned outputs riêng giữ **9/27 columns và Arrow types/order**; thêm metadata key `oulad_task106`, không thêm cột QA.
Metadata gốc `oulad_task102`/`oulad_task103`/`pandas` giữ bytes; không gán `clean` thành observed true demand.
Output file hashes khác input vì thêm metadata và serialization, không phải dữ liệu thay đổi.

## E-121…E-125

| Evidence / FR | Status | Evidence và giới hạn |
|---|---|---|
| E-121 / FR-023 | PASS — runtime invariants | Relative W/zero/mask/45quarantine giữ nguyên; FIX-01..06 trong focused tests, kết quả suite tại review-report |
| E-122 / FR-024 | PASS | Exact dedup policy + key-collision fail; actual0duplicates;M:1/count conservation |
| E-123 / FR-025 | PASS kỹ thuật | Mapping7/7 Table1/source/version;không mergeB/J/đổi labels;Q-004rubric PENDING |
| E-124 / FR-026 | PASS — dispositions | Đủ9DQ cóevidence/action/effect/limitation/status;không giả sửaVLE/auxiliary/overlap |
| E-125 / FR-027 | PASS — cleaning reconciliation component | Before/after/grain/schema/content/metadata roundtrip;fullAC-FR-027post-cleanEDA/plotdelta NOT_RUN — TASK-107 |

Các PASS là invariant/roundtrip của pipeline, **không tự chứng nhận pytest**. Actual focused test command/count/result tại [review](../specs/review-report.md#task-106--evidence-thực-chạy).
FR-027 toàn bộ vẫn PLANNED chờ TASK-107; technical TASK-106 không đòi tự chạy task kế tiếp.

## Before / after — toàn bảng

| dataset | metric | before | after |
|---|---|---|---|
| observed | rows | 5951 | 5951 |
| observed | columns | 9 | 9 |
| observed | unique_keys | 5951 | 5951 |
| observed | full_duplicate_excess | 0 | 0 |
| observed | key_duplicate_excess | 0 | 0 |
| observed | target_sum | 32548 | 32548 |
| observed | target_zero_rows | 2660 | 2660 |
| synthetic | rows | 7672 | 7672 |
| synthetic | columns | 27 | 27 |
| synthetic | unique_keys | 7672 | 7672 |
| synthetic | full_duplicate_excess | 0 | 0 |
| synthetic | key_duplicate_excess | 0 | 0 |
| synthetic | target_sum | 62247 | 62247 |
| synthetic | target_zero_rows | 2111 | 2111 |

Observed:22runs,5951Wdays=3291active+2660recorded-zero;sum32548dated+45run-levelquarantine=32593.
W run coverage không thiếu row; outsideW=UNKNOWN/OUT_OF_WINDOW, không zero-fill. No-row share2660/5951=44.698370%, không measured missing-demand rate.
Unknown-mask có3291eligible và cùngsum32548;zero-complete có5951eligible;không impute45dates.
Synthetic:7672rows=7courses×1096dates,2024-01-01..2026-12-31;no gaps,same62247target,2111zero course-days.
scenario_group NULL7672 làhợp lệ,unknown_mask NULL2660 cóýnghĩa;không globaldrop/impute.

### Nulls theo ý nghĩa

| dataset | field | before_nulls | after_nulls | policy |
|---|---|---|---|---|
| observed | code_module | 0 | 0 | REQUIRED_NON_NULL |
| observed | code_presentation | 0 | 0 | REQUIRED_NON_NULL |
| observed | relative_day | 0 | 0 | REQUIRED_NON_NULL |
| observed | recorded_known_date_signups | 0 | 0 | REQUIRED_NON_NULL |
| observed | observation_window_start | 0 | 0 | REQUIRED_NON_NULL |
| observed | observation_window_end | 0 | 0 | REQUIRED_NON_NULL |
| observed | missing_day_mask | 0 | 0 | REQUIRED_NON_NULL |
| observed | unknown_mask_signups | 2660 | 2660 | VALID_NULL |
| observed | undated_count | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | scenario_id | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | series_id | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | course_code | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | date | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | time_index | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | enrollments | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | coverage_status | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | scenario_group | 7672 | 7672 | VALID_NULL |
| synthetic | event_known_at | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | provenance | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | calibration_partition | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | generator_version | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | seed | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | trend_factor | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | weekday_factor | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | semester_factor | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | holiday_factor | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | campaign_factor | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | expected_rate | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | noise_component | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | semester_start_flag | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | semester_end_flag | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | holiday_flag | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | campaign_flag | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | published_domain | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | published_domain_source | 0 | 0 | REQUIRED_NON_NULL |
| synthetic | module_domain_mapping_version | 0 | 0 | REQUIRED_NON_NULL |

### Course / domain conservation

| dataset | dimension | label | before_sum | after_sum |
|---|---|---|---|---|
| observed | by_course | AAA | 748 | 748 |
| observed | by_course | BBB | 7900 | 7900 |
| observed | by_course | CCC | 4426 | 4426 |
| observed | by_course | DDD | 6257 | 6257 |
| observed | by_course | EEE | 2932 | 2932 |
| observed | by_course | FFF | 7751 | 7751 |
| observed | by_course | GGG | 2534 | 2534 |
| observed | by_domain | STEM | 21366 | 21366 |
| observed | by_domain | Social Sciences | 11182 | 11182 |
| synthetic | by_course | AAA | 2548 | 2548 |
| synthetic | by_course | BBB | 13157 | 13157 |
| synthetic | by_course | CCC | 9788 | 9788 |
| synthetic | by_course | DDD | 10716 | 10716 |
| synthetic | by_course | EEE | 7090 | 7090 |
| synthetic | by_course | FFF | 12720 | 12720 |
| synthetic | by_course | GGG | 6228 | 6228 |
| synthetic | by_domain | STEM | 40314 | 40314 |
| synthetic | by_domain | Social Sciences | 21933 | 21933 |

Domain chỉ enrichment tạm để validate/report, không thêm field vào observedoutput. M:1mapping7/7 từ [Table1metadata](../docs/metadata/module-domain.md).
Không SIM_CAT thay published_domain;B/J/presentation labels giữ nguyên.

### Từng run: W, masks và quarantine

| run | rows_before | rows_after | dated_before | dated_after | W_before | W_after | active_before_after | zero_before_after | masked_null_before_after | undated_run_before_after |
|---|---|---|---|---|---|---|---|---|---|---|
| AAA/2013J | 247 | 247 | 383 | 383 | [-198, 48] | [-198, 48] | [127, 127] | [120, 120] | [120, 120] | [0, 0] |
| AAA/2014J | 167 | 167 | 365 | 365 | [-156, 10] | [-156, 10] | [109, 109] | [58, 58] | [58, 58] | [0, 0] |
| BBB/2013B | 346 | 346 | 1766 | 1766 | [-276, 69] | [-276, 69] | [164, 164] | [182, 182] | [182, 182] | [1, 1] |
| BBB/2013J | 231 | 231 | 2235 | 2235 | [-198, 32] | [-198, 32] | [172, 172] | [59, 59] | [59, 59] | [2, 2] |
| BBB/2014B | 404 | 404 | 1608 | 1608 | [-322, 81] | [-322, 81] | [185, 185] | [219, 219] | [219, 219] | [5, 5] |
| BBB/2014J | 208 | 208 | 2291 | 2291 | [-163, 44] | [-163, 44] | [136, 136] | [72, 72] | [72, 72] | [1, 1] |
| CCC/2014B | 325 | 325 | 1931 | 1931 | [-312, 12] | [-312, 12] | [228, 228] | [97, 97] | [97, 97] | [5, 5] |
| CCC/2014J | 194 | 194 | 2495 | 2495 | [-156, 37] | [-156, 37] | [134, 134] | [60, 60] | [60, 60] | [3, 3] |
| DDD/2013B | 478 | 478 | 1299 | 1299 | [-310, 167] | [-310, 167] | [181, 181] | [297, 297] | [297, 297] | [4, 4] |
| DDD/2013J | 307 | 307 | 1933 | 1933 | [-205, 101] | [-205, 101] | [171, 171] | [136, 136] | [136, 136] | [5, 5] |
| DDD/2014B | 387 | 387 | 1225 | 1225 | [-304, 82] | [-304, 82] | [164, 164] | [223, 223] | [223, 223] | [3, 3] |
| DDD/2014J | 177 | 177 | 1800 | 1800 | [-163, 13] | [-163, 13] | [131, 131] | [46, 46] | [46, 46] | [3, 3] |
| EEE/2013J | 213 | 213 | 1050 | 1050 | [-195, 17] | [-195, 17] | [152, 152] | [61, 61] | [61, 61] | [2, 2] |
| EEE/2014B | 288 | 288 | 694 | 694 | [-275, 12] | [-275, 12] | [140, 140] | [148, 148] | [148, 148] | [0, 0] |
| EEE/2014J | 240 | 240 | 1188 | 1188 | [-156, 83] | [-156, 83] | [125, 125] | [115, 115] | [115, 115] | [0, 0] |
| FFF/2013B | 323 | 323 | 1611 | 1611 | [-305, 17] | [-305, 17] | [164, 164] | [159, 159] | [159, 159] | [3, 3] |
| FFF/2013J | 212 | 212 | 2282 | 2282 | [-198, 13] | [-198, 13] | [163, 163] | [49, 49] | [49, 49] | [1, 1] |
| FFF/2014B | 346 | 346 | 1495 | 1495 | [-305, 40] | [-305, 40] | [175, 175] | [171, 171] | [171, 171] | [5, 5] |
| FFF/2014J | 267 | 267 | 2363 | 2363 | [-156, 110] | [-156, 110] | [130, 130] | [137, 137] | [137, 137] | [2, 2] |
| GGG/2013J | 194 | 194 | 952 | 952 | [-190, 3] | [-190, 3] | [123, 123] | [71, 71] | [71, 71] | [0, 0] |
| GGG/2014B | 221 | 221 | 833 | 833 | [-214, 6] | [-214, 6] | [103, 103] | [118, 118] | [118, 118] | [0, 0] |
| GGG/2014J | 176 | 176 | 749 | 749 | [-156, 19] | [-156, 19] | [114, 114] | [62, 62] | [62, 62] | [0, 0] |

Run-levelundated column lặp daily:chỉ đọcmetadata/runquarantine,không cộng cột theo5951rows.
Negative datedsum32312 giữnguyên;relative range[-322,167]. Không exacthistoricstart_date suyra từ offsets.

## Rule và DQ dispositions

Exact full-row duplicate được drop chỉ khi mọi field/null giống nhau;target delta giải thích bằng exact copies.
Sau dedup nếu businesskey collision còn lại → ContractError(FAIL/QUARANTINE), không chọnrow/cộngtarget;không xuất artifactlỗi.
Unknown/conflicting mapping/schema,synthetic gap/null/negative/noninteger target → fail;không sửa bằng guessing.
Không học cleaningthreshold bằng2014/futuretargets;không dùng diagnosticfactors/noise/expected_rate làmfeatures.

| id | evidence | action | effect | status | limitation |
|---|---|---|---|---|---|
| DQ-001 | P0A:45 undated; observed quarantine metadata rechecked | KEEP_RUN_QUARANTINE_NO_DATE_IMPUTATION | 0 timed rows added or removed | QUARANTINED | 45 dates remain unknown, no allocation |
| DQ-002 | INHERITED_P0A:787170 VLE exact duplicates;2195960 business excess;NOT_RESCANNED | EXCLUDE_VLE_FROM_ENROLLMENT | No VLE repair or target join | OUT_OF_SCOPE/DEFERRED | Click grain needs separate task if requested |
| DQ-003 | Relative date/window metadata rechecked; exact historic dates unavailable | KEEP_RELATIVE_TIME | No calendar conversion | RETAINED_LIMITATION | No historic weekdays/holidays identifiable |
| DQ-004 | 7/7 Table1 mapping verified locally; missing CSV categories inherited from P0A | VERIFY_EXTERNAL_DOMAIN_ONLY | M:1; no observed category column added | PENDING_Q004 | Rubric equivalence pending; campaigns/capacity still assumed |
| DQ-005 | 22 windows;3291active+2660recorded-zero;zero/mask counters rechecked | KEEP_A009_AND_UNKNOWN_MASK | No zero outside W or missing-day interpolation | PRESERVED_SENSITIVITY | 44.698370% no-row share is not missing-demand rate |
| DQ-006 | INHERITED_P0A auxiliary nulls:Exam11,score173,VLEweeks5243each,imd1111;NOT_RESCANNED | NO_AUXILIARY_GLOBAL_DROP_OR_IMPUTATION | No auxiliary/student rows processed | OUT_OF_SCOPE/DEFERRED | Per-field policy needed only if later authorized |
| DQ-007 | INHERITED_P0A:imd_band10-20 label inconsistency;NOT_RESCANNED | NO_DEMOGRAPHIC_NORMALIZATION | No demographic processing | OUT_OF_SCOPE/DEFERRED | Explicit mapping/privacy review required if used |
| DQ-008 | INHERITED_P0A:1801 shared2013/2014;3538 multi-run students;NOT_RESCANNED | DEFER_ENTITY_OVERLAP_TO_TASK202 | No IDs/features/independence claim | DEFERRED_TASK202 | Chronological split is not entity-independent proof |
| DQ-009 | Rechecked FFF/2014B relative_day=-22,count114;negative dated sum32312 | RETAIN_PEAK_AND_VALID_NEGATIVES | No deletion/capping/winsorization | REVIEW_REQUIRED | Observed cause UNKNOWN; EDA flags inherited, no causal campaign claim |

DQ-009 cụthể: **FFF/2014B,relative_day=-22,count114 giữnguyên,REVIEW_REQUIRED,causeUNKNOWN**.
428observed/211synthetic flags và threshold9.8956 của peak là **INHERITED_TASK105**, không rerun detector/EDA hoặc tự coi anomalies làerrors.
DQ-002/006/007/008 chỉ inheritedP0A,không content-rescan hoặcclaim đã sửa. Q-004categoryrubric/Q-011business/G4 chưa ký.

## Schema / lineage / reproducibility

| dataset | input_path | input_sha256 | output_path | output_sha256 |
|---|---|---|---|---|
| observed | data/derived/observed-enrollment.parquet | 2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c | data/processed/observed-enrollment-clean.parquet | d645ee849b9b11ec4691e1d49d83f7e354dad51749b8b4682446972aceec521d |
| synthetic | data/derived/synthetic-enrollment.parquet | e719f15b07eb432f4bd329c061f733e2051f5e87b136b75429500cc38262c6f0 | data/processed/synthetic-enrollment-clean.parquet | 9f56ee6ce4e0cc39ae0c276ad304c89be89c5c2b2a59a848dac1cab331a724e6 |

Clean metadata gồm:clean_version=TASK106-v1,dataset,lineage(inputpath/inputSHA256/cleanerSHA256/configSHA256/mappingSHA256),
rulelist,9DQdispositions,before/after audit,executionmethod vàruntimeversions. Cácfieldbổsung thuộcmetadataoutputmới,không đổi27columncontract/dictionaryfreeze.
Original observedquarantine/window/provenance vàsyntheticevents/freeze/featurepolicyđược giữ.
cleanerSHA256=b8d8927858f12fe29fd132310437de248862e3b30bf86d7bafaa906f9b7ea61f;configSHA256=0024978d06d977e11fd540103aa68defd7f7f52609ec374509c0c3e1323c6b27;mappingSHA256=073cf3aeda534b7e45588d6832b8157d8e9bc22767bca3ba96333ae80117ad14.

Từprojectroot,packages hiệncó,không install/network:

```sh
python3 -B -m src.data.clean --root .
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -B -m pytest -q -p no:cacheprovider tests/test_clean.py
```

Focused integration fixture chạy pipeline để xuất đúng2Parquet+report;không cần chạyCLI riêng thêm khioutputs/testsđãPASS.
Determinism bytes trên cùngruntime;idempotence trênnội dung. Không hứa byteidentity quaengineversions.
Report không tự nhận testsPASS;suite evidence/hashes protected cuối tạireview-report.
Không Git/cloud/deploy/publish hoặcpostcleaningEDA. **STOP_AFTER_TASK_106.**
