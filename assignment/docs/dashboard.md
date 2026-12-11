# TASK-302 — Chạy dashboard local

Chỉ local/internal;không cloud/publication/production/submission approval. Dashboard tại `http://127.0.0.1:8501`;API docs tại `http://127.0.0.1:8000/docs`. Root API `/` không có dashboard.

## Môi trường

Python3.12.6,venv `.venv-task302` không dùng system-site-packages. Streamlit1.67.0/Altair6.3.0 và exact packages trong [requirements lock](../requirements-task302.lock);[direct requirements](../requirements-task302.in). FastAPI và pytest cùng interpreter này. Package hệ thống giữ nguyên;pre-existing system conflicts không được sửa và không truyền vào venv.

Tạo lại trên Python3.12.6 tương thích (chỉ sau quyền cài dependency/PyPI hiện hành):

```bash
python3 -m venv .venv-task302
.venv-task302/bin/python -m pip install --index-url https://pypi.org/simple -r requirements-task302.lock
.venv-task302/bin/python -m pip check
```

## API — Terminal 1

Từ repository root:

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 LOKY_MAX_CPU_COUNT=1
.venv-task302/bin/python -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000
```

Thread caps tránh native sklearn import bị treo trong sandbox,đã kiểm chứng bằng import probe;không fit model hoặc thay recipe. Nếu port8000 đang có API đúngversion,không cần chạy instance trùng;hoặc dùng port khác và đổi TASK302_API_URL tương ứng.

## Dashboard — Terminal 2

```bash
TASK302_API_URL=http://127.0.0.1:8000 .venv-task302/bin/python -m streamlit run app/dashboard.py --server.address=127.0.0.1 --server.port=8501 --server.headless=true --browser.gatherUsageStats=false
```

Mở [dashboard local](http://127.0.0.1:8501). Chọn domain STEM/Social Sciences,N1..56 và exactas_of do GET/metadata cung cấp. Default point-first hiển thị computed API bounds nếu có,UNAVAILABLE/null nếu không;strict409 không tự fallback hoặc tái sử dụng forecast cũ. Actual bands không có nominal90%guarantee.

Ví dụ actual EXPLORATORY: `http://127.0.0.1:8501/?domain=STEM&as_of=2026-08-13&horizon=28`. Actual UNAVAILABLE: as_of2025-03-25,H28. N>28 chuyển H56 sensitivity và chỉ chọn dates eligible theo H56. Historical là90 ngày aggregate SYNTHETIC từ frozen TASK201 Parquet,versionkhớp API,labels<=as_of;không đọc future actuals để vẽ/score. Module mapping7/7 là paper metadata,không taxonomy chi tiết hoặc category field của courses.csv.

Daily orange line/bands và weekly point sums/aggregate bands đều API supplied. Blue line chỉ mature synthetic history;dashed rule là cutoff. Weekly partial window ghi covered_days/partial vànullbounds,không prorate staffing. CALIBRATED screenshot trong evidence là controlled TEST FIXTURE ở API riêng,không mode production hoặc actual calibration claim.

## Kiểm thử và evidence

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 LOKY_MAX_CPU_COUNT=1
.venv-task302/bin/python -m pytest tests/test_dashboard.py -q
```

Unit/Streamlit AppTest chỉ test TASK302,không rerun TASK206/207/208 hoặc toàn bộ API suite đãPASS. [Review](../reports/task302-review.md),[JUnit](../reports/task302-run/pytest.xml),[test log](../reports/task302-run/pytest.log),[browser receipt](../reports/task302-run/browser-smoke.json),[verification](../reports/task302-run/verification.json).

Browser smoke helper `scripts/task302_browser_smoke.py` dùng Chrome có sẵn,localports/profile/processes riêng và chụp UI thật;không cài/tải browser. Output screenshots đã có sẽ failclosed để tránh overwrite evidence. Screenshot automation cần quyền mở localprocess/ports;không cần và không cấp cloud approval. Screenshot CALIBRATED fixture luôn marked TEST FIXTURE;không dùng làm businessforecast.
