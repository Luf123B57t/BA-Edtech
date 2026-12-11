# TASK-102 — Source manifest

Artifact do AI tạo theo quyền user ngày2026-11-17; không phải instructor approval hoặc student-authored claim.

## Inputs và SHA256

| Source | SHA256 |
|---|---|
| archive/courses.csv | 4f16eee7454b15e109b0a21a0e43be820e6846ed6f9301bb7feb5ab5ad737a75 |
| archive/studentRegistration.csv | 0d32676285372aaf2e7a80304e5b274b4fba24313e2ca4c04317225e1ec90170 |

Nội dung chỉ audit hai bảng trên; không đọc studentInfo/studentVle để tính signup. Hashes cũ của các bảng khác/PDF ở [P0A manifest](../specs/data-audit.md#inventory-và-integrity); kiểm bảo toàn8nguồn qua tests, không re-audit VLE rows.

## Artifact và reconciliation

- Input registrations=32593; dated=32548; undated=45.
- Output daily rows=5951; sum recorded_known_date_signups=32548; active days=3291; no-record days=2660.
- Join rows=32593; orphans=0; duplicate composite keys=0; negative dates=32312, day0=2, positive=234.
- Peak daily=114: diagnostic flag REVIEW_DQ-009, chưa kết luận lỗi/campaign; không drop hoặc cap.
- [Parquet](../data/derived/observed-enrollment.parquet): SHA256=2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c.
- Metadata key=oulad_task102: relative time, W_run, A-009 zero policy/coverage assumption, per-run quarantine, field lineage và2source hashes. Zero trong W chỉ là recorded signups; true demand UNKNOWN. No student IDs/demographics/rows hoặc actual calendar.

## Quarantine tổng hợp — không gán ngày

| Module | Presentation | Undated registrations |
|---|---|---:|
| BBB | 2013B | 1 |
| BBB | 2013J | 2 |
| BBB | 2014B | 5 |
| BBB | 2014J | 1 |
| CCC | 2014B | 5 |
| CCC | 2014J | 3 |
| DDD | 2013B | 4 |
| DDD | 2013J | 5 |
| DDD | 2014B | 3 |
| DDD | 2014J | 3 |
| EEE | 2013J | 2 |
| FFF | 2013B | 3 |
| FFF | 2013J | 1 |
| FFF | 2014B | 5 |
| FFF | 2014J | 2 |

Tổng quarantine=45. undated_count lặp theo ngày trong Parquet là thuộc tính run, không cộng dọc daily rows.

## Code và environment

| Source code | SHA256 |
|---|---|
| src/data/audit.py | 077fda76ccc68517c0ec79e26274491700c53f8a4b5cb7b6ac4e05945f638777 |
| src/data/aggregate.py | c60017e97163fad9890e8ce656f15a691041d25ea10e2a84ea37f2303e534075 |

Python=3.12.6; pandas=2.3.3; pyarrow=25.0.1. Không có random/synthetic hoặc wall-clock field trong output; deterministic với cùng input/code/environment.

## Phạm vi evidence

Đã đo lại registration/courses schemas, key uniqueness, registration→courses M:1, dates/counts và22run windows/coverage. Các metrics studentVle duplicate/clicks, profiles5bảng còn lại, joins khác và cross-year student overlap chỉ kế thừa P0A, không tái đo.

Tests/runtime evidence riêng tại [review TASK-102](../specs/review-report.md#task-102--kết-quả-thực-chạy). Manifest do pipeline tạo không tự chứng nhận tests PASS.

Nguồn attribution: Kuzilek, Hlosta & Zdrahal(2017), [OULAD paper](https://doi.org/10.1038/sdata.2017.171), [UCI dataset](https://doi.org/10.24432/C5KK69), [CC BY4.0](https://creativecommons.org/licenses/by/4.0/). License upstream đã verify ở P0A/spec; local mirror/version identity chưa verified. Change notice: aggregate relative-day counts, zero-complete dưới A-009 và quarantine aggregate; không sửa raw. Privacy/publication/GitHub/cloud chưa được phê duyệt.
