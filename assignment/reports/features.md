# TASK-201 — Category Feature Engineering

**DONE — 40 unique cases PASS / 0 unresolved FAIL; E-201…E-205 PASS; STOP_AFTER_TASK_201.** Internal scope theo [ADR-020](../specs/decisions.md#adr-020--category-primary-features-và-g6-nội-bộ-task-201). `G6_INTERNAL_APPROVED_FOR_TASK_201`; TASK-107 DONE cho internal DoD. `Q-004_RUBRIC_PENDING`, `AC-NFR-001_SUBMISSION_PENDING` và cloud/publication DEFERRED giữ riêng. TASK-202 TODO/NOT_RUN/NOT_ALLOWED.

## Nguồn, aggregation và schema

Đọc immutable [synthetic-clean](../data/processed/synthetic-enrollment-clean.parquet): **7.672rows/27columns**,7modules,1scenario,1.096days. Group theo `(scenario_id,published_domain,date)`; target `category_enrollments=sum(enrollments)`. Mapping từ [Table1 contract](../docs/metadata/module-domain.md),7/7 đúng, mỗi module chỉ thuộc1category. Validate member set/day, unique source key, count type/nonnegative/null/coverage/source/version, rồi mới aggregate; missing không được fill0.

Output [category-enrollment.parquet](../data/features/category-enrollment.parquet): **2.192rows ×14columns**,2024-01-01..2026-12-31 inclusive,2categoryseries×1.096days,0duplicate keys/0missingdays. **STEM40.314 +Social Sciences21.933 =62.247 registrations**, bằng source total. Module totals và source-row counts bảo toàn; không coi2categories là7independent series.

[Feature manifest](features-manifest.json) và Parquet metadata `oulad_task201` ghi source/config/mapping/builder hashes, grain/target/member roster, availability/feature/missing/encoding/scaling policies. Manifest ngoài Parquet thêm output hash/schema, tránh self-hash circularity. Dictionary27columns frozen không sửa; schema artifact mới được mô tả riêng dưới đây.

| Field | Arrow type | Unit / domain | Logic / provenance / feature policy |
|---|---|---|---|
| scenario_id | string | scenario; SIM_42_MAIN | Giữ scenario identity; không predictor |
| published_domain | string | category; STEM / Social Sciences | External Table1 mapping; train-only one-hot |
| date | timestamp[ns] | calendar day; 2024-01-01..2026-12-31 | SYNTHETIC calendar; không lịch OU thực |
| category_enrollments | int64 | registrations/category-day; integer >=0 | Tổng7module phân đúng2categories; label, chỉ dùng lag lịch sử |
| member_count | int64 | modules/category; STEM4; Social Sciences3 | Mapping membership; metadata không predictor |
| event_known_at | timestamp[ns, tz=UTC] | UTC publication timestamp; 2023-01-01T00:00:00Z trong snapshot | MAX(member publication,schedule publication); availability guard |
| semester_start_flag | bool | boolean; false/true | OR members; checked against published synthetic semester-start schedule |
| semester_end_flag | bool | boolean; false/true | OR members; scheduled duration250 +end window |
| holiday_flag | bool | boolean; false/true | OR members; synthetic holiday calendar |
| campaign_flag | bool | boolean; false/true | OR members; campaign schedule, không realized response |
| time_index | int64 | days since scenario anchor; 0..1095 | DERIVED từ fixed2024-01-01 calendar |
| provenance | string | label; SYNTHETIC_CATEGORY_DERIVED | Không OBSERVED OU demand |
| published_domain_source | string | source locator; EXTERNAL_VERIFIED_PAPER_TABLE_1 | Metadata nguồn đã xác minh trong M1, không network lại |
| module_domain_mapping_version | string | version; OULAD_2017_TABLE_1 | Static mapping lineage, không predictor |

Observed-clean giữ nguyên diagnostic riêng:5.951relative-day rows/32.548dated +45run-level quarantine theo evidence M1, không đo lại totals; SHA-256 được kiểm lại. Không cộng quarantine lặp theo daily rows, không nối relative_day với synthetic date hoặc cộng chéo run thành lịch thực. Không raw-row parsing/VLE/student-level join.

## Supplemental module conservation

Đếm từ currentclean source chỉ để kiểm conservation/độ dị biệt về volume, không chạy lại M1EDA hoặc tạo7forecastingseries. Module AAA2548 so vớiBBB13157 cho thấy không được suy category demand chia đều courses; các module chia sẻ scenario/calendar nên không độc lập.

| Module supplemental | Published category | Synthetic registrations |
|---|---|---|
| AAA | Social Sciences | 2548 |
| BBB | Social Sciences | 13157 |
| CCC | STEM | 9788 |
| DDD | STEM | 10716 |
| EEE | STEM | 7090 |
| FFF | STEM | 12720 |
| GGG | Social Sciences | 6228 |

## Feature availability và missing policy

- Public API trong [build.py](../src/features/build.py): `aggregate_categories`, `training_features`, `recursive_feature_path`, `FeaturePreprocessor`, `run_pipeline`. Không training model hoặc tạo folds.
- `as_of` là **cuối ngàyUTC** của ngày scenario, actual prefix chỉ gồm date<=as_of. Row training ngày d dùng feature_as_of=d−1; labels chỉ có date<=cutoff caller cung cấp. Không đưa current label vào predictor.
- 13numeric predictors: weekday0..6,month1..12,time_index và4flags; lag1/7/14/28; rolling_mean7/28. Rolling dùng **shift(1) trước rolling**, đủ min_periods=window, theo scenario/category riêng.
- Calendar flags đối chiếu với `calendar_config` trong immutable upstream metadata, rồi OR theo các member. Snapshot có cùng lịch giữa modules, nên OR không nhân cường độ theo số modules. Hàm không đọc cohort volume/profile/normalizer hay latent effect factors. 01/02 và01/10 là synthetic term assumptions, không khai giảng OU lịch sử.
- Cả publication của member và lịch chung phải<=origin. Lịch synthetic snapshot biết từ2023-01-01; nếu chưa biết, trainingflags=NaN/feature_ready=false, futurepath fail `Schedule unknown at origin`. Không thay unknown bằngfalse. Futurepath giữ originalorigin ngay cả h>1.
- Cold-start thiếu lag/rolling giữ NaN/feature_ready=false, không zero/backfill/impute. Gaps/member/null actual đã biết gây lỗi. Generated zero hợp lệ vẫn được giữ. Không dự báo vượt calendar đã cung cấp.
- Multistep chỉ đọc actual prefix một lần, sau đó append **caller predictions** vào history. `predict_step` chỉ nhận calendar/static/lag/rolling features, không future label/latent diagnostics. Đây là feature-path interface; callbacks trong tests là fixtures kiểm chứng, không trainedmodel hoặc baseline evaluation.
- Không predictors `expected_rate`, `noise_component`, bất kỳ `*_factor`, future actual target, cohort diagnostics hoặc student identifiers/demographics. Identifier/scenario/member/provenance/publication metadata dùng guard/alignment, không tự thành predictors.

## Train-only encoding và scaling

`FeaturePreprocessor.fit(train,cutoff)` reject rows sau cutoff/feature chưa ready; fit vocabulary chỉ trên train. Default unseen-category=error; option explicit indicator cho category hợp lệ chưa có trong train. `SIM_CAT_*`/unknown taxonomy luôn reject, không được dùng indicator để vượt namespace.

Standard scaler chỉ fit numeric training features, population std(ddof=0),constant std0→1; transform không refit và reject fittedcutoff>forecastorigin hoặc feature_as_of>origin. Tree preprocessing dùng identity vì không cần thay thang đo cho split thresholds; standard là lựa chọn cho model cần normalization, không tự áp cho mọi model. Output với2categories gồm13numeric+2one-hot=15predictors; target không được scale như input.

Actual smoke trên artifact mới với cutoff **2024-12-31** (chỉ kiểm feature availability, **không phải triển khai fold TASK-202**):732historical rows,56cold-start not-ready,**676eligible rows ×15encoded predictors**. Numeric scaler fit đúng676rows này. Hand fixture lag_1=[28,29,30] cho mean29/std=sqrt(2/3); standard output mean0, constant-month scale1. Không fitfull3years hoặc dùng validation/test labels để fit transform.

## Evidence thực chạy

Initial focused suite: 2026-11-18T06:32:02.716651+00:00 → 2026-11-18T06:32:10.616884+00:00; **39PASS/7.04s**, runner7.9s,exit0. Review sauPASS phát hiện failed-refit có thể đổi cutoff trước khi validation kết thúc; sửa fit cập nhật cutoff/parameters cùng lúc sau validation, thêm1regression. Chỉ chạy9affectedcases (E204/E205/pipeline): **9PASS/31deselected/3.02s**, runner3.674s,exit0, 2026-11-18T06:37:20.169405+00:00 → 2026-11-18T06:37:23.843238+00:00. **40unique cases hiệnPASS**, gồm31unaffected initialcases và9affected/newcases; không cộng48executions thành48unique cases. Không rerun M1 suites.

| Evidence | Actual checks | Result |
|---|---|---|
| E-201 / FR-028 | 16cases: actual2192/62247/calendar/mapping7/7/OR/source-version; bad keys/member/target/flag rejects; latent perturbation; historical plan availability/coldstart; latestmember publication | PASS |
| E-202 / FR-029 | 12cases: futuretarget sốlớn/NaN/text không đổi training prefix hoặc35-step feature path; recursive lag dùng predictedhistory; no cross-categorymix; originaloriginplan guard; missinghistory/calendar vàinvalidprediction rejects | PASS |
| E-203 / FR-030 | 2cases: day31label31,lag1/7/14/28=30/24/17/3; rolling7=27,rolling28=16.5; cùngngàylabel perturb không đổi features; scenario vàcategory tách riêng | PASS |
| E-204 / FR-031 | 2cases: train-only vocabulary; unseenerror/indicator; SIM_CAT reject | PASS |
| E-205 / FR-032 | 6cases: atomic failed-refit preserves cutoff/parameters; standard scaler exactfixture/fixedfit; identitytree; targets/diagnostics excluded; reject postcutofffit/later-fitted transform/futureavailability/missingfeatures | PASS |
| Pipeline contract | 2cases: real-source roundtrip/metadata/schema/deterministic byte-identical replay/new-output nooverwrite; sourceSHA mismatch fail trướcwrite | PASS |
| Protected integrity | **41/41 SHA-256 MATCH** từ baseline trước scope/code đến sauactualrun; numeric/test evidence sections M1 byte-identical | PASS |

ActualCLI tạo workspace output sau initialtests; sau atomicfit fix, build vào newtemporary staging root và thay đúng2outputs mới TASK-201 để cập nhật builder lineage hash. Categoryvalues/schema so exact không đổi; integration reruns chỉ ghi temporary output roots. Frozen artifacts không ghi lại. Source/output hashes:

- Synthetic-clean source: `9f56ee6ce4e0cc39ae0c276ad304c89be89c5c2b2a59a848dac1cab331a724e6`.
- Category output: `464d1ff32a77dc72eda380112f2f68eea478aab0ea07a0cfd773f9e5705d53ab`.
- Feature manifest: `9f9f7da617c769a02035460287c0182a95309cf4255d8e41fbb032a857022e88`.

Chạy focused tests khi input/code thay đổi:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -B -m pytest -q -p no:cacheprovider tests/test_features.py
```

Tái tạo vào **output root mới** để không overwrite artifact hiện có:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m src.features.build --root . --output-root /tmp/task201-replay
```

`run_pipeline` refuse overwrite cả artifact/manifest, không tự sửa source khi validationfail. Byte determinism chỉ được kiểm trong cùng engine/runtime, không hứa qua các phiên bản Parquet khác nhau.

## Dependency và giới hạn còn mở

| Issue | Tác động | Disposition / next task |
|---|---|---|
| FE-CAT-01 | Old planned macro-course metric/represented-course eligibility vàAPI sum-course-points không tự trở thành category-primary logic.2categories không tạo7independent series hoặc thêm temporal blocks. | Cần category-aware design review trước TASK-202+/301; không đổi splits/formulas hoặc chạy các task này. |
| FE-CAT-02 | Category forecast không xác định phân bổ demand từngcourse; Q-011existingstaff/course và không giả fungibility vẫn giữ. | TASK-401 cần quyết định phân rã/forecast bổ sung hợp lệ hoặc báo unavailable; không dùng staffing pool hoặc chia ngược theo tỷ lệ tùy ý. |
| Q-004_RUBRIC_PENDING | Internal design đã chốt2categories; formal category rubric chưa nghiệm thu. | Giữ FR-022BLOCKED riêng, không chặn internal TASK-201. |
| AC-NFR-001_SUBMISSION_PENDING | Hồ sơ nghiệm thu submission còn mở. | Không nâng NFR-001PASS hoặc tuyên bố submission-ready. |
| External validity/model accuracy | Chưa có model/backtest/coverage/power results; aggregation không sửa2014sensitivity mismatches hoặc CCCfallback. | TASK-202+chưa thực hiện; giữ limitations M1. |
| Cloud/publication | Ngoài scope. | DEFERRED. |

Không blocker kỹ thuật của TASK-201. Không thay frozen artifacts/calibration/config, không network/install/model/deploy/publish/commit/push.9scope/statusdocs được cập nhật có kiểm soát; 5artifacts mới là source/test/report/categoryParquet/manifest.

## Protected SHA-256 before/after

Hash bytes, không parse7CSV hoặc chạy lại content-audit. Baseline 2026-11-18T06:26:08.601577+00:00; after 2026-11-18T06:38:03.522522+00:00. Hai tài liệu review M1 được sửa phần scope/gate theo yêu cầu, nên không claim full-file hashunchanged: chỉ các numerical/test evidence sections được so exact và giữ nguyên. 41protectedfiles dưới đây không đổibyte.

| Protected path | Before / after SHA-256 (MATCH) |
|---|---|
| `EdTech_Enrollment_Forecasting_Project_Announcement (1).pdf` | `2532aa88f3a781a79db684a7cf672d33d08c98fcf892538b77c27d0802f164f5` |
| `archive/assessments.csv` | `8cc738fb88ad760571d6f2a23059bfee0ffcae3bcd830514c9cbd5c6d5a046f1` |
| `archive/courses.csv` | `4f16eee7454b15e109b0a21a0e43be820e6846ed6f9301bb7feb5ab5ad737a75` |
| `archive/studentAssessment.csv` | `fd5320786328d05af841ee7dd4b5871b9dada3b9fe9d6a3642b2f42635510a6e` |
| `archive/studentInfo.csv` | `7e6f3e474a5eee00639d2a414a6c7e928745823c2d2c2563ca1780145f99b0d6` |
| `archive/studentRegistration.csv` | `0d32676285372aaf2e7a80304e5b274b4fba24313e2ca4c04317225e1ec90170` |
| `archive/studentVle.csv` | `52668253d876c5becbcb72185977152700cecab2942aca807fecc3dd54b937f0` |
| `archive/vle.csv` | `d1b28303dea802ad87b4484e1196e878e06824850b9a4fe8aa34693439fe87e9` |
| `config/simulation.yaml` | `0024978d06d977e11fd540103aa68defd7f7f52609ec374509c0c3e1323c6b27` |
| `data/derived/observed-enrollment.parquet` | `2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c` |
| `data/derived/synthetic-enrollment.parquet` | `e719f15b07eb432f4bd329c061f733e2051f5e87b136b75429500cc38262c6f0` |
| `data/processed/observed-enrollment-clean.parquet` | `d645ee849b9b11ec4691e1d49d83f7e354dad51749b8b4682446972aceec521d` |
| `data/processed/synthetic-enrollment-clean.parquet` | `9f56ee6ce4e0cc39ae0c276ad304c89be89c5c2b2a59a848dac1cab331a724e6` |
| `docs/data-contracts.md` | `5bc03621ab8c1504534c36df47646a354ecd9d0ccf4434e13d80ce467d1f1d0b` |
| `docs/data-dictionary.md` | `46c822c388a24d883104b1c4b11522fe9cf1814beabb5ef30c5a8db4eb7bb4a6` |
| `docs/metadata/module-domain.md` | `073cf3aeda534b7e45588d6832b8157d8e9bc22767bca3ba96333ae80117ad14` |
| `docs/reproducibility.md` | `d82ad9a890fbb55c3ccdc75ae6d544019e9bd8efc39ae6695ff66432c98ac2bd` |
| `notebooks/02_eda.ipynb` | `9e57e7d655c1864fe5ed1e00561de3106b08065304732e278567b80d909602c2` |
| `reports/business-understanding.md` | `aa3fbbdd608369f61eec132952c18fc80504e1360f3ff77170518ae62d124fe7` |
| `reports/cleaning.md` | `58f1930d744cf4da196e613061b8c1164f3252cc75f986a4ab8540a44c024c5f` |
| `reports/eda.md` | `8b27137e8d1df09f7ad3047b5d687d1ca1b6ac8e8c373ab05380a46f907eae04` |
| `reports/figures/eda/01_trend.png` | `f8b7f87c3b0d27439d9d5f273464e16bfabc980267b706336d612d90089bcd89` |
| `reports/figures/eda/02_seasonality.png` | `2ff2759c1b6ae353f149ed258661945008b2f023ff6410d5c79d297040d66d15` |
| `reports/figures/eda/03_acf.png` | `ed45b5f547945e3c7c7566bd80ef12e7623c7555936f568ca5d1435ab28f0ce2` |
| `reports/figures/eda/04_stl.png` | `d18634bf3ecfb8e8db923a8190b24d171bd2a2ce357920acc7a3fbf2c362730e` |
| `reports/figures/eda/05_spikes.png` | `20fae43ccac8b4981c874dbb69999d8064b6d3ce202d31fd461fab41b3853c2c` |
| `reports/figures/eda/06_groups.png` | `cc25e0b64bd34364e3181c650f713df6964110917d0165353bc718616bfb0408` |
| `reports/figures/eda/07_relative_runs.png` | `3fb259279c1279ef81a65c46960ce4851e005c324375f9b5b8f72f7e559d90ed` |
| `reports/figures/m1-review/pre-post-overlay.png` | `dbbbdfaca05d2da123ea461d631685ab43fe9c99106635ad3ba3f4624f239fcf` |
| `reports/oulad-2014-sensitivity.md` | `38c2a619e85ff4433153102a7469603b8d5893b632eff40f62780cc3c850dce3` |
| `reports/simulation-validation.md` | `1dad96674353c2180795bd8bacf3e7fcdad59c9c676f384b0c57554125f2636a` |
| `reports/source-manifest.md` | `0b6d1562a27d00856e93755cddb7b525c53309baa7e5ca0b183aacc707057769` |
| `scripts/m1_postclean_verify.py` | `86dfe797aa7796220bc55b7ac6d3d16f44153ec7d9987d50699b6a57008f908b` |
| `src/data/aggregate.py` | `c60017e97163fad9890e8ce656f15a691041d25ea10e2a84ea37f2303e534075` |
| `src/data/audit.py` | `077fda76ccc68517c0ec79e26274491700c53f8a4b5cb7b6ac4e05945f638777` |
| `src/data/clean.py` | `b8d8927858f12fe29fd132310437de248862e3b30bf86d7bafaa906f9b7ea61f` |
| `src/data/simulate.py` | `d258c8900478ca08e919c4cc31a936940d76d293c8176bc190b75fad5d62c81a` |
| `tests/test_audit_snapshots.py` | `c634e4ef2a187e058c0cdc069a7c392d0c3aef6c5c80b2eff8bac755fab0cd2d` |
| `tests/test_clean.py` | `1c3d3bbae500f7e560d87bcb657e9f353cd6ef277aecb5079600ab59d8a595e2` |
| `tests/test_m1_postclean_verify.py` | `500c238d456423a5092219812c3f8fd8f05d6264b3f89c4e2c63935e7747685f` |
| `tests/test_simulation.py` | `e6ab0ad81c29543550bef8c651d79b1bceb21982cd7f116c6c30e67d938db595` |

**TASK-201 DONE; TASK-202 TODO/NOT_RUN. STOP_AFTER_TASK_201.**

## Final document verification

PASS 2026-11-18T06:41:59.276111+00:00:373local links/anchors,0broken; git diff --no-index --check PASS và diff --stat đã xem; DAGacyclic;29tasks12DONE/15TODO/2BLOCKED;68primaryrequirements31PASS/6BLOCKED/31PLANNED. Hai helper checks ban đầu phát hiện traceability chưa cập nhật5rows và sửa marker tênsection của checker; đã sửa, finalvalidationPASS, không phải lỗi dữ liệu/features.

Files changed:5new (`src/features/build.py`, `tests/test_features.py`, `reports/features.md`, `reports/features-manifest.json`, `data/features/category-enrollment.parquet`);9scope/statusdocs modified (`AGENTS.md`, `specs/tasks.md`, `specs/spec.md`, `specs/00-understanding.md`, `specs/decisions.md`, `specs/traceability.md`, `specs/plan.md`, `specs/review-report.md`, `reports/m1-review.md`). Không Git init/commit/push. STOP_AFTER_TASK_201.
