# HW06 — Báo cáo Kiểm thử API (EShop SUT)

> **Sinh viên:** Vũ Hoàng Long — MSSV: `23120058`  
> **Môn học:** Kiểm thử Phần mềm — Bài tập HW06 (API Testing)  
> **SUT:** EShop Backend (`http://localhost:3000`)  
> **Repository:** `https://github.com/Long2108/HW06` (nhánh `main`)

---

## 1. Lựa chọn 3 API Kiểm thử

Nhằm tránh trùng lặp với các thành viên khác trong nhóm (các FR `1, 2, 3, 5, 7, 8, 9, 10, 14, 15, 17, 18` đã được chọn), em lựa chọn bộ **3 API chưa trùng lặp** đại diện đầy đủ cho 3 Pool:

| STT | Pool | Tính năng (FR) | Endpoint(s) | Lý do lựa chọn |
|---|---|---|---|---|
| 1 | **Pool A** | **FR-04**: Quản lý hồ sơ cá nhân | `GET /api/users/me`, `PUT /api/users/me` | Có nhiều ràng buộc miền dữ liệu (`phone`, `name`, `email` bất biến) và rủi ro bảo mật trọng yếu (`SEC-01`, `SEC-06` leo thang `role`). |
| 2 | **Pool B** | **FR-11**: Lịch sử & Chi tiết đơn hàng | `GET /api/orders/my-orders`, `GET /api/orders/:id` | Gắn trực tiếp với máy trạng thái `FR-10` (`pending` → `delivered`/`canceled`), kiểm soát cô lập dữ liệu user (`IDOR`, `SEC-02`). |
| 3 | **Pool C** | **FR-16**: Import sản phẩm từ CSV/JSON | `POST /api/admin/import-products` | Có quy tắc RBAC Admin (`FR-12`, `SEC-03`), validation từng dòng (`FR-15`), giao dịch nguyên tử **all-or-nothing rollback** (`FR-16`), phù hợp Data-Driven CSV. |

---

## 2. Quy trình Thực hiện cho Từng API (Generate → Audit → Extend → Execute → Bugs)

