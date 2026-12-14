# Bàn giao BA-EdTech · 14/12/2026

| Yêu cầu | Bằng chứng bàn giao | Trạng thái |
|---|---|---|
| D1 · GitHub, code và hướng dẫn chạy | [GitHub](https://github.com/Luf123B57t/BA-Edtech), [README](../../README.md), [code nghiên cứu](../src/) · [manifest sau audit](../audit-fix-manifest.json) | Bản phát hành sau audit gồm code, notebook và tài liệu bàn giao. Điều kiện quyền tác giả mở riêng. |
| D2 · Từ điển synthetic fields | [Dictionary](../docs/data-dictionary.md), [simulation config](../config/simulation.yaml) | Có dictionary và metadata 27 trường. |
| D3 · API và dashboard live | [Dashboard hiện tại](https://ba-edtech-demo.streamlit.app/), [API readiness](https://ba-enrollment-api.onrender.com/health/ready), [review M3](m3-review.md) | Kiểm tra HTTP ngày 14/12 đạt. Quan sát API sẵn sàng lại sau 52,6 giây. Đối chiếu thời điểm startup cần log Render. |
| D4 · Monitoring | [Notebook đã thực thi](../notebooks/07_monitoring.ipynb), [báo cáo](monitoring.md), [receipt](monitoring-replay.json) | 112 cặp replay và 3 cảnh báo theo mốc diagnostic 871/899/927. PSI thiếu mẫu ở cửa sổ đánh giá. |
| D5 · PDF, PPTX và demo | [Báo cáo PDF](final-report.pdf), [Slides PPTX](final-slides.pptx), [Kịch bản demo](demo-script.md), [khuyến nghị](business-recommendations.md) | Báo cáo và slide đã xuất. Rehearsal kỹ thuật đã chạy. Nhóm xác nhận buổi trình bày hoặc bản ghi dùng để nộp. |

## Kiểm tra

- Python 3.12.6: 727 test pass trên bản clone công khai; 173 skip có lý do thiếu nguồn riêng. Các ca cần raw OULAD và đề gốc có kiểm tra điều kiện đầu vào riêng. Hai runner cho kết quả lặp byte-for-byte. Từng cặp trong 112 cặp replay khớp test H28 đã lưu. [Rehearsal](demo-rehearsal-2026-12-14.json) · [Replay](monitoring-replay.json).
- Checklist phạm vi: bài trình bày có dữ liệu OULAD, tính hợp lệ của kịch bản mô phỏng, phạm vi hai nhóm ngành, giới hạn số block kiểm thử, khoảng thăm dò và khuyến nghị onboarding. Đã rà trực quan 5 trang PDF và 7 slide. PDF và slide dùng cùng số liệu cho ca demo, bảng final test và khuyến nghị.
- Attribution và ghi chú biến đổi dữ liệu ở [NOTICE](../../NOTICE.md), [governance](../docs/data-governance.md) và báo cáo. Dữ liệu bàn giao gồm bảng tổng hợp và mô phỏng. Quyền tác giả mã và chính sách dùng AI cần nhóm và giảng viên xác nhận. Q-004 về mức nhóm ngành và Q-011 về biên chế/ngân sách vẫn cần reviewer phù hợp.

Bản này sẵn sàng cho nhóm rà soát và thực hành demo. Nghiệm thu chính thức còn phụ thuộc phê duyệt tác giả, rubric, log vận hành và buổi trình bày của nhóm.
