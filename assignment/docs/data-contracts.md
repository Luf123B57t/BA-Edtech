# TASK-102 — Observed OULAD data contract

Scope: `archive/studentRegistration.csv` + `archive/courses.csv` → [observed-enrollment.parquet](../data/derived/observed-enrollment.parquet) và [source manifest](../reports/source-manifest.md). AI implementation theo quyền user ngày2026-11-17; instructor approval chưa được cung cấp, không gán student authorship. Không thực hiện TASK-103.

## Source validation và join

- UTF-8 strict, comma CSV, exact header/order/width, không NUL. Parse/schema lỗi phải fail, không coercion/fallback/synthetic. Header registration: code_module, code_presentation, id_student, date_registration, date_unregistration; courses: code_module, code_presentation, module_presentation_length.
- Module là string3ký tự A–Z; presentation theo 20xxB/J. Student key là positive integer lexical không leading zero, giữ string trong memory; không xuất giá trị ID. Relative dates là signed Int64 hoặc blank-string null; length là positive Int64. Negative relative dates hợp lệ, không tạo Gregorian date.
- Registration composite key=(module,presentation,student); courses key=(module,presentation). Key null/duplicate bị reject, không tự drop. Join registration→courses M:1, mọi registration phải match và số row không tăng. Không join studentInfo/studentVle hoặc count deregistrations thành signups.
- `audit.py` tái đo schema/inventory/keys/join/dates của hai bảng, total/coverage/peak/gaps của từng run. Registration-after-length và unregister-before-register là diagnostic counters, không tự xóa; snapshot tests yêu cầu0 như P0A. Metrics5bảng còn lại/click duplicates/joins khác/entity overlap chỉ kế thừa P0A, không content-reaudit.

## Derived schema

Grain unique `(code_module,code_presentation,relative_day)`, sort module/presentation/day. Estimand **recorded_known_date_signups**, provenance DERIVED_FROM_OBSERVED, time_basis RELATIVE. Count distinct student-run records; uniqueness input làm group size tương đương distinct count. Không infer event tái đăng ký trong cùng run hoặc active enrollment stock.

| Field | Dtype | Unit / range | Logic / provenance |
|---|---|---|---|
| code_module | string | module code | OBSERVED code, giữ nguyên |
| code_presentation | string | run code | OBSERVED code, giữ run riêng |
| relative_day | int64 | ngày tương đối, âm hợp lệ | DERIVED full integer grid trong W_run; không actual calendar |
| recorded_known_date_signups | int64 | registrations/day, ≥0 | DERIVED count dated student-run rows; không row trong W→0 theo A-009 |
| observation_window_start | int64 | relative day | DERIVED min known registration day/run; thuộc tính window, không feature biết trước |
| observation_window_end | int64 | relative day | DERIVED max known registration day/run; retrospective support |
| missing_day_mask | bool | true/false | True khi no-record date trong W; sensitivity mask, không measured missing-demand indicator |
| unknown_mask_signups | nullable Int64 | count≥1 hoặc null | Giữ recorded counts ngày có row; null ở no-row dates, để so sample denominator khác zero-complete |
| undated_count | int64 | registrations/run, ≥0 | DERIVED quarantine total/run, lặp theo daily rows, **không cộng dọc ngày** |

W_run=[min_known_day,max_known_day] inclusive. Không tạo row ngoài W; lookup ngoài W/unknown run trả None (UNKNOWN/OUT_OF_WINDOW), không0. Run không có dated records không có W hoặc daily rows; undated total vẫn trong metadata/manifest. `lookup_count(..., unknown_mask=True)` trả None cho no-row dates trong W. Không suy true_enrollment_demand=0; estimand đó UNKNOWN vì snapshot coverage/selection và undated allocation không identifiable.

Metadata Parquet key `oulad_task102` chứa contract_version, estimand/time_basis/provenance, source_hashes của2inputs, zero_policy, coverage_assumption, observation_window từng run, field_provenance, true_enrollment_demand=UNKNOWN và **undated_quarantine** chỉ `(module,presentation,undated_count)` trên affected runs. Không lưu student IDs/rows/demographics trong Parquet hoặc quarantine. Reconcile quarantine bằng metadata, không sum cột undated_count lặp theo ngày.

Snapshot chuẩn theo [P0A](../specs/data-audit.md#coverage-per-run):32,593=32,548dated+45undated;22runs/7modules;5,951window days=3,291active+2,660no-record; sum target32,548. Mask sensitivity giữ3,291eligible days và cùng sum32,548;44.698370% là no-row share, không missing-demand rate. Không extrapolate zero ngoài W hoặc impute45dates. Peak114 giữ nguyên và flag REVIEW_DQ-009, không gán campaign cause. [FIX-01..06](../specs/spec.md#estimands-và-zero-policy) là acceptance fixtures.

Không thêm published_domain vào TASK-102: contract enriched/synthetic/domain metadata thuộc TASK-103; codes/run grain hiện tại không thay mapping Table1 đã đặc tả. Không tạo synthetic/calendar/EDA/model/API hoặc thực hiện calibration2013/2014 ở pipeline này.

## Chạy và kiểm chứng

Từ repository root, chỉ dùng pandas/pyarrow/pytest đã có; không install hoặc đổi contract sang CSV nếu thiếu engine. Thiếu pandas/pyarrow → dependency blocker, không tạo output thay thế. Output Parquet Snappy/2.6, no index, metadata JSON sorted; không random seed hoặc wall-clock field. Hai lần cùng input/code/environment phải byte-identical; không hứa identity qua engine versions khác nhau.

```sh
python3 -B -m src.data.aggregate --root .
python3 -B -m src.data.audit --root .
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -B -m pytest -q -p no:cacheprovider tests/test_audit_snapshots.py
```

Lệnh aggregate tạo đúng Parquet và source-manifest; audit chỉ in aggregate JSON hai nguồn (không ID values). Tests có FIX-01..06, snapshot schema/inventory/22run coverage đối chiếu P0A, invalid inputs, M:1/grain/window/count/mask, metadata/privacy, Parquet roundtrip, deterministic pipeline rerun. Session hash guard so8nguồn CSV/PDF trước/sau với P0A; các bảng ngoài scope chỉ đọc bytes cho SHA256, không parse rows. Integration tests tạo/rerun đúng hai output để kiểm determinism; fixture lỗi dùng dữ liệu giả trong temporary directory, không copy raw student records. Không pytest/bytecode cache trong repo.

Source manifest ghi raw2hashes, code2hashes, output hash, versions, quarantine aggregates và scope measured/inherited. Manifest không tự chứng nhận tests PASS; evidence thực chạy tại [review](../specs/review-report.md#task-102--kết-quả-thực-chạy). Upstream attribution/license và local mirror uncertainty trong manifest; public release/cloud/Git/academic submission approval vẫn riêng, không suy từ quyền tạo code của user.
