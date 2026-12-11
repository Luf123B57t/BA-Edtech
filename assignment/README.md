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

API nghiên cứu `src/api/app.py` và nhiều tests kiểm **toàn bộ chuỗi hash**, bao gồm raw và PDF: sẽ fail khi thiếu nguồn hoặc byte khác. Demo ở thư mục gốc đã tách phần này và không cần raw. Không sửa hash/policy để che lỗi hoặc gọi một bộ mirror khác là exact reproduction.

Các runner tạo simulation, feature, model, evaluation có thể đọc label hoặc tạo output. Chỉ chạy khi thực sự cần một run mới, đọc contract của từng runner, dùng output directory mới và giữ nguyên frozen artifacts. Không chạy toàn bộ pipeline như bước cài đặt mặc định.

Kiểm tra test trên môi trường UI có đủ nguồn gốc và fixture:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q -p no:cacheprovider tests/test_api.py tests/test_dashboard.py
```

Đây là hướng dẫn chạy, không phải kết quả test mới. Các số PASS trong reports là evidence có ngày của các lần trước; đợt publication chỉ kiểm tra tính nguyên vẹn, nội dung công bố và smoke demo đóng gói. Các bản `build/task303-release*` được giữ vì tests deployment/UI tham chiếu đúng các phiên bản này; không dùng runner để ghi đè.

## Trạng thái assignment

Xem [checklist](docs/repository-checklist.md). Việc publish code không chứng nhận hoàn tất monitoring, báo cáo cuối hoặc yêu cầu code do thành viên tự viết. Những giới hạn/gates trong `specs/` là lịch sử và trạng thái công việc; quyền owner ngày 2026-12-11 mở riêng việc kiểm tra, đóng gói và push code/data lên `main`, không phê duyệt fit/score lại hoặc các task chưa làm.
