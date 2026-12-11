# TASK-201 — Verification closure

**PASS — full final-state replay 40/40 cases; deterministic PyArrow replay và integrity đạt. TASK-201 giữ DONE; TASK-202 TODO/NOT_RUN/NOT_ALLOWED. STOP_AFTER_TASK_201_VERIFICATION.**

Phạm vi theo [closure prompt](../CODEX_TASK201_VERIFICATION_CLOSURE.md): chỉ verification trên currentworkspace, không tái triển khai, không dùng ZIP hoặc khôi phục nguồn lịch sử. Chỉ tạo file báo cáo này. [Feature report trước](features.md) và [manifest hiện tại](features-manifest.json) giữ nguyên; evidence mới không thay thế mốc lịch sử bằng xác nhận giả.

## Verdict theo phạm vi evidence

| Check | Status | Evidence thực chạy |
|---|---|---|
| Dependency/import preflight | PASS | Python/pytest/pandas/NumPy/PyArrow và3source imports thành công, không install/network |
| Full final-state pytest | VERIFIED / PASS | **40distinctcases/40PASS,0FAIL,0ERROR,0SKIP,0XFAIL,0XPASS**, một lượt trên source cuối cùng; không cộng39+9lượt trước |
| PyArrow replay2freshtemporaryroots | VERIFIED / PASS | 2.192×14; schema/keys/target/flags/provenance vàmọi14columns khớp main;eachreplay30.688cells/0diff |
| Byte/manifest determinism | BYTE_REPLAY_IDENTICAL | ReplayA=ReplayB=main cho Parquet vàmanifest bytes; metadata cũngkhớp |
| Recorded41hashes vs current | CURRENT_HASH_MATCH | Đọc bytes độc lập lượt này:41/41currenthash khớp bảnghash trong features.md |
| Closure start→finish integrity | VERIFIED / PASS | **44/44mandatory files MATCH**:41protected+build.py/categoryParquet/manifest; thêm11guards gồmtest/featuresreport/currentstatusdocs;**55/55MATCH** |
| Pre-TASK-201 historical immutability | HISTORICAL_NOT_VERIFIED | Chưa xác lập được baseline trướcTASK201 có provenance thời gian xác thực độc lập; record41hashes/before-aftertimestamps cũ làAGENT_REPORTED. Currentmatch không tự chứng minh bất biến lịch sử |
| Local documentation links | PASS | 23existingactiveMarkdown docs/445local links/anchors,0broken; report mới được kiểm riêng cuối lượt |
| git diff --check | NOT_AVAILABLE | Workspace không phảiGitworktree; `git rev-parse --is-inside-work-tree` exit128. Không gitinit hoặc thay bằng claimGitPASS |
| Source/test/manifest changes | NONE | Không tìm thấy lỗi logic có thể tái hiện; không bổ sung tests hoặc chỉnhAPI/freeze/artifacts |

Không có `TASK201_CLOSURE_BLOCKED` do fullpytest/parityfail. Giới hạn lịch sử vẫn NOT_VERIFIED và không phải lỗi code. Rubric/submission PENDING, cloud/publication DEFERRED; các dependency category-aware metrics/eligibility và category→course staffing vẫn giữ cho downstream, không xử lý TASK-202.

## Environment và preflight

- Python: `3.12.6 (v3.12.6:a4a2d2b0d85, Sep  6 2024, 16:08:03) [Clang 13.0.0 (clang-1300.0.29.30)]`.
- Executable: `/Library/Frameworks/Python.framework/Versions/3.12/bin/python3`.
- Platform: `macOS-12.7.6-x86_64-i386-64bit`.
- pytest **9.1.1**; pandas **2.3.3**; NumPy **1.26.4**; PyArrow **25.0.1**.
- Imports: `src.data.clean`, `src.data.aggregate`, `src.data.audit` từ đúng sourcepaths hiện tại; không gọi pipeline M1.
- PyArrow main vàreplay footer: `parquet-cpp-arrow version 25.0.1`. Có3nonfatalCPU-cache `sysctlbyname` warnings trongsandbox; imports/replay đều hoàn tất, không dependencyblocker.
- Preflight start **2026-11-18T08:28:37.998209+00:00**, baseline completed **2026-11-18T08:28:41.576606+00:00**; post-run **2026-11-18T08:32:24.735801+00:00**,UTC.
- [Source contract](../docs/data-contracts.md), [source manifest](source-manifest.md), AC-FR-028…032, [builder](../src/features/build.py), [tests](../tests/test_features.py), currentParquet/manifest đã đọc; không raw-row scan/VLE/EDA/model/fold implementation.

