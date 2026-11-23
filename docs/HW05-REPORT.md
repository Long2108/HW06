# HW05 — Báo cáo kiểm thử hiệu năng

> Sinh viên: Vũ Hoàng Long (23120058)  
> Trạng thái: đã chạy bốn cấu hình trên bản sao backend tách biệt. Trước khi nộp, sinh viên cần xem lại minh chứng, tự ghi hình video, bổ sung liên kết và đối chiếu máy với HW04.

## 1. Hệ thống và phạm vi

Đối tượng kiểm thử (SUT) là backend EShop được cung cấp, chạy Node.js/Express với SQLite; API mặc định tại `http://localhost:3000`. Đề bài yêu cầu dùng cùng một luồng nghiệp vụ xuyên suốt Load, Stress và Spike, bao gồm xác thực, đọc sản phẩm và thao tác giỏ hàng/checkout.

| Nhóm | Request trong luồng | Ghi chú từ mã nguồn |
|---|---|---|
| Nặng về xác thực | `POST /api/login` | Tài khoản seed hợp lệ; không tạo đăng nhập sai trong tải thử. |
| Nặng về đọc | `GET /api/products?search=Pro`, `GET /api/products/{id}` | Tìm kiếm và xem chi tiết sản phẩm. |
| Giao dịch | `POST /api/cart`, `POST /api/checkout` | Ghi giỏ hàng và tạo đơn. API checkout nhận tổng tiền cố định do client gửi. |

Mọi cấu hình dùng cùng luồng. Một dòng CSV cung cấp thông tin đăng nhập, mã sản phẩm, số lượng và địa chỉ giao hàng. Toàn bộ VU dùng chung một tài khoản nên không mô phỏng khách hàng độc lập; đây là giới hạn của thiết kế hiện tại.

## 2. Kịch bản và lý do thiết kế

Các tệp chạy được nằm trong `performance/plans/`. Cả ba đều gọi `workflow.js` và dùng cùng kiểm tra trạng thái, token/mã đơn và cấu trúc phản hồi.

| Kịch bản | VU và thời lượng | Mục đích | Dạng báo cáo |
|---|---|---|---|
| Load | Tăng 1→5 trong 2 phút, giữ 5 trong 5 phút, giảm trong 2 phút; nghỉ 1 giây giữa các API. | Đo tải nền thận trọng trên máy chưa biết trước. | Báo cáo HTML theo endpoint và CSV thô. |
| Stress | Tăng theo nấc 1→5→10→20→30 VU; các giai đoạn 2/3/3/3 phút, sau đó giảm 2 phút. | Tìm dấu hiệu suy giảm theo từng nấc và ghi mức cuối đã thử. | JSON tổng hợp. |
| Spike | Từ 1→2 VU trong 30 giây, nhảy lên 30 trong 10 giây, giữ 2 phút, giảm về 2 trong 10 giây, quan sát hồi phục 1 phút rồi giảm tải. | Quan sát phản ứng trước đợt tăng tải nhanh và quá trình hồi phục. | Kết quả console. |

Đây là thông số khởi đầu, không đại diện lưu lượng production. Nên chạy Load trước và giảm đỉnh nếu dịch vụ/máy báo lỗi, cạn tài nguyên hoặc database tăng bất thường. Các ngưỡng ban đầu (`p95 < 1s` cho Load, `<2s` cho Stress/Spike, tỷ lệ lỗi dưới 1%/5%) chỉ là giới hạn tham khảo; cần đánh giá lại theo baseline thực đo và hướng dẫn môn học.

### Rà soát của người học đối với thiết kế AI

Luồng chung đã được đối chiếu với route trong `backend/server.js`. Một số lựa chọn có vẻ hợp lý nhưng không an toàn nếu chưa đọc mã: dùng mật khẩu sai lặp lại (mỗi lần sai cộng hai lượt và khóa 3 phút), giả định endpoint thêm giỏ có ngữ nghĩa chuẩn (thực tế chỉ nối JSON tùy ý vào bộ nhớ), hoặc cho rằng checkout kiểm chứng giỏ (không có). Vì vậy kế hoạch dùng thông tin đăng nhập hợp lệ và gọi đúng route. Một dòng CSV khiến mọi VU dùng chung tài khoản; điều này có thể gây tranh chấp SQLite và không đại diện khách hàng độc lập. Endpoint checkout lưu tổng tiền do client gửi, nên script không chứng minh tính đúng đắn nghiệp vụ. Đây là phép đo mã hiện có, không phải xác nhận checkout đúng nghiệp vụ.

