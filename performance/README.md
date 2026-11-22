# HW05 — Kiểm thử hiệu năng EShop

Đây là bộ kịch bản chạy được, xây dựng từ mã nguồn EShop được cung cấp. Sinh viên: Vũ Hoàng Long (23120058). Hậu tố ngày `20261123` là ngày chuẩn bị plan; cập nhật nếu đổi tên/tạo lại plan vào ngày khác.

## Thành phần

- `plans/`: kịch bản k6 Load, Stress, Spike dùng chung workflow đầu-cuối trong `workflow.js`.
- `data/users.csv`: dữ liệu CSV gồm đăng nhập, sản phẩm, số lượng và địa chỉ giao hàng. Dùng tài khoản seed; không thêm đăng nhập sai vào tải thử này.
- `results/`: CSV thô, báo cáo sinh tự động, summary và telemetry của các lượt đã chạy.
- `evidence/`: ảnh chụp thật, cấu hình máy và ghi chú chạy cục bộ.

Xem `../docs/HW05-REPORT.md` để biết endpoint, đánh giá mã nguồn, giới hạn SUT, quy trình chạy, checklist minh chứng, phân tích và đề xuất CI. Phụ lục kiểm toán AI ở `../docs/AI-AUDIT.md`.

## Điều kiện và an toàn

Cài k6 và xác nhận bằng `k6 version`. Backend chạy theo `setup_guide.md`; lệnh `node database.js` sẽ xóa và tạo lại các bảng, làm mất dữ liệu kiểm thử hiện có. Chỉ chạy nếu chủ động muốn reset database đó. Các kịch bản tạo đơn hàng trong SQLite và thêm mục vào giỏ trong bộ nhớ ở mỗi iteration. Dùng database bản sao dùng một lần và dừng nếu máy/dịch vụ mất ổn định. Không đưa máy chủ demo ra Internet công khai.

Email/mật khẩu thử nghiệm là tài khoản demo seed trong repository. CSV chỉ có một dòng nên mọi VU dùng chung tài khoản. Đăng nhập hợp lệ đặt lại bộ đếm đăng nhập sai; không phát sinh tải đăng nhập sai cố ý. Chỉ chạy trên môi trường cục bộ tách biệt.

## Chạy từ `performance/plans`

Ví dụ PowerShell:

```powershell
cd performance/plans
k6 run --out csv=../results/load-raw.csv 23120058_Load_20261123.js
k6 run --out csv=../results/stress-raw.csv --summary-export ../results/stress-aggregate.json 23120058_Stress_20261123.js
k6 run --out csv=../results/spike-raw.csv 23120058_Spike_20261123.js *> ../results/spike-console.txt
```

Các artifact đã lưu gồm ba dạng báo cáo: HTML theo endpoint cho Load (`python ../scripts/build-report.py --scenario Load --raw ../results/load-raw.csv --summary ../results/load-summary.json --resources ../results/load-resource.csv --out ../results/load-view.html`), JSON tổng hợp Stress và console Spike. Mỗi lượt có CSV từng mẫu. k6 không xuất định dạng JMeter `.jtl` hay dashboard HTML mặc định; nộp artifact tương đương này và giải thích việc dùng công cụ thay thế. `handleSummary` trong plan cũng ghi JSON theo kịch bản. Giữ đường dẫn `--summary-export` của Stress tách biệt với `stress-summary.json` để tránh ghi đè.

Có thể đặt `BASE_URL` để nhắm tới bản sao cục bộ khác. `THINK_TIME` là số giây nghỉ giữa các API. Tải theo nấc ban đầu được chọn thận trọng; chạy Load, xem response/lỗi/tài nguyên rồi mới quyết định có an toàn để chạy Stress/Spike không. Không coi ngưỡng ban đầu là SLO đã đo.

## Kết quả thực tế

Load, Stress, Spike và Soak 10 phút đã chạy xong. CSV thô, summary, báo cáo và số đo tài nguyên đã được lưu trong `results/`. Xem bảng kết quả trong `../docs/HW05-REPORT.md` và tự đánh giá tại `SUBMISSION-README.md`.
