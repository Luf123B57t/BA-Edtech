# Đối chiếu assignment — 2026-12-11

Đối chiếu trực tiếp cả 4 trang PDF gốc `EdTech_Enrollment_Forecasting_Project_Announcement (1).pdf` tại workspace; không phát hành PDF này lên repo. Đây là kiểm tra hiện trạng, không chấm điểm hoặc chứng nhận hoàn thành assignment.

| Deliverable / yêu cầu | Artifact hiện có | Kết luận |
|---|---|---|
| GitHub source code, notebooks/scripts (p3) | `src/`, `scripts/`, `notebooks/02_eda.ipynb`, `tests/`; demo ở root | Đã chọn để publication; AI/code-authorship review còn riêng |
| OULAD + synthetic extension (p1–2) | 5 Parquet aggregate/synthetic/clean/category; simulation config và source hashes | Data dùng cho model/demo đã kèm; raw local không public; mirror identity chưa xác minh |
| Dictionary mọi synthetic field (p2–3) | `docs/data-dictionary.md` | Có, 27 synthetic fields và metadata |
| EDA, decomposition, cleaning, chronological features (p2) | Notebook, `reports/eda.md`, `reports/cleaning.md`, `reports/features.md`, figures, source | Có artifacts/evidence lịch sử; category rubric Q-004 còn pending |
| Classical vs ML, MAE/RMSE/MAPE, backtesting, intervals (p2–3) | Baselines/ETS/ML source; `reports/task206-run`, `reports/task208-run`, model card | Có kết quả frozen; synthetic internal validity, intervals EXPLORATORY/UNAVAILABLE |
| N-day API + Streamlit + live link (p3–4) | Demo root, URLs trong README | Có; local smoke riêng lần publication, cloud evidence là lịch sử; TASK303 còn cold-start correlation |
| Monitoring actual vs predicted, rolling MAE/MAPE, triggers (p3–4) | TASK304 trong specs | **Thiếu implementation/notebook/report monitoring**, chưa mở task |
| Staffing/marketing recommendations (p3) | Business charter và assumptions | **Thiếu kết quả/runtime recommendations**, TASK401 TODO |
| Final report PDF + slides PPTX (p3) | Chưa có deliverables cuối | **Thiếu**, TASK402/403 TODO |
| Live hoặc recorded class demo (p3) | Có app; chưa có script/recording cuối | Chưa đủ evidence trình bày cuối |
| Team-authored code (p1,4) | Có AI assistance theo quyền nội bộ | **Chưa được chứng nhận đáp ứng**; cần team/giảng viên review |

Không chạy train/fit/score/calibration lại và không triển khai TASK304/305 hoặc milestone mới trong đợt publication. Push lên `main` không thay trạng thái nghiệm thu các task này. Các tests PASS cũ được giữ đúng thời điểm chạy, không ghi thành fresh results.
