# HW06 — Báo cáo Tích hợp CI/CD (GitHub Actions + Newman)

> **Sinh viên:** Vũ Hoàng Long (`23120058`)  
> **Workflow file:** `.github/workflows/hw06-api-tests.yml`  
> **Repository:** `https://github.com/Long2108/HW06` (nhánh `main`)

---

## 1. Cấu hình Pipeline CI/CD

Pipeline được cấu hình bằng **GitHub Actions** tại `.github/workflows/hw06-api-tests.yml`, tự động kích hoạt khi `push` hoặc `pull_request` vào nhánh `main`/`long` (hoặc chạy thủ công `workflow_dispatch`):

1. **Checkout & Setup:** Sử dụng `actions/checkout@v4` và `actions/setup-node@v4` (Node.js 20).
2. **Install Dependencies:** Cài đặt `backend/` (`express`, `sqlite3`, `jsonwebtoken`, ...) và `hw6/` (`newman`, `newman-reporter-htmlextra`).
3. **Start SUT Backend:** Khởi chạy `node backend/server.js` chạy nền trên `http://127.0.0.1:3000` và kiểm tra readiness qua `curl -s http://127.0.0.1:3000/api/products`.
4. **CI Regression Gate (`eshop-ci-gate.postman_collection.json`):** Chạy Newman không kèm `--suppress-exit-code` làm cổng kiểm soát Pass/Fail của job CI.
5. **Full Audited Diagnostic Suite (`eshop-hw06-api-tests.postman_collection.json`):** Chạy với `if: always()` và `--suppress-exit-code` để luôn xuất báo cáo HTML/JSON đầy đủ 177 requests / 200 assertions làm artifact (`hw06-newman-reports`).

---

## 2. Hai Sample Commits (All-Passing vs. 1 Test Case Failing)

### Sample Commit 1 — Toàn bộ test case CI Gate ĐẠT (All Passing)
- **Commit Hash:** `c116ab8` (`ci(hw6): add GitHub Actions workflow and passing CI gate suite`)
- **Mô tả:** `eshop-ci-gate.postman_collection.json` chạy 11 request kiểm tra các luồng cốt lõi của cả 3 API (`FR-04` profile GET/PUT + 401, `FR-11` checkout + `my-orders` + `404`, `FR-16` import hợp lệ + kiểm chứng `GET /api/products` + mảng rỗng `400`).
- **Kết quả thực thi (`hw6/reports/ci-sample-pass-console.txt`):**
  - `requests`: **11 executed, 0 failed**
  - `assertions`: **13 executed, 0 failed (100% PASS)**
  - `Exit Code`: **0**
- **Link GitHub Actions Run:** https://github.com/Long2108/HW06/actions/runs/47545304264 (Conclusion: `success` ✅)
- **Ảnh chụp minh chứng:** `hw6/reports/screenshots/ci-run-pass.png`

![GitHub Actions Run #1 Passing](screenshots/ci-run-pass.png)

### Sample Commit 2 — Có đúng 1 test case THẤT BẠI (1 Failing Test Case)
- **Commit Hash:** `5a1c2f2` (`ci(hw6): enable SEC-06 role escalation gate (1 test case failing)`)
- **Mô tả:** Bật thêm test case hồi quy `CI-12 [FR-04 / SEC-06] Reject role=admin escalation in PUT /api/users/me` vào `eshop-ci-gate.postman_collection.json` để bắt lỗi leo thang đặc quyền (`BUG-01`) trên SUT.
- **Kết quả thực thi (`hw6/reports/ci-sample-fail-console.txt`):**
  - `requests`: **12 executed, 0 failed**
  - `assertions`: **14 executed, 1 failed**
  - Chi tiết lỗi: `AssertionError: [SEC-06] Must reject role=admin with 400 or 403 — expected 200 to be one of [ 400, 403 ]`
  - `Exit Code`: **1 (CI Pipeline Failed như kỳ vọng)**
- **Link GitHub Actions Run:** https://github.com/Long2108/HW06/actions/runs/47545418791 (Conclusion: `failure` ❌)
- **Ảnh chụp minh chứng:** `hw6/reports/screenshots/ci-run-fail.png`

![GitHub Actions Run #2 Failing](screenshots/ci-run-fail.png)

---

## 3. Hướng dẫn Push 2 Sample Commits để kích hoạt đúng 2 GitHub Actions Runs

Vì GitHub Actions sự kiện `push` chỉ tự chạy cho commit mới nhất nếu push nhiều commit cùng lúc, sinh viên thực hiện tuần tự 2 lệnh sau để có đủ 2 workflow run (1 xanh, 1 đỏ) trên tab **Actions**:

```bash
# Bước 1: Push Sample Commit A (All Passing) và đợi workflow xanh hoàn tất
git push origin c116ab8:refs/heads/long

# Bước 2: Sau khi Run #1 báo Passed (xanh), push tiếp phần còn lại (có Sample Commit B 5a1c2f2 và các commit báo cáo)
git push origin long
```
*(Nếu muốn Run #2 đứng riêng tại `5a1c2f2` trên GitHub Actions trước khi push báo cáo cuối, push `git push origin 5a1c2f2:refs/heads/long` rồi mới `git push origin long`.)*
