# Kịch bản demo trên lớp · khoảng 5 phút

Chuẩn bị slide, [dashboard Streamlit](https://ba-edtech-demo.streamlit.app/) và notebook monitoring có sẵn output. Nếu cloud đang thức dậy, mở tab [API readiness](https://ba-enrollment-api.onrender.com/health/ready) và dùng demo local theo [README](../../README.md#chạy-demo-trên-máy).

| Thời gian | Thao tác | Lời trình bày và kết quả mong đợi |
|---|---|---|
| 0:00–0:45 | Mở slide về dữ liệu | “Nhóm dùng OULAD để xây dựng hồ sơ tương đối theo đợt học. Dự báo thử nghiệm chạy trên lịch mô phỏng cho STEM và Social Sciences.” |
| 0:45–2:00 | Mở [STEM, N=1, as-of 13/08/2026](https://ba-edtech-demo.streamlit.app/?domain=STEM&horizon=1&as_of=2026-08-13&strict=0) | “Ngày 14/08 có điểm khoảng 69,05 lượt và khoảng thăm dò 6–132.” Chỉ điểm cam, vạch bounds và bảng ngày. Đổi N sang 28, giữ as-of để thấy bốn tuần đầy đủ. |
| 2:00–3:05 | Mở slide staffing/marketing và [bảng khuyến nghị](business-recommendations.md) | “Tuần 14/08, dự báo STEM khoảng 741,63 lượt, vượt 680 chỗ hiện có. Kịch bản bổ sung 2 người với 20 triệu VND. Social Sciences có khoảng 39,95 chỗ trống và nhận 2 triệu VND marketing theo quy tắc. Khi đối chiếu sau sự kiện, 5/8 nhóm-tuần thiếu tổng cộng 894 chỗ.” |
| 3:05–4:20 | Mở [notebook monitoring](../notebooks/07_monitoring.ipynb), cuộn đến biểu đồ và bảng alert | “Hai snapshot tạo 112 cặp sau khi nhận số đăng ký mô phỏng. Dùng ba mốc diagnostic làm tham chiếu, replay tạo hai cảnh báo MAE ngày 05/09 và một cảnh báo MAPE ngày 30/09. Mỗi nhóm chỉ có 56 ngày, nên PSI thiếu mẫu.” |
| 4:20–5:00 | Mở slide giới hạn và chốt | “Với bài thử trên dữ liệu mô phỏng, ML có MAE 29,16 ở H28 và 25,75 ở H56. Cần xác nhận trên dữ liệu vận hành và đối chiếu biên chế trước khi dùng để ra quyết định thật.” |

Nếu được hỏi về strict mode, bật tùy chọn yêu cầu khoảng đã hiệu chuẩn. UI báo thiếu bằng chứng hiệu chuẩn tương ứng HTTP 409. Quay lại chế độ mặc định để demo tiếp. Bản ghi rehearsal kỹ thuật gồm public HTTP, Streamlit AppTest, các runner và notebook trong [review M3](m3-review.md). Buổi trình bày và tình trạng nộp do nhóm xác nhận.