## Full pytest trên phiên bản source cuối cùng

Lệnh thực chạy từ workspace; JUnit chỉ ghi vào thư mục tạm, không chọn/deselect test:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m pytest -q -p no:cacheprovider tests/test_features.py --junitxml '/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task201-closure-go05rgc4/full-final-state.xml'
```

`PYTEST_DISABLE_PLUGIN_AUTOLOAD=UNSET`. Runner dùng đúngPythonexecutable ở trên. Start **2026-11-18T08:29:02.960043+00:00**,finish **2026-11-18T08:29:12.950495+00:00**,pytest **6.84s**,runner **9.99s**,exit**0**.

```text
........................................                                 [100%]
40 passed in 6.84s
```

JUnit kiểm40distinctnames,0failure/error/skipped nodes; stdout không xfailed/xpassed. Phân bổ **E20116/E20212/E2032/E2042/E2056 +2pipelinecontractcases =40**. Source hashes trước/sau:

- `src/features/build.py`: `ac26e7fb3a657f267e3ab8e2fdd7bdfe816563ccac47123ebb898616dda746c1`.
- `tests/test_features.py`: `fa526ae59367242fb622892bfa7b2fd07e7f8dcc0bcd212ae559fffafa2906b5`.

| Thành phần | Existing test đã thực chạy | Kết quả |
|---|---|---|
| Lag1/7/14/28,shifted rolling7/28 | `test_e203_hand_calculated_shifted_lags_and_rolling` | PASS:lag30/24/17/3,rolling27/16.5;currenttarget perturb không đổi predictors |
| Recursive horizon35/futureactual poisoning | `test_e202_future_target_perturbation_cannot_change_feature_path[large/missing/text]` | PASS:3cases,35-step path và historicalprefix unchanged |
| Recursive predictedhistory/no categorymix | `test_e202_recursive_lags_use_prior_predictions_and_no_category_mixing` | PASS:h2lag1 dùng h1prediction;h8lag7 dùng h1prediction;categories tách riêng |
| Original-origin publicationguard | `test_e202_schedule_known_at_original_origin_not_later_step` | PASS:plan chỉ biết ở bước sau vẫn bị reject tại originalorigin |
| Known-at-origin/coldstart | `test_e201_historical_availability_and_warmup; test_e201_unknown_historical_plan_is_missing_not_false` | PASS:732rows,676ready/56coldstart;unknownplanNaN,khôngfalse/zero fill |
| Train-only encoding/unseen | `test_e204_train_only_encoder_with_explicit_unseen_policy; test_e204_simulated_category_cannot_enter_published_namespace` | PASS:trainvocabulary,unseenerror/indicator;SIM_CATreject |
| Train-only fit/transform/scaling | `6test_e205 cases, gồm failed_refit_preserves_cutoff_and_parameters` | PASS:cutoffguards,standard exactfixture,identitytree,atomicfailedfit;target/diagnostics excluded |
| Mapping/membership/scenario separation | `test_e201_actual_category_snapshot_and_conservation; test_e203_scenarios_are_separate` | PASS:7/7mapping,4STEM/3Social,scopekeys vàcounts conserved |

Các tests hiện có đã bao phủ đủ thành phần được closure yêu cầu; **không thêm test**, không claim đây là chứng minh tuyệt đối mọi khả năng leakage. Đây là xác minh bounded TASK-201, không modelaccuracy/backtest/externalvalidity hoặc acceptance TASK-202.

## Deterministic replay qua PyArrow

Lệnh helper tạm thực chạy thành công, với projectroot trên importpath:

```sh
PYTHONPATH='/Users/minhdt/Desktop/Project BA' PYTHONDONTWRITEBYTECODE=1 python3 -u -B '/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task201-closure-go05rgc4/replay.py'
```

Successfulpair start **2026-11-18T08:31:22.291358+00:00**,finish **2026-11-18T08:31:23.128908+00:00**,exit0. `run_pipeline(root,output_root)` gọi2lần trong2fresh`TemporaryDirectory` mới; outputroot khác workspace. Contextmanager đã xóa cả2replayroots sau kiểm tra. Testsintegration cũng chỉ ghi `tmp_path`; không gọi defaultoutputroot.

PyArrow đọc3Parquets,sort/alignment theo scenario/category/date,assert unique2192keys vàcompareall14columns exact, physicalschema/types/nullability cùng fullmetadata. Mỗi category1096contiguousdays2024-01-01..2026-12-31; **STEM40.314,SocialSciences21.933,total62.247**. Targetinteger/nonnegative;flags/provenance/source/version vàmembercounts trongfullcolumnparity. ParquetSHA được so vớimanifest;memberroster/schema/source/builderlineage đều khớp.

| Comparison | Values/schema | Full metadata | Parquet SHA-256 | Manifest SHA-256 |
|---|---|---|---|---|
| Replay1 vs main | 14/14columns,30.688key-aligned cells exact;0diff | MATCH | `464d1ff32a77dc72eda380112f2f68eea478aab0ea07a0cfd773f9e5705d53ab` | `9f9f7da617c769a02035460287c0182a95309cf4255d8e41fbb032a857022e88` |
| Replay2 vs main | 14/14columns,30.688key-aligned cells exact;0diff | MATCH | `464d1ff32a77dc72eda380112f2f68eea478aab0ea07a0cfd773f9e5705d53ab` | `9f9f7da617c769a02035460287c0182a95309cf4255d8e41fbb032a857022e88` |

Hai replaymanifest semantic/byteidentical với nhau vàmain; không có `BYTE_REPLAY_NOT_IDENTICAL`, không overwrite artifactchính. Kết quả này chỉ cho currentcode/input/runtime; không chứng minh byteidentity quaengineversions khác.

**Ghi nhận verifier-only adjustments:** helper tạm ban đầu chưa có projectroot trên importpath (`ModuleNotFoundError: src`,pipeline chưa chạy); đã thêm `PYTHONPATH`. Lượt tiếp theo đã qua schema/value checks nhưng helper so Pythonmembertuples với JSONarrays trực tiếp; sửa helper bằng JSONcanonicalization trước compare. Đây là khác biệt transport tuple→list, không target/schema/manifest artifact mismatch. Không sửa source/test/manifest. Sau sửahelper, successfulpair ở trên hoàn tất2freshreplays. Các output của lần helper dừng sớm cũng đượcTemporaryDirectorycleanup; không giấu các lần thử thành fullpytest/parityPASS.

## SHA-256 — closure baseline và giới hạn lịch sử

Danh sách41protected lấy nguyên từ evidence [features.md](features.md); thêm3mandatoryTASK201artifacts tạo core44.11extraguards gồm `tests/test_features.py`, feature report và9scope/statusdocs (AGENTS vàM1review nằm trong9file này); tổng55files. Bảng dưới ghi một SHA khi **đầu=cuối**; mỗi giá trị được đo bằngchunkedbytehash, không parseCSV.5manifestreferences builder/output/source/config/mapping đềuCURRENT_HASH_MATCH.

**Phân biệt rõ:** bảngrecorded41 vàtimestamps cũ được kế thừa, không phải Gitbaseline có thể xác thực thời điểm. Lượt này xác minh currentfilehash vàbảo toàn từ đầuclosure; không dựng lại baseline/trạng thái đã xóa, không suy mọi file đã bất biến xuyên suốtTASK201 hoặc trướcTASK104. `HISTORICAL_NOT_VERIFIED` giữ nguyên.

| File | Nhóm | SHA-256 đầu = cuối closure | Current vs recorded TASK-201 |
|---|---|---|---|
| `AGENTS.md` | 11extra guards | `d7d81bde091e2d9134e8065669915b1bf23c14959a90e3ccad3574804e0419fb` | closure baseline MATCH |
| `EdTech_Enrollment_Forecasting_Project_Announcement (1).pdf` | 41protected | `2532aa88f3a781a79db684a7cf672d33d08c98fcf892538b77c27d0802f164f5` | CURRENT_HASH_MATCH |
| `archive/assessments.csv` | 41protected | `8cc738fb88ad760571d6f2a23059bfee0ffcae3bcd830514c9cbd5c6d5a046f1` | CURRENT_HASH_MATCH |
| `archive/courses.csv` | 41protected | `4f16eee7454b15e109b0a21a0e43be820e6846ed6f9301bb7feb5ab5ad737a75` | CURRENT_HASH_MATCH |
| `archive/studentAssessment.csv` | 41protected | `fd5320786328d05af841ee7dd4b5871b9dada3b9fe9d6a3642b2f42635510a6e` | CURRENT_HASH_MATCH |
| `archive/studentInfo.csv` | 41protected | `7e6f3e474a5eee00639d2a414a6c7e928745823c2d2c2563ca1780145f99b0d6` | CURRENT_HASH_MATCH |
| `archive/studentRegistration.csv` | 41protected | `0d32676285372aaf2e7a80304e5b274b4fba24313e2ca4c04317225e1ec90170` | CURRENT_HASH_MATCH |
| `archive/studentVle.csv` | 41protected | `52668253d876c5becbcb72185977152700cecab2942aca807fecc3dd54b937f0` | CURRENT_HASH_MATCH |
| `archive/vle.csv` | 41protected | `d1b28303dea802ad87b4484e1196e878e06824850b9a4fe8aa34693439fe87e9` | CURRENT_HASH_MATCH |
| `config/simulation.yaml` | 41protected | `0024978d06d977e11fd540103aa68defd7f7f52609ec374509c0c3e1323c6b27` | CURRENT_HASH_MATCH |
| `data/derived/observed-enrollment.parquet` | 41protected | `2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c` | CURRENT_HASH_MATCH |
| `data/derived/synthetic-enrollment.parquet` | 41protected | `e719f15b07eb432f4bd329c061f733e2051f5e87b136b75429500cc38262c6f0` | CURRENT_HASH_MATCH |
| `data/features/category-enrollment.parquet` | 3TASK201artifacts | `464d1ff32a77dc72eda380112f2f68eea478aab0ea07a0cfd773f9e5705d53ab` | manifest builder/output hash MATCH |
| `data/processed/observed-enrollment-clean.parquet` | 41protected | `d645ee849b9b11ec4691e1d49d83f7e354dad51749b8b4682446972aceec521d` | CURRENT_HASH_MATCH |
| `data/processed/synthetic-enrollment-clean.parquet` | 41protected | `9f56ee6ce4e0cc39ae0c276ad304c89be89c5c2b2a59a848dac1cab331a724e6` | CURRENT_HASH_MATCH |
| `docs/data-contracts.md` | 41protected | `5bc03621ab8c1504534c36df47646a354ecd9d0ccf4434e13d80ce467d1f1d0b` | CURRENT_HASH_MATCH |
| `docs/data-dictionary.md` | 41protected | `46c822c388a24d883104b1c4b11522fe9cf1814beabb5ef30c5a8db4eb7bb4a6` | CURRENT_HASH_MATCH |
| `docs/metadata/module-domain.md` | 41protected | `073cf3aeda534b7e45588d6832b8157d8e9bc22767bca3ba96333ae80117ad14` | CURRENT_HASH_MATCH |
| `docs/reproducibility.md` | 41protected | `d82ad9a890fbb55c3ccdc75ae6d544019e9bd8efc39ae6695ff66432c98ac2bd` | CURRENT_HASH_MATCH |
| `notebooks/02_eda.ipynb` | 41protected | `9e57e7d655c1864fe5ed1e00561de3106b08065304732e278567b80d909602c2` | CURRENT_HASH_MATCH |
| `reports/business-understanding.md` | 41protected | `aa3fbbdd608369f61eec132952c18fc80504e1360f3ff77170518ae62d124fe7` | CURRENT_HASH_MATCH |
| `reports/cleaning.md` | 41protected | `58f1930d744cf4da196e613061b8c1164f3252cc75f986a4ab8540a44c024c5f` | CURRENT_HASH_MATCH |
| `reports/eda.md` | 41protected | `8b27137e8d1df09f7ad3047b5d687d1ca1b6ac8e8c373ab05380a46f907eae04` | CURRENT_HASH_MATCH |
| `reports/features-manifest.json` | 3TASK201artifacts | `9f9f7da617c769a02035460287c0182a95309cf4255d8e41fbb032a857022e88` | closure baseline MATCH |
| `reports/features.md` | 11extra guards | `5b05df8dc981dda1b4c1a34cd7f9cebc7631a87d254886a24defef2e4b934ee2` | closure baseline MATCH |
| `reports/figures/eda/01_trend.png` | 41protected | `f8b7f87c3b0d27439d9d5f273464e16bfabc980267b706336d612d90089bcd89` | CURRENT_HASH_MATCH |
| `reports/figures/eda/02_seasonality.png` | 41protected | `2ff2759c1b6ae353f149ed258661945008b2f023ff6410d5c79d297040d66d15` | CURRENT_HASH_MATCH |
| `reports/figures/eda/03_acf.png` | 41protected | `ed45b5f547945e3c7c7566bd80ef12e7623c7555936f568ca5d1435ab28f0ce2` | CURRENT_HASH_MATCH |
| `reports/figures/eda/04_stl.png` | 41protected | `d18634bf3ecfb8e8db923a8190b24d171bd2a2ce357920acc7a3fbf2c362730e` | CURRENT_HASH_MATCH |
| `reports/figures/eda/05_spikes.png` | 41protected | `20fae43ccac8b4981c874dbb69999d8064b6d3ce202d31fd461fab41b3853c2c` | CURRENT_HASH_MATCH |
| `reports/figures/eda/06_groups.png` | 41protected | `cc25e0b64bd34364e3181c650f713df6964110917d0165353bc718616bfb0408` | CURRENT_HASH_MATCH |
| `reports/figures/eda/07_relative_runs.png` | 41protected | `3fb259279c1279ef81a65c46960ce4851e005c324375f9b5b8f72f7e559d90ed` | CURRENT_HASH_MATCH |
| `reports/figures/m1-review/pre-post-overlay.png` | 41protected | `dbbbdfaca05d2da123ea461d631685ab43fe9c99106635ad3ba3f4624f239fcf` | CURRENT_HASH_MATCH |
| `reports/m1-review.md` | 11extra guards | `c2f5cb31473cb5f20788c1424c1f6206f7239590d01b58167bef021fd4233be4` | closure baseline MATCH |
| `reports/oulad-2014-sensitivity.md` | 41protected | `38c2a619e85ff4433153102a7469603b8d5893b632eff40f62780cc3c850dce3` | CURRENT_HASH_MATCH |
| `reports/simulation-validation.md` | 41protected | `1dad96674353c2180795bd8bacf3e7fcdad59c9c676f384b0c57554125f2636a` | CURRENT_HASH_MATCH |
| `reports/source-manifest.md` | 41protected | `0b6d1562a27d00856e93755cddb7b525c53309baa7e5ca0b183aacc707057769` | CURRENT_HASH_MATCH |
| `scripts/m1_postclean_verify.py` | 41protected | `86dfe797aa7796220bc55b7ac6d3d16f44153ec7d9987d50699b6a57008f908b` | CURRENT_HASH_MATCH |
| `specs/00-understanding.md` | 11extra guards | `ebcb0efe38fe0b3e6a75a76031eca9823cdd8c5a0bc9e7782f3f5553dc1e348c` | closure baseline MATCH |
| `specs/decisions.md` | 11extra guards | `53ecebbe341b7c78d7321adba94975df1e4509e70a6137570bf5ad6d5484968a` | closure baseline MATCH |
| `specs/plan.md` | 11extra guards | `a80714db7f1b944eac10167435f4508c630eb6fe51d79d2676250e7d5180a0f1` | closure baseline MATCH |
| `specs/review-report.md` | 11extra guards | `cf3a1b4e233fe756772a128735b29aaa29f04ff349d31f805679899f671839f4` | closure baseline MATCH |
| `specs/spec.md` | 11extra guards | `3ee607f74c051affe3cf5793684c6cdd66514ae9adf2cc57d5640f238ae661ce` | closure baseline MATCH |
| `specs/tasks.md` | 11extra guards | `6c8cac7ceb74b3c068cce05ea8bd5fe268475d517ae5062bdec2b6f0d8cb0d00` | closure baseline MATCH |
| `specs/traceability.md` | 11extra guards | `2380bb8f04489e3df81d44c8b8ee5495396a760a1d35bac28b3693383376bcb9` | closure baseline MATCH |
| `src/data/aggregate.py` | 41protected | `c60017e97163fad9890e8ce656f15a691041d25ea10e2a84ea37f2303e534075` | CURRENT_HASH_MATCH |
| `src/data/audit.py` | 41protected | `077fda76ccc68517c0ec79e26274491700c53f8a4b5cb7b6ac4e05945f638777` | CURRENT_HASH_MATCH |
| `src/data/clean.py` | 41protected | `b8d8927858f12fe29fd132310437de248862e3b30bf86d7bafaa906f9b7ea61f` | CURRENT_HASH_MATCH |
| `src/data/simulate.py` | 41protected | `d258c8900478ca08e919c4cc31a936940d76d293c8176bc190b75fad5d62c81a` | CURRENT_HASH_MATCH |
| `src/features/build.py` | 3TASK201artifacts | `ac26e7fb3a657f267e3ab8e2fdd7bdfe816563ccac47123ebb898616dda746c1` | manifest builder/output hash MATCH |
| `tests/test_audit_snapshots.py` | 41protected | `c634e4ef2a187e058c0cdc069a7c392d0c3aef6c5c80b2eff8bac755fab0cd2d` | CURRENT_HASH_MATCH |
| `tests/test_clean.py` | 41protected | `1c3d3bbae500f7e560d87bcb657e9f353cd6ef277aecb5079600ab59d8a595e2` | CURRENT_HASH_MATCH |
| `tests/test_features.py` | 11extra guards | `fa526ae59367242fb622892bfa7b2fd07e7f8dcc0bcd212ae559fffafa2906b5` | closure baseline MATCH |
| `tests/test_m1_postclean_verify.py` | 41protected | `500c238d456423a5092219812c3f8fd8f05d6264b3f89c4e2c63935e7747685f` | CURRENT_HASH_MATCH |
| `tests/test_simulation.py` | 41protected | `e6ab0ad81c29543550bef8c651d79b1bceb21982cd7f116c6c30e67d938db595` | CURRENT_HASH_MATCH |

## Scope cuối lượt

Trước khi tạo report, workspace inventory không thêm/xóa file và55guardhashes không đổi. Chỉ thêm `reports/task201-verification-closure.md`; không sửaAGENTS/taskregistry/spec/source/tests/manifest/data/config/generator/dictionary/notebook/figures/M1/EDA. TASK-201 giữDONE, TASK-202 giữTODO/NOT_RUN, mọi gate chưa nghiệm thu giữ nguyên. Báo cáoclosure chứa evidence mới nên không cần sửatraceability/review-report chỉ để lặp lại.

`git diff --check` **NOT_AVAILABLE**: `fatal: not a git repository (or any of the parent directories): .git`. Local links của report mới: **8/8 PASS**,0broken; whitespace/trailing-space check **PASS**, thời điểm **2026-11-18T08:35:41.167437+00:00**. Cộng với445links của23existingdocs đã kiểm: **453local links PASS**. Workspace chỉ có1file mới này;0source/test/manifest/statusdoc changes. `git diff --check` vẫn NOT_AVAILABLE (không Gitworktree). Không Gitinit/reset/commit/push, network/install/deploy/publication.

## Appendix — helper thực chạy (temporary, không thêm source vào repository)

```python
from pathlib import Path
import json, tempfile, datetime, hashlib
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from src.features import build as fe