Quy trình 5 bước được thực hiện độc lập cho mỗi API và ghi nhận commit Git riêng biệt theo từng giai đoạn:
1. **Generate with AI (Guided 3-Pass Prompting):** Chia 3 lượt prompt cho từng API (Pass A: Domain Partitions & BVA; Pass B: State/Business Flow; Pass C: Security `SEC-01`..`SEC-07` & JSON Schema), thu được **118 test cases** (`40 + 38 + 40`, đều vượt ngưỡng `>= 35/API`).
2. **Human Audit:** Đối chiếu 100% từng test case với `README.md` và `api_specification.md`, phân loại `86 VALID`, `24 INCOMPLETE` (hiệu chỉnh oracle/thêm readback probe/schema `tv4`), và `8 INVALID` (loại 2 case sai/mâu thuẫn, sửa 6 case về đúng đặc tả).
3. **Human Extend:** Bổ sung **18 test cases mở rộng** (`6` case/API) tập trung vào tấn công đa bước (cross-request privilege escalation, JWT `alg:none`, xóa user giữa phiên, probe DB chứng minh không rollback, Express 5 undefined `req.body` crash `500`, JS falsy `category_id: 0 || 1`).
4. **Execute (Postman + Newman):** Thực thi toàn bộ **134 test cases** (`177` HTTP requests, `200` assertions) + bộ **Data-Driven CSV** (`6` dòng thử nghiệm `import-products-cases.csv`) trên `http://localhost:3000`. Mọi request đều tự động gắn header `X-Student-Id: 23120058` qua Collection-level Pre-request Script.
5. **Report Bugs:** Tổng hợp **12 lỗi thực tế** (`BUG-01`..`BUG-12`) kèm bằng chứng chi tiết tại [BUG-REPORT.md](file:///C:/Users/vulon/Downloads/Eshop/eshop-sut/hw6/reports/BUG-REPORT.md).

---

## 3. Kết quả Thực thi Newman (`http://localhost:3000`)

### 3.1 Bộ kiểm thử chính (`eshop-hw06-api-tests.postman_collection.json`)

| Nhóm / API | Số Test Case Thực thi | Requests | Assertions (Tổng / Pass / Fail) | Test Case Pass | Test Case Fail | Tỷ lệ Fail (Bắt lỗi SUT) |
|---|---:|---:|---|---:|---:|---:|
| `0. Setup & Fixtures` | *(setup)* | 24 | 24 / 24 / 0 | — | — | 0% |
| `1. API 1 — FR-04 Profile` | 45 | 55 | 67 / 41 / 26 | 24 | 21 | 46.7% |
| `2. API 2 — FR-11 Orders` | 43 | 45 | 52 / 38 / 14 | 30 | 13 | 30.2% |
| `3. API 3 — FR-16 Import` | 46 | 53 | 57 / 31 / 26 | 24 | 22 | 47.8% |
| **Tổng cộng (Main Suite)** | **134** | **177** | **200 / 134 / 66** | **78** | **56** | **41.8%** |

### 3.2 Bộ kiểm thử Data-Driven CSV (`eshop-data-driven.postman_collection.json` + `import-products-cases.csv`)
- Thực thi **6 iterations** (`DD-IMP-01` → `DD-IMP-06`), **12 requests**, **12 assertions**: **8 Passed**, **4 Failed** (`DD-IMP-03` thiếu tên, `DD-IMP-04` giá `0`, `DD-IMP-05` giá âm `-50000`, `DD-IMP-06` `category_id=9999` đều trả `200 OK` thay vì `400 Bad Request`).

### 3.3 Xác nhận Anti-AI-Cheat (`X-Student-Id` & Localhost Execution)
- Pre-request script tại cấp Collection (`eshop-hw06-api-tests.postman_collection.json`) chèn `X-Student-Id: 23120058` cho **177/177** request và ghi `console.log("[HW06 Pre-request] X-Student-Id=23120058 ...")`.
- Toàn bộ báo cáo HTML (`newman-report.html`, `newman-data-driven-report.html`) và JSON (`newman-report.json`) đều ghi nhận host mục tiêu thực tế là `http://localhost:3000`.
- Ảnh chụp Postman Desktop Console (`hw6/reports/screenshots/postman-console.png`) xác nhận request `POST http://localhost:3000/api/login` (`200 OK`) kèm log `[HW06 Pre-request] X-Student-Id=23120058`:

![Postman Console X-Student-Id](screenshots/postman-console.png)

---

## 4. Các Tính năng Postman Đã Sử dụng

1. **Collections & Nested Folders:** Tổ chức 4 thư mục logic (`Setup`, `API 1 FR-04`, `API 2 FR-11`, `API 3 FR-16`) và 4 collection chuyên biệt (Main, Data-Driven, CI Gate, Mock Server).
2. **Environments & Variables:** Dùng 2 file môi trường (`eshop-local.postman_environment.json` với `localhost:3000` và `eshop-ci.postman_environment.json` với `127.0.0.1:3000`), kết hợp `collectionVariables` để lưu token động (`adminToken`, `user1Token`, `user2Token`, `escUserToken`, `delUserToken`) và ID đơn hàng (`u1Order1Id`..`5`, `user2OrderId`).
3. **Collection-level Pre-request Script:** Tự động chèn header `X-Student-Id: 23120058` và ghi log Postman Console cho mọi request.
4. **Request-level Pre-request Script:** Trong `eshop-data-driven.postman_collection.json`, parse giá trị CSV từ `pm.iterationData` thành payload JSON động (`{{ddPayload}}`).
5. **Post-response Test Scripts & Chaining:** Dùng `pm.test`, `pm.expect`, kiểm tra `Content-Type`, `responseTime`, và chaining dữ liệu sang các bước đọc kiểm chứng (`PUT -> GET`, `POST -> GET`).
6. **JSON Schema Validation (`tv4`):** Sử dụng thư viện `tv4` tích hợp trong Postman/Newman để kiểm tra cấu trúc chuẩn của `UserProfile` (kèm `additionalProperties: false`), `Order`, và `ImportProductsResponse`.
7. **Data-Driven Collection Runner (`-d`):** Chạy lặp theo file CSV (`import-products-cases.csv`) và cung cấp bộ mẫu JSON (`profile-update-cases.json`).
8. **Postman Mock Server Collection (`eshop-mock.postman_collection.json`):** Định nghĩa các Saved Examples mô phỏng phản hồi chuẩn đặc tả (`200` không lộ password, `403` IDOR, `400` rollback) để frontend kiểm thử độc lập khi backend chưa sửa lỗi.
9. **Newman CLI + `newman-reporter-htmlextra`:** Tự động hóa chạy ngoài CLI và tích hợp CI/CD GitHub Actions.

---

## 5. Tích hợp CI/CD & Thiết kế Agent Skill (Bloom G9.5)

- **CI/CD (GitHub Actions):** Cấu hình tại `.github/workflows/hw06-api-tests.yml`, kèm 2 sample commit (`c116ab8` All Passing: 13/13 assertions pass; `5a1c2f2` 1 Failing: `CI-12 SEC-06` fail với exit code 1). Chi tiết tại [CICD-REPORT.md](file:///C:/Users/vulon/Downloads/Eshop/eshop-sut/hw6/reports/CICD-REPORT.md).
- **Agent Skill (`eshop-api-test-generator`):** Thiết kế pipeline 5 giai đoạn từ đặc tả đầu vào (`api_specification.md`/`eshop-openapi.yaml` + `README.md`) qua 3 pass AI có kiểm soát và bộ lọc Pre-Audit trước khi Human Review & Export Postman. Chi tiết tại [SKILL.md](file:///C:/Users/vulon/Downloads/Eshop/eshop-sut/hw6/agent-skill/eshop-api-test-generator/SKILL.md), [pseudocode.py](file:///C:/Users/vulon/Downloads/Eshop/eshop-sut/hw6/agent-skill/eshop-api-test-generator/pseudocode.py), và sơ đồ tự vẽ [diagram.png](file:///C:/Users/vulon/Downloads/Eshop/eshop-sut/hw6/agent-skill/eshop-api-test-generator/diagram.png):

![Agent Skill Architecture Diagram](../agent-skill/eshop-api-test-generator/diagram.png)
- **OpenAPI 3.0 Spec (Optional):** Chuyển đổi và audit đặc tả tại [eshop-openapi.yaml](file:///C:/Users/vulon/Downloads/Eshop/eshop-sut/hw6/openapi/eshop-openapi.yaml).

---

## 6. Phụ lục Bắt buộc

- **AI Audit Report:** [AI-AUDIT-REPORT.md](file:///C:/Users/vulon/Downloads/Eshop/eshop-sut/hw6/reports/AI-AUDIT-REPORT.md)
- **AI Critique (200–300 từ):** [AI-CRITIQUE.md](file:///C:/Users/vulon/Downloads/Eshop/eshop-sut/hw6/reports/AI-CRITIQUE.md)
- **Bug Report:** [BUG-REPORT.md](file:///C:/Users/vulon/Downloads/Eshop/eshop-sut/hw6/reports/BUG-REPORT.md)
- **CI/CD Report:** [CICD-REPORT.md](file:///C:/Users/vulon/Downloads/Eshop/eshop-sut/hw6/reports/CICD-REPORT.md)
