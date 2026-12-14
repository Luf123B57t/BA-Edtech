# Bộ code nghiên cứu và data

Đây là bản sao chọn lọc, giữ nguyên byte của source, dữ liệu đã xử lý và các kết quả khoa học hiện có. **Chạy demo theo [README gốc](../README.md)** để không cần raw OULAD hoặc train lại.

## Môi trường nghiên cứu

Tại thư mục repo:

```bash
cd assignment
python3.12 -m venv .venv-research
source .venv-research/bin/activate
python -m pip install -r requirements-research.txt
```

`requirements-research.txt` ghi các dependency trực tiếp theo phiên bản đã dùng trong môi trường scientific gốc; không phải lock đầy đủ dependency bắc cầu hoặc bằng chứng cài mới đã PASS. Môi trường UI có lock riêng tại `requirements-task302.lock`. Không dùng lẫn hai môi trường nếu pip báo conflict.

Đọc notebook `notebooks/02_eda.ipynb` cùng `reports/eda.md`; kết quả notebook đã lưu sẵn. Dữ liệu có sẵn trong `data/derived`, `data/processed`, `data/features`. Model comparison và final-test outputs có trong `reports/task206-run` và `reports/task208-run`.

## Tái lập từ raw

Raw nằm ngoài Git để giữ giới hạn công bố dữ liệu của dự án. Tự lấy bộ OULAD từ nguồn assignment ghi trong [governance](docs/data-governance.md), đặt 7 CSV vào `assignment/archive/` và đối chiếu SHA-256 với `data/raw-source-manifest.json`. Bản PDF assignment gốc cần đặt đúng tên tại `assignment/` nếu chạy các kiểm tra provenance có pin PDF. PDF này không được phát hành cùng repo.

API nghiên cứu và các kiểm thử provenance dùng hash gốc của raw OULAD, PDF và các phiên bản đã đóng băng. Khi đã có đủ nguồn, tạo workspace riêng với các bản test lịch sử đã xác minh.

```bash
python -m scripts.stage_research --output-root /tmp/ba-research-original
cd /tmp/ba-research-original
python -m uvicorn src.api.app:app --host 127.0.0.1 --port 8001
```

Tùy chọn `--phase ml` phục hồi thêm tài liệu đúng byte cho preflight TASK-205. Chỉ tạo workspace riêng khi cần tái lập nghiên cứu. Demo từ thư mục gốc sử dụng bản đóng gói.

Các runner tạo simulation, feature, model, evaluation có thể đọc label hoặc tạo output. Chỉ chạy khi thực sự cần một run mới, đọc contract của từng runner, dùng output directory mới và giữ nguyên frozen artifacts. Không chạy toàn bộ pipeline như bước cài đặt mặc định.

### Kiểm thử và tái lập backtest

Từ repo gốc, cài môi trường với `python -m pip install -r requirements.txt -r assignment/requirements-research.txt`. Trong `assignment/`, chạy:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q -p no:cacheprovider -rs tests
python -m scripts.reproduce_backtest baseline --output-root /tmp/ba-baseline
python -m scripts.reproduce_backtest ets --output-root /tmp/ba-ets
```

Hai lệnh backtest sao chép đúng bản `plan.md` có SHA-256 khớp manifest lịch sử vào workspace tạm, rồi chạy pipeline với đầu ra riêng. Các kiểm tra exact hash và ranh giới thời gian vẫn áp dụng.

Bộ kiểm thử trên clone công khai báo skip khi fixture cần PDF và CSV gốc. Sau khi đặt đủ các nguồn, chạy từ checkout với `--require-private-inputs` để thiếu nguồn trở thành lỗi. Test tạo dữ liệu viết vào thư mục tạm. CI trên GitHub kiểm checkout sạch sau test.

## Trạng thái assignment

Xem [checklist](docs/repository-checklist.md). Việc publish code không chứng nhận hoàn tất monitoring, báo cáo cuối hoặc yêu cầu code do thành viên tự viết. Những giới hạn/gates trong `specs/` là lịch sử và trạng thái công việc; quyền owner ngày 2026-12-11 mở riêng việc kiểm tra, đóng gói và push code/data lên `main`, không phê duyệt fit/score lại hoặc các task chưa làm.

## Monitoring và khuyến nghị

Chạy từ thư mục `assignment/` với Python 3.12. Hai runner cần `pyarrow` và `PyYAML`. Notebook cần thêm kernel Python, `pandas` và `matplotlib`.

```bash
python -m scripts.run_monitoring_replay --output /tmp/ba-monitoring-replay.json
python -m scripts.run_business_recommendations --output /tmp/ba-onboarding-recommendations.json
python -m pytest -q tests/test_monitoring_replay.py tests/test_business_recommendations.py
```

Các runner đọc snapshot forecast và Parquet đã đóng gói. Dữ liệu monitoring theo thời điểm đến mô phỏng. Khuyến nghị staffing và marketing dùng roster và chi phí giả định trong `config/onboarding-scenario.yaml`. Xem [bộ tài liệu bàn giao](reports/delivery-checklist.md).
