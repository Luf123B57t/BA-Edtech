# Business Planning - Module 8

## Quyết định phạm vi

Yêu cầu owner ngày 23/12/2026 mở lại phần staffing/marketing của Business Planning và cho phép what-if, evidence, commit/push vào đúng nhánh app đã xác minh. Đây là quyền riêng cho thay đổi này; không thay scientific tasks hoặc instructor/student-authorship acceptance. Module 8 PDF trang 3 yêu cầu chuyển forecast thành staffing và marketing theo course/category. Các giả định thương mại đến từ owner, không từ OULAD/PDF.

App public `https://ba-edtech-group5.streamlit.app` đã được mở bằng Chrome. Nút Source dẫn tới `https://github.com/luf123b57t/ba-edtech/blob/UI-update/deploy/task303/frontend.py`, xác minh nhánh và entry hiện hành. Không thay cấu hình deployment, subdomain, pin hoặc backend.

## Contract

- Fixed H28 cutoff 13/08/2026, forecast 14/08–10/09; 2 category × 4 tuần đủ 7 ngày. Daily points từ `data/responses.zip` đã kiểm release SHA-256, report gốc kiểm allowlist/hash. Không fit, score, calibration hay generate lại dữ liệu.
- Default staff STEM 17, Social Sciences 8; năng suất 40 registrations/staff-week; cost thêm 10 triệu VND/staff-week, budget marketing chung 2 triệu VND/tuần. Không chia sẻ staff/capacity giữa categories. Staff thêm chỉ dùng trong tuần đó.
- Adapter `frontend/planning_model.py` dùng lại nguyên `assignment/src/business/recommendations.py`. Required staff = ceil(E/q), staff thêm = max(0, required - baseline), cost chỉ tính phần thêm. Marketing phân bổ floor theo baseline spare capacity, không theo capacity sau mở rộng. Zero spare giữ toàn budget.
- Tính toàn bộ hai category trước khi lọc. Chọn một category không renormalize marketing. KPI marketing dùng reserved budget khi xem All categories; dùng allocated share khi chọn category. Combined budget cộng staffing thêm với cùng scope marketing. Shared retained balance vẫn hiển thị rõ.
- Decimal daily sums giữ precision gốc. Saved weekly sums từng dùng binary float; sai khác nhỏ hơn 1e-9 registration, không đổi integer decisions. Không sửa saved artifacts để ép khớp.
- Saved default và Custom what-if tách rõ. What-if sửa 5 business assumptions, không sửa forecast. Reset khôi phục default. Lưu lựa chọn qua navigation. CSV chứa nguyên precision, assumptions, source/version và outcomes có prefix `saved_default_`.
- Plan vs. Outcomes luôn dùng frozen default cùng bộ lọc, kể cả khi xem custom. Không dùng outcomes cho staffing/marketing forward. Không claim counterfactual marketing, ROI, revenue, profit hoặc causal effects.

## Kết quả mặc định

3 staff-weeks, 120 registration places qua 4 tuần, cost thêm 30.000.000 VND. Marketing reserve 8.000.000, allocate 7.999.998, retain 2 VND. Combined reserve 38.000.000 VND, chưa tính baseline payroll. Frozen retrospective: 5/8 category-week cases, shortage 894 registrations, chỉ là synthetic.

## Kiểm chứng và tái lập

```bash
python -m pytest -q frontend/test_regressions.py frontend/test_planning.py
cd assignment
python -m pytest -q tests/test_business_recommendations.py tests/test_deployment.py tests/test_task303_n1_ui.py
```

Evidence scripts nằm tại `tools/business_planning/`. Chạy từ root repo, dùng đường dẫn output riêng ngoài protected inputs:

```bash
python tools/business_planning/export_planning_results.py --repo . --output /path/to/evidence
MPLCONFIGDIR=/tmp/ba-planning-mpl python tools/business_planning/generate_planning_figures.py --output /path/to/evidence
python tools/business_planning/verify_planning_evidence.py --output /path/to/evidence --seal --zip
```

Bước verify/seal cần bộ documentation và screenshot manifest đi kèm. `--seal` cập nhật checksum sau khi mọi evidence đã hoàn tất. Không sửa artifacts cũ trong `assignment/`, `data/`, `app/`, `deploy/` hoặc release manifest. Bốn trang còn lại giữ nguyên logic. Tests AppTest/TestClient không phải bằng chứng visual cloud; receipts và screenshot manifest phân biệt riêng.