root = Path.cwd()
scratch = Path("/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task201-closure-go05rgc4")
tests = json.loads((scratch / "full-final-state.json").read_text())
assert tests["accepted"], "Full final-state pytest must pass before replay"
started = datetime.datetime.now(datetime.timezone.utc).isoformat()
main_manifest = json.loads((root / fe.MANIFEST).read_text())
main = pq.read_table(root / fe.OUTPUT)

def align(table):
    assert table.num_rows == 2192 and table.num_columns == 14
    assert table.schema.equals(main.schema, check_metadata=False)
    key_values = list(zip(*(table[name].to_pylist() for name in fe.KEYS)))
    assert len(key_values) == len(set(key_values)) == 2192
    for domain, expected in {"STEM": 40314, "Social Sciences": 21933}.items():
        group = table.filter(pc.equal(table["published_domain"], domain))
        assert group.num_rows == 1096
        assert pc.sum(group[fe.TARGET]).as_py() == expected
        dates = sorted(group["date"].to_pylist())
        assert str(dates[0].date()) == "2024-01-01"
        assert str(dates[-1].date()) == "2026-12-31"
        assert all((y - x).days == 1 for x, y in zip(dates, dates[1:]))
    assert pc.sum(table[fe.TARGET]).as_py() == 62247
    return table.take(pc.sort_indices(table, sort_keys=[(name, "ascending") for name in fe.KEYS]))

