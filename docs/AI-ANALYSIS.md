# HW05 — Phân tích hiệu năng và rà soát của người học

## Prompt đã dùng

> Phân tích toàn bộ CSV thô k6 và summary của các lượt Load, Stress, Spike và Soak. Báo cáo số request, số iteration, tốc độ request, status/tỷ lệ lỗi HTTP, p50/p95/p99/max độ trễ request theo mili giây, số check đạt/trượt và working set/private memory tối đa của backend được lấy mẫu. Phân biệt đơn vị request với iteration. Đối chiếu trường threshold kiểu cũ trong summary với mẫu thô; không suy luận lỗi chỉ từ tên trường. Sau đó đề xuất ngưỡng cho lượt chạy tiếp theo và đánh giá các tối ưu SQLite/index/connection pool dựa trên mã nguồn được cung cấp.

## Kết quả phân tích AI

| Cấu hình | Iteration | Request | Tốc độ | Lỗi HTTP | p50 / p95 / p99 / max (ms) | Check | Working set Node tối đa |
|---|---:|---:|---:|---:|---:|---:|---:|
| Load (tối đa 5 VU, 9 phút) | 434 | 2.170 | 4,012 req/s | 0/2.170 | 0,874 / 4,513 / 5,691 / 33,958 | 3.906 đạt, 0 trượt | 62,94 MB |
| Stress (tối đa 30 VU, 13 phút) | 2.098 | 10.490 | 13,426 req/s | 0/10.490 | 0,543 / 4,083 / 4,678 / 63,765 | 18.882 đạt, 0 trượt | 65,77 MB |
| Spike (đột biến 30 VU, 4 phút) | 831 | 4.155 | 17,281 req/s | 0/4.155 | 0,539 / 4,121 / 4,857 / 28,447 | 7.479 đạt, 0 trượt | 74,34 MB |
| Soak (30 VU, 10 phút) | 3.600 | 18.000 | 29,935 req/s | 0/18.000 | 0,533 / 6,135 / 13,588 / 83,126 | 32.400 đạt, 0 trượt | 69,80 MB |

CSV thô chỉ có HTTP 200 và `http_req_failed=0` ở cả bốn cấu hình. Summary Stress dạng cũ từ `--summary-export` ghi `http_req_failed: {passes: 0, fails: 10490, value: 0}` cùng cờ threshold `false`; các nhãn này dễ đọc nhầm. Tính lại từ 10.490 mẫu thô cho thấy tỷ lệ lỗi bằng 0; `false` có nghĩa là ngưỡng không bị vượt. Các check HTTP và mã đơn cũng đều đạt. Theo cách diễn giải của Grafana, threshold chỉ thất bại khi điều kiện bị vi phạm; do đó cần dùng mẫu thô để xác nhận ngữ nghĩa JSON cũ.

Trong Soak 10 phút ở 30 VU, dữ liệu thô cho thấy 18.000 request, tốc độ 29,935 req/s, 0% lỗi, p95 6,135 ms và p99 13,588 ms. Working set Node tăng từ 47,91 MB lúc bắt đầu lên đỉnh 69,80 MB, cuối lượt là 69,77 MB; private bytes tối đa 77,25 MB. Thành công và độ trễ ổn định trong khoảng đo, nhưng bộ nhớ không trở về mức đầu. Mã nguồn nối thêm từng mục vào mảng giỏ trong bộ nhớ tiến trình và checkout không xóa giỏ; đây là nguyên nhân khả dĩ, chưa phải bằng chứng rằng toàn bộ mức tăng xuất phát từ đó. Vì vậy ngưỡng endurance đo được là 30 VU / 29,935 RPS trong 10 phút, với working set tối đa 69,80 MB trên máy này, không phải giới hạn chung cho mọi hệ thống.

### Ngưỡng đề xuất cho lần chạy lại

Dựa trên baseline, có thể thử p95 Load < 100 ms và tỷ lệ request lỗi < 1%, check đạt > 99% cho demo cục bộ. Đây là ngưỡng thăm dò, không phải SLO production; Stress/Spike có thể dùng p95 < 250 ms và tỷ lệ lỗi < 5% để nhận biết bão hòa mà không kỳ vọng hệ thống phải sập. Script ban đầu dùng ngưỡng 1–2 giây; sau khi p95 thực đo dưới 5 ms, mức đó quá rộng để phát hiện regression có ý nghĩa. Hãy chạy lại trên cùng máy và database seed trước khi kết luận thay đổi nhỏ là regression.

### Tính khả thi của các hướng tối ưu

- **Index:** chỉ nên thử với danh mục lớn đại diện và `EXPLAIN QUERY PLAN`; seed hiện tại có năm sản phẩm, truy vấn tìm kiếm đang quét bảng nhưng lượt đo chưa cho thấy bottleneck độ trễ.
- **SQLite WAL:** có thể benchmark cho tải đọc/ghi đồng thời, nhưng không đảm bảo cải thiện và làm thay đổi hành vi journal/độ bền.
- **Connection pool:** khuyến nghị pool chung cho database mạng không phù hợp trực tiếp với demo `sqlite3` lưu file. Cần xác nhận hành vi kết nối/khóa ghi của driver rồi đo tranh chấp.
- **Tính lại tổng checkout và xóa giỏ:** đây là sửa lỗi chức năng có thể thấy trong mã, không phải tối ưu hiệu năng; cần kiểm tra tính đúng đắn riêng.

## Ghi chú rà soát của người học

Các giá trị trên được tính từ CSV thô và summary kịch bản, không sao chép nhãn một cách máy móc. Đơn vị k6 là mili giây. Mỗi iteration hoàn tất có năm request và chín check; vì vậy số request bằng năm lần iteration, số check bằng chín lần iteration. Lượt Stress thoát mã 0. CSV chỉ có một tài khoản cho mọi VU và giỏ được giữ trong bộ nhớ tiến trình; kết quả không thể khái quát cho các phiên khách hàng độc lập. Soak 10 phút đã hoàn tất: 30 VU, 29,935 req/s, 18.000 request, không lỗi, p95 6,135 ms; working set Node từ 47,91 MB lúc đầu lên đỉnh 69,80 MB.

## Tài liệu tham khảo

- [Ngưỡng trong Grafana k6](https://grafana.com/docs/k6/latest/using-k6/thresholds/)
- [Trao đổi của cộng đồng Grafana về cờ threshold trong JSON cũ](https://community.grafana.com/t/summary-export-command/98472)
