# TASK-301 — Local forecast API contract

Phạm vi [ADR-024](../specs/adr-024-task301-local-serving.md), G6_INTERNAL_APPROVED_FOR_TASK301. FastAPI phục vụ immutable saved ML forecast snapshots, không fit/predict/evaluate lại model. Category forecast là target đã aggregate từ7modules trước training, không tổng các module model chưa tồn tại. Không live OU demand/production/cloud/publication claim.

Chạy local: `python3 -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000`. Local OpenAPI `/docs`. Không cần package mới; dùng environment hiện có. Tests: `python3 -m pytest tests/test_api.py -q`; không chạy old model/evaluation suites.

## Routes và request

| Route | Behavior |
|---|---|
| GET /health/live |200 khi process sống,kể cả model chưa ready |
| GET /health/ready |200 sau startup integrity/catalog validation;503 khi thiếu/mismatch/changed input |
| GET /metadata |200 mapping7/7, model/data/generator/mapping versions và danh sách supported as_of/protocol/category snapshots;không targets/actuals |
| POST /forecast |ĐúngN daily point rows và weekly point sums từ artifact đúng as_of/category/protocol |

```json
{
  "scenario_id": "SIM_42_MAIN",
  "grouping": {"level": "published_domain", "code": "STEM"},
  "as_of": "2026-08-13",
  "horizon_days": 28,
  "interval_mode": "prefer_calibrated"
}
```

scenario_id mặc định SIM_42_MAIN;horizon_days mặc định28,strict integer1..56 (không bool,float,string);interval_mode mặc định prefer_calibrated. `as_of` bắt buộc: ISO YYYY-MM-DD (hiểu UTC end-of-day) hoặc timestamp UTC end-of-day23:59:59.999999[999]Z;không tự chuyển local timezone/cutoff. grouping.code chính xác STEM/Social Sciences. course-level request trả422 UNSUPPORTED_GROUPING;không map AAA thành Social Sciences forecast ngầm. Extra request fields (targets/features/expected_rate/noise/model params) bị reject422.

N<=28 dùng H28 prefix;29..56 dùng H56 prefix tại cùng origin. Không dùng H56 để âm thầm thay H28 thiếu snapshot,không ghép/shift/extend paths. As-of chỉ những origins có saved snapshot và recipe freeze<=origin;thiếu đúng snapshot409 INSUFFICIENT_POINT_HISTORY. Requested as_of phải bằng training cutoff;không backdate model hoặc chọn snapshot tương lai. GET /metadata liệt kê availability thực tế. Đây là local artifact-backed service; arbitrary/current-date forecasting cần artifact hợp lệ qua task/approval riêng.

Optional `expected_model_version`, `expected_data_version`, `expected_mapping_version`:mismatch409 VERSION_MISMATCH. model_version định danh fixed ML recipe+protocol+origin+point digest;data_version=category feature SHA256;mappingversion OULAD_2017_TABLE_1. Valid `X-Request-ID` (ASCII letters/digits/._-,1..64) echo trong response/header;thiếu/invalid dùng generated transport ID. Với cùng input+versions, scientific response deterministic;generated request_id được loại khi so payload khoa học.

## Success200 và uncertainty

Response có scenario_id/grouping/as_of/horizon_days/protocol/model_version/model_recipe_sha256/data_version/generator_version/module_domain_mapping_version/training_cutoff/time_basis/provenance/interval_status/interval_level/interval_target_level/interval_method/calibration_evidence/warnings/predictions/weekly_predictions/request_id. Provenance phân biệt SYNTHETIC target, DERIVED category/ML forecast, ASSUMED calendar/90%target và EXTERNAL_VERIFIED_PAPER_TABLE_1 mapping source;không gán mapping cho courses.csv. Units daily registrations/category/day,weekly registrations/category/covered_window.

Daily items `{date,horizon_day,point,lower,upper,interval_status,interval_level,interval_method,calibration_evidence}` đúngN unique increasing dates as_of+1..N;point finite>=0 float,không rounding. Supported bounds integer>=0,lower<=point<=upper. Weekly items gồm7day origin-relative blocks,`covered_days,partial,point_sum` và bounds/status tương ứng. Complete7days dùng aggregate-week residual quantile;partial week null bounds/UNAVAILABLE,không sum marginal bounds/prorate staffing.

| State | Default prefer_calibrated | Strict require_calibrated |
|---|---|---|
| CALIBRATED |200,bounds+level0.9 chỉ khi mọi A025 evidence đủ |200 chỉ khi tất cả requested daily days đủ;actual data hiện không đạt |
| EXPLORATORY |200,computed bounds,level=null,target0.9 chỉ ASSUMED,warning EXPLORATORY_NOT_CALIBRATED |409 INSUFFICIENT_CALIBRATION |
| UNAVAILABLE |200,lower/upper/method/level=null,warning INTERVAL_UNAVAILABLE |409 INSUFFICIENT_CALIBRATION |

Mixed daily support: per-item statuses/bounds;header worst-case UNAVAILABLE>EXPLORATORY>CALIBRATED. Strict xét mọi requested daily day;weekly diagnostics không thay daily gate. Headerlevel chỉ có khi mọi daily day CALIBRATED. Actual production band builder không assert independence/credibleCI nên không tạo CALIBRATED. API-01 dùng controlled eligible fixture riêng trong tests,không giả certificate cho actual data.

Frozen TASK207 absolute aggregate error policy;only non-test residuals with origin+H<=requested_origin,>=2 usable residuals cho exploratory;không test residuals/diagnostic errors/final-test metrics. Metadata n_raw/candidate_origin_blocks/n_effective+reason/represented_course_count/aggregate_scope/model/data/recipe versions và heldoutCI limitations rõ. H28maxK18/neff≈4.389..16.827,H56maxK7/neffUNKNOWN;coverage_ci_status NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS. No guaranteed90% coverage. Point availability độc lập interval availability.

## Error contract và health

| HTTP | error_code | Cause |
|---:|---|---|
|422|INVALID_REQUEST|Malformed JSON/date/time/horizon/scenario/mode/extra fields |
|422|UNSUPPORTED_GROUPING|course/SIM_CAT/unknown published domain |
|409|INSUFFICIENT_POINT_HISTORY|No eligible exact-origin/protocol snapshot;selection freeze>as_of |
|409|VERSION_MISMATCH|Requested expected version differs |
|409|INSUFFICIENT_CALIBRATION|Strict opt-in và ít nhất một daily band chưa CALIBRATED |
|503|MODEL_UNAVAILABLE|Missing/unverified/corrupt serving artifacts or startup failure |
|503|SOURCE_INTEGRITY_CHANGED|Serving input stat fingerprint changed after validated startup |

Error body `{error_code,message,request_id,provenance,details}`;không raw exceptions/paths/student IDs/secrets/invalid user values echo. Internal failure503 sanitized. Liveness không phụ thuộc readiness. Startup pins original frozen recipe/context/source/input hashes và schema/identity/mapping before readiness;requests dùng immutable in-memory catalog+deep-copy responses và stat checks. Không target Parquet/CSV đọc khi forecast,không request-time model.fit/model.predict/scoring. Catalog chỉ selectedML,không rank/chọn lại theo final outcomes.

## Evidence

[G6 closure](../reports/task301-checks/g6-closure.json),[serving manifest](../reports/task301-checks/serving-manifest.json). E301/API01..07,E010 warmed p95<2s(single concurrency/local demo/A021),E215 và protected SHA evidence được ghi theo thực chạy trong task registry/review/verification;không suy technical local PASS thành production/submission hoặc fullM3/G6 approval.
