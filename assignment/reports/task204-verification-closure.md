# TASK-204 — Verification closure

**PASS;TASK-204 DONE/E-207 PASS.** Closure hoàn tất trước TASK-205 implementation. Không sửa thành phần TASK-204 đã PASS.

| Check | Evidence thực chạy | Status |
|---|---|---|
| Native full suite | 74 unique collected/74PASS/0FAIL/0ERROR/0SKIP,exit0,pytest13.98s | PASS |
| Scope/coverage | 78 exact fold/window entries=72 real fits+6final-test LOCKED;48H28/24H56;2688predictions,alpha0.2 | PASS |
| Per-fold contract | Origins/stages/categories/horizons/timestamps/date keys/forecast lengths MATCH manifests | PASS |
| Semantic replay | Two temp replays in suite MATCH;one reloaded projection MATCH approved main params/forecasts/schema/source hashes | PASS |
| Leakage/category guards | Native poison/category/order/test-lock cases from full74suite PASS;no test outcome reads | PASS |
| Integrity current turn | 65/65 protected hashes MATCH baseline `2026-11-18T13:40:01.789799+00:00` through `2026-11-18T13:41:58.870446+00:00` | PASS |
| Historical immutability | Baseline mới không chứng minh lịch sử trước TASK-204 | NOT_VERIFIED |
| Git diff/check/stat | No Git worktree;no git init | NOT_AVAILABLE |

