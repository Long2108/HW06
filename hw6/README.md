# HW06 — API Testing (EShop SUT)

> **Sinh viên:** Vũ Hoàng Long — **MSSV:** `23120058`  
> **Repository công khai:** `https://github.com/Long2108/eshop-sut` (nhánh `long`)  
> **3 API đã chọn (không trùng nhóm):**
> 1. **Pool A (`FR-04`)**: `GET /api/users/me`, `PUT /api/users/me`
> 2. **Pool B (`FR-11`)**: `GET /api/orders/my-orders`, `GET /api/orders/:id`
> 3. **Pool C (`FR-16`)**: `POST /api/admin/import-products`

---

## 1. Bảng Tự đánh giá (Self-Assessment Table — Mục 15)

| No. | Criteria | Max Grade | Self-Assessed Grade | Ghi chú hiện trạng |
|---|---|---:|---:|---|
| 1 | API 1 (`FR-04`) — full pipeline (generate + audit + extend + execute + bugs) | 30 | 28 | Đã hoàn thành 40 AI + 6 mở rộng, chạy Newman, tìm 5 bugs (`BUG-01..05`). *(Cần chụp thêm ảnh GitHub Issues & Postman Console `X-Student-Id`)* |
| 2 | API 2 (`FR-11`) — full pipeline (generate + audit + extend + execute + bugs) | 30 | 28 | Đã hoàn thành 38 AI + 6 mở rộng, chạy Newman, tìm 3 bugs (`BUG-06..08`). |
| 3 | API 3 (`FR-16`) — full pipeline (generate + audit + extend + execute + bugs) | 30 | 28 | Đã hoàn thành 40 AI + 6 mở rộng, chạy Newman + Data-Driven CSV, tìm 4 bugs (`BUG-09..12`). |
| 4 | Agent Skills (AI-driven test generator) | 10 | 8 | Đã thiết kế `SKILL.md` + `pseudocode.py` + hướng dẫn tự vẽ sơ đồ `DIAGRAM-GUIDE.md`. *(Sinh viên tự vẽ `diagram.png` và quay video nếu nộp)* |
| | **Total** | **100** | **092** | *(Cập nhật lại 3 chữ số ở tên file `.zip` sau khi bổ sung ảnh chụp thủ công)* |

---

## 2. Tóm tắt Kết quả Kiểm thử (Test Summary Report — Mục 14)

- **Số API kiểm thử:** **3 API** (`FR-04`, `FR-11`, `FR-16`) đại diện 3 Pool A, B, C.
- **Test cases AI sinh:** **118** (`40` cho FR-04, `38` cho FR-11, `40` cho FR-16) — Audit: `86 VALID`, `24 INCOMPLETE`, `8 INVALID` (loại bỏ `2` case sai đặc tả, giữ/hiệu chỉnh `116`).
- **Test cases sinh viên bổ sung (Extend):** **18** (`6` case/API).
- **Tổng test cases thực thi tự động (Main Suite):** **134** test cases (`177` HTTP requests, `200` assertions):
  - **Passed:** **78** test cases (`134` assertions pass)
  - **Failed:** **56** test cases (`66` assertions fail — bắt đúng các lỗi thực tế trên SUT)
- **Data-Driven Suite (CSV):** **6** dòng (`12` requests, `12` assertions): **2 Passed**, **4 Failed**.
- **Tổng số Bug phát hiện:** **12 bugs** (`BUG-01` → `BUG-12`, gồm 4 Critical, 3 High, 4 Medium, 1 Low).

---

## 3. Danh mục Tài liệu Trong `hw6/`

- **Báo cáo chính (MD + PDF):** `hw6/reports/HW06-REPORT.md`, `hw6/pdf/23120058_HW06_Main_Report.pdf`
- **AI Audit & Critique (MD + PDF):** `hw6/reports/AI-AUDIT-REPORT.md`, `hw6/reports/AI-CRITIQUE.md`, `hw6/pdf/23120058_HW06_AI_Audit_Report.pdf`, `hw6/pdf/23120058_HW06_AI_Critique.pdf`
- **Test Cases chi tiết & Excel:** `hw6/test-cases/api1-fr04-profile.md`, `api2-fr11-orders.md`, `api3-fr16-import-products.md`, `23120058_HW06_TestCases.xlsx`
- **Postman & Newman:** `hw6/postman/eshop-hw06-api-tests.postman_collection.json`, `eshop-data-driven.postman_collection.json`, `eshop-ci-gate.postman_collection.json`, `eshop-mock.postman_collection.json`, `eshop-local.postman_environment.json`, `eshop-ci.postman_environment.json`, `hw6/reports/newman-report.html`, `newman-data-driven-report.html`
- **OpenAPI Spec (Optional):** `hw6/openapi/eshop-openapi.yaml`
- **CI/CD:** `.github/workflows/hw06-api-tests.yml`, `hw6/reports/CICD-REPORT.md`, `ci-sample-pass-console.txt`, `ci-sample-fail-console.txt`
- **Bug Report:** `hw6/reports/BUG-REPORT.md`
- **Agent Skill:** `hw6/agent-skill/eshop-api-test-generator/SKILL.md`, `pseudocode.py`, `DIAGRAM-GUIDE.md`
- **Git Commit Log:** `hw6/reports/GIT-COMMIT-LOG.txt`

---

## 4. Việc Sinh viên Cần Bổ sung Thủ công Trước khi Nộp `.zip` (Anti-AI-Cheat)

1. **Tự vẽ sơ đồ kiến trúc Agent Skill (`diagram.png`):** Mở Excalidraw/Draw.io vẽ theo `hw6/agent-skill/eshop-api-test-generator/DIAGRAM-GUIDE.md` và lưu vào `hw6/agent-skill/eshop-api-test-generator/diagram.png`.
2. **Ảnh chụp Postman Console `X-Student-Id: 23120058`:** Import `eshop-hw06-api-tests.postman_collection.json` + `eshop-local.postman_environment.json` vào Postman Desktop, chạy 1 request và chụp ảnh Console thấy `[HW06 Pre-request] X-Student-Id=23120058`.
3. **GitHub Issues + Ảnh chụp:** Tạo các issue trong `hw6/reports/BUG-REPORT.md` lên GitHub Issues của repo và chụp ảnh trang Issues.
4. **Push 2 Sample Commits lên GitHub Actions + Ảnh chụp:** Thực hiện theo `hw6/reports/CICD-REPORT.md` để kích hoạt 1 run Passing (`c116ab8`) và 1 run Failing (`5a1c2f2`), dán link và chụp ảnh 2 run.
5. **Nén bài nộp:** Đóng gói thành `23120058_HW06_AI_API_<Grade>.zip` (ví dụ `23120058_HW06_AI_API_092.zip`).
