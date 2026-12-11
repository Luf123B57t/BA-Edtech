# TASK-104 — Open issues resolution

Ngày: **2026-11-18** (Asia/Ho_Chi_Minh). Workspace: `/Users/minhdt/Desktop/Project BA`.

**TASK-104=DONE; TASK-105=TODO — STOP_AFTER_TASK_104_REVIEW.** Kết luận: **TASK-104 ACCEPTED WITH VERIFICATION LIMITATIONS**. Không phát hiện lỗi thực chất của dictionary. Registry: **29 tasks =8 DONE/19 TODO/2 BLOCKED**; đây là số task, không phải tỷ lệ effort.

Theo chỉ dẫn mới nhất, người dùng đã chủ động xóa Markdown/review lịch sử. Không khôi phục, tái tạo hoặc dùng cấu trúc ZIP cũ làm chuẩn. Chỉ hiện trạng local và kết quả đo trực tiếp dưới đây là evidence mới. Các quyết định lịch sử trong tài liệu được giữ dưới dạng lời ghi nhận, không biến thành approval gốc.

## Issue register

| Issue | Evidence | Action | Status | Next input |
|---|---|---|---|---|
| ISS-01 — tham chiếu lịch sử | Inventory 8 links bên dưới; user xác nhận chủ động xóa | Bỏ đúng 8 hyperlink hỏng trong 6 documents, thay bằng historical source unavailable; không tạo nguồn thay thế | RESOLVED — sửa references; nguồn vẫn unavailable | Không cần phục hồi nguồn theo chỉ dẫn user |
| ISS-02 — 22 protected files trước TASK-104 | Không có Git repository hoặc baseline commit/hash có provenance trước TASK-104; bảng current hashes bên dưới | Hạ mức xác minh claim lịch sử tại tasks/traceability/review; giữ task DONE | NOT_VERIFIED — historical baseline unavailable | Chỉ đánh giá lại nếu có baseline xác thực đã tồn tại trước TASK-104; không tạo baseline hồi tố |
| ISS-03 — coverage/value-level/provenance | Transcript hiện trạng R01..R10; dictionary/config/Parquet thực tế | Replay an toàn, 10 nhóm PASS/0 FAIL; tách evidence hiện tại với agent report cũ | VERIFIED — trong phạm vi 10 nhóm; full historical transcript NOT_VERIFIED | Không cần rerun khi input không đổi; xem giới hạn bên dưới |
| ISS-04 — Q-004 | [Published mapping](../docs/metadata/module-domain.md); [Q register](../specs/00-understanding.md#ambiguity-ledger) | Chuẩn bị câu hỏi/rubric evidence; giữ mapping đúng 7/7 | PENDING — instructor/rubric reviewer | Quyết định broad-domain có đủ course-category rubric; người duyệt/ngày/phạm vi/hạn chế |
| ISS-05 — Q-011 | [Business assumptions](business-understanding.md#business-scenario-và-kiểm-tra-số-học); [ADR-019](../specs/decisions.md#adr-019--g1-giới-hạn-và-charter-task-101) | Ghi inputs và câu hỏi cần business/operations/marketing duyệt | PENDING | Existing staff từng course/tuần; q/c/B, onboarding scope, budget roster, partial weeks/fungibility và heuristic |
| ISS-06 — G4 / Q-001 | [Authorship disclosure](../AGENTS.md); PDF p1,4 theo hồ sơ hiện có | Ghi rõ AI-generated source/tests TASK-102/103 do user cho phép, chưa có instructor consent | PENDING — G4_PENDING_INSTRUCTOR | Giảng viên xác nhận việc dùng AI đã xảy ra, remediation nếu cần và phạm vi hỗ trợ tiếp theo |
| ISS-07 — cloud/publication | TASK-303/404 BLOCKED ở [tasks](../specs/tasks.md); Q-002/Q-012/Q-019 | Giữ gates; không deploy/publish/account/API action | DEFERRED | Đúng gate: account owner, release/privacy/license/attribution review, quota/cost và permission cụ thể |
| ISS-08 — current local sources | 3 PDF links và1 prompt link tồn tại tại workspace, inventory bên dưới | Giữ các link hợp lệ; không suy mất file từ packaging cũ | VERIFIED — PRESENT_LOCALLY | Không cần chỉnh links hoặc đối chiếu cấu trúc ZIP |

## Links và source availability

Scan trước sửa: **338 local inline Markdown links**, **8 missing targets**. Tất cả 8 cùng trỏ tới tên lịch sử `G1_APPROVED_TASK101_CODEX_2026-11-17.md`; tên này không còn là hyperlink sau sửa. Các dòng dưới là vị trí **trước sửa**, không phải bằng chứng approval.

| Location trước sửa | Label | Action |
|---|---|---|
| `AGENTS.md:17` | `G1/TASK-101 approval` | Bỏ hyperlink; ghi `historical source unavailable` |
| `reports/business-understanding.md:3` | `phê duyệt giới hạn` | Bỏ hyperlink; ghi `historical source unavailable` |
| `specs/00-understanding.md:15` | `G1/TASK-101 approval2026-11-17` | Bỏ hyperlink; ghi `historical source unavailable` |
| `specs/constitution.md:3` | `approval` | Bỏ hyperlink; ghi `historical source unavailable` |
| `specs/decisions.md:3` | `G1/TASK-101 approval` | Bỏ hyperlink; ghi `historical source unavailable` |
| `specs/decisions.md:193` | `approval2026-11-17` | Bỏ hyperlink; ghi `historical source unavailable` |
| `specs/review-report.md:159` | `G1/TASK-101 approval` | Bỏ hyperlink; ghi `historical source unavailable` |
| `specs/review-report.md:196` | `approval` | Bỏ hyperlink; ghi `historical source unavailable` |

Không sửa nội dung quyết định để giả có phê duyệt mới. Không truy tìm hay tái tạo review/approval đã xóa. Tên file còn xuất hiện dưới dạng plain text trong lịch sử không phải broken hyperlink.

| Current source link | Local target | Kết quả |
|---|---|---|
| specs/data-audit.md:3 | PDF root | PRESENT_LOCALLY |
| specs/00-understanding.md:9 | PDF root | PRESENT_LOCALLY |
| reports/business-understanding.md:7 | PDF root | PRESENT_LOCALLY |
| specs/00-understanding.md:10 | Original prompt root | PRESENT_LOCALLY |

PDF là `EdTech_Enrollment_Forecasting_Project_Announcement (1).pdf`; prompt là `CODEX_EDTECH_FULL_START_DATA_AUDIT_SPEC_PROMPT.md`. Không có kết luận mới về ZIP.

## Xác minh TASK-104 hiện trạng

Đã đọc AGENTS, tasks, TASK-104 review/traceability, dictionary và config/metadata hiện có; chỉ đọc thêm contracts/source-manifest/domain mapping/business charter/test fixtures để xác định nguồn và tránh side effects. Packages có sẵn: Python3.12.6, NumPy1.26.4, pandas2.3.3, pyarrow25.0.1; không cài mới.

Lệnh read-only ở phụ lục đã chạy **một lần thành công**, từ workspace root, `python3 -B -`, không lưu script/cache/test/output data; không import generator. UTC start **2026-11-18T00:50:15.121103+00:00**, finish **2026-11-18T00:50:17.017891+00:00**, elapsed Python **1.897s**, shell wall **2.513802515s**, **exit 0**. Có 3 warning Arrow không đọc được CPU-cache sysctl do sandbox; đọc Parquet và assertions vẫn hoàn tất. Đây là **10 nhóm assertions**, không phải 10 pytest cases hoặc audit độc lập do người khác thực hiện.

| Current replay | Status | Scope |
|---|---|---|
| R01_SCHEMA_DICTIONARY | VERIFIED — PASS | 27 Arrow columns/order/types; 169 definitions đủ 6 thuộc tính, không trùng; null contract |
| R02_MANIFEST_TYPES_COVERAGE | VERIFIED — PASS | 142/142 paths = config58 + application69 + transport15; 1.168 instances |
| R03_CONFIG_FREEZE_CHAIN | VERIFIED — PASS | Config byte hash, canonical freeze/assumptions hash, calendar/source/feature mirrors |
| R04_ROW_VALUES_RANGES | VERIFIED — PASS | Target integer ≥0; ranges, timestamps/UTC, factors hữu hạn, noise = target − expected_rate |
| R05_MAPPING_FEATURE_POLICY | VERIFIED — PASS | 7/7 published-domain mapping, source/version; 27 lineage keys; allowlist8, cấm diagnostics/future target |
| R06_CALIBRATION_EVENT_METADATA | VERIFIED — PASS | 2013-only training-run labels, 7 PMFs/3.346 values; CCC fallback; 63 events/21 full/42 partial |
| R07_GRAIN_CALENDAR_TARGET_TOTAL | VERIFIED — PASS | 7 courses ×1.096 ngày; unique scenario/course/date và course/date; không gap; tổng62.247 |
| R08_OBSERVED_RECONCILIATION_WINDOWS | VERIFIED — PASS | 5.951 rows/22 W_run; 32.548 dated +45 aggregate quarantine =32.593; 3.291 active/2.660 zero |
| R09_TASK_REGISTRY | VERIFIED — PASS | 29 unique task IDs =8DONE/19TODO/2BLOCKED; TASK-104DONE/TASK-105TODO |
| R10_CURRENT_SOURCE_HASH_CHAIN | VERIFIED — PASS | Observed/source-manifest/generator/2raw-source hashes khớp metadata; dated/undated source totals |

Coverage **169/169 entries**, **27/27 main columns**, **142/142 qualified config/application/transport paths**, không thiếu/thừa/duplicate definitions. Có **6 thuộc tính/entry**: name, type, unit, range/domain, logic/assumptions, provenance. Types/ranges được kiểm theo actual rows/metadata; phần diễn giải provenance/assumptions/feature restrictions được đối chiếu tài liệu.

Published-domain AAA/BBB/GGG=Social Sciences; CCC/DDD/EEE/FFF=STEM, nguồn ngoài `EXTERNAL_VERIFIED_PAPER_TABLE_1` kế thừa xác minh đã ghi trong mapping doc; không truy cập web lại và không tuyên bố mới external verification. `scenario_group` toàn null, là tùy chọn SYNTHETIC riêng. OBSERVED catalog/2013 source, DERIVED aggregation/PMF, SYNTHETIC target/calendar và ASSUMED knobs được phân biệt trong dictionary; broad-domain rubric vẫn PENDING.

Feature allowlist chỉ 8 fields lịch/code/domain và scheduled flags. `expected_rate`, `noise_component`, cả5 diagnostic factors và realized future `enrollments` không là predictive features. Các flags chỉ được dùng nếu schedule đã biết tại origin; không claim đã triển khai hoặc runtime-test feature builder/model. Event ngày01/02,01/10 là assumptions, không historical OU start dates.

Quarantine45 lấy tổng **metadata/run-level**; không cộng `undated_count` lặp theo 5.951 daily rows. Không parse student-level CSV/VLE; byte hashing raw chỉ phục vụ integrity.

### Phân loại evidence

| Evidence | Classification | Giới hạn |
|---|---|---|
| R01..R10 actual present-state checks | VERIFIED — PASS | Chỉ assertions cụ thể trong command; không external independent review |
| D104-01..06 trong review cũ | AGENT_REPORTED lịch sử; hiện trạng tương ứng được R01..R08/R10 hỗ trợ | Không tái hiện thời điểm cũ hoặc rerun generation/calibration |
| D104-07: toàn bộ68 references/AC/DAG lịch sử | AGENT_REPORTED; full historical replay NOT_RUN | Bổ sung registry hiện tại ởR09 và links sau sửa; không claim kiểm lại toàn bộ historical assertions |
| D104-08: bất biến22 files từ trướcTASK-104 | AGENT_REPORTED_PASS; INDEPENDENT_VERIFICATION=NOT_VERIFIED | Không có baseline trướcTASK-104 xác thực; current internal hash chain không chứng minh thời gian |
| Pytest TASK-102/103, generator/seed/ablation/sensitivity runtime | NOT_RUN | Fixture tests/test_simulation.py:52 và tests/test_audit_snapshots.py:63 gọi run_pipeline(ROOT), có thể ghi approved artifacts; evidence cũ không được gộp vào 10 checks mới |
| Kết quả “23 structural/metadata checks” trong review đã xóa | NOT_VERIFIED trong lượt hiện tại | Không có transcript gốc hiện hành; không dùng ZIP cũ hoặc tính lại thành23 pytest |

Không tính lại calibration, deterministic generator/ablations hoặc sensitivity2014 đã PASS; metadata labels/PMFs/events có thể xác minh hiện tại nhưng không chứng minh toàn bộ process lịch sử. Không model accuracy/external-validity claim.

## 22 protected files — historical integrity

**D104-08: AGENT_REPORTED_PASS; INDEPENDENT_VERIFICATION=NOT_VERIFIED — historical baseline unavailable.**

`git rev-parse --is-inside-work-tree` trả exit128: `fatal: not a git repository (or any of the parent directories): .git`. Không có baseline commit/tree/manifest có provenance được xác thực trướcTASK-104 trong workspace hiện tại. Timestamp của files hoặc hashes cùng trạng thái hiện tại không thay thế baseline. Không tạo lại evidence lịch sử.

Bảng sau là **SHA-256 hiện tại, đo trước lượt sửa Markdown này tại2026-11-18T00:49:13.312280+00:00**, không phải hashes trướcTASK-104. Dùng để kiểm scope của riêng lượt maintenance hiện tại; cột historical để rõ chưa thể kết luận UNCHANGED trướcTASK-104.

| Protected path | Current SHA-256 | Pre-TASK-104 comparison |
|---|---|---|
| `EdTech_Enrollment_Forecasting_Project_Announcement (1).pdf` | `2532aa88f3a781a79db684a7cf672d33d08c98fcf892538b77c27d0802f164f5` | NOT_VERIFIED |
| `archive/assessments.csv` | `8cc738fb88ad760571d6f2a23059bfee0ffcae3bcd830514c9cbd5c6d5a046f1` | NOT_VERIFIED |
| `archive/courses.csv` | `4f16eee7454b15e109b0a21a0e43be820e6846ed6f9301bb7feb5ab5ad737a75` | NOT_VERIFIED |
| `archive/studentAssessment.csv` | `fd5320786328d05af841ee7dd4b5871b9dada3b9fe9d6a3642b2f42635510a6e` | NOT_VERIFIED |
| `archive/studentInfo.csv` | `7e6f3e474a5eee00639d2a414a6c7e928745823c2d2c2563ca1780145f99b0d6` | NOT_VERIFIED |
| `archive/studentRegistration.csv` | `0d32676285372aaf2e7a80304e5b274b4fba24313e2ca4c04317225e1ec90170` | NOT_VERIFIED |
| `archive/studentVle.csv` | `52668253d876c5becbcb72185977152700cecab2942aca807fecc3dd54b937f0` | NOT_VERIFIED |
| `archive/vle.csv` | `d1b28303dea802ad87b4484e1196e878e06824850b9a4fe8aa34693439fe87e9` | NOT_VERIFIED |
| `config/simulation.yaml` | `0024978d06d977e11fd540103aa68defd7f7f52609ec374509c0c3e1323c6b27` | NOT_VERIFIED |
| `data/derived/observed-enrollment.parquet` | `2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c` | NOT_VERIFIED |
| `data/derived/synthetic-enrollment.parquet` | `e719f15b07eb432f4bd329c061f733e2051f5e87b136b75429500cc38262c6f0` | NOT_VERIFIED |
| `docs/data-contracts.md` | `5bc03621ab8c1504534c36df47646a354ecd9d0ccf4434e13d80ce467d1f1d0b` | NOT_VERIFIED |
| `docs/metadata/module-domain.md` | `073cf3aeda534b7e45588d6832b8157d8e9bc22767bca3ba96333ae80117ad14` | NOT_VERIFIED |
| `docs/reproducibility.md` | `d82ad9a890fbb55c3ccdc75ae6d544019e9bd8efc39ae6695ff66432c98ac2bd` | NOT_VERIFIED |
| `reports/oulad-2014-sensitivity.md` | `38c2a619e85ff4433153102a7469603b8d5893b632eff40f62780cc3c850dce3` | NOT_VERIFIED |
| `reports/simulation-validation.md` | `1dad96674353c2180795bd8bacf3e7fcdad59c9c676f384b0c57554125f2636a` | NOT_VERIFIED |
| `reports/source-manifest.md` | `0b6d1562a27d00856e93755cddb7b525c53309baa7e5ca0b183aacc707057769` | NOT_VERIFIED |
| `src/data/aggregate.py` | `c60017e97163fad9890e8ce656f15a691041d25ea10e2a84ea37f2303e534075` | NOT_VERIFIED |
| `src/data/audit.py` | `077fda76ccc68517c0ec79e26274491700c53f8a4b5cb7b6ac4e05945f638777` | NOT_VERIFIED |
| `src/data/simulate.py` | `d258c8900478ca08e919c4cc31a936940d76d293c8176bc190b75fad5d62c81a` | NOT_VERIFIED |
| `tests/test_audit_snapshots.py` | `c634e4ef2a187e058c0cdc069a7c392d0c3aef6c5c80b2eff8bac755fab0cd2d` | NOT_VERIFIED |
| `tests/test_simulation.py` | `e6ab0ad81c29543550bef8c651d79b1bceb21982cd7f116c6c30e67d938db595` | NOT_VERIFIED |

Current config hash, synthetic và observed hash đều khớp pins trong manifest/dictionary. Canonical frozen payload: `403548e1bcdbee354d0632c47d72545a1f78b50792f24a76b05ba119f8671037`. Chúng chỉ xác minh internal consistency hiện tại.

Dictionary riêng: SHA-256 `46c822c388a24d883104b1c4b11522fe9cf1814beabb5ef30c5a8db4eb7bb4a6`,169 entries; không được sửa trong lượt này.

## Quyết định còn mở — không tự duyệt

| Question | Evidence | Người có thẩm quyền duyệt | Status |
|---|---|---|---|
| Q-004: hai broad academic domains có đáp ứng rubric “course category” không? | Mapping Table1 7/7, source/version trong metadata và từng row; CSV không category column; SIM_CAT không thay mapping | Giảng viên/course rubric reviewer; chưa có danh tính/ngày/quyết định được cung cấp | PENDING |
| Q-011: chấp nhận onboarding-only hay cần scope giảng dạy; nguồn existing instructors/course/week, q/c/B và roster nào; marketing dùng existing slack; partial-week rule và fungibility nào? | Charter/A-017: q40 signups/instructor-week,c10triệuVND/instructor-week,B2triệuVND/roster-week đều ASSUMED; existing baseline phải độc lập, không suy từ forecast; heuristic không causalROI | Business/operations và marketing reviewer; instructor xác nhận scope học phần; chưa có sign-off thật | PENDING |
| Q-001/G4: AI tạo source/tests TASK-102/103 đã xảy ra có được phép theo PDF p1,4; nếu chưa phù hợp cần remediation gì và cho phép hỗ trợ tới đâu ở các task sau? | User đã cho AI coding theo từng task; không phải instructor consent, không có claim student-authored | Giảng viên/course academic-policy reviewer; chưa có quy định/approval cụ thể được cung cấp | PENDING — G4_PENDING_INSTRUCTOR |

Marketing charter giữ `slack=max(0,q×existing−forecast)`, không dùng capacity sau ceil-staffing để mua budget. Partial weeks phải có covered_days, không tự prorate; domain staffing là tổng course-level plans, chưa giả instructor fungibility. Những bằng chứng số học trước đây không thay business approval.

Các số **3 tuning/2 test origins** và power **NOT_ESTIMATED** trong charter là giới hạn giữ nguyên; không dùng 7 courses, daily rows hoặc seeds làm independent temporal replications. Không đo thêm performance hoặc thay splits.

Cloud/publication Q-002/Q-012/Q-019 **DEFERRED**; đúng người duyệt tại gate sau là account owner/user/team cùng reviewer privacy/release/academic phù hợp. Không coi license metadata hoặc local user coding permission là quyền public/deploy.

## Thay đổi và kết thúc

Tạo duy nhất `reports/task104-open-issues-resolution.md`. Sửa8 Markdown hiện hữu: `AGENTS.md`, `reports/business-understanding.md`, `specs/constitution.md`, `specs/00-understanding.md`, `specs/decisions.md` để bỏ link hỏng; `specs/tasks.md`/`specs/traceability.md` để giới hạn claim historical hashes; `specs/review-report.md` vừa sửa link/claim vừa thêm addendum evidence. Giữ IDs/task states/requirements/calibration/contracts.

**Final integrity (UTC 2026-11-18T00:58:13.713081+00:00): VERIFIED — PASS.** 22/22 SHA-256 hiện tại khớp số đo đầu lượt maintenance (2026-11-18T00:49:13.312280+00:00); dictionary giữ SHA-256 và169 entries. Đây chỉ là kiểm tra scope của lượt review này, **không** xác nhận 22 files UNCHANGED từ trướcTASK-104. Chỉ thêm1 Markdown/sửa8 Markdown/không xóa file; các file dữ liệu/config/source/tests không đổi so số đo đầu lượt này.

`git diff --check` và `git diff --stat` đã thử: cả2 exit129, “Not a git repository”; kết quả Git diff **NOT_VERIFIED / unavailable**, không ghi PASS giả và không git init. Link/anchor và whitespace ở phần sửa được kiểm bằng Python; xem kết quả kiểm tài liệu cuối dưới đây.

**Final links/edited-whitespace verification: VERIFIED — PASS.** Python check UTC 2026-11-18T00:58:59.178932+00:00, exit0: **339 local inline links,0 missing files/anchors**, dictionary169 entries/SHA256 MATCH. Scan loại code fences và kiểm cả anchors, không gọi network để kiểm external links. New report whitespace/conflict-marker check exit0/PASS; không thay thế Git diff check đang unavailable. Không rerun 10 nhóm data assertions sau thay đổi chỉ Markdown vì inputs/config/dictionary không đổi. Một anchor sai trong bản nháp report đã được sửa trước final PASS.

Kết quả issue: **RESOLVED1, VERIFIED2, NOT_VERIFIED1, PENDING3, DEFERRED1**. Đã đóng lỗi liên kết và bổ sung trực tiếp evidence schema/coverage/value-level. Còn thiếu baseline lịch sử xác thực; Q-004/Q-011/G4 chỉ đúng người có thẩm quyền mới duyệt được. Không yêu cầu khôi phục nguồn người dùng đã xóa.

**STOP_AFTER_TASK_104_REVIEW.**

## Phụ lục — exact read-only replay command đã chạy

Chỉ cần chạy lại nếu inputs hoặc assertion logic thay đổi; không dùng lệnh này để tái sinh data hoặc chứng minh integrity lịch sử.

```sh
python3 -B - <<'PY'
from pathlib import Path
import time,datetime,platform
started=datetime.datetime.now(datetime.timezone.utc).isoformat();timer=time.perf_counter();checks=[]
import hashlib,json,re,math
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
text=Path('docs/data-dictionary.md').read_text();definitions={}
for line in text.splitlines():
 if not line.startswith('| '+chr(96)):continue
 cells=[v.strip().replace(r'\|','|') for v in re.split(r'(?<!\\)\|',line)[1:-1]]
 assert len(cells)==6,(cells[0],len(cells))
 assert all(cells),(cells[0],'missing attribute')
 name=cells[0].strip(chr(96));assert name not in definitions,('duplicate',name)
 definitions[name]=[cells[1].strip(chr(96)),*cells[2:]]
p=Path('data/derived/synthetic-enrollment.parquet')
digest=hashlib.sha256(p.read_bytes()).hexdigest()
assert digest=='e719f15b07eb432f4bd329c061f733e2051f5e87b136b75429500cc38262c6f0'
table=pq.read_table(p);frame=table.to_pandas()
manifest=json.loads(table.schema.metadata[b'oulad_task103'])
pandas_meta=json.loads(table.schema.metadata[b'pandas'])
config=json.loads(Path('config/simulation.yaml').read_text())
column_names=[k for k in definitions if not k.startswith(('config','manifest','pandas'))]
assert column_names==table.column_names and len(column_names)==27
for field in table.schema:assert definitions[field.name][0]==str(field.type),(field.name,'Arrow dtype')
assert len(frame)==7672 and frame.drop(columns='scenario_group').notna().all().all()
assert frame.scenario_group.isna().all() and all(f.nullable for f in table.schema)
checks.append('R01_SCHEMA_DICTIONARY')
paths=set();occurrences={};type_errors=[]
def matches_type(value,t):
 if t=='object|null':return value is None or isinstance(value,dict)
 if t=='object':return isinstance(value,dict)
 if t.startswith('array<') and t.endswith('>'):return isinstance(value,list) and all(matches_type(x,t[6:-1]) for x in value)
 if t=='string':return isinstance(value,str)
 if t=='bool':return type(value) is bool
 if t=='int':return type(value) is int
 if t=='float':return type(value) is float and math.isfinite(value)
 if t=='number':return type(value) in (int,float) and math.isfinite(value)
 raise AssertionError(('undefined dictionary type',t))
def walk(value,path,emit=True):
 if emit:
  paths.add(path);occurrences[path]=occurrences.get(path,0)+1
  if path not in definitions:type_errors.append((path,'undocumented'))
  elif not matches_type(value,definitions[path][0]):type_errors.append((path,'type',type(value).__name__,definitions[path][0]))
 if isinstance(value,dict):
  for key,item in value.items():
   norm='{course}' if path.endswith('.calibration.parameters') else '{column}' if path=='manifest.field_provenance' else '{path}' if path.endswith('.source_hashes') else key
   walk(item,path+'.'+norm)
 elif isinstance(value,list):
  for item in value:
   if isinstance(item,dict):walk(item,path+'[]',emit=False)
for name,value in [('config',config),('manifest',manifest),('pandas',pandas_meta)]:walk(value,name)
assert not type_errors,type_errors[:20]
documented_paths=set(definitions)-set(column_names)
assert paths==documented_paths,{'missing':sorted(paths-documented_paths),'extra':sorted(documented_paths-paths)}
checks.append('R02_MANIFEST_TYPES_COVERAGE')
hash_json=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
frozen=config['frozen_calibration'];payload=frozen['payload'];cal=payload['calibration']
assert hashlib.sha256(Path('config/simulation.yaml').read_bytes()).hexdigest()==manifest['config_sha256']
assert hash_json(payload)==frozen['sha256']==manifest['frozen_calibration_sha256']
assert hash_json({k:v for k,v in config.items() if k!='frozen_calibration'})==payload['assumptions_sha256']
assert manifest['sources']==payload['sources'] and manifest['frozen_at']==frozen['frozen_at']
assert manifest['calendar_config']=={k:config[k] for k in manifest['calendar_config']}
assert manifest['feature_allowlist']==config['feature_allowlist']
checks.append('R03_CONFIG_FREEZE_CHAIN')
assert frame.generator_version.eq(config['generator_version']).all() and frame.seed.eq(config['seed']).all()
assert frame.scenario_id.eq('SIM_42_MAIN').all() and (frame.series_id==frame.scenario_id+':'+frame.course_code).all()
assert frame.provenance.eq('SYNTHETIC').all() and frame.coverage_status.eq('COMPLETE').all()
assert frame.enrollments.ge(0).all() and frame.enrollments.dtype=='int64'
assert frame.time_index.between(0,1095).all()
assert frame.date.between(pd.Timestamp(config['start_date']),pd.Timestamp(config['end_date'])).all()
assert ((frame.date-pd.Timestamp(config['start_date'])).dt.days==frame.time_index).all()
assert frame.event_known_at.eq(pd.Timestamp(config['schedule_known_at'])).all() and str(frame.event_known_at.dtype)=='datetime64[ns, UTC]'
assert frame.trend_factor.between(*config['trend_bounds']).all()
def in_domain(series,values):return np.isclose(series.to_numpy()[:,None],np.array(values)[None,:],rtol=1e-12,atol=1e-12).any(axis=1).all()
assert in_domain(frame.weekday_factor,np.array(config['weekday_weights_mon_sun'])/np.mean(config['weekday_weights_mon_sun']))
assert in_domain(frame.semester_factor,[1,config['semester_start_multiplier'],config['semester_end_multiplier'],config['semester_start_multiplier']*config['semester_end_multiplier']])
assert in_domain(frame.holiday_factor,[1,config['holiday_multiplier']]) and in_domain(frame.campaign_factor,[1,config['campaign_multiplier']])
assert np.isfinite(frame[['trend_factor','weekday_factor','semester_factor','holiday_factor','campaign_factor','expected_rate','noise_component']]).all().all()
assert frame.expected_rate.ge(0).all()
np.testing.assert_allclose(frame.noise_component,frame.enrollments-frame.expected_rate,rtol=0,atol=1e-12)
checks.append('R04_ROW_VALUES_RANGES')
mapping={}
for line in Path('docs/metadata/module-domain.md').read_text().splitlines():
 c=[x.strip() for x in line.split('|')[1:-1]]
 if c and re.fullmatch('[A-Z]{3}',c[0]):
  assert c[0] not in mapping;mapping[c[0]]=c[1:]
expected={'AAA':'Social Sciences','BBB':'Social Sciences','CCC':'STEM','DDD':'STEM','EEE':'STEM','FFF':'STEM','GGG':'Social Sciences'}
assert {k:v[0] for k,v in mapping.items()}==expected and set(frame.course_code)==set(expected)
assert (frame.published_domain==frame.course_code.map(expected)).all()
assert frame.published_domain_source.eq(manifest['domain_source']).all() and frame.module_domain_mapping_version.eq(manifest['mapping_version']).all()
assert all(v[1:]==[manifest['domain_source'],manifest['mapping_version']] for v in mapping.values())
assert all(token in definitions['published_domain'][3] for token in ['AAA/BBB/GGG','CCC/DDD/EEE/FFF'])
assert set(manifest['field_provenance'])==set(frame.columns) and all(k in frame.columns for k in manifest['feature_allowlist'])
banned={'expected_rate','noise_component','trend_factor','weekday_factor','semester_factor','holiday_factor','campaign_factor','enrollments'}
assert not banned.intersection(manifest['feature_allowlist']) and set(manifest['diagnostic_only_fields'])==banned-{'enrollments'}
assert len(manifest['feature_allowlist'])==8
checks.append('R05_MAPPING_FEATURE_POLICY')
assert cal['support_end']-cal['support_start']+1==478 and cal['training_dated_total']==13511 and cal['training_run_count']==9
for course,prior in cal['parameters'].items():
 assert len(prior['profile'])==478 and all(0<=x<=1 for x in prior['profile']) and math.isclose(sum(prior['profile']),1,abs_tol=1e-12)
 assert prior['volume']>0 and prior['fallback']==(course=='CCC')
 assert all(re.fullmatch('[A-Z]{3}/2013[BJ]',x) for x in prior['training_runs'])
 assert prior['training_active_days']<=prior['training_window_days'] and prior['unknown_mask_daily_rate']>=prior['zero_policy_daily_rate']>0
 assert frame.loc[frame.course_code.eq(course),'calibration_partition'].eq(prior['partition']).all()
events=manifest['events'];assert len(events)==63 and sum(not e['partial'] for e in events)==21
for e in events:
 assert e['course_code'] in expected and e['known_at']==config['schedule_known_at']
 assert pd.Timestamp(e['semester_end'])==pd.Timestamp(e['cohort_start'])+pd.Timedelta(days=config['semester_duration_days'])
 assert pd.Timestamp(e['profile_start'])==pd.Timestamp(e['cohort_start'])+pd.Timedelta(days=cal['support_start'])
 assert pd.Timestamp(e['profile_end'])==pd.Timestamp(e['cohort_start'])+pd.Timedelta(days=cal['support_end'])
 assert e['base_volume']==cal['parameters'][e['course_code']]['volume']
 assert 0<=e['in_window_expected_volume']<=e['full_expected_volume']+1e-8 and e['seasonal_normalizer']>0
 assert e['partial']==(pd.Timestamp(e['profile_start'])<pd.Timestamp(config['start_date']) or pd.Timestamp(e['profile_end'])>pd.Timestamp(config['end_date']))
assert len(manifest['validation']['ablations'])==7 and len(manifest['validation']['per_course'])==7 and len(manifest['validation']['strength_sensitivity'])==2
checks.append('R06_CALIBRATION_EVENT_METADATA')

assert not frame.duplicated(['scenario_id','course_code','date']).any()
assert not frame.duplicated(['course_code','date']).any()
days=pd.date_range(config['start_date'],config['end_date'],freq='D')
assert len(days)==1096 and frame.date.eq(frame.date.dt.normalize()).all()
for course,g in frame.groupby('course_code'):
 assert len(g)==1096 and pd.DatetimeIndex(g.date.sort_values()).equals(days)
assert int(frame.enrollments.sum())==62247
checks.append('R07_GRAIN_CALENDAR_TARGET_TOTAL')
observed_path=Path('data/derived/observed-enrollment.parquet')
observed_table=pq.read_table(observed_path);obs=observed_table.to_pandas()
om=json.loads(observed_table.schema.metadata[b'oulad_task102'])
assert obs.shape==(5951,9) and not obs.duplicated(['code_module','code_presentation','relative_day']).any()
assert obs.recorded_known_date_signups.dtype=='int64' and obs.recorded_known_date_signups.ge(0).all()
dated=int(obs.recorded_known_date_signups.sum())
undated=sum(q['undated_count'] for q in om['undated_quarantine'])
assert dated==32548 and undated==45 and dated+undated==32593
assert (obs.recorded_known_date_signups>0).sum()==3291 and (obs.recorded_known_date_signups==0).sum()==2660
quarantine={(q['code_module'],q['code_presentation']):q['undated_count'] for q in om['undated_quarantine']}
windows={(w['code_module'],w['code_presentation']):(w['window_start'],w['window_end']) for w in om['observation_window']}
assert len(windows)==22
for key,g in obs.groupby(['code_module','code_presentation']):
 lo,hi=windows[key]
 assert sorted(g.relative_day)==list(range(lo,hi+1))
 assert g.observation_window_start.eq(lo).all() and g.observation_window_end.eq(hi).all()
 assert g.undated_count.eq(quarantine.get(key,0)).all()
 assert (g.missing_day_mask==g.recorded_known_date_signups.eq(0)).all()
 assert g.unknown_mask_signups.isna().equals(g.missing_day_mask)
 assert g.loc[~g.missing_day_mask,'unknown_mask_signups'].equals(g.loc[~g.missing_day_mask,'recorded_known_date_signups'].astype('Int64'))
assert obs.relative_day.min()<0 and om['time_basis']=='RELATIVE'
assert om['zero_policy']=='A-009_ZERO_COMPLETE_ONLY_WITHIN_W_RUN'
checks.append('R08_OBSERVED_RECONCILIATION_WINDOWS')
taskrows=[]
for line in Path('specs/tasks.md').read_text().splitlines():
 if re.match(r'^\| TASK-\d{3} \|',line):
  cells=[s.strip() for s in line.split('|')[1:-1]]
  taskrows.append((cells[0],cells[9]))
assert len(taskrows)==29 and len(dict(taskrows))==29
states={s:sum(v==s for k,v in taskrows) for s in ['DONE','TODO','BLOCKED']}
assert states=={'DONE':8,'TODO':19,'BLOCKED':2}
assert dict(taskrows)['TASK-104']=='DONE' and dict(taskrows)['TASK-105']=='TODO'
checks.append('R09_TASK_REGISTRY')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sources=manifest['sources']
assert sha(observed_path)==sources['observed_sha256']
assert sources['observed_sha256'] in Path('reports/source-manifest.md').read_text()
assert sha('reports/source-manifest.md')==sources['task102_manifest_sha256']
assert sha('src/data/simulate.py')==manifest['generator_sha256']
assert om['source_hashes']==sources['source_hashes']
assert all(sha(p)==h for p,h in sources['source_hashes'].items())
assert sources['dated_count']==dated and sources['undated_count']==undated
checks.append('R10_CURRENT_SOURCE_HASH_CHAIN')
print(json.dumps({'started_utc':started,'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'duration_seconds':round(time.perf_counter()-timer,3),'runtime':{'Python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'pyarrow':__import__('pyarrow').__version__},
 'checks':[{'id':c,'status':'PASS'} for c in checks],'check_groups':len(checks),'failed':0,
 'dictionary_entries':len(definitions),'attributes_per_entry':6,'schema_coverage':'27/27',
 'manifest_coverage':f'{len(paths)}/{len(documented_paths)}',
 'manifest_groups':{name:sum(k==name or k.startswith(name+'.') for k in paths) for name in ['config','manifest','pandas']},
 'concrete_instances':sum(occurrences.values()),'pmf_values':478*7,'events':len(events),
 'synthetic_shape':list(frame.shape),'synthetic_total':int(frame.enrollments.sum()),
 'observed_shape':list(obs.shape),'dated':dated,'undated':undated,'task_states':states,
 'result':'PASS'},ensure_ascii=False))
PY
```

