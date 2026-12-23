# BA-Edtech — Enrollment Forecasting

Dự báo số lượt đăng ký mới theo hai nhóm STEM / Social Sciences bằng Python, FastAPI và Streamlit. Repo gồm **demo chạy được với dữ liệu đóng gói** và **code nghiên cứu kèm dữ liệu tổng hợp, notebook, tests, kết quả đánh giá** trong [`assignment/`](assignment/).

Xem [bộ tài liệu bàn giao](assignment/reports/delivery-checklist.md) để mở báo cáo PDF, slide PPTX, notebook monitoring, khuyến nghị và kịch bản demo. Code có hỗ trợ AI. Nhóm và giảng viên xác nhận riêng điều kiện về quyền tác giả và bài nộp.

## Chạy demo trên máy

Demo sử dụng forecast snapshots đã tính sẵn, không cần tải raw OULAD, train lại hoặc tài khoản cloud. Dùng Python **3.12**; môi trường gốc được kiểm tra với Python 3.12.6.

```bash
git clone --branch main https://github.com/Luf123B57t/BA-Edtech.git
cd BA-Edtech
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Mở terminal thứ nhất tại thư mục `BA-Edtech`:

```bash
source .venv/bin/activate
export TASK303_RELEASE_SHA256=04ea0d1645624f2d8eb29dfbc39ca413cf235eab7babc2e40715f78c7fa1c133
python -m uvicorn deploy.task303.api:app --host 127.0.0.1 --port 8001 --workers 1
```

Mở terminal thứ hai tại cùng thư mục:

```bash
source .venv/bin/activate
export TASK303_RELEASE_SHA256=04ea0d1645624f2d8eb29dfbc39ca413cf235eab7babc2e40715f78c7fa1c133
export TASK303_LOCAL=1
export TASK303_API_URL=http://127.0.0.1:8001
python -m streamlit run deploy/task303/frontend.py --server.address=127.0.0.1 --server.port=8501 --server.headless=true --browser.gatherUsageStats=false --theme.base=light --theme.primaryColor='#2563eb'
```

Entry `deploy/task303/frontend.py` mở giao diện **EdForecast**: điều hướng 5 trang, biểu đồ dự báo, kết quả chính, CSV và thông tin kỹ thuật trong mục mở rộng. API, dữ liệu, validators và manifest/pin hiện có được giữ nguyên. Entry cũ `deploy/task303/dashboard.py` vẫn dùng được. Xem [hướng dẫn frontend](docs/frontend-redesign.md).

Mở:

- Dashboard: <http://127.0.0.1:8501>.
- API docs: <http://127.0.0.1:8001/docs>.
- Readiness: <http://127.0.0.1:8001/health/ready>.
- N=1, STEM: <http://127.0.0.1:8501/?domain=STEM&horizon=1&as_of=2026-08-13&strict=0>.

Ví dụ gọi API:

```bash
curl -X POST http://127.0.0.1:8001/forecast \
  -H 'Content-Type: application/json' \
  -d '{"grouping":{"level":"published_domain","code":"STEM"},"as_of":"2026-08-13","horizon_days":1}'
```

Ở ví dụ này forecast ngày 2026-08-14 xấp xỉ **69.0533**, bounds **6..132**, trạng thái **EXPLORATORY**. N có thể chọn 1..56; `/metadata` liệt kê các snapshot hợp lệ. Forecast dựa trên dữ liệu **synthetic**, không phải nhu cầu tuyển sinh thực tế hoặc forecast theo ngày hiện tại. Khoảng EXPLORATORY không bảo đảm coverage 90%; UNAVAILABLE có bounds null. Chế độ strict yêu cầu CALIBRATED có thể trả HTTP 409 đúng thiết kế.

Nếu API chưa ready hoặc UI báo `RELEASE_MANIFEST_PIN_MISMATCH`, kiểm tra biến pin ở cả hai terminal, thư mục làm việc và nội dung các file gốc. Không tự sửa manifest để bỏ kiểm tra integrity. Bộ kiểm thử bản clone công khai dùng Python 3.12.6 và các phiên bản đã ghim. Hướng dẫn kiểm thử đầy đủ nằm trong README của assignment.

## Code và dữ liệu của assignment

| Đường dẫn | Nội dung |
|---|---|
| `deploy/task303/`, `app/`, `data/` | Demo nhẹ: API, dashboard N=1 đã sửa, history và frozen responses |
| [`assignment/src/`](assignment/src/) | Aggregate OULAD, simulation, cleaning, features, baselines, ETS, ML, evaluation, intervals, API nghiên cứu |
| [`assignment/notebooks/02_eda.ipynb`](assignment/notebooks/02_eda.ipynb) | EDA có output và decomposition |
| [`assignment/data/`](assignment/data/README.md) | 5 Parquet observed aggregate, synthetic, cleaned và category series |
| [`assignment/config/simulation.yaml`](assignment/config/simulation.yaml) | Seed, assumptions và frozen calibration |
| [`assignment/docs/data-dictionary.md`](assignment/docs/data-dictionary.md) | Dictionary synthetic fields và metadata |
| [`assignment/reports/`](assignment/reports/) | EDA, model comparison, final-test metrics, model card, provenance, bằng chứng kiểm tra |
| [`assignment/tests/`](assignment/tests/) | Tests của pipeline, API và UI |
| [`assignment/scripts/`](assignment/scripts/) | Các runner có gate và công cụ xác minh |

Xem [`assignment/README.md`](assignment/README.md) để thiết lập môi trường nghiên cứu và hiểu giới hạn chạy lại. Không dùng lệnh train/evaluate để khởi động demo.

## Nguồn dữ liệu và attribution

Kuzilek, J., Hlosta, M., & Zdrahal, Z., *Open University Learning Analytics Dataset (OULAD)*. [UCI dataset / DOI](https://doi.org/10.24432/C5KK69), [paper (2017)](https://doi.org/10.1038/sdata.2017.171), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Assignment chỉ định [Kaggle mirror](https://www.kaggle.com/datasets/anlgrbz/student-demographics-online-education-dataoulad). Exact mirror/version của bộ raw local chưa được xác minh với upstream.

Dữ liệu được biến đổi thành aggregate relative-day counts, giữ quarantine tổng hợp của 45 đăng ký không có ngày; simulation dùng prior 2013, lịch và các yếu tố kinh doanh giả định; category series là tổng theo published-domain mapping từ Table 1 của paper. Các ngày synthetic không phải lịch học thực tế. Xem [governance](assignment/docs/data-governance.md) và [manifest raw](assignment/data/raw-source-manifest.json).

Raw có ID sinh viên và bảng VLE lớn được giữ ngoài Git; repo đã có toàn bộ dữ liệu tổng hợp dùng cho demo và nghiên cứu. Không có virtualenv, cache, secrets hoặc browser session được đưa lên repo.

## Bản demo cloud

- API: <https://ba-enrollment-api.onrender.com>.
- Dashboard: <https://ba-edtech-group5.streamlit.app>.

Kiểm tra ngày 14/12/2026 xác nhận URL hiện hành và phản hồi forecast của API. Khi Render Free đang thức dậy, API có thể mất thêm thời gian để sẵn sàng. Xem [kiểm tra triển khai](assignment/reports/m3-review.md). Frontend hiện hành đã xác minh qua nút Source ngày 23/12/2026: nhánh `UI-update`, entry `deploy/task303/frontend.py`. API Render giữ deployment riêng. [Business Planning](docs/business-planning.md) hỗ trợ staffing, capacity, marketing và what-if với forecast cố định.
