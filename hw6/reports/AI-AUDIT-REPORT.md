# AI Audit Report — Nhật ký Sử dụng & Rà soát AI (HW06)

> **Sinh viên:** Vũ Hoàng Long (`23120058`)  
> **Khai báo sử dụng AI:** *"I use AI tools for the following tasks: step-by-step API test case generation (domain partitions, BVA, state/business flow, security SEC-01..SEC-07, schema validation) for FR-04, FR-11, and FR-16; drafting OpenAPI 3.0 specification and Postman/Newman test automation scripts; structuring CI/CD workflow and reusable Agent Skill pseudocode — all reviewed, audited, corrected, extended, and executed by the student."*

---

## 1. Thông tin Công cụ & Phiên làm việc

| Thuộc tính | Giá trị |
|---|---|
| Tên công cụ AI | Antigravity AI Assistant (Google DeepMind — Gemini 4 Hydrogen High) |
| Ngày & giờ thực hiện | `2026-12-05` (`22:39` → `23:05` UTC+7) |
| Tài liệu đầu vào cung cấp cho AI | `README.md` (SRS EShop), `api_specification.md`, `hw6/2026.HW06.API Testing_En.md`, `backend/server.js`, `backend/database.js` |
| Nguyên tắc điều khiển AI | Chia nhỏ thành 3 Pass prompt độc lập cho mỗi API (Domain/BVA → State/Flow → Security/Schema), tuyệt đối không dùng một prompt chung duy nhất; sau đó thực hiện Human Audit 100% test case. |

---

## 2. Nhật ký Tương tác Chi tiết (Prompts & Outputs)

