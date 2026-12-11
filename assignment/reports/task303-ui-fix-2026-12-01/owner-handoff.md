# TASK-303 — N1 UI v3, owner handoff

Local fix **23/23 tests PASS, exit 0**. Candidate `/Users/minhdt/Desktop/Project BA/build/task303-release-v3` gồm đúng15 files; chỉ `app/dashboard.py` và `release-manifest.json` khác v2. Root dashboard và v2 giữ nguyên. Scientific/history/response ZIP/dependencies/API code không đổi. [Verification](verification.json), [raw pytest](pytest.log), [JUnit](pytest.xml). Không có browser screenshot của candidate; AppTest không giả thành browser rendering.

## Review và cập nhật app hiện có

Bản v3 có manifest SHA-256:

```text
04ea0d1645624f2d8eb29dfbc39ca413cf235eab7babc2e40715f78c7fa1c133
```

Owner tự thao tác GitHub/Streamlit/Render; agent chưa commit/push/login/deploy. Chỉ publish sau owner review bản v3/pin này; không upload workspace/reports/tests/raw/PDF/virtualenv. Không cần tạo app mới hoặc đổi URL. Theo [Streamlit manage app](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app), push vào branch ứng dụng đang theo dõi tự cập nhật app; do đó phải kiểm tra Render Auto-Deploy trước push để không làm API dùng manifest mới với pin cũ.

1. Trong Render, **xác nhận Auto-Deploy đang Off** và API vẫn ở commit `f0bd221`. Nếu không Off, owner tắt trước khi cập nhật branch chung. Giữ API deployment/pin v2 hiện hành; **không đổi Render pin sang v3 khi Render vẫn chạy commit v2**, không bấm Manual Deploy. Đây là UI-only successor; API responses/data versions tương thích và không đổi.
2. Trong checkout release owner từng dùng để push `Luf123B57t/BA-Edtech`, kiểm tra không có uncommitted edits và HEAD đúng `f0bd221ffc9426e9d13058f5e7ecb7f4d0ec4794` trên `task303-release-v2`. Nếu khác, dừng gửi output `git status --short` và `git log -1 --oneline` để đối chiếu; không reset/force-push. Copy **chỉ hai file** dưới đây vào cùng đường dẫn trong checkout đó:
   - `/Users/minhdt/Desktop/Project BA/build/task303-release-v3/app/dashboard.py`
   - `/Users/minhdt/Desktop/Project BA/build/task303-release-v3/release-manifest.json`
   Sau copy, `git diff --name-only` phải chỉ có hai đường dẫn trên. Candidate giữ original v2 trong workspace, còn branch đang chạy có thể nhận commit UI revision v3; branch name không phải manifest revision.
3. Owner commit/push hai file đã review lên branch ứng dụng hiện đang theo dõi. Trong Settings → Secrets của **Streamlit app hiện có**, đổi riêng biến nonsecret `TASK303_RELEASE_SHA256` thành pin v3 trên; giữ API URL/allowlist/timeout. Không gửi nội dung Secrets cho agent. Trong lúc pin và code chưa đồng bộ, app có thể tạm báo RELEASE_UNAVAILABLE; khi cả hai khớp mới kiểm tra. Không thay dependency/Python hoặc tạo thêm app.
4. Mở [N1 STEM](https://ba-edtech-demo.streamlit.app/?domain=STEM&horizon=1&as_of=2026-08-13&strict=0) trong tab mới. Điểm forecast màu cam ở **2026-08-14, 69.0533** phải nhìn thấy; vạch daily interval lấy từ API **6..132**, EXPLORATORY, không90%guarantee. Chụp một ảnh chart N1 cùng lựa chọn sidebar; weeklypartial1day vẫn UNAVAILABLE/null, đây là đúngcontract. Không phải chụp lại toàn bộ ma trận đã PASS. Gửi thêm commit mới sau push để agent kiểm read-only đúng hai file/pin.

Các thay đổi cloud/Git ở trên là thao tác owner cần thực hiện, **chưa được agent thực hiện hoặc xác minh**. Nếu owner chọn không publish, localfix vẫn PASS nhưng liveissue chưa đóng.

## Cold-start evidence còn lại

Đã có quota/billing/Free/startup/graceful-shutdown evidence; không yêu cầu chụp lại. Chưa có tương quan request-to-ready và recovery khi instance thực sự thức dậy; không gọi49.1sdeploy hoặc8sstartup-log là cold-start latency.

Khi API tự idle (không tạo cron/keepalive/paidresources), trước khi mở dashboard, owner có thể ghi đúng một readiness observation từ Terminal:

```sh
date -u '+%Y-%m-%dT%H:%M:%SZ'
curl --silent --show-error --max-time 120 --write-out '\nhttp=%{http_code} total_seconds=%{time_total}\n' 'https://ba-enrollment-api.onrender.com/health/ready'
date -u '+%Y-%m-%dT%H:%M:%SZ'
```

Gửi output thật cùng log Render quanh thời điểm đó (giữ timestamp/timezone), và dashboard sau hồi phục. Nếu không có startup/wake tương ứng, chỉ ghi observed response latency/cold state NOT_VERIFIED; không ép redeploy/restart hay giảPASS. TASK303 IN_PROGRESS tới review live N1 và xử lý giới hạn vận hành đúng evidence; TASK304/305 chưa mở.