main_aligned = align(main)
runs = []
roots = []
with tempfile.TemporaryDirectory(prefix="replay-a-", dir=scratch) as one, \
     tempfile.TemporaryDirectory(prefix="replay-b-", dir=scratch) as two:
    for directory in [one, two]:
        destination = Path(directory)
        roots.append(str(destination))
        returned = fe.run_pipeline(root, destination)
        replay = pq.read_table(destination / fe.OUTPUT)
        aligned = align(replay)
        columns = {name: main_aligned[name].equals(aligned[name]) for name in main.column_names}
        assert all(columns.values()), columns
        assert main_aligned.equals(aligned, check_metadata=False)
        manifest_text = (destination / fe.MANIFEST).read_text()
        document = json.loads(manifest_text)
        # JSON transport represents Python member tuples as arrays/lists.
        assert json.loads(json.dumps(returned)) == document
        assert fe.sha256(destination / fe.OUTPUT) == document["output_sha256"]
        assert document["builder_sha256"] == fe.sha256(root / "src/features/build.py")
        assert document["source_sha256"] == fe.sha256(root / fe.SOURCE)
        assert document["members"] == main_manifest["members"]
        assert document["schema"] == main_manifest["schema"]
        runs.append({
            "temporary_root": str(destination),
            "shape": [replay.num_rows, replay.num_columns],
            "all_14_columns_equal_to_main": columns,
            "key_aligned_cells_compared": replay.num_rows * replay.num_columns,
            "full_metadata_equal_to_main": main.schema.equals(replay.schema, check_metadata=True),
            "output_sha256": fe.sha256(destination / fe.OUTPUT),
            "manifest_sha256": fe.sha256(destination / fe.MANIFEST),
            "manifest_semantic_equal_to_main": document == main_manifest,
            "manifest_byte_equal_to_main": manifest_text == (root / fe.MANIFEST).read_text(),
            "schema": {f.name: str(f.type) for f in replay.schema},
            "parquet_created_by": pq.read_metadata(destination / fe.OUTPUT).created_by,
        })
    pair_byte_equal = runs[0]["output_sha256"] == runs[1]["output_sha256"]
    pair_manifest_equal = runs[0]["manifest_sha256"] == runs[1]["manifest_sha256"]
    main_byte_equal = all(r["output_sha256"] == fe.sha256(root / fe.OUTPUT) for r in runs)
    main_manifest_equal = all(r["manifest_sha256"] == fe.sha256(root / fe.MANIFEST) for r in runs)
    result = {
        "started_utc": started,
        "finished_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "pyarrow_version": pa.__version__,
        "main_parquet_created_by": pq.read_metadata(root / fe.OUTPUT).created_by,
        "runs": runs,
        "category_totals": {"STEM": 40314, "Social Sciences": 21933},
        "total": 62247,
        "pair_byte_equal": pair_byte_equal,
        "pair_manifest_byte_equal": pair_manifest_equal,
        "main_byte_equal": main_byte_equal,
        "main_manifest_byte_equal": main_manifest_equal,
        "byte_status": "BYTE_REPLAY_IDENTICAL" if all([pair_byte_equal, pair_manifest_equal, main_byte_equal, main_manifest_equal]) else "BYTE_REPLAY_NOT_IDENTICAL",
        "value_schema_parity": "PASS",
    }
result["temporary_outputs_removed"] = all(not Path(p).exists() for p in roots)
assert result["temporary_outputs_removed"]
(scratch / "replay.json").write_text(json.dumps(result, ensure_ascii=False, indent=2))
print(json.dumps({k: v for k, v in result.items() if k != "runs"}, ensure_ascii=False, indent=2))
print("Each replay: 2192 rows x 14 columns, 30688 key-aligned cells equal; flags/provenance included.")
```

**STOP_AFTER_TASK_201_VERIFICATION.**
