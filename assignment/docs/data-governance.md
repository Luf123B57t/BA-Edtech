# Nguồn, quyền dữ liệu và phạm vi publication — 2026-12-11

Owner yêu cầu kiểm tra thư mục và push các file code/data cần thiết lên `Luf123B57t/BA-Edtech`, sau đó chọn nhánh `main` và yêu cầu README cách chạy. Quyền mới mở việc publication bộ file được rà soát này; không phải instructor acceptance hoặc xác nhận student authorship.

OULAD: Kuzilek, J., Hlosta, M., & Zdrahal, Z. [UCI dataset, DOI 10.24432/C5KK69](https://doi.org/10.24432/C5KK69); [paper 2017, DOI 10.1038/sdata.2017.171](https://doi.org/10.1038/sdata.2017.171). [UCI dataset page](https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset) ghi CC BY 4.0; metadata/license được đối chiếu ngày 2026-12-11. [License](https://creativecommons.org/licenses/by/4.0/).

Assignment PDF p1 chỉ định [Kaggle mirror](https://www.kaggle.com/datasets/anlgrbz/student-demographics-online-education-dataoulad) làm base. Không tải dataset trong lần publication. Nguồn tải/mirror version ban đầu và byte identity với upstream vẫn NOT_VERIFIED; hashes local trong `data/raw-source-manifest.json` là nguồn kiểm chứng bytes đang có, không chứng nhận upstream identity. Không thay bộ raw khi một mirror khác có hash khác.

Change notice: tạo daily observed aggregate theo relative time; zero-complete trong snapshot spans dưới A-009; giữ 45 undated registrations ở metadata/quarantine tổng hợp; sinh synthetic daily series với seed42, prior2013 và lịch/trend/events/noise giả định; cleaning được chứng minh no-op ở dữ liệu hiện có; tổng hợp modules thành STEM/Social Sciences theo published Table1; xuất forecast/metrics và bounded synthetic history cho demo. Không biến lịch synthetic thành lịch thực hoặc forecast thành real demand.

Public data chỉ gồm observed aggregate, synthetic và category aggregates/frozen responses. Không công bố student-level raw, student IDs/demographics, secrets, credentials hoặc browser state. Các số định danh giả trong fixtures kiểm tra là dữ liệu test, không phải export từ raw. Các raw CSV và PDF assignment gốc được giữ ngoài Git; attribution áp dụng cho dữ liệu có nguồn OULAD. Repo không tự cấp một license mới cho code gốc hoặc tài liệu assignment.

Phần code có hỗ trợ AI theo quyền nội bộ từng task đã lưu trong project. PDF p1,4 yêu cầu team-authored code; owner publication approval không giải quyết yêu cầu học thuật này. Không được mô tả bộ repo này là submission-ready trước review của team/giảng viên và hoàn tất các deliverables còn thiếu.
