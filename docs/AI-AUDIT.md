# Báo cáo kiểm toán việc dùng AI — HW05

**Khai báo:** Tôi đã dùng công cụ AI để hỗ trợ các công việc được ghi dưới đây.

> Tài liệu này ghi lại phần hỗ trợ AI và những trích đoạn prompt/đầu ra còn được lưu. Thời điểm chính xác của một số tương tác đầu không có trong bản hội thoại được lưu nên không tự suy đoán.

## Tương tác 1

- Công cụ AI: OpenAI Codex (GPT-6)
- Ngày: 2026-11-22 (Asia/Saigon; không còn dữ liệu giờ chính xác)
- Yêu cầu của người dùng: “đọc yêu cầu homework 5 rồi thực hiện dựa trên mã nguồn eshop có sẵn trong thư mục”
- Quy trình: Đọc PDF HW05, phân biệt yêu cầu bài tập với yêu cầu của người dùng, xem mã EShop và ánh xạ deliverable kiểm thử hiệu năng sang endpoint backend.
- Công việc/đầu ra AI: Nhận diện yêu cầu dùng chung workflow cho Load/Stress/Spike, dữ liệu CSV, ba dạng báo cáo, kết quả thô và minh chứng máy/video, ngưỡng Soak, phân tích/critique AI, đề xuất CI và phụ lục audit. Xem route trong `backend/server.js`; phát hiện đăng nhập sai cộng hai lượt và khóa ba phút, giỏ lưu trong bộ nhớ, checkout tin `total_amount` do client gửi, tìm kiếm sản phẩm nối chuỗi vào SQL. Tạo kịch bản k6 và CSV; sau đó chạy cả bốn cấu hình trên database bản sao tách biệt. Câu trả lời đầu phản ánh đúng tình trạng ở thời điểm đó; các lượt chạy tiếp theo được ghi bên dưới.
- Cần người học rà soát: Đối chiếu PDF/mã nguồn, tên plan, kết quả thô, nội dung báo cáo/audit và tự hoàn tất bằng chứng cá nhân.

### Trích nguyên văn câu trả lời cuối ở tương tác đầu

> Mình đã đọc đề HW05 và chuẩn bị bộ khung bài tập dựa trên mã nguồn EShop. Tài liệu nhận diện được các route thực tế và ghi rõ một số giới hạn của backend: đăng nhập sai cộng 2 lần thử và khóa 3 phút; giỏ hàng lưu trong bộ nhớ; checkout nhận tổng tiền do client gửi.
>
> Các tệp mới:
> - Ba kịch bản Load, Stress, Spike
> - CSV dữ liệu đầu vào
> - Hướng dẫn chạy
> - Báo cáo HW05 nháp
> - AI Audit Report
> - README nộp bài nháp
>
> Chưa có `k6` trong môi trường, nên mình chưa chạy kịch bản. Vì vậy log, số liệu endurance, ảnh phần cứng, video, AI critique dựa trên số đo thật và commit log vẫn cần được tạo/hoàn thiện; mình để các mục này ở trạng thái TODO, không tạo bằng chứng giả. Tên plan hiện có `STUDENTID` làm chỗ giữ; hãy thay bằng mã sinh viên trước khi chạy. Mình cũng thấy `backend/database.sqlite` và `backend/node_modules/` đang có thay đổi trong workspace, nên không đưa chúng vào các tài liệu mới.

## Tương tác 2

- Công cụ AI: OpenAI Codex (GPT-6)
- Ngày: 2026-11-23; bản hội thoại lưu không ghi giờ chính xác.
- Prompt nguyên văn: “làm toàn bộ homework 5, bạn có quyền sử dụng máy tính, mã sinh viên là 23120058, họ tên là Vũ Hoàng Long”
- Công việc đã thực hiện: Đặt tên/mã sinh viên vào plan; cài k6 2.4.0 từ bản phát hành chính thức Grafana sau khi tra cứu winget không tìm được package; dùng bản sao database riêng vì import `database.js` sẽ xóa và tạo lại bảng; chạy Load, Stress, Spike; lưu CSV thô/summary, ảnh Task Manager và mẫu working set/private memory mỗi giây; lưu `dxdiag.txt`; tạo Skill và plan Soak 10 phút. Soak hoàn tất ở 30 VU trong 10 phút với 18.000 request, 29,935 req/s, không request lỗi.
- Người học cần kiểm tra: Họ tên/mã số, hostname so với HW04, giá trị CSV/summary, video cá nhân và các bước báo cáo cuối.

## Tương tác 3 — phân tích kết quả bằng AI

- Công cụ AI: OpenAI Codex (GPT-6)
- Thời gian: 2026-11-23 01:27 (Asia/Saigon)
- Prompt nguyên văn (tiếng Anh): “Analyze the complete k6 raw CSV and summary output for the Load, Stress and Spike runs, plus Soak. Report request count, iteration count, request rate, HTTP status/error rate, p50/p95/p99/max request latency in milliseconds, check pass/fail counts, and sampled backend working-set/private-memory maximum. Distinguish request and iteration units. Inspect any legacy summary threshold fields against the raw samples; do not infer failures from a field name alone. Then suggest thresholds for a follow-up run and assess the proposed SQLite/index/connection-pool optimizations based on the supplied source.”
- Bản dịch prompt: Phân tích CSV thô và summary k6 của Load, Stress, Spike và Soak; báo cáo số request/iteration, tốc độ, status/tỷ lệ lỗi HTTP, p50/p95/p99/max độ trễ theo mili giây, số check đạt/trượt và mức working set/private memory backend tối đa. Phân biệt request với iteration; đối chiếu threshold cũ bằng mẫu thô; không suy luận lỗi chỉ từ tên trường. Đề xuất ngưỡng lần chạy sau và đánh giá tối ưu SQLite/index/connection pool theo mã nguồn.
- Kết quả AI: Lập bảng metric trong `AI-ANALYSIS.md`, chỉ ra 10.490 dòng HTTP 200 và mẫu tỷ lệ lỗi bằng 0 trong Stress, giải thích cách đọc nhãn `fails`/threshold dạng cũ, và đánh giá các hướng index/WAL/connection pool/checkout kèm bằng chứng cần thiết. Các giá trị đã được đối chiếu với CSV đầy đủ và file k6 xuất ra.

## Hạn chế về thời điểm

Không còn bản ghi thời điểm chính xác của hai tương tác đầu. Các mốc giờ không được khôi phục bằng phỏng đoán.