## 3. Quy trình chạy và minh chứng

1. Ghi hostname, CPU, RAM, hệ điều hành, phiên bản Node và k6. Chụp Task Manager cho tiến trình backend `node` và lưu thông tin hệ thống trong `performance/evidence/`.
2. Dùng bản sao dùng một lần của `backend/database.sqlite`; không chạy `node database.js` trên database đang dùng vì lệnh này xóa và tạo lại bảng. Khởi động backend rồi xác nhận dịch vụ hoạt động.
3. Chạy Load và xem log, tài nguyên; sau đó mới chạy Stress và Spike, để dịch vụ hồi phục giữa các lượt. Lưu output thô và lệnh chính xác. Ảnh cho từng lượt cần thể hiện minh chứng thật.
4. Nếu cố ý kiểm tra khóa tài khoản, dừng tải và ghi cách khôi phục. Đăng nhập thành công sẽ đặt lại `login_attempts`/`locked_until`; hoặc chạy lại trên database tách biệt đã seed lại. Các kịch bản hiện tại không dùng mật khẩu sai.
5. Soak được chạy ở mức 30 VU, là nấc cao nhất trong Stress: 29,935 RPS, không request lỗi, p95 6,135 ms, working set Node tối đa 69,80 MB. Bộ nhớ tăng từ 47,91 lên 69,80 MB trong 10 phút. Vì vậy đây là mức tải ổn định quan sát được trong cửa sổ 10 phút, không phải giới hạn phần cứng; giỏ hàng tăng trong bộ nhớ tiến trình và không được xóa.
6. Đề bài yêu cầu video YouTube không công khai dài ít nhất 6 phút, hiển thị k6 và bộ theo dõi tài nguyên, có giọng thuyết minh tiếng Việt của sinh viên. Thêm URL sau khi tự ghi và tải video.

### Kết quả các lượt chạy (tính từ artifact đã lưu)

| Kịch bản | Thời gian bắt đầu/kết thúc | VU | Request | RPS | p50 | p95 | p99 | Tỷ lệ lỗi | Bộ nhớ backend tối đa | Artifact |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Load | 2026-11-23 01:03–01:12 +07 | 5 | 2.170 | 4,012 | 0,874 ms | 4,513 ms | 5,691 ms | 0% | 62,94 MB | `performance/results/load-raw.csv` |
| Stress | 2026-11-23 00:40–00:53 +07 | 30 | 10.490 | 13,426 | 0,543 ms | 4,083 ms | 4,678 ms | 0% | 65,77 MB | `performance/results/stress-raw.csv` |
| Spike | 2026-11-23 01:13–01:17 +07 | 30 | 4.155 | 17,281 | 0,539 ms | 4,121 ms | 4,857 ms | 0% | 74,34 MB | `performance/results/spike-raw.csv` |
| Soak (10 phút) | 2026-11-23 01:18–01:28 +07 | 30 | 18.000 | 29,935 | 0,533 ms | 6,135 ms | 13,588 ms | 0% | 69,80 MB | `performance/results/soak-raw.csv` |

Không có request HTTP hay kiểm tra chức năng nào thất bại trong bốn cấu hình. Phát hiện khi rà mã nguồn được ghi riêng tại `BUG-FINDINGS.md`; chưa tạo issue công khai vì chưa có địa chỉ kho mã/đích đăng được chỉ định.

## 4. Phân tích log bằng AI và nhận diện khả năng đọc nhầm

Xem `AI-ANALYSIS.md` để biết prompt, metric đã tính và đánh giá tối ưu. Cần kiểm chứng từng nhận định AI với dữ liệu thô, phân biệt số request, iteration, check, lỗi HTTP và cờ ngưỡng.

