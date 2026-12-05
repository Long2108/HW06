# Hướng dẫn vẽ sơ đồ kiến trúc (Self-Drawn Diagram — Anti-AI-Cheat)

> **Lưu ý quan trọng (Mục 7 & Mục 11 của đề HW06):**  
> Đề bài yêu cầu sơ đồ kiến trúc của AI-driven API Test Generator **phải do chính sinh viên tự vẽ** (bằng Draw.io / Excalidraw / Lucidchart / PowerPoint / giấy vẽ chụp lại), **không** dùng AI sinh trực tiếp ảnh sơ đồ để tránh vi phạm quy định Anti-AI-Cheat.

## Các khối thành phần sinh viên cần vẽ trong `diagram.png`

Bạn hãy mở [Excalidraw](https://excalidraw.com/) hoặc [diagrams.net (Draw.io)](https://app.diagrams.net/) và vẽ sơ đồ luồng dữ liệu gồm 5 khối theo thiết kế trong `pseudocode.py`:

1. **Input Documents (Bên trái):**
   - `api_specification.md` / `eshop-openapi.yaml` (Endpoints, Parameters, JSON Shapes)
   - `README.md` (SRS: `FR-04`, `FR-11`, `FR-16` & `SEC-01`..`SEC-07`)
2. **Stage 1 — Spec & Rule Parser:**
   - Trích xuất hợp đồng API (`EndpointSpec`), ràng buộc miền giá trị, phân quyền (`auth_required`, `admin_only`), và state machine (`FR-10`).
3. **Stage 2 — Guided 3-Pass AI Generator:**
   - **Pass A:** Domain Partitions & BVA (per parameter)
   - **Pass B:** State Transitions, Atomicity & Multi-step Flow
   - **Pass C:** Security (`SEC-01`..`SEC-07`, IDOR, RBAC, SQLi, XSS) & JSON Schema (`tv4`)
4. **Stage 3 — Spec-Consistency Pre-Audit & Human-in-the-Loop Gate (Điểm kiểm soát quan trọng):**
   - Gắn cờ cảnh báo trường ảo / thiếu bước đọc kiểm chứng DB (`NEEDS_REVIEW`)
   - Sinh viên đánh nhãn `VALID / INVALID / INCOMPLETE`, chỉnh sửa và bổ sung `>= 5` extension test cases
5. **Stage 4 & 5 — Exporter & Execution Pipeline (Bên phải):**
   - Xuất Postman Collection v2.1 (tự chèn Pre-request `X-Student-Id: 23120058`) + Data-driven CSV + Excel
   - Thực thi qua **Newman / GitHub Actions CI/CD** → xuất HTML Report & Bug Report (GitHub Issues).

Sau khi vẽ xong, lưu ảnh với tên `diagram.png` đặt tại:
`hw6/agent-skill/eshop-api-test-generator/diagram.png`
(và đính kèm vào gói `.zip` nộp bài).
