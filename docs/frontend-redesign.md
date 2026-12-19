# EdForecast — frontend local

Triển khai theo `design_spec.md` của owner ngày 19/12/2026, trên nhánh `UI-update`, từ main `4333ae5`. Bản local được kiểm tra ban đầu trên `frontend/edforecast-redesign`; receipt giữ tên nhánh tại thời điểm kiểm tra. Scope chỉ gồm presentation, tests frontend và hướng dẫn chạy. Toàn bộ UI mới dùng tiếng Anh.

## Chạy

Dùng môi trường và API theo README root. Giữ pin hiện có, rồi thay entry Streamlit bằng:

```bash
export TASK303_RELEASE_SHA256=04ea0d1645624f2d8eb29dfbc39ca413cf235eab7babc2e40715f78c7fa1c133
export TASK303_LOCAL=1
export TASK303_API_URL=http://127.0.0.1:8001
python -m streamlit run deploy/task303/frontend.py --server.address=127.0.0.1 --server.port=8501 --server.headless=true --browser.gatherUsageStats=false --theme.base=light --theme.primaryColor='#2563eb'
```

Không cần train, score, calibration, data generation hoặc đổi dependency. Không sửa `.streamlit/config.toml` đang nằm trong manifest. CSS được scope trong frontend và dùng native widgets, không dùng generated class names. Inter dùng system fallback nếu chưa có trên máy.

Frontend mới là entry riêng vì cả `app/dashboard.py` và `deploy/task303/dashboard.py` cũ nằm trong release manifest đã pin. Hai file này, backend `deploy/task303/api.py`, `release.py`, manifest, dữ liệu và toàn bộ assignment giữ nguyên. API-origin allowlist, timeout bounds, kiểm version, eligibility, provenance và fail-closed behavior dùng lại code cũ; không có đường bỏ qua integrity.

## Các màn hình và nguồn

| Màn hình | Nội dung / nguồn |
|---|---|
| Forecast Overview | `/metadata`, `/forecast`, history window hiện có; ba KPI, daily/weekly, N=1 marker, bảng và CSV |
| Data & Insights | Attribution, lineage, EDA figures đã lưu, feature manifest, simulation config và dictionary |
| Model Performance | `assignment/reports/task208-run/final-metrics.csv`; lọc đúng category + protocol + final-test cohort, không trộn tuning/validation |
| Monitoring | Readiness request thật và timestamp UTC; offline replay từ `monitoring-replay.json`, tách riêng availability với model quality |
| Business Planning | Mô tả peak/low và weekly points của selection; link tới kịch bản onboarding đã lưu, ghi rõ scope riêng |

Report/figure pins và exact source paths nằm trong `frontend/report-sources.json`. Research files được đọc, không sửa hoặc tạo lại. Thiếu file hoặc không khớp pin sẽ hiển thị unavailable. Nguồn report liên kết tới commit main cụ thể. Các trang research không đòi hỏi raw CSV/PDF/student IDs.

Không thêm calculator staffing/budget hoặc giả định business mới. Business Planning dùng phương án descriptive + report được design spec cho phép. Không có live monitoring stream, real-time fitting hoặc cam kết coverage 90%. Đổi Data/Monitoring rồi quay lại vẫn giữ selection; query parameters hợp lệ được bảo toàn.

## Kiểm thử

```bash
python -m pytest -q frontend/test_regressions.py
```

Tests dùng API TestClient và saved snapshots, không network/cloud, fit/predict/score hoặc replay pipeline. Bao phủ hai category, N=1/7/28/29/56 và mọi eligible date; so sánh nguyên payload API và CSV với ZIP gốc, kiểm strict rejection, invalid query, metadata drift, release corruption, research unavailable và điều hướng 5 trang. UI layout cần kiểm bằng browser local; không coi AppTest là bằng chứng visual/responsive.

Kết quả thực chạy: **36 PASS**, 178 selection/snapshot checks theo metadata; tuần lẻ N=8 kiểm riêng. Browser local đã review desktop, mobile 390px, tablet 1024px và N=1 marker/bounds. Git diff của backend/data/assignment và 14 payload trong manifest đều không đổi. [Receipt](frontend-verification.json) ghi runtime, scope và giới hạn. Môi trường kiểm tra tạm dùng Python 3.12.16; không thay pin Python 3.12.6 của project. Chưa xác minh responsive trong cloud deployment.

Cloud hiện hành và nhánh `task303-release-v2` không bị thay đổi. Owner yêu cầu đưa thay đổi lên nhánh riêng `UI-update`; receipt ghi trạng thái kiểm tra local trước commit/push. Triển khai cloud sau này cần dùng entry mới và có đủ `frontend/` cùng các reports cần hiển thị; không tự sửa pin để đổi frontend cũ. Không nâng trạng thái scientific task hoặc instructor/submission acceptance từ kết quả UI này.