Start `2026-11-18T13:40:01.812055+00:00`,finish `2026-11-18T13:40:18.689207+00:00`;runner16.877s. Python3.12.6,dependencies `{'pytest': '9.1.1', 'pandas': '2.3.3', 'numpy': '1.26.4', 'pyarrow': '25.0.1', 'scipy': '1.16.3', 'statsmodels': '0.15.0', 'scikit-learn': '1.8.0'}`.16 current source/input copies read-only in `/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task205-rgskku10/project`;source-import assertion passed. Approved reports/JSON không overwrite. No skip/deselect;no TASK-201/202/203 suite reruns.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH='/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task205-rgskku10/project' python3 -B -m pytest -q -p no:cacheprovider tests/test_classical.py --basetemp '/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task205-rgskku10/pytest-a' --junitxml '/var/folders/dh/42hmh6_16d3b6lbhrm7j0m240000gn/T/task205-rgskku10/phase-a.xml'
```

Stable semantic digest `d99a5dad6150371e347af3da2345a4adac6808b41d636a184194cc14bc60ea88`. Only measured `runtime_seconds`,`fallback_runtime_seconds`,`pipeline_runtime_seconds` excluded;full JSON bytes vary with timings. Main artifact SHA `162ec9a1f38b02ca4378d3f5160c86cc92a12950b76109a182edcfc952ca58ee` unchanged. PyArrow CPU-cache sysctl warnings nonfatal;real dependencies,no engine mocks for integration.

Final test LOCKED;no metrics/selection/calibration/intervals. H28K18/H56K7,n_effective UNKNOWN,calibration NOT_ESTABLISHED. Rubric/submission PENDING,cloud/publication DEFERRED. TASK-205 E-208 NOT_RUN;next phase implementation/preparation only.

| Protected path | Before = after SHA-256 |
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
| `data/features/category-enrollment.parquet` | `464d1ff32a77dc72eda380112f2f68eea478aab0ea07a0cfd773f9e5705d53ab` |
| `data/processed/observed-enrollment-clean.parquet` | `d645ee849b9b11ec4691e1d49d83f7e354dad51749b8b4682446972aceec521d` |
| `data/processed/synthetic-enrollment-clean.parquet` | `9f56ee6ce4e0cc39ae0c276ad304c89be89c5c2b2a59a848dac1cab331a724e6` |
| `docs/data-contracts.md` | `5bc03621ab8c1504534c36df47646a354ecd9d0ccf4434e13d80ce467d1f1d0b` |
| `docs/data-dictionary.md` | `46c822c388a24d883104b1c4b11522fe9cf1814beabb5ef30c5a8db4eb7bb4a6` |
| `docs/metadata/module-domain.md` | `073cf3aeda534b7e45588d6832b8157d8e9bc22767bca3ba96333ae80117ad14` |
| `docs/reproducibility.md` | `d82ad9a890fbb55c3ccdc75ae6d544019e9bd8efc39ae6695ff66432c98ac2bd` |
| `notebooks/02_eda.ipynb` | `9e57e7d655c1864fe5ed1e00561de3106b08065304732e278567b80d909602c2` |
| `reports/backtest-manifest.json` | `6c5c0631c348ef7687b2799e9ae754c815c447a2abcc809418d74218f9291409` |
| `reports/backtest-manifest.md` | `024dfe1f34743b5bcc8024c1073a9a249f2a1fb81297daf6bdbd985b3bab82a7` |
| `reports/business-understanding.md` | `aa3fbbdd608369f61eec132952c18fc80504e1360f3ff77170518ae62d124fe7` |
| `reports/calibration-feasibility.md` | `8fe16d7a35e07a7d7d910d00d66273b7e531d2b961664bf8ac44e1345d9ef383` |
| `reports/cleaning.md` | `58f1930d744cf4da196e613061b8c1164f3252cc75f986a4ab8540a44c024c5f` |
| `reports/eda.md` | `8b27137e8d1df09f7ad3047b5d687d1ca1b6ac8e8c373ab05380a46f907eae04` |
| `reports/features-manifest.json` | `9f9f7da617c769a02035460287c0182a95309cf4255d8e41fbb032a857022e88` |
| `reports/features.md` | `5b05df8dc981dda1b4c1a34cd7f9cebc7631a87d254886a24defef2e4b934ee2` |
| `reports/figures/eda/01_trend.png` | `f8b7f87c3b0d27439d9d5f273464e16bfabc980267b706336d612d90089bcd89` |
| `reports/figures/eda/02_seasonality.png` | `2ff2759c1b6ae353f149ed258661945008b2f023ff6410d5c79d297040d66d15` |
| `reports/figures/eda/03_acf.png` | `ed45b5f547945e3c7c7566bd80ef12e7623c7555936f568ca5d1435ab28f0ce2` |
| `reports/figures/eda/04_stl.png` | `d18634bf3ecfb8e8db923a8190b24d171bd2a2ce357920acc7a3fbf2c362730e` |
| `reports/figures/eda/05_spikes.png` | `20fae43ccac8b4981c874dbb69999d8064b6d3ce202d31fd461fab41b3853c2c` |
| `reports/figures/eda/06_groups.png` | `cc25e0b64bd34364e3181c650f713df6964110917d0165353bc718616bfb0408` |
| `reports/figures/eda/07_relative_runs.png` | `3fb259279c1279ef81a65c46960ce4851e005c324375f9b5b8f72f7e559d90ed` |
| `reports/figures/m1-review/pre-post-overlay.png` | `dbbbdfaca05d2da123ea461d631685ab43fe9c99106635ad3ba3f4624f239fcf` |
| `reports/leakage-audit.md` | `648a37d8936c53d3a1dcf815f86abf85d84ee9a6253f10b0aa0f55496c1a4f81` |
| `reports/m1-review.md` | `c2f5cb31473cb5f20788c1424c1f6206f7239590d01b58167bef021fd4233be4` |
| `reports/oulad-2014-sensitivity.md` | `38c2a619e85ff4433153102a7469603b8d5893b632eff40f62780cc3c850dce3` |
| `reports/simulation-validation.md` | `1dad96674353c2180795bd8bacf3e7fcdad59c9c676f384b0c57554125f2636a` |
| `reports/source-manifest.md` | `0b6d1562a27d00856e93755cddb7b525c53309baa7e5ca0b183aacc707057769` |
| `reports/task201-verification-closure.md` | `69c05a9c87e0ec8bd50c25f40545fe04587814338b67b7b11229ca98a56c0190` |
| `scripts/m1_postclean_verify.py` | `86dfe797aa7796220bc55b7ac6d3d16f44153ec7d9987d50699b6a57008f908b` |
| `specs/00-understanding.md` | `ebcb0efe38fe0b3e6a75a76031eca9823cdd8c5a0bc9e7782f3f5553dc1e348c` |
| `specs/plan.md` | `a80714db7f1b944eac10167435f4508c630eb6fe51d79d2676250e7d5180a0f1` |
| `specs/spec.md` | `3ee607f74c051affe3cf5793684c6cdd66514ae9adf2cc57d5640f238ae661ce` |
| `src/data/aggregate.py` | `c60017e97163fad9890e8ce656f15a691041d25ea10e2a84ea37f2303e534075` |
| `src/data/audit.py` | `077fda76ccc68517c0ec79e26274491700c53f8a4b5cb7b6ac4e05945f638777` |
| `src/data/clean.py` | `b8d8927858f12fe29fd132310437de248862e3b30bf86d7bafaa906f9b7ea61f` |
| `src/data/simulate.py` | `d258c8900478ca08e919c4cc31a936940d76d293c8176bc190b75fad5d62c81a` |
| `src/evaluation/splits.py` | `e1df01894b929c2ccc864d7b05306002124036696bd91953a2607e454434e918` |
| `src/features/build.py` | `ac26e7fb3a657f267e3ab8e2fdd7bdfe816563ccac47123ebb898616dda746c1` |
| `tests/test_audit_snapshots.py` | `c634e4ef2a187e058c0cdc069a7c392d0c3aef6c5c80b2eff8bac755fab0cd2d` |
| `tests/test_clean.py` | `1c3d3bbae500f7e560d87bcb657e9f353cd6ef277aecb5079600ab59d8a595e2` |
| `tests/test_features.py` | `fa526ae59367242fb622892bfa7b2fd07e7f8dcc0bcd212ae559fffafa2906b5` |
| `tests/test_m1_postclean_verify.py` | `500c238d456423a5092219812c3f8fd8f05d6264b3f89c4e2c63935e7747685f` |
| `tests/test_simulation.py` | `e6ab0ad81c29543550bef8c651d79b1bceb21982cd7f116c6c30e67d938db595` |
| `tests/test_splits.py` | `f777ca2e6ac90a4eb0ec0378699974992c74aa153a4dda94c672d01bd17190ff` |
| `reports/task202-verification-closure.md` | `9cc13f1e70003f979c518b2702f10429ccd32fc173caf4cf4cf926ed400e4143` |
| `src/models/baselines.py` | `5fb2fcab87a55f22425d501fe50206662f464d24186139eb2c03a9af4ea80a3a` |
| `tests/test_baselines.py` | `0975cd2a42de53dd47bf57e920cf04ed747760787d1211d365ddf90b756a75e2` |
| `reports/baselines.md` | `22a7e6684985977dd0ba39c8be04b953fed9bc7dd0d9a987edcc1a8dcfe8fb3f` |
| `src/models/classical.py` | `43d825c36c6d8532f242e268e3f1fca2064bd31a88043c5fad9ad903aaf607bf` |
| `tests/test_classical.py` | `f4cbc6cec153f5ee4e9939ac04baa4b31b99b4432dd2ca467c3afc10750d907e` |
| `reports/classical-models.json` | `162ec9a1f38b02ca4378d3f5160c86cc92a12950b76109a182edcfc952ca58ee` |
| `reports/classical.md` | `2d232feb7ba96b70c93a9f279ab39f7ca73696e2806c294a5125cf2f564b07b7` |
