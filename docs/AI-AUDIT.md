# AI Audit Report — HW05 (session record)

Declaration: I use AI tools for the following tasks.

> This records AI assistance and the preserved prompt/output excerpts. Exact wall-clock time is unavailable for the first interactions; it is left unspecified rather than guessed.

## Interaction 1

- AI tool: OpenAI Codex (GPT-6)
- Date: 2026-11-22 (Asia/Saigon; time to be completed from session history)
- User request: “đọc yêu cầu homework 5 rồi thực hiện dựa trên mã nguồn eshop có sẵn trong thư mục”
- Prompt/process: Read the provided HW05 PDF; distinguish assignment text from user instructions; inspect the EShop source and map the required performance-testing deliverables to actual backend endpoints.
- AI output: Extracted requirements for one shared end-to-end workflow across Load/Stress/Spike, CSV data, three distinct report views, genuine raw results and hardware/video evidence, soak threshold, AI analysis/critique, CI proposal and audit appendix. Inspected the routes in `backend/server.js`; found login increments failed attempts by two and sets a three-minute lock; cart is in-memory; checkout trusts client `total_amount`; product search interpolates query text. Created k6 plans and CSV data, then ran all four profiles on an isolated database copy. The first reply accurately described the state at that time; later runs and documents are recorded below.
- Human review required: Confirm correct assessment against the PDF and code; confirm plan filenames; install/use k6; inspect plans; execute locally; preserve genuine outputs; complete the report and audit.

## AI critique (to be completed after student review)

See `AI-CRITIQUE.md` for the 282-word reflection based on completed runs. Student review and personalization remain necessary.

## Additional interactions

Append each subsequent AI tool interaction with tool name, date/time, exact prompt, unedited AI output and the student's review/correction. Do not backfill fabricated prompts or outputs.



## Interaction 2

- AI tool: OpenAI Codex (GPT-6)
- Date: 2026-11-23; exact wall-clock time is not exposed in the preserved conversation transcript.
- Exact prompt: “làm toàn bộ homework 5, bạn có quyền sử dụng máy tính, mã sinh viên là 23120058, họ tên là Vũ Hoàng Long”
- AI output / work performed: Applied student name and ID to the plan filenames; installed k6 v2.4.0 from the official Grafana release assets after the winget manifest lookup returned no matching package; used an isolated copy of the backend database because importing `database.js` drops and recreates tables; executed Load, Stress and Spike runs; collected raw CSV and summary outputs; captured Task Manager images and per-second Node working-set/private-memory samples; collected `dxdiag.txt`; created the Skill and a 10-minute Soak plan. Raw outputs are preserved under `performance/results/`, hardware and screenshots under `performance/evidence/`. Soak later completed at 30 VUs for 10 minutes with 18,000 requests, 29.935 req/s and no failed requests.
- Human review: Verify the student ID/name, hardware hostname against HW04, all CSV/summary values, and student-only video/report steps before submitting.

## Interaction 3 — AI results analysis

- AI tool: OpenAI Codex (GPT-6)
- Date/time: 2026-11-23 01:27 Asia/Saigon
- Exact prompt (also in `docs/AI-ANALYSIS.md`): “Analyze the complete k6 raw CSV and summary output for the Load, Stress and Spike runs, plus Soak. Report request count, iteration count, request rate, HTTP status/error rate, p50/p95/p99/max request latency in milliseconds, check pass/fail counts, and sampled backend working-set/private-memory maximum. Distinguish request and iteration units. Inspect any legacy summary threshold fields against the raw samples; do not infer failures from a field name alone. Then suggest thresholds for a follow-up run and assess the proposed SQLite/index/connection-pool optimizations based on the supplied source.”
- AI output: Produced the three-scenario metric table in `docs/AI-ANALYSIS.md`, identified the 10,490 HTTP 200 Stress rows and zero failure-rate samples, explained the legacy summary's `fails`/threshold labels, and classified indexes/WAL/connection-pool/checkout changes with evidence requirements. This output was checked against the full CSV and k6 exports.

## Interaction 1 — timestamp limitation

- AI tool: OpenAI Codex (GPT-6)
- Date: 2026-11-22; exact wall-clock time is not exposed in the preserved conversation transcript.
- Exact prompt: “đọc yêu cầu homework 5 rồi thực hiện dựa trên mã nguồn eshop có sẵn trong thư mục”
- AI output (verbatim final response):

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

Exact timestamps for the first two chat interactions were not available in the retained transcript; they are left explicit rather than guessed.



