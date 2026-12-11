# P0A — Báo cáo data audit OULAD

Ngày thực hiện: 2026-11-16 (Asia/Ho_Chi_Minh). Trạng thái **AUDIT_EXECUTED** ngày2026-11-16; semantic/interpretation revision2026-11-17 theo independent review, không sửa số liệu đo. G1 đã APPROVED_FOR_M1_PLANNING theo ADR-019; TASK-101 chỉ kế thừa số liệu audit, không content-reaudit. Nguồn đối chiếu: [PDF gốc](<../EdTech_Enrollment_Forecasting_Project_Announcement (1).pdf>) và [requirement register](00-understanding.md#requirement-register).

## Phạm vi và phương pháp

- Discovery đệ quy toàn workspace, suffix không phân biệt hoa/thường CSV/TSV/Parquet: đúng 7 CSV, một bộ tại `archive/`; không thấy copy khác, TSV/Parquet, README, config, license hay OULAD dictionary. Cây hiện tại sâu tối đa 2 tầng; không di chuyển dữ liệu.
- `pwd` = `/Users/minhdt/Desktop/Project BA`. `git status --short` trả “not a git repository”; không có Git baseline, không chạy git init/add/commit/push. Ban đầu chỉ prompt, PDF, 7 CSV và .DS_Store.
- Tất cả phép kiểm bảng dưới đây là **FULL_SCAN** trên mọi hàng, không sampling: strict UTF-8 decode; `csv.reader(strict=True)` đếm data rows/chiều rộng; SHA-256 streaming 4 MiB; profile pandas chunks 200000 (`dtype=str, keep_default_na=False`); numeric conversion cho trường numeric; distinct toàn cột, blank-string null; domain category đầy đủ. Không coercion code_module/code_presentation sang số. Kiểm NUL byte toàn file.
- Các bảng nhỏ được giữ để đối chiếu keys; studentVle đọc chunk, exact/full-row uniqueness qua SQLite **:memory:** với primary key 6 cột (module,presentation,student,site,date,sum_click), không disk spill (`temp_store=MEMORY`). Đếm business key bằng GROUP BY 5 cột bỏ sum_click. Không load nguyên CSV lớn vào DataFrame. RAM cho exact index tăng theo unique rows; peak RAM **NOT_CHECKED**, không claim bounded constant memory.
- Full audit hoàn tất 145.01 giây. Không lưu script, notebook, cache, dataset hoặc hình render ra đĩa. Một lượt đầu dừng trước scan studentVle vì thứ tự parent lookup `KeyError: vle`; sửa thứ tự đọc parent trước, chạy lại thành công. Đây là lỗi orchestration, không phải parse lỗi dataset; không có 3 lỗi cùng nguyên nhân. Lệnh `ps` không được sandbox cho phép; không escalation, không ảnh hưởng kết quả scan.
- PDF đọc bằng macOS PDFKit trực tiếp và render cả 4 trang trong memory; đã kiểm bảng trên trang 1–4. Audit2026-11-16 không dùng network, không cài package; revision2026-11-17 chỉ đọc web metadata/license theo prompt mới, không tải CSV/archive. Pandas/SQLite/PDFKit có sẵn; pypdf/fitz/pdftotext không có. Warning Arrow sysctl cache-size và macOS CFMessagePort không ảnh hưởng đọc/đếm/render.
- Không in bản ghi hay liên kết student-level; chỉ số tổng hợp/domain cột. ID min/max dưới đây là extrema tổng hợp phục vụ audit, không row mẫu. Không phân tích nhân khẩu ngoài schema/null/domain bắt buộc.

## Inventory và integrity

Tổng CSV: **10,900,970 data rows**, **464,367,129 byte**. Mỗi file format CSV, delimiter comma, UTF-8-decodable strict (không thể phân biệt unique encoding gốc khi nội dung ASCII-compatible), READ_OK. Counts không gồm header.

| File relative | Byte | Rows exact | Columns | Mode | Read |
|---|---:|---:|---:|---|---|
| `archive/assessments.csv` | 8200 | 206 | 6 | FULL_SCAN | READ_OK |
| `archive/courses.csv` | 526 | 22 | 3 | FULL_SCAN | READ_OK |
| `archive/studentAssessment.csv` | 5690310 | 173912 | 5 | FULL_SCAN | READ_OK |
| `archive/studentInfo.csv` | 3461652 | 32593 | 12 | FULL_SCAN | READ_OK |
| `archive/studentRegistration.csv` | 1109984 | 32593 | 5 | FULL_SCAN | READ_OK |
| `archive/vle.csv` | 260126 | 6364 | 6 | FULL_SCAN | READ_OK |
| `archive/studentVle.csv` | 453836331 | 10655280 | 6 | FULL_SCAN | READ_OK |

| Source | SHA-256 (FULL_SCAN) |
|---|---|
| `archive/assessments.csv` | `8cc738fb88ad760571d6f2a23059bfee0ffcae3bcd830514c9cbd5c6d5a046f1` |
| `archive/courses.csv` | `4f16eee7454b15e109b0a21a0e43be820e6846ed6f9301bb7feb5ab5ad737a75` |
| `archive/studentAssessment.csv` | `fd5320786328d05af841ee7dd4b5871b9dada3b9fe9d6a3642b2f42635510a6e` |
| `archive/studentInfo.csv` | `7e6f3e474a5eee00639d2a414a6c7e928745823c2d2c2563ca1780145f99b0d6` |
| `archive/studentRegistration.csv` | `0d32676285372aaf2e7a80304e5b274b4fba24313e2ca4c04317225e1ec90170` |
| `archive/vle.csv` | `d1b28303dea802ad87b4484e1196e878e06824850b9a4fe8aa34693439fe87e9` |
| `archive/studentVle.csv` | `52668253d876c5becbcb72185977152700cecab2942aca807fecc3dd54b937f0` |
| PDF, 177727 byte, 4 trang | `2532aa88f3a781a79db684a7cf672d33d08c98fcf892538b77c27d0802f164f5` |

| Phép kiểm | Kết quả đo | Scope |
|---|---|---|
| Empty file / duplicate header / wrong-width record / UTF-8 decode / CSV parse | 0 file trống; 0 duplicate header; 0 wrong-width; 0 decode/parse lỗi | FULL_SCAN, 7 CSV |
| NUL-byte / invalid numeric lexeme ở numeric columns | 0 / 0 | FULL_SCAN |
| Case/schema consistency | Header đúng như mỗi bảng bên dưới; code domains nhất quán cả 7 bảng; không alias/case conflict quan sát được | FULL_SCAN |
| Null encoding | Blank string được tính null; không sentinel NA/NULL trong domain category quan sát; numeric nonblank parse thành công | FULL_SCAN |
| ID lexical type | Các ID non-null integer lexical; mã module/presentation là string; không cast mất ký tự | FULL_SCAN |
| License, nguồn tải chính xác/Kaggle version | OU/UCI CC BY4.0: EXTERNAL VERIFIED2026-11-17; download URL/Kaggle version và byte-identity với upstream chưa xác minh, local pinned bằng SHA256 | Metadata verified; mirror identity NOT_CHECKED, Q-002 |

## Schema profiles

Mỗi dòng: physical dtype từ nội dung, null count/rate tính trên tất cả rows, distinct **không gồm null**, min/max numeric hoặc toàn bộ domain string. Provenance mọi con số profile = **OBSERVED** từ CSV; không đổi null/distinct/min/max/domain trong revision. Relative-day/duration semantics đối chiếu [OU official description](https://research.stem.open.ac.uk/ouanalyse/open-dataset-more/) là **EXTERNAL VERIFIED2026-11-17**, giữ A-005 để trace. OU ghi B=tháng2/J=tháng10, không có exact start day. Physical types/columns là local evidence, metadata meaning là nguồn ngoài; không trộn provenance và không tạo actual calendar-date column.

### assessments

| Column | Dtype observed | Null count / rate | Distinct | Min/max hoặc domain | Semantic guess | Provenance |
|---|---|---:|---:|---|---|---|
| `code_module` | string | 0 / 0.000000% | 7 | AAA, BBB, CCC, DDD, EEE, FFF, GGG | Mã module; giữ string, không đồng nghĩa category | OBSERVED; semantics như chú thích |
| `code_presentation` | string | 0 / 0.000000% | 4 | 2013B, 2013J, 2014B, 2014J | Mã run; giữ string, regex ^20(13\|14)[BJ]$ đúng domain quan sát | OBSERVED; semantics như chú thích |
| `id_assessment` | integer | 0 / 0.000000% | 206 | 1752 … 40088 | Assessment identifier | OBSERVED; semantics như chú thích |
| `assessment_type` | string | 0 / 0.000000% | 3 | CMA, Exam, TMA | Loại bài đánh giá | OBSERVED; semantics như chú thích |
| `date` | integer | 11 / 5.339806% | 74 | 12 … 261 | Relative day so start; EXTERNAL VERIFIED S-OU/A-005; không exact calendar | OBSERVED; semantics như chú thích |
| `weight` | decimal | 0 / 0.000000% | 24 | 0 … 100 | Trọng số assessment theo %; EXTERNAL VERIFIED S-OU | OBSERVED; semantics như chú thích |

### courses

| Column | Dtype observed | Null count / rate | Distinct | Min/max hoặc domain | Semantic guess | Provenance |
|---|---|---:|---:|---|---|---|
| `code_module` | string | 0 / 0.000000% | 7 | AAA, BBB, CCC, DDD, EEE, FFF, GGG | Mã module; giữ string, không đồng nghĩa category | OBSERVED; semantics như chú thích |
| `code_presentation` | string | 0 / 0.000000% | 4 | 2013B, 2013J, 2014B, 2014J | Mã run; giữ string, regex ^20(13\|14)[BJ]$ đúng domain quan sát | OBSERVED; semantics như chú thích |
| `module_presentation_length` | integer | 0 / 0.000000% | 7 | 234 … 269 | Độ dài run theo ngày; EXTERNAL VERIFIED S-OU/A-005; không suy coverage | OBSERVED; semantics như chú thích |

### studentAssessment

| Column | Dtype observed | Null count / rate | Distinct | Min/max hoặc domain | Semantic guess | Provenance |
|---|---|---:|---:|---|---|---|
| `id_assessment` | integer | 0 / 0.000000% | 188 | 1752 … 37443 | Assessment identifier | OBSERVED; semantics như chú thích |
| `id_student` | integer | 0 / 0.000000% | 23369 | 6516 … 2698588 | Student identifier; chỉ key nội bộ, không export row-level | OBSERVED; semantics như chú thích |
| `date_submitted` | integer | 0 / 0.000000% | 312 | -11 … 608 | Ngày nộp relative so start; EXTERNAL VERIFIED S-OU/A-005; không feature forecast | OBSERVED; semantics như chú thích |
| `is_banked` | integer | 0 / 0.000000% | 2 | 0 … 1 | Cờ banked 0/1; không dùng forecast | OBSERVED; semantics như chú thích |
| `score` | integer | 173 / 0.099476% | 101 | 0 … 100 | Điểm đánh giá; không biết trước forecast | OBSERVED; semantics như chú thích |

### studentInfo

| Column | Dtype observed | Null count / rate | Distinct | Min/max hoặc domain | Semantic guess | Provenance |
|---|---|---:|---:|---|---|---|
| `code_module` | string | 0 / 0.000000% | 7 | AAA, BBB, CCC, DDD, EEE, FFF, GGG | Mã module; giữ string, không đồng nghĩa category | OBSERVED; semantics như chú thích |
| `code_presentation` | string | 0 / 0.000000% | 4 | 2013B, 2013J, 2014B, 2014J | Mã run; giữ string, regex ^20(13\|14)[BJ]$ đúng domain quan sát | OBSERVED; semantics như chú thích |
| `id_student` | integer | 0 / 0.000000% | 28785 | 3733 … 2716795 | Student identifier; chỉ key nội bộ, không export row-level | OBSERVED; semantics như chú thích |
| `gender` | string | 0 / 0.000000% | 2 | F, M | Nhãn demographic, không dùng | OBSERVED; semantics như chú thích |
| `region` | string | 0 / 0.000000% | 13 | East Anglian Region, East Midlands Region, Ireland, London Region, North Region, North Western Region, Scotland, South East Region, South Region, South West Region, Wales, West Midlands Region, Yorkshire Region | Nhãn region, không dùng | OBSERVED; semantics như chú thích |
| `highest_education` | string | 0 / 0.000000% | 5 | A Level or Equivalent, HE Qualification, Lower Than A Level, No Formal quals, Post Graduate Qualification | Nhãn giáo dục, không dùng | OBSERVED; semantics như chú thích |
| `imd_band` | string | 1111 / 3.408707% | 10 | 0-10%, 10-20, 20-30%, 30-40%, 40-50%, 50-60%, 60-70%, 70-80%, 80-90%, 90-100% | Nhãn deprivation band, không normalize tự động | OBSERVED; semantics như chú thích |
| `age_band` | string | 0 / 0.000000% | 3 | 0-35, 35-55, 55<= | Nhãn age band, không dùng | OBSERVED; semantics như chú thích |
| `num_of_prev_attempts` | integer | 0 / 0.000000% | 7 | 0 … 6 | Số lần học trước; không dùng | OBSERVED; semantics như chú thích |
| `studied_credits` | integer | 0 / 0.000000% | 61 | 30 … 655 | Credits; không dùng | OBSERVED; semantics như chú thích |
| `disability` | string | 0 / 0.000000% | 2 | N, Y | Cờ demographic, không dùng | OBSERVED; semantics như chú thích |
| `final_result` | string | 0 / 0.000000% | 4 | Distinction, Fail, Pass, Withdrawn | Outcome sau học; cấm future feature | OBSERVED; semantics như chú thích |

### studentRegistration

| Column | Dtype observed | Null count / rate | Distinct | Min/max hoặc domain | Semantic guess | Provenance |
|---|---|---:|---:|---|---|---|
| `code_module` | string | 0 / 0.000000% | 7 | AAA, BBB, CCC, DDD, EEE, FFF, GGG | Mã module; giữ string, không đồng nghĩa category | OBSERVED; semantics như chú thích |
| `code_presentation` | string | 0 / 0.000000% | 4 | 2013B, 2013J, 2014B, 2014J | Mã run; giữ string, regex ^20(13\|14)[BJ]$ đúng domain quan sát | OBSERVED; semantics như chú thích |
| `id_student` | integer | 0 / 0.000000% | 28785 | 3733 … 2716795 | Student identifier; chỉ key nội bộ, không export row-level | OBSERVED; semantics như chú thích |
| `date_registration` | integer | 45 / 0.138066% | 332 | -322 … 167 | Ngày đăng ký relative so start; EXTERNAL VERIFIED S-OU/A-005; dated estimand | OBSERVED; semantics như chú thích |
| `date_unregistration` | integer | 22521 / 69.097659% | 416 | -365 … 444 | Ngày hủy relative so start; S-OU/A-005 VERIFIED; null không xác định current active stock | OBSERVED; semantics như chú thích |

### vle

| Column | Dtype observed | Null count / rate | Distinct | Min/max hoặc domain | Semantic guess | Provenance |
|---|---|---:|---:|---|---|---|
| `id_site` | integer | 0 / 0.000000% | 6364 | 526721 … 1077905 | VLE resource identifier | OBSERVED; semantics như chú thích |
| `code_module` | string | 0 / 0.000000% | 7 | AAA, BBB, CCC, DDD, EEE, FFF, GGG | Mã module; giữ string, không đồng nghĩa category | OBSERVED; semantics như chú thích |
| `code_presentation` | string | 0 / 0.000000% | 4 | 2013B, 2013J, 2014B, 2014J | Mã run; giữ string, regex ^20(13\|14)[BJ]$ đúng domain quan sát | OBSERVED; semantics như chú thích |
| `activity_type` | string | 0 / 0.000000% | 20 | dataplus, dualpane, externalquiz, folder, forumng, glossary, homepage, htmlactivity, oucollaborate, oucontent, ouelluminate, ouwiki, page, questionnaire, quiz, repeatactivity, resource, sharedsubpage, subpage, url | Loại hoạt động VLE | OBSERVED; semantics như chú thích |
| `week_from` | integer | 5243 / 82.385292% | 30 | 0 … 29 | Tuần material dự kiến được dùng từ; EXTERNAL VERIFIED S-OU, không exact date | OBSERVED; semantics như chú thích |
| `week_to` | integer | 5243 / 82.385292% | 30 | 0 … 29 | Tuần material dự kiến được dùng tới; EXTERNAL VERIFIED S-OU, không exact date | OBSERVED; semantics như chú thích |

### studentVle

| Column | Dtype observed | Null count / rate | Distinct | Min/max hoặc domain | Semantic guess | Provenance |
|---|---|---:|---:|---|---|---|
| `code_module` | string | 0 / 0.000000% | 7 | AAA, BBB, CCC, DDD, EEE, FFF, GGG | Mã module; giữ string, không đồng nghĩa category | OBSERVED; semantics như chú thích |
| `code_presentation` | string | 0 / 0.000000% | 4 | 2013B, 2013J, 2014B, 2014J | Mã run; giữ string, regex ^20(13\|14)[BJ]$ đúng domain quan sát | OBSERVED; semantics như chú thích |
| `id_student` | integer | 0 / 0.000000% | 26074 | 6516 … 2698588 | Student identifier; chỉ key nội bộ, không export row-level | OBSERVED; semantics như chú thích |
| `id_site` | integer | 0 / 0.000000% | 6268 | 526721 … 1049562 | VLE resource identifier | OBSERVED; semantics như chú thích |
| `date` | integer | 0 / 0.000000% | 295 | -25 … 269 | Relative day so start; EXTERNAL VERIFIED S-OU/A-005; không exact calendar | OBSERVED; semantics như chú thích |
| `sum_click` | integer | 0 / 0.000000% | 498 | 1 … 6977 | Count click, không phải enrollment | OBSERVED; semantics như chú thích |

## Candidate keys và duplicates

Null business key = **0 rows** ở cả 7 bảng; tất cả kiểm toàn bảng. Full duplicate = mọi cột giống hệt; business duplicate excess = rows trừ distinct business keys (không tự suy lỗi).

| Table | Candidate/business key | Full duplicate excess | Business duplicate excess | Kết luận |
|---|---|---:|---:|---|
| courses | module,presentation | 0 | 0 | Key unique; module đơn lẻ không unique |
| studentInfo | module,presentation,student | 0 | 0 | Một row/student/run |
| studentRegistration | module,presentation,student | 0 | 0 | Một row/student/run; không quan sát event log re-registration |
| assessments | assessment | 0 | 0 | ID globally unique trong file |
| studentAssessment | assessment,student | 0 | 0 | Key unique |
| vle | site | 0 | 0 | site unique; dùng thêm module/presentation để kiểm scope |
| studentVle | module,presentation,student,site,date | 787170 | 2195960 | Không unique; không phải bảng enrollment |

studentVle có **9,868,110 distinct full rows**, **8,459,320 distinct 5-field keys**. Sau exact dedup có **1,179,074 business-key groups** vẫn nhiều giá trị sum_click; max multiplicity **8 distinct click values**, không phải max raw physical rows/group. Full lexical bổ sung quét10,655,280 rows phát hiện0 leading-zero/negative-zero numeric representations; vì thế integer storage không gộp nhầm hai lexeme khác nhau trong phép so exact rows. Không suy tự động sum hay drop: chưa có event-grain contract (Q-014). Không có thay đổi raw.

## Join integrity

Các cột module/presentation/student/site/assessment trong bảng là viết gọn `code_module/code_presentation/id_student/id_site/id_assessment`. Parent-key multiplicity **1** cho mọi join đã đo, unmatched/orphan **0 rows**; không có null key. Left join số hàng giữ bằng child rows.

| Child → parent | Key thật | Child rows / left join rows | Unmatched | Multiplicity |
|---|---|---:|---:|---|
| studentRegistration → courses | module+presentation | 32593 / 32593 | 0 | 1:1 matching, courses→registration 1:N |
| studentInfo → courses | module+presentation | 32593 / 32593 | 0 | N:1 |
| assessments → courses | module+presentation | 206 / 206 | 0 | N:1 |
| vle → courses | module+presentation | 6364 / 6364 | 0 | N:1 |
| studentRegistration → studentInfo | module+presentation+student | 32593 / 32593 | 0 | 1:1 |
| studentInfo → studentRegistration | module+presentation+student | 32593 / 32593 | 0 | 1:1 |
| studentAssessment → assessments | assessment | 173912 / 173912 | 0 | N:1 |
| studentAssessment→assessments → studentInfo | module+presentation+student | 173912 / 173912 | 0 | N:1 |
| studentVle → courses | module+presentation | 10655280 / 10655280 | 0 | N:1 |
| studentVle → vle | module+presentation+site | 10655280 / 10655280 | 0 | N:1 |
| studentVle → studentInfo | module+presentation+student | 10655280 / 10655280 | 0 | N:1 |

**False join đo được:** registration→courses chỉ `code_module` làm **32,593→114,540 rows**; registration→assessments theo run tạo **323,925 rows**, không thể COUNT(*) sau join để tính target. StudentInfo↔registration đúng composite key là 1:1; registration↔studentVle là 1:N và nhiều ngày/site, phải aggregate độc lập trước join. Một module có nhiều run, tuyệt đối không dùng id_student hoặc code_module đơn lẻ làm enrollment-event key. Không có orphan không có nghĩa join mọi grain đều an toàn.

## Enrollment target và time-index feasibility

- 7 modules, 22 runs; presentation domain 2013B/2013J/2014B/2014J. S-OU xác nhận B bắt đầu tháng2 và J tháng10; chưa biết ngày trong tháng nên không suy actual start date/weekday. **28,785 unique students**, **32,593 student-run rows**; membership distribution: 25,247 students×1 run, 3,293×2, 221×3, 23×4, 1×5. **1,801 students** có cả mã năm 2013 và 2014.
- `date_registration`: **45 null**, **32,548 known**; negative **32,312** (99.2749% known), zero **2**, positive **234**, range **−322..167**. Không coi ngày âm là invalid; ý nghĩa “trước presentation start” đã **EXTERNAL VERIFIED** từ OU (A-005/Q-005); exact day-of-month vẫn thiếu. Không có known registration sau module_presentation_length; không suy capture coverage từ đó.
- `date_unregistration`: 22,521 null, 10,072 non-null, range −365..444; **0** known pair có unregister < register. Không coi null là chứng cứ still active, không đếm deregistration thành đăng ký mới. Length234..269 là duration theo ngày được OU xác nhận ý nghĩa (A-005), không registration-span. OU mô tả empty unregister cho người hoàn thành; snapshot vẫn không đủ để suy current active stock/as_of live.
- **Hai estimands A-003/A-009:** `recorded_known_date_signups` là count của dated records đã có trong snapshot, không đồng nhất `true_enrollment_demand` của platform. Count distinct student trong composite key/run/relative_day; tổng **32,548**,45 undated quarantine không impute. Trong defined span W_run=[min_known_day,max_known_day], giả định snapshot là danh sách cố định đầy đủ các dated records đang xét: ngày không row có recorded count0 theo định nghĩa, không khẳng định true demand0. Ngoài W không mở rộng zero. Unknown-mask là sensitivity khác, không được gọi là missing-data measurement.
- Cross-run student được đếm ở mỗi lần học khác nhau; không có event sequence cho re-registration trong cùng run. Flow phục vụ onboarding; không active enrollment stock/capacity. Selection/censoring/45undated rows ngăn identification true demand; không suy teaching load.
- **Course/domain level:** observed run grain giữ nguyên. CSV không có category field, nhưng paper Table1 cung cấp module→published_domain(STEM/Social Sciences) cho7/7modules; source EXTERNAL_VERIFIED_PAPER_TABLE_1. Primary group comparison dùng broad published domains, supplemental module/B-J; không gộp runs thành historic calendar. SIM_CAT chỉ optional scenario grouping, platform vẫn không metadata.
- **Hai time bases:** (a) observed per-run relative index giữ original integer, không weekday/month/holiday thật; (b) synthetic calendar t→2024-01-01+t theo A-006. Mapping run→real calendar **BLOCKED** nếu yêu cầu lịch sử thật; không nối run thành một history. Synthetic series mới được calibrate từ OULAD, không append fake dates lên observed rows.

## Coverage per run

Span = max known registration day − min +1 là defined snapshot window W_run. No-record/gap đếm **absence of dated rows**: recorded-known-date estimand có count0 trong W dưới A-009; true platform demand chưa biết. Sensitivity unknown-mask che các ngày này. Đây không phải đo tỷ lệ missing data, và45 undated records là missing-date ở cấp row riêng. Week = floor(relative_day/7), không weekday/calendar week. Folds là **upper bound hình học** floor((span−90)/28) nếu chấp nhận recorded snapshot window/zero policy và90-day train; chưa chạy backtest, không chứng minh đủ chất lượng/statistical power.

| Module/run | Known / unknown | Min..max day | Span | Active days | No-record days (%) | Longest gap | Weeks span/active | Peak daily | 28d folds upper bound |
|---|---:|---|---:|---:|---:|---:|---|---:|---:|
| AAA/2013J | 383 / 0 | -198..48 | 247 | 127 | 120 (48.58%) | 27 | 36/32 | 15 | 5 |
| AAA/2014J | 365 / 0 | -156..10 | 167 | 109 | 58 (34.73%) | 5 | 25/25 | 11 | 2 |
| BBB/2013B | 1766 / 1 | -276..69 | 346 | 164 | 182 (52.60%) | 52 | 50/42 | 67 | 9 |
| BBB/2013J | 2235 / 2 | -198..32 | 231 | 172 | 59 (25.54%) | 11 | 34/33 | 100 | 5 |
| BBB/2014B | 1608 / 5 | -322..81 | 404 | 185 | 219 (54.21%) | 31 | 58/49 | 93 | 11 |
| BBB/2014J | 2291 / 1 | -163..44 | 208 | 136 | 72 (34.62%) | 26 | 31/28 | 84 | 4 |
| CCC/2014B | 1931 / 5 | -312..12 | 325 | 228 | 97 (29.85%) | 5 | 47/47 | 110 | 8 |
| CCC/2014J | 2495 / 3 | -156..37 | 194 | 134 | 60 (30.93%) | 13 | 29/28 | 92 | 3 |
| DDD/2013B | 1299 / 4 | -310..167 | 478 | 181 | 297 (62.13%) | 74 | 69/46 | 61 | 13 |
| DDD/2013J | 1933 / 5 | -205..101 | 307 | 171 | 136 (44.30%) | 76 | 45/34 | 57 | 7 |
| DDD/2014B | 1225 / 3 | -304..82 | 387 | 164 | 223 (57.62%) | 57 | 56/46 | 71 | 10 |
| DDD/2014J | 1800 / 3 | -163..13 | 177 | 131 | 46 (25.99%) | 7 | 26/26 | 81 | 3 |
| EEE/2013J | 1050 / 2 | -195..17 | 213 | 152 | 61 (28.64%) | 14 | 31/30 | 40 | 4 |
| EEE/2014B | 694 / 0 | -275..12 | 288 | 140 | 148 (51.39%) | 16 | 42/40 | 55 | 7 |
| EEE/2014J | 1188 / 0 | -156..83 | 240 | 125 | 115 (47.92%) | 66 | 35/27 | 58 | 5 |
| FFF/2013B | 1611 / 3 | -305..17 | 323 | 164 | 159 (49.23%) | 41 | 47/38 | 80 | 8 |
| FFF/2013J | 2282 / 1 | -198..13 | 212 | 163 | 49 (23.11%) | 6 | 31/31 | 88 | 4 |
| FFF/2014B | 1495 / 5 | -305..40 | 346 | 175 | 171 (49.42%) | 11 | 50/48 | 114 | 9 |
| FFF/2014J | 2363 / 2 | -156..110 | 267 | 130 | 137 (51.31%) | 90 | 39/27 | 87 | 6 |
| GGG/2013J | 952 / 0 | -190..3 | 194 | 123 | 71 (36.60%) | 10 | 29/28 | 51 | 3 |
| GGG/2014B | 833 / 0 | -214..6 | 221 | 103 | 118 (53.39%) | 29 | 32/26 | 64 | 4 |
| GGG/2014J | 749 / 0 | -156..19 | 176 | 114 | 62 (35.23%) | 12 | 26/25 | 37 | 3 |

Span min/median/max **167 / 243.5 / 478 ngày**; no-record pooled **44.698370%** (recorded zero-in-snapshot, không missing-demand rate); longest internal gap **90 ngày**, no-record rate per run **23.11–62.13%**. Weeks-span min/max **25–69**, không đủ nhiều annual cycles để khẳng định observed annual seasonality; weekly aggregation bớt sparse nhưng giảm sample size, không giữ day-level API nếu không disaggregate bằng giả định. Daily relative alignment không xác định weekly weekday effect. Peak daily **114** registrations; chưa kết luận outlier lỗi hay campaign.

Observed backtest28 ngày có geometry2–13 folds với train90 cho recorded-known-date estimand trong W; vẫn cần eligibility/truncation và unknown-mask sensitivity. True-demand coverage không được chứng minh;56 ngày ít folds hơn. Đề xuất principal modelling/evaluation trên synthetic 1096-day/course calendar (A-006/A-008), observed làm calibration2013 và2014 post-freeze relative-profile/run-total sensitivity riêng; baseline observed relative-day chỉ khi window/coverage policy và fold support đủ. Synthetic holdout chỉ simulation-internal validity, không live-demand generalization; chưa chạy evaluation.

## Observed–synthetic boundary và calibration

| Component | Nhãn | Có thể ước lượng/kiểm từ hiện trạng | Không được claim |
|---|---|---|---|
| Original registration rows, run codes, offsets, lengths | OBSERVED | Counts/null/domain, distribution per run | Actual start date, real weekday/campaign effect |
| Daily relative recorded-known-date flow, profiles/run totals/gaps | DERIVED | Zero-in-snapshot trong W dưới A-009; unknown-mask sensitivity;45 quarantine | Không suy zero true demand hoặc missing-data rate từ no-row rate |
| Calibration parameters từ 2013 subset, pooled fallback | DERIVED | Volume/relative profile của calibration subset sau TASK-102 | Dùng 2014/test thông tin để tune rồi gọi holdout độc lập |
| Scenario dates/optional SIM_CAT/academic/holiday/campaign/trend/weekday/noise | SYNTHETIC; config ASSUMED | Config, seed, distribution/sensitivity, comparison phần OULAD có support | Empirical causal marketing uplift, external validity thực tế |
| Horizon/cost/capacity/monitor thresholds/nominal coverage | ASSUMED | Review/scenario sensitivity | Số liệu từ giảng viên/OULAD |

Noise variance từ OULAD chỉ mô tả residual của relative-profile **sau** mô hình hóa/coverage assumptions; không chứng minh random noise process riêng. Holiday/weekly/campaign parameters không identifiable từ schema hiện có. Module CCC không có 2013 run: pooled calibration fallback bắt buộc gắn assumption, không lén dùng 2014 holdout. Synthetic truth latent components là simulator diagnostics, cấm dùng future realized components/target để model forecast.

## Data quality issues

Mọi issue có trạng thái **OPEN — disposition PLANNED**; phát hiện đã đo, chưa cleaning/repair. Severity là triage, không biến limitation thành corruption.

| ID | Severity | Evidence FULL_SCAN | Recommendation | Task |
|---|---|---|---|---|
| DQ-001 | HIGH | 45/32593 registration dates null (0.138066%); 15 run affected. | Quarantine khỏi timed target; reconcile 32548+45=32593; không impute ngày. | TASK-102 |
| DQ-002 | MEDIUM | studentVle exact duplicates 787170; business duplicate excess 2195960. | Giữ raw; không dùng VLE để đếm đăng ký; xác minh grain trước bất kỳ aggregation click. | TASK-106 |
| DQ-003 | HIGH | Không có absolute start_date/coverage metadata; relative registration range -322..167. | Relative semantics/B-Feb/J-Oct đã verify; exact day thiếu; giữ relative và synthetic anchor riêng; Q-003/Q-005. | TASK-102 |
| DQ-004 | HIGH | Không category/platform/campaign/holiday/capacity fields trong cả 7 schema. | Published academic domains lấy từ paper Table1 external, không CSV; campaign/holiday/capacity vẫn assumptions; Q-004 chỉ broad-domain rubric sign-off. | TASK-103 |
| DQ-005 | HIGH | 22 run span167–478; pooled no-record44.6984%; longest within-span gap90 ngày. | Không gọi no-row rate là missing rate; recorded target zero trong W dưới A-009, true demand unknown; so unknown-mask sensitivity; annual seasonality chưa đủ. | TASK-106 |
| DQ-006 | LOW | assessments date11 null đều Exam; studentAssessment score173 null; vle week_from/to5243 null mỗi cột; imd_band1111 null. | Không dùng auxiliary fields cho target; không global-drop rows; giữ per-field policy. | TASK-106 |
| DQ-007 | LOW | imd_band có nhãn 10-20, khác hậu tố % ở các bins còn lại. | Không phân tích demographics; nếu cần normalize phải explicit mapping và privacy review. | TASK-106 |
| DQ-008 | HIGH | 1801 students chung2013/2014; 3538 students có nhiều run (3293×2,221×3,23×4,1×5). | Không dùng ID/outcomes features; báo overlap, tránh tuyên bố entity-independent evaluation. | TASK-202 |
| DQ-009 | MEDIUM | Peak daily known-date114 (FFF/2014B); positive registration234; 32312 negative; không có campaign labels thật. | Giữ valid negatives theo S-OU; spikes flag/review không tự xóa/claim campaign; E-119/E-124 và cleaning disposition. | TASK-105, TASK-106 |

## Assumptions và blockers

[A-001..A-025 và Q-001..Q-020](00-understanding.md#assumptions) là register chuẩn. Q-001 AI coding và Q-002 release privacy/attribution/Q-012 cloud/Q-019 publication là **G4/G2 future blockers**; license upstream OU/UCI CC BY4.0 đã EXTERNAL VERIFIED, không còn blocker vì chưa biết license, không block đọc local hay viết spec. Q-005 semantic đã resolved external; Q-003 thiếu exact start day; Q-006 yêu cầu estimand-specific zero/mask, không impute undated hay suy true demand. Không có blocker đọc dataset/PDF.

Hai hướng khi thiếu metadata: (1) giữ relative observed + synthetic calendar, công bố limitation; (2) sau approval thu thập official dictionary/start-date/category/coverage có license rồi revise ADR/spec trước implementation. Không thay OULAD bằng synthetic khi lỗi audit.

## Tái lập và bảo toàn

Chạy từ root bằng Python hiện có: rglob suffix lower→binary SHA256/NUL→strict csv.reader counts/width→pandas string chunks 200000 profile và numeric lexical validation→small-table composite-key counts→in-memory SQLite exact studentVle keys→parent tuple membership/counts→registration groupby run/day, gap=max(diff(sorted_days)−1), no-row-rate=(span−distinct_days)/span (không missing-data rate). Source CSV giữ nguyên bytes; before/after SHA256 được đối chiếu tại [review report](review-report.md). Header/keys/row counts và toàn bộ hash ở trên là fixtures audit để so lần sau; môi trường/version runtime được ghi tại review, không coi audit code là submission source.


## Semantic revision và nguồn ngoài — 2026-11-17

Theo M-01/I-01/I-02: không đổi inventory, hashes, schema statistics, coverage rows hay duplicate/join counts của audit2026-11-16. [OU description](https://research.stem.open.ac.uk/ouanalyse/open-dataset-more/) xác nhận offset/duration semantics; [OU overview](https://research.stem.open.ac.uk/ouanalyse/dataset/) và [UCI OULAD](https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset) xác nhận tháng B/J và upstream CC BY4.0. Nhãn **EXTERNAL VERIFIED**, truy cập2026-11-17. Exact historic day, upstream-byte/mirror-version match và snapshot platform completeness vẫn chưa verified; không tải lại dữ liệu. License phải kèm attribution/change notice; privacy/publication/cloud/AI gates không được miễn.

M-01 planned fixtures/contract tại [spec estimands](spec.md#estimands-và-zero-policy), hai tầng validation tại [plan](plan.md#hai-tầng-evaluation-và-freeze-protocol); số đo44.698370% luôn là no-row share trong defined spans. M1 TASK-102 phải xuất audit-ready source/snapshot tests theo quyền học thuật; lượt này chỉ semantic docs, không tuyên bố đã có reproducible audit script.

## Round2 domain interpretation — M-05

Sửa diễn giải trước: không category column trong CSV **không có nghĩa thiếu mọi category/domain metadata**. [Paper Table1](https://pmc.ncbi.nlm.nih.gov/articles/PMC5704676/) xác nhận Social Sciences=AAA/BBB/GGG, STEM=CCC/DDD/EEE/FFF. Source `EXTERNAL_VERIFIED_PAPER_TABLE_1`, version `OULAD_2017_TABLE_1`; mapping7/7 ở [understanding](00-understanding.md#published-domain-metadata-contract--m-05). Không thêm cột/sửa raw, inventory/profile/coverage/duplicate/join measurements không đổi. New external join contract module→domain là1:1 metadata, repeated run/day rows→metadata M:1, phải preserve row/count totals; đây là new semantic contract, không rerun/full-audit join claim.
