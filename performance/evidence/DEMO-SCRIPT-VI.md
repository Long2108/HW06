# Kịch bản demo HW05 (tiếng Việt, tối thiểu 6 phút)

**Người học tự ghi âm/ghi hình và đọc bằng giọng của mình.** Mở đồng thời cửa sổ terminal/k6, Task Manager (chi tiết tiến trình Node), thư mục `performance/results`, và các ảnh chụp thật. Không cần chạy lại các profile dài khi quay; hãy trình bày các kết quả đã lưu và chỉ quay lại nếu muốn minh họa một smoke run.

## Dàn ý 7 phút

**0:00–0:40 — Giới thiệu.** “Em là Vũ Hoàng Long, mã sinh viên 23120058. Đây là bài HW05 kiểm thử hiệu năng EShop. Em dùng k6 cho ba profile được yêu cầu và chạy thêm Soak 10 phút. Các kịch bản dùng chung một luồng nghiệp vụ và dữ liệu CSV.” Hiển thị thư mục dự án và README.

**0:40–1:35 — Môi trường và an toàn.** Nêu Windows 11, Ryzen 7 5700X3D, RAM 32 GB, Node 24.20.0 và k6 2.4.0. Mở `HARDWARE-SPECS.md`; giải thích backend chạy từ bản sao cơ sở dữ liệu dùng riêng trong `performance/runtime`, vì script seed có thao tác xóa/tạo lại bảng. Mở file CSV, chỉ ra đây là một tài khoản seed dùng chung nên kết quả chưa mô phỏng người mua độc lập.

**1:35–2:25 — Workflow và Load.** Mở `plans/workflow.js`: đăng nhập, tìm sản phẩm, xem chi tiết, thêm giỏ và checkout; mỗi vòng có 5 request và 9 check. Nêu Load 5 VU trong 9 phút: 2,170 request, 4.012 request/giây, p95 4.513 ms, không lỗi. Mở `load-view.html`, `load-raw.csv` và ảnh `TaskManager-Load.png`.

**2:25–3:20 — Stress.** Mô tả các nấc 1, 5, 10, 20, 30 VU và giảm tải, tổng 13 phút. Kết quả 10,490 request, 13.426 request/giây, p95 4.083 ms, 0% lỗi, working set Node tối đa 65.77 MB. Mở JSON/tệp raw và `TaskManager-Stress-peak.png`. Nói rõ 30 VU là nấc tối đa đã thử trong profile, không phải giới hạn phần cứng được chứng minh.

**3:20–4:05 — Spike.** Giải thích tăng nhanh lên 30 VU, giữ tải rồi hạ để quan sát hồi phục. Có 4,155 request, 17.281 request/giây, p95 4.121 ms, 0% lỗi và 74.34 MB working set tối đa. Hiển thị `spike-console.txt`, raw CSV và ảnh Task Manager.

**4:05–5:00 — Soak.** 30 VU liên tục trong 10 phút: 18,000 request, 29.935 request/giây, p95 6.135 ms, 0% lỗi. Working set tăng từ 47.91 MB lên 69.80 MB. Đây là ngưỡng ổn định quan sát được trong khoảng đo trên máy này; không phải năng lực tối đa phổ quát. Mã giỏ hàng giữ dữ liệu trong bộ nhớ, là một nguyên nhân khả dĩ cần profiling thêm. Hiển thị `soak-view.html`, chuỗi telemetry và `TaskManager-Soak.png`.

**5:00–6:00 — Bẫy diễn giải và mã nguồn.** Trong summary Stress, `http_req_failed` có `fails: 10490` và cờ threshold `false`. Không được đọc `fails` như số HTTP thất bại hoặc `false` như test hỏng. Raw có 10,490 HTTP 200 và mọi mẫu failure-rate bằng 0; tiến trình k6 thoát thành công. Mở `AI-ANALYSIS.md`. Sau đó nêu hai phát hiện từ source: login sai cộng hai lần thử và khóa 180 giây; checkout nhận tổng tiền từ client, không xóa giỏ. Đây là phát hiện đọc mã, không phải lỗi quan sát được trong workload hợp lệ.

**6:00–7:00 — Cải tiến và kết luận.** Trình bày đề xuất CI: smoke ngắn cho mỗi commit, profile đầy đủ định kỳ hoặc khi đổi API/DB; so p95 theo baseline cùng runner và seed, chạy lặp xác nhận trước khi báo regression. SQLite WAL/index chỉ benchmark sau khi đo bottleneck; connection pool kiểu DB mạng không áp dụng nguyên xi cho sqlite3. Kết luận rằng mọi số liệu đã lưu trong raw artifacts, nhưng workload dùng một account và hostname cần đối chiếu HW04. Kết thúc bằng vị trí README/báo cáo.

## Trước khi upload

- Quay màn hình có cả k6/output và Task Manager trong khung hình; thu tiếng thuyết minh của chính sinh viên.
- Đảm bảo video dài ít nhất 6 phút, đặt chế độ unlisted theo yêu cầu môn học.
- Chèn URL thật vào README/báo cáo; không để placeholder khi nộp.
