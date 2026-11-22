# HW05 — Tóm tắt bài nộp (bản nháp)

**Sinh viên:** Vũ Hoàng Long  
**Mã số:** 23120058  
**Repository:** Chưa phát hành repository công khai  
**Video demo:** Chưa ghi hình/tải lên; cần giọng thuyết minh của sinh viên

## Tự đánh giá (tạm thời)

| Tiêu chí | Điểm tối đa | Tự chấm tạm | Minh chứng |
|---|---:|---:|---|
| Kiểm thử Load | 30 | 27 | 9 phút, 5 VU; 2.170 request; CSV thô, báo cáo HTML theo endpoint, mẫu tài nguyên và ảnh Task Manager thật. |
| Kiểm thử Stress | 20 | 18 | 13 phút, tăng theo nấc đến 30 VU; 10.490 request; CSV thô, JSON summary, telemetry và ảnh chụp. |
| Kiểm thử Spike | 20 | 18 | 4 phút, tăng đột biến đến 30 VU; 4.155 request; CSV thô, console, telemetry và ảnh chụp. |
| Phân tích AI và phát hiện đọc nhầm | 10 | 9 | Đối chiếu lỗi HTTP và threshold dạng cũ với dữ liệu thô; có phân tích và critique. |
| Đề xuất kiểm thử hiệu năng liên tục | 10 | 9 | Workflow CI, chiến lược baseline và phân tích đánh đổi trong báo cáo HW05. |
| Agent Skill | 10 | 9 | Skill đã được kiểm tra hợp lệ cục bộ; xem `agent-skill/eshop-performance/SKILL.md`. |
| **Tổng** | **100** | **90** | Tự đánh giá, giảng viên có thể chấm khác. Video, liên kết repository và sinh viên rà soát vẫn còn thiếu. |

## Các lượt đo

| Cấu hình | Thời lượng | VU tối đa | Request | Thông lượng | p95 | Lỗi | Working set Node tối đa |
|---|---:|---:|---:|---:|---:|---:|---:|
| Load | 9 phút | 5 | 2.170 | 4,012 req/s | 4,513 ms | 0% | 62,94 MB |
| Stress | 13 phút | 30 | 10.490 | 13,426 req/s | 4,083 ms | 0% | 65,77 MB |
| Spike | 4 phút | 30 | 4.155 | 17,281 req/s | 4,121 ms | 0% | 74,34 MB |
| Soak | 10 phút | 30 | 18.000 | 29,935 req/s | 6,135 ms | 0% | 69,80 MB |

Mọi request hoàn tất đều trả HTTP 200 và các check chức năng đều đạt. Bộ nhớ Soak tăng từ 47,91 MB lên 69,80 MB; giả thuyết giỏ tích lũy được trình bày trong `../docs/AI-ANALYSIS.md`. Tải thử dùng chung một tài khoản nên có giới hạn. Kết quả chỉ mô tả máy và dữ liệu này.

## Nội dung gói

- Kịch bản và workflow chung: `plans/`
- Dữ liệu CSV: `data/users.csv`
- CSV thô, báo cáo, summary và telemetry: `results/`
- Ảnh Task Manager thật và báo cáo phần cứng: `evidence/`
- Báo cáo chính: `../docs/HW05-REPORT.md`
- Phân tích AI, audit, critique và phát hiện mã nguồn: `../docs/`
- Kịch bản ghi hình tiếng Việt: `evidence/DEMO-SCRIPT-VI.md`

Trước khi nộp, hãy đọc lại critique, đối chiếu hostname với HW04, tự ghi và tải video thuyết minh, thêm liên kết repository/video theo yêu cầu và xuất PDF/ZIP cuối. Chưa đăng issue công khai vì chưa có đích repository. Không khẳng định đã nộp Moodle từ gói cục bộ này.