| Nguy cơ đọc nhầm | Bằng chứng thô | Cách hiểu đúng | Vì sao dễ gây nhầm |
|---|---|---|---|
| Đọc `http_req_failed.fails=10490` là có request HTTP thất bại | CSV Stress có 10.490 dòng request, tất cả status 200; 10.490 mẫu `http_req_failed` đều bằng 0. | Tỷ lệ request lỗi thực tế bằng 0; trường `fails` của Rate đếm mẫu có giá trị false. | Tên trường trong JSON summary cũ dễ làm đảo nghĩa; cần so tỷ lệ với bản ghi thô. |
| Đọc cờ threshold Stress `false` là thất bại | p95 Stress = 4,083 ms so với `<2000 ms`; tỷ lệ lỗi = 0 so với `<0.05`; k6 thoát mã 0. | `false` nghĩa là điều kiện ngưỡng không bị vi phạm, nên đạt. | Quy ước boolean của JSON cũ dễ bị hiểu ngược. |

### Nhận xét AI (yêu cầu 200–300 từ)

Xem `AI-CRITIQUE.md` (sinh viên cần đọc và cá nhân hóa trước khi nộp).

### Đánh giá hướng tối ưu

| Ý tưởng | Nhận định ban đầu từ mã nguồn | Bằng chứng cần có |
|---|---|---|
| Thêm index | Chỉ nên làm sau khi xem query plan và xác định bottleneck. Bảng hiện có ít dữ liệu seed; cần tăng dữ liệu trước khi kết luận thiếu index. | `EXPLAIN QUERY PLAN`, dữ liệu lớn đại diện và lượt đo trước/sau. |
| SQLite WAL | Có thể thử để cải thiện khả năng đọc/ghi đồng thời, nhưng không chắc chắn hiệu quả và ảnh hưởng chế độ journal/độ bền. | Xác nhận hành vi driver SQLite, đo đĩa và lock; benchmark cùng tải. |
| Connection pool | Khuyến nghị pool cho DB mạng không áp dụng nguyên xi cho `sqlite3` dạng file. Trước hết đánh giá tranh chấp ghi và cấu hình driver. | Tài liệu driver và số đo hàng đợi/lock. |
| Tính lại tổng checkout và lưu/xóa giỏ đúng cách | Đây là sửa lỗi chức năng nhìn thấy trong mã, không nên gọi là tối ưu hiệu năng. Tách riêng rồi kiểm thử lại. | Kiểm thử hồi quy và thiết kế API checkout. |

## 5. Đề xuất kiểm thử hiệu năng liên tục (G9.6)

Mỗi commit nên chạy kiểm tra unit/integration và profile smoke hiệu năng ngắn, ít VU, trên database seed tách biệt. Chạy Load/Stress đầy đủ trên nhánh chính/theo lịch hoặc khi thay đổi API, database/schema, xác thực, giỏ hàng, checkout hay dependency. Lưu metric thô và thông tin môi trường thành artifact CI. So sánh p95 theo endpoint với baseline cuốn chiếu của cùng runner và quy mô dữ liệu; đánh dấu khi p95 xấu đi vượt cả ngưỡng thực dụng (ví dụ 20%) lẫn mức tuyệt đối tối thiểu để giảm nhiễu, hoặc tỷ lệ lỗi vượt giới hạn cố định. Chạy lại một lần trước khi đánh fail; giữ cả kết quả đầu làm bằng chứng. Cố định runner và dữ liệu để giảm sai khác.

```mermaid
flowchart LR
  A[Commit / PR] --> B[Phát hiện thay đổi API, DB, dependency]
  B --> C{Có liên quan hiệu năng?}
  C -- Không --> D[Unit + integration]
  C -- Có --> E[Tạo DB seed tách biệt]
  E --> F[Warm-up + k6 smoke ngắn]
  F --> G[Thu metric thô + CPU/RAM]
  G --> H[So p95 endpoint và lỗi với baseline]
  H --> I{Regression vượt ngưỡng?}
  I -- Không --> J[Lưu artifact; đạt]
  I -- Có --> K[Chạy lại trên cùng runner]
  K --> L{Lần chạy lại xác nhận?}
  L -- Không --> M[Đánh dấu nhiễu; giữ minh chứng]
  L -- Có --> N[Đánh fail; đính kèm diff và artifact]
```

