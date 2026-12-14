# Kiểm tra triển khai và monitoring

## Cloud · 14/12/2026

- URL Streamlit thay thế trả HTTP 200 sau các redirect chuẩn Streamlit. URL cũ trả 404. Kiểm chứng này đọc được trang và xác nhận đường dẫn hiện hành. Việc vẽ biểu đồ live được ghi nhận bằng ảnh ở lần owner kiểm tra ngày 01/12.
- FastAPI trả 200 READY và trả 200 cho một dự báo STEM N=1. Phản hồi ngày 14/08/2026 có point 69,0533046801, bounds 6–132 và trạng thái EXPLORATORY. Đây là kiểm tra tích hợp công khai mức HTTP.
- Sau hơn 15 phút giữa hai lượt kiểm tra API của nhóm kiểm thử, endpoint `robots.txt` trả phản hồi chặn crawl mà Render dùng khi instance ngủ. Hai request readiness đầu timeout. Tính từ request readiness đầu tiên, quan sát được 200 READY sau **52,6 giây**, rồi forecast trả 200 sau 0,276 giây. Đây là thời gian quan sát qua HTTP, gồm khoảng nghỉ giữa các lần thử. Thời điểm process startup và lưu lượng từ người khác chưa có log provider để đối chiếu.

[Receipt HTTP](cloud-smoke-2026-12-14.json) · [Ảnh/ghi nhận N=1 của owner](task303-ui-fix-2026-12-01/n1-live-owner-observation.json) · [Tài liệu Render](https://render.com/docs/free#spinning-down-on-idle)

## Monitoring và rehearsal

Notebook đã chạy trên môi trường Python 3.12 với bản đóng gói hiện hành. Cửa sổ cuối có đủ 28 cặp mỗi nhóm. Tham chiếu lấy đúng ba mốc diagnostic H28 871/899/927. Replay tạo hai cảnh báo MAE và một cảnh báo MAPE. PSI thiếu mẫu cho replay chính và đã được kiểm bằng fixture dịch chuyển có kiểm soát. Các test Streamlit thực thi entry point với FastAPI và kiểm các ca một ngày, nhiều ngày, strict cùng các trạng thái khoảng. Rehearsal loopback chạy từ môi trường Python 3.12 cài mới, xác nhận trạng thái READY, health Streamlit và phản hồi đủ điểm cho N=1/28/56. Trình duyệt live chưa khả dụng trong lần rehearsal này.

[Receipt rehearsal local](demo-rehearsal-2026-12-14.json) · [Monitoring report](monitoring.md) · [Notebook](../notebooks/07_monitoring.ipynb) · [Kịch bản demo](demo-script.md)

TASK-304 hoàn tất ở phạm vi replay mô phỏng. TASK-305 đã rà kỹ thuật, còn phần đối chiếu log cold start của TASK-303 và nghiệm thu bài nộp của nhóm.
