# EdForecast — giao diện UI-update

**Cập nhật 23/12/2026:** Business Planning đã mở lại staffing, marketing và what-if theo [contract mới](business-planning.md). Default dùng lại logic và forecast cũ; bốn trang còn lại giữ nguyên. Nút Source của app public xác nhận `UI-update` và `deploy/task303/frontend.py`. Những mô tả places-only bên dưới là lịch sử bản 20/12, được contract mới supersede riêng trang planning.

Kiểm thử bản 23/12: 83 frontend/planning PASS; 92 business/deployment/N1 regression PASS, 66 private-source checks SKIP. Không train/score hoặc sửa research artifacts.

Giao diện 5 trang dùng Streamlit, trình bày bằng tiếng Anh. Bản cập nhật ngày 20/12/2026 áp dụng trên nhánh `UI-update`, tiếp nối commit `fe16b80`. Chỉ thay frontend, kiểm thử frontend và hướng dẫn; dữ liệu và backend đã ghim được giữ nguyên.

## Chạy local

Dùng Python 3.12 và môi trường demo theo README root. Khởi động API theo README, rồi chạy giao diện mới:

```bash
export TASK303_RELEASE_SHA256=04ea0d1645624f2d8eb29dfbc39ca413cf235eab7babc2e40715f78c7fa1c133
export TASK303_LOCAL=1
export TASK303_API_URL=http://127.0.0.1:8001
python -m streamlit run deploy/task303/frontend.py --server.address=127.0.0.1 --server.port=8501 --server.headless=true --browser.gatherUsageStats=false --theme.base=light --theme.primaryColor='#2563eb'
```

Không cần train, score, calibration hoặc tạo lại dữ liệu để chạy demo.

## Nội dung hiện hành

| Trang | Nội dung và thao tác |
|---|---|
| Forecast Overview | Chọn category, số ngày và ngày cuối dữ liệu; tự cập nhật KPI, biểu đồ daily/weekly, bảng và CSV. Bỏ Advanced settings và các banner kỹ thuật; nguồn synthetic giữ ở footer, giải thích khoảng dự báo nằm trong Forecast details. |
| Data & Insights | Nguồn OULAD, quy trình dữ liệu, bốn hình EDA, bullet giải thích ngắn và dictionary có tìm kiếm. Giữ DOI/paper/license; bỏ link repo, Technical details và link Simulation assumptions. |
| Model Performance | Chọn cả 4 mô hình, category, độ dài kiểm thử 28/56 ngày và Test period. KPI, bảng và biểu đồ cùng lọc theo kỳ kiểm thử; tô xanh mô hình đang xem. Bộ chọn này chỉ đổi kết quả đánh giá; Forecast Overview vẫn dùng mô hình phục vụ đã ghim. |
| Monitoring | Service status kiểm tra API thật và ghi timestamp UTC; Model quality/alerts/biểu đồ dùng Demo replay có kỳ dữ liệu rõ ràng. Có Check again, hai tab Error trend/Forecast vs. observed và How alerts work thu gọn. |
| Business Planning | Kế hoạch places giả định cho 14/08–10/09/2026, từ dự báo H28 ngày 13/08. Category và Week lọc đồng bộ places hiện có, places cần thêm, places theo kế hoạch, simulated outcomes và actions. Không có cost, staff, marketing hoặc shared budget trên trang. |

Trên trang kế hoạch, **Places still needed** là số chỗ còn cần thêm; **Places not used** là số chỗ còn dư. Places cơ sở STEM 680 và Social Sciences 320 mỗi tuần là giả định. Ví dụ đã lưu bổ sung places theo khối 40. Khi xem cả hai nhóm và bốn tuần, kế hoạch bổ sung 120 places; đối chiếu mô phỏng có 5/8 trường hợp còn thiếu chỗ, tổng 894 places. Kết quả này mô tả kịch bản cố định, không phải kế hoạch vận hành đã xác nhận.