### Phiên 1 — Sinh test case API 1 (`FR-04: GET/PUT /api/users/me`)
- **Timestamp:** `2026-12-05 22:45 UTC+7`
- **Prompt 1A (Domain & BVA):** *"Dựa trên `api_specification.md` (§2.1–2.2) và `README.md` (FR-04), hãy phân tích phân vùng tương đương và giá trị biên cho tất cả tham số của `GET /api/users/me` và `PUT /api/users/me` (`name`, `phone`, `shipping_address`, `email`, `role`, kiểu dữ liệu). Sinh các test case đầu tiên cho nhóm Domain/BVA."*
- **Prompt 1B (State & Business Flow):** *"Tiếp tục bổ sung nhóm test case luồng nghiệp vụ và trạng thái cho FR-04: kiểm chứng persistence `PUT` → `GET`, cập nhật từng phần, tính idempotent, không cho đổi `email`, tài khoản bị khóa, và hồ sơ admin."*
- **Prompt 1C (Security SEC-01..07 & Schema):** *"Bổ sung nhóm test case bảo mật theo SEC-01..SEC-06 (thiếu JWT, sai JWT, leo thang `role`, lộ `password`, IDOR `id: 1`, SQLi, XSS) và kiểm tra JSON Schema, tổng hợp đủ >= 35 test cases cho FR-04."*
- **AI Output (tóm tắt):** Sinh 40 test cases (`TC-A1-01` → `TC-A1-40`) lưu tại [api1-fr04-profile.md](file:///C:/Users/vulon/Downloads/Eshop/eshop-sut/hw6/test-cases/api1-fr04-profile.md).
- **Kết quả Human Audit:** `28 VALID`, `10 INCOMPLETE`, `2 INVALID` (`TC-A1-09` AI cho phép `+84` sai chuẩn FR-04; `TC-A1-22` AI giả định khóa đăng nhập FR-02 thu hồi JWT trên `/users/me`). Sinh viên hiệu chỉnh 11 case, loại 1 case (`TC-A1-22`), bổ sung **6 test case mở rộng** (`TC-A1-EXT-01`..`06`).

### Phiên 2 — Sinh test case API 2 (`FR-11: GET /api/orders/my-orders & GET /api/orders/:id`)
- **Timestamp:** `2026-12-05 22:47 UTC+7`
- **Prompt 2A (Domain & BVA):** *"Từ `api_specification.md` (§4.4–4.5) và `README.md` (FR-11), sinh test case Domain/BVA cho tham số `:id` (biên `1`, `0`, `-1`, không tồn tại, chuỗi chữ, số thực, overflow, ký tự đặc biệt) và trường hợp user chưa có đơn hàng."*
- **Prompt 2B (State & Flow):** *"Bổ sung test case luồng nghiệp vụ cho FR-11 gắn với máy trạng thái FR-10 (`pending`, `confirmed`, `shipping`, `delivered`, `canceled`), thứ tự sắp xếp `ORDER BY id DESC`, tách biệt đơn hàng giữa User 1 và User 2, và tính nhất quán giữa `my-orders` với `/orders/:id`."*
- **Prompt 2C (Security & Schema):** *"Bổ sung test case SEC-02/04/05, IDOR chéo user, parameter pollution `?user_id=`, SQLi trên `:id`, và kiểm tra JSON Schema chi tiết cho đối tượng Order."*
- **AI Output (tóm tắt):** Sinh 38 test cases (`TC-A2-01` → `TC-A2-38`) lưu tại [api2-fr11-orders.md](file:///C:/Users/vulon/Downloads/Eshop/eshop-sut/hw6/test-cases/api2-fr11-orders.md).
- **Kết quả Human Audit:** `29 VALID`, `6 INCOMPLETE`, `3 INVALID` (`TC-A2-11` bịa tham số phân trang `page/limit`; `TC-A2-21` cho rằng đơn hủy biến mất khỏi lịch sử; `TC-A2-33` bịa mảng `items` không có trong spec). Sinh viên loại `TC-A2-21`, sửa `TC-A2-11` & `TC-A2-33`, bổ sung **6 test case mở rộng** (`TC-A2-EXT-01`..`06`).

### Phiên 3 — Sinh test case API 3 (`FR-16: POST /api/admin/import-products`)
- **Timestamp:** `2026-12-05 22:48 UTC+7`
- **Prompt 3A (Domain & BVA):** *"Từ `api_specification.md` (§6.3) và `README.md` (FR-15, FR-16), sinh test case Domain/BVA cho mảng `products` và các thuộc tính `name` (1..255), `price` (> 0), `description`, `imageUrl`, `category_id`, cùng chuỗi RFC 4180 có dấu phẩy và nháy kép."*
- **Prompt 3B (State & Atomicity):** *"Bổ sung test case kiểm tra quy tắc giao dịch nguyên tử all-or-nothing rollback của FR-16 khi có 1 dòng lỗi giữa batch hợp lệ, và luồng E2E kiểm tra lại qua `GET /api/products`."*
- **Prompt 3C (Security SEC-02/03/04/05 & Schema):** *"Bổ sung test case phân quyền Admin (`SEC-03` chặn user thường), giả mạo header `X-Role`, SQLi, XSS/`javascript:` URL, và JSON Schema phản hồi."*
- **AI Output (tóm tắt):** Sinh 40 test cases (`TC-A3-01` → `TC-A3-40`) lưu tại [api3-fr16-import-products.md](file:///C:/Users/vulon/Downloads/Eshop/eshop-sut/hw6/test-cases/api3-fr16-import-products.md).
- **Kết quả Human Audit:** `29 VALID`, `8 INCOMPLETE`, `3 INVALID` (`TC-A3-04` nhầm `multipart/form-data` thay vì JSON Array §6.3; `TC-A3-10` cho phép `price=0` trái FR-15/16; `TC-A3-21` kỳ vọng `207 Multi-Status` partial import trái yêu cầu rollback toàn bộ). Sinh viên hiệu chỉnh toàn bộ và bổ sung **6 test case mở rộng** (`TC-A3-EXT-01`..`06`).

### Phiên 4 — Hỗ trợ OpenAPI, Postman Collection, CI/CD & Agent Skill
- **Timestamp:** `2026-12-05 22:50 – 22:58 UTC+7`
- **Prompt:** *"Chuyển đổi phần đặc tả liên quan sang OpenAPI 3.0 (`eshop-openapi.yaml`), sinh bộ Postman Collection v2.1 có Pre-request Script gắn `X-Student-Id: 23120058`, Data-driven CSV, Mock Server examples, cấu hình GitHub Actions CI/CD (1 pass / 1 fail sample), và phác thảo Agent Skill `eshop-api-test-generator`."*
- **AI Output & Human Audit:** Sinh `eshop-openapi.yaml`, `build_postman.py`, `.github/workflows/hw06-api-tests.yml`, `SKILL.md`, `pseudocode.py`. Sinh viên đã chạy thực tế toàn bộ qua Newman trên `http://localhost:3000`, phát hiện và chỉnh sửa trực tiếp 3 điểm script (thứ tự cô lập `escUser` trước `TC-A1-31`, bổ sung `additionalProperties: false` trong `tv4` schema của `TC-A1-36`, và chuẩn hóa auth rejection `401/403` cho `TC-A3-28`).

---

## 3. Bảng Tổng hợp Kết quả Human Audit

| API / FR | AI Sinh | VALID | INCOMPLETE | INVALID | Loại bỏ | Sửa & Giữ | Sinh viên Mở rộng | Tổng Thực thi |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| API 1 — FR-04 (`/api/users/me`) | 40 | 28 | 10 | 2 | 1 | 39 | +6 | **45** |
| API 2 — FR-11 (`/api/orders/*`) | 38 | 29 | 6 | 3 | 1 | 37 | +6 | **43** |
| API 3 — FR-16 (`/api/admin/import-products`) | 40 | 29 | 8 | 3 | 0 | 40 | +6 | **46** |
| **Tổng cộng** | **118** | **86 (72.9%)** | **24 (20.3%)** | **8 (6.8%)** | **2** | **116** | **+18** | **134** |
