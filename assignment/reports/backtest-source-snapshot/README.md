# Bản tài liệu lịch sử để tái lập

Hai tệp này khôi phục phần tài liệu trước các phần bổ sung ADR-022 và ADR-023. Bản `plan.md` khớp đúng SHA-256 `a80714db7f1b944eac10167435f4508c630eb6fe51d79d2676250e7d5180a0f1` trong backtest manifest. Bản `spec.md` khớp SHA-256 `3ee607f74c051affe3cf5793684c6cdd66514ae9adf2cc57d5640f238ae661ce` trong hồ sơ đầu vào TASK-205. Tài liệu hiện hành vẫn nằm trong `specs/`.

Lệnh `python -m scripts.reproduce_backtest` dùng bản kế hoạch lịch sử để chạy baseline và ETS trong workspace tạm. Lệnh `python -m scripts.stage_research --phase ml` chuẩn bị các tài liệu nguồn có cùng hash cho TASK-205.
