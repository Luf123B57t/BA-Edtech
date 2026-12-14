# Monitoring dự báo đăng ký

**SIMULATED REPLAY** · H28 · 14/08 đến 08/10/2026 · hai nhóm ngành

## Giao thức

Lịch phát lại dùng hai snapshot cố định cho mỗi nhóm, as-of 13/08 và 10/09/2026, mỗi snapshot dự báo 28 ngày kế tiếp. Dự báo đã đóng gói được nạp trước khi đọc số đăng ký mô phỏng. Khóa forecast gồm scenario, nhóm, protocol, ngày mục tiêu, as-of, bước horizon, phiên bản dự báo, mô hình và dữ liệu. Lịch chọn trước một dự báo cho mỗi nhóm/ngày mục tiêu. Nếu lịch bị trùng, runner từ chối ghép.

Các timestamp lưu và đến thuộc đồng hồ mô phỏng. Số đăng ký đến lúc 09:00 UTC ngày kế tiếp, trừ mỗi ngày thứ chín đến trễ thêm ba ngày. Mỗi lần đọc sử dụng watermark 23:59 UTC và phiên bản actual mới nhất đã đến. Actual phải đến sau khi lưu forecast lần đầu. Bản phát lại dùng actual v1. Test kiểm thêm revision và late arrival. Độ trễ chỉ áp dụng cho kênh giám sát. Snapshot mốc 983 dùng lịch sử nguồn đến 10/09 theo giao thức mô hình. Một hệ thống huấn luyện dùng cùng luồng đến trễ cần đánh giá lại theo dữ liệu sẵn có lúc fit.

MAE dùng mọi cặp đã đến trong cửa sổ 28 ngày theo ngày mục tiêu. MAPE chỉ dùng actual dương, cùng số cặp dương, số cặp zero và coverage công bố. Cảnh báo MAE/MAPE đòi ít nhất 20 cặp và hai cửa sổ có ngày kết thúc khác nhau vượt 1,25 lần tham chiếu validation H28 cùng nhóm. Tham chiếu lấy đúng ba mốc diagnostic 871, 899 và 927. Mỗi nhóm có đủ 84 dự báo, đối chiếu từng bước và phiên bản với snapshot ZIP và số đăng ký mô phỏng trong Parquet. Báo cáo JSON ghi SHA-256 của nguồn diagnostic và mã phiên bản của từng mốc. MAPE đòi coverage tối thiểu 20%. Nếu tham chiếu gần zero, dùng ngưỡng tuyệt đối 2 lượt/ngày cho MAE hoặc 5% cho MAPE. Cảnh báo PSI dùng ngưỡng 0,2 khi cả hai mẫu có ít nhất 100 điểm. Tham chiếu PSI có 112 ngày lịch sử trước replay và dùng các bin cố định có làm trơn.

| Nhóm | Cặp validation | Cặp actual dương | MAE tham chiếu | MAPE tham chiếu |
|---|---:|---:|---:|---:|
| STEM | 84 | 83 | 11,41 | 81,64% |
| Social Sciences | 84 | 82 | 6,31 | 59,73% |

## Kết quả phát lại

- **112 cặp đã đến**, 56 mỗi nhóm, trong đó 12 cặp đến trễ theo lịch mô phỏng. Có 116 bản ghi theo watermark, gồm 58 mốc mỗi nhóm.
- **Ba cảnh báo** gồm hai MAE và một MAPE. Mỗi cảnh báo ghi phiên bản mô hình, dữ liệu, chính sách và đề nghị người vận hành xem xét.
- **Không đủ mẫu để tính PSI** cho replay chính. Mỗi nhóm có tối đa 56 điểm hiện tại. Test có fixture dịch chuyển phân phối vượt 0,2, fixture ổn định và fixture thiếu mẫu.

| Watermark UTC | Nhóm | Chỉ số | Giá trị | Ngưỡng |
|---|---|---|---:|---:|
| 05/09 | STEM | MAE | 47,63 | 14,26 |
| 05/09 | Social Sciences | MAE | 12,87 | 7,89 |
| 30/09 | Social Sciences | MAPE | 100,88% | 74,66% |

| Nhóm | Số cặp ở cửa sổ cuối | MAE (lượt/ngày) | MAPE | Coverage MAPE |
|---|---:|---:|---:|---:|
| STEM | 28 | 23,73 | 97,55% | 100% |
| Social Sciences | 28 | 19,34 | 130,99% | 100% |

Kết quả mô tả hoạt động của chính sách cảnh báo trong replay. MAPE lớn có thể đi cùng ngày đăng ký ít. Đây là bộ kiểm tra ngoại tuyến trên snapshot đã lưu, với thời điểm đến được mô phỏng. Cảnh báo yêu cầu xem lại nguyên nhân sai số trước khi quyết định huấn luyện lại.

[Notebook đã thực thi](../notebooks/07_monitoring.ipynb) · [Kết quả và phiên bản đầu vào](monitoring-replay.json) · [Cấu hình](../config/monitoring.yaml) · [Tests](../tests/test_monitoring_replay.py)
