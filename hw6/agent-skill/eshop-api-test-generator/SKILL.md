---
name: eshop-api-test-generator
description: Generates structured, specification-grounded API test cases (domain partitions, BVA, state transitions, SEC-01..SEC-07 security, and JSON schema validation), runs a human-audit checklist, and exports Postman v2.1 collections from EShop API & SRS specifications.
---

# EShop AI-Driven API Test Generator Skill

## Mục đích
Skill tái sử dụng cho phép AI tạo bộ test case API đầy đủ (>= 35 test case / API) từ tài liệu đặc tả (`api_specification.md` + `README.md` hoặc OpenAPI `.yaml`), tránh tình trạng prompt một lần sinh test case chung chung, đồng thời tự động gắn cơ chế kiểm tra chéo (Audit Checklist) và xuất thành Postman Collection + Data-Driven CSV.

## Đầu vào (Inputs)
1. `api_spec`: Đặc tả endpoint (`api_specification.md` hoặc `eshop-openapi.yaml`) gồm method, path, headers, request schema, response schema.
2. `srs_rules`: Các quy tắc nghiệp vụ & bảo mật (`README.md`: `FR-xx`, `SEC-01`..`SEC-07`, trạng thái máy FR-10).
3. `target_fr`: Mã tính năng hoặc endpoint mục tiêu (ví dụ: `FR-04 /api/users/me`).
4. `student_id`: MSSV (ví dụ `23120058`) để tự động chèn Pre-request Script `X-Student-Id`.

## Quy trình 5 giai đoạn (5-Stage Pipeline)
1. **Stage 1 — Spec & Constraint Parser:**
   - Trích xuất Method, Path params, Query params, Request body fields, Auth requirements (`Bearer JWT`, `role === 'admin'`), và Domain constraints (ví dụ: phone `^0\d{9,10}$`, `price > 0`, `name <= 255`).
   - Ánh xạ các quy tắc `SEC-01`..`SEC-07` liên quan tới endpoint.
2. **Stage 2 — Guided Multi-Prompt Generation (3 pass tách biệt):**
   - **Pass A (Domain Partitions & BVA):** Sinh test hợp lệ, không hợp lệ, biên dưới/trên, sai kiểu dữ liệu cho từng tham số.
   - **Pass B (State & Business Flow):** Sinh chuỗi đa bước (Setup → Action → Verification Readback `GET`, chuyển đổi trạng thái hợp lệ/bất hợp lệ, atomicity rollback).
   - **Pass C (Security & Schema):** Sinh vector `SEC-01` (không lộ password/token), `SEC-02` (thiếu/sai/`alg:none` JWT), `SEC-03` (user thường gọi API Admin), `SEC-04/05` (XSS/SQLi + kiểm chứng bảng còn nguyên), `SEC-06` (leo thang `role`), IDOR, và JSON Schema (`tv4`).
3. **Stage 3 — Spec-Grounded Audit Filter:**
   - Đối chiếu từng test case sinh ra với `srs_rules` để gắn nhãn sơ bộ: phát hiện tham số ảo (hallucinated fields như `items`, `page`), kiểm tra ngưỡng biên chính xác (`>` vs `>=`, `+84` vs `0`), và kiểm tra xem test ghi có kèm request đọc kiểm chứng hay không.
   - Chuyển sang bước **Human Review** để con người chốt `VALID / INVALID / INCOMPLETE` và bổ sung >= 5 edge case mở rộng.
4. **Stage 4 — Artifact Emitter:**
   - Xuất Markdown test suite, Excel workbook (`.xlsx`), và Postman Collection v2.1 (`eshop-*.postman_collection.json`) kèm Pre-request Script `X-Student-Id: {student_id}`.
5. **Stage 5 — Newman Execution & Bug Triage:**
   - Chạy Newman trên môi trường local/CI, thu thập danh sách assertion fail và phân loại lỗi SUT so với đặc tả.

## Quy tắc bắt buộc khi vận hành Skill
- **Không** sinh tất cả test case trong một prompt duy nhất; bắt buộc tách 3 Pass (Domain/BVA, Flow/State, Security/Schema).
- Mọi test case ghi dữ liệu (`POST`/`PUT`/`DELETE`) hoặc kiểm tra rollback **phải** có request đọc lại (`GET`) hoặc xác nhận side-effect DB.
- Không tự sửa đặc tả để hợp thức hóa bug của SUT; assertion trong Postman phải bám sát đặc tả chuẩn.