Đánh đổi: chạy Stress đầy đủ mỗi commit tốn thời gian CI và tài nguyên runner dùng chung. Vì vậy đề xuất dùng smoke nhanh có điều kiện và chạy sâu theo lịch/khi thay đổi liên quan. Ngưỡng quá chặt tạo cảnh báo giả trên máy nhiễu; quá lỏng thì bỏ sót suy giảm. Chạy lại để xác nhận giảm báo động giả nhưng tăng độ trễ/chi phí. Baseline phải đi cùng runner, kích thước database, seed và phiên bản k6; nếu không, khác biệt môi trường có thể bị nhầm là regression.

## 6. Danh sách trước khi nộp

- [ ] Xác nhận hậu tố ngày trong tên plan đúng ngày chuẩn bị cuối.
- [x] Chạy Load, Stress, Spike và Soak 10 phút; lưu raw output và báo cáo.
- [x] Lưu ảnh thật cho từng cấu hình, thông tin máy và số liệu Soak.
- [ ] Tự ghi/tải video thuyết minh tiếng Việt ít nhất 6 phút và thêm URL không công khai.
- [x] Chuẩn bị phân tích AI, critique 282 từ và audit theo prompt/output đã lưu; sinh viên vẫn cần xem lại.
- [ ] Thêm liên kết GitHub, issue thật nếu có và commit log theo yêu cầu; không tạo bằng chứng giả.
- [ ] Xuất PDF cuối và tạo ZIP theo đúng tên quy định sau khi có đủ minh chứng.
- [x] Có tự đánh giá tạm thời dựa trên minh chứng và README tổng kết.

## Phụ lục — Bản nhận xét AI (critique)
AI đã giúp chuyển yêu cầu HW05 thành các kịch bản k6 có thể chạy lặp lại và một workflow API dùng chung, nhưng thiết kế đầu tiên có mô hình tải còn yếu: CSV chỉ có một tài khoản seed nên mọi virtual user dùng chung danh tính và giỏ hàng có trạng thái thay đổi. Ngưỡng độ trễ ban đầu cũng khá rộng, từ 1 đến 2 giây. Lượt Load cục bộ đo p95 là 4,513 ms, cho thấy các ngưỡng này quá lỏng để phát hiện thay đổi đáng kể. Trước khi có số đo thật, AI chưa thể chọn baseline hữu ích.

Đọc mã và chạy thử phát hiện các hành vi mà chỉ nhìn tên endpoint sẽ không thấy. Đăng nhập sai cộng thêm hai lượt thử và khóa tài khoản trong ba phút. Checkout tin tổng tiền do client gửi và không xóa giỏ trong bộ nhớ. Trong Soak 10 phút, 30 VU duy trì 29,935 request mỗi giây, không có request lỗi và p95 là 6,135 ms, nhưng working set Node tăng từ 47,91 lên 69,80 MB. Mức tăng này phù hợp với giả thuyết mảng giỏ hàng tích lũy mục, dù lượt chạy chưa chứng minh được quan hệ nhân quả. Vì vậy báo cáo xem 30 VU là mức ổn định quan sát trong 10 phút, không phải giới hạn lý thuyết của phần cứng.

Summary Stress còn có bẫy diễn giải: `http_req_failed` ghi `fails: 10490` và cờ threshold cũ là `false`. Có thể đọc vội thành tất cả request thất bại. CSV thô lại cho thấy 10.490 phản hồi HTTP 200, mọi mẫu tỷ lệ lỗi bằng không và p95 4,083 ms; k6 kết thúc thành công. Tôi đã kiểm tra các mẫu trước khi diễn giải summary. Tôi rút ra rằng AI có thể soạn kế hoạch và nhận diện dấu hiệu hữu ích, nhưng tôi phải kiểm chứng đơn vị, cách tổng hợp, trạng thái ứng dụng và ý nghĩa summary bằng mã nguồn cùng dữ liệu thô. Lần tới tôi sẽ chuẩn bị nhiều tài khoản tách biệt và yêu cầu AI nêu rõ giả định.

*Số từ: khoảng 270 từ. Sinh viên cần đọc lại và cá nhân hóa trước khi nộp.*

