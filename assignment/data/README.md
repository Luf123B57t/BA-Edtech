# Dữ liệu trong Git

| File | Rows | Vai trò |
|---|---:|---|
| `derived/observed-enrollment.parquet` | 5,951 | Recorded-known-date signups theo module/presentation/relative day; aggregate từ OULAD |
| `derived/synthetic-enrollment.parquet` | 7,672 | 7 modules × 1,096 ngày synthetic, 27 fields |
| `processed/observed-enrollment-clean.parquet` | 5,951 | Aggregate observed đã kiểm tra cleaning |
| `processed/synthetic-enrollment-clean.parquet` | 7,672 | Synthetic đã kiểm tra cleaning |
| `features/category-enrollment.parquet` | 2,192 | Series theo hai published-domain categories; feature builder tạo lag/rolling theo từng fold |

Không có ID sinh viên hoặc demographics trong các bảng này. 45 đăng ký không có ngày được giữ ở quarantine tổng hợp, không tự gán ngày. Zero observed là số recorded signups trong snapshot window theo A-009, không chứng minh true demand bằng zero.

`../docs/data-dictionary.md` mô tả fields; `../config/simulation.yaml` giữ assumptions/seed/calibration. File `raw-source-manifest.json` ghi hash của raw local để người tái lập kiểm tra, không chứa raw records. Raw không cần cho demo ở repo root nhưng cần cho các provenance guards của pipeline nghiên cứu.