Forecast, evaluation và planning giữ lựa chọn riêng khi điều hướng. Trang đánh giá chỉ liệt kê các kỳ có metrics đã lưu; ngày snapshot dự báo không đồng nghĩa có kết quả kiểm thử riêng. H28 có hai origin 955/983; H56 có một origin 955. Không trộn tuning/validation vào final-test metrics.

## Nguồn và integrity

- Forecast Overview dùng API hiện có và history đã đóng gói. Các request/response vẫn qua validators và kiểm data version.
- Research reports/hình EDA được đọc theo allowlist và SHA-256 trong `frontend/report-sources.json`. Thiếu file hoặc sai pin sẽ hiển thị unavailable.
- Model Performance đọc `assignment/reports/task208-run/final-metrics.csv`; từng kỳ dùng đúng các dòng `category_origin`.
- Monitoring đọc `assignment/reports/monitoring-replay.json`. API Ready chỉ xác nhận dịch vụ trả lời; không chứng minh chất lượng mô hình hoặc dữ liệu mới.
- Business Planning đọc `assignment/reports/onboarding-recommendations.json` đã pin và kiểm data version. Chỉ lọc/cộng các kết quả đã lưu; không chạy lại recommendation pipeline hoặc thay giả định.

Backend `deploy/task303/api.py`, `release.py`, legacy dashboards, `app/`, `data/`, toàn bộ `assignment/`, release manifest, dependencies và `.streamlit/config.toml` không đổi. Frontend mới là entry riêng vì legacy dashboards nằm trong manifest đã ghim. Không có đường bỏ qua integrity hoặc fallback tạo số liệu thay thế.

Link cũ có `strict=1` trên Forecast Overview vẫn giữ yêu cầu calibrated và có nút phục hồi rõ ràng khi không có calibration; không âm thầm hạ yêu cầu.

## Kiểm thử và giới hạn

```bash
python -m pytest -q frontend/test_regressions.py
```

Kiểm tra trước publication ngày 20/12/2026: **51 PASS**, 2 deprecation warnings, 6.89 giây; Python 3.12.16, Streamlit 1.67.0 và Altair 6.3.0. Python 3.12.6 đã ghim của dự án không bị thay đổi.

Kiểm thử dùng TestClient/AppTest và artifacts đã lưu: selection/snapshot/CSV, N=1 và bounds unavailable, strict-link recovery, điều hướng, bộ chọn 4 mô hình, từng kỳ đánh giá, API lỗi, report/release integrity, 3 category selections × 5 week selections của planning. Không network cloud, fit/predict/score, calibration hoặc chạy lại replay.

Chrome local đã xem bố cục các trang trong quá trình chỉnh sửa; bản places-only cuối đã được tải lại trực tiếp trên tab đang mở và xác nhận không còn nội dung tiền/marketing/Shortfall. Chưa kiểm lại responsive ở các kích thước khác hoặc visual trên cloud. [Receipt ban đầu](frontend-verification.json) ghi 36 tests của phiên bản trước, không thay thế kết quả kiểm thử bản cập nhật này.

Dữ liệu dự báo và kết quả đối chiếu là synthetic. Khoảng dự báo là exploratory/unavailable, không bảo đảm coverage 90%. Monitoring chưa có live enrollment feed và không tự retrain. Kế hoạch places dùng giả định cần xác nhận nghiệp vụ. Kết quả UI không nâng trạng thái scientific task hoặc instructor/submission acceptance.

## Chuẩn bị cloud

Entry mới là `deploy/task303/frontend.py`. Deployment cần có đầy đủ `frontend/`, release artifacts và các reports/config/figures trong allowlist. Giữ pin release hiện có; đặt API URL theo môi trường deployment, không dùng địa chỉ localhost trên cloud.

Lần publication này chỉ cập nhật nhánh GitHub `UI-update`. Không thay nhánh deployment hiện hành `task303-release-v2` hoặc cấu hình Render/Streamlit.
