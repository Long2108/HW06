# HW06 — Báo cáo Lỗi Phát hiện (Bug Report)

> **Sinh viên:** Vũ Hoàng Long (`23120058`)  
> **SUT:** EShop Backend (`backend/server.js`, `http://localhost:3000`)  
> **Nguồn kiểm chứng:** Thực thi thực tế bằng Newman (`hw6/reports/newman-report.json`) đối chiếu với `README.md` và `api_specification.md`.

---

## 1. Tổng hợp 12 Lỗi Thực tế Phát hiện

| Mã lỗi | API / FR | Mức độ | Tóm tắt lỗi | Test case phát hiện (bao gồm Extend) |
|---|---|---|---|---|
| **BUG-01** | API 1 (`FR-04`) | **Critical** | Leo thang đặc quyền (`SEC-06`): `PUT /api/users/me` cho phép client gửi `"role": "admin"` hoặc `"superadmin"` và cập nhật thẳng vào CSDL. | `TC-A1-30`, `TC-A1-31`, **`TC-A1-EXT-01`** |
| **BUG-02** | API 1 (`FR-04`) | **High** | Lộ dữ liệu nhạy cảm (`SEC-01`, `SEC-07`): `GET /api/users/me` dùng `SELECT * FROM users` nên trả về `password` plaintext, `reset_token` (OTP), `login_attempts`, `locked_until`. | `TC-A1-01`, `TC-A1-32`, `TC-A1-36`, **`TC-A1-EXT-03`** |
| **BUG-03** | API 1 (`FR-04`) | **Medium** | Thiếu validate định dạng SĐT (`phone`): chấp nhận SĐT 9 số, 12 số, không bắt đầu bằng `0`, `+84`, chứa chữ, chuỗi rỗng `""`, kiểu số. | `TC-A1-05`..`TC-A1-10`, `TC-A1-18` |
| **BUG-04** | API 1 (`FR-04`) | **Medium** | Thiếu kiểm tra `name` rỗng/khoảng trắng và ghi đè `NULL` khi cập nhật từng phần (partial update chỉ gửi `phone` làm mất `name` và `shipping_address`). | `TC-A1-11`, `TC-A1-12`, `TC-A1-20b`, `TC-A1-39`, **`TC-A1-EXT-04`** |
| **BUG-05** | API 1 (`FR-04`) | **Medium** | Crash `500 TypeError` khi gửi `PUT /api/users/me` không có body/thiếu `Content-Type`; và trả `200 OK` rỗng khi token thuộc về user đã bị xóa. | **`TC-A1-EXT-02`**, **`TC-A1-EXT-06`** |
| **BUG-06** | API 2 (`FR-11`) | **Critical** | Thiếu xác thực (`SEC-02`): `GET /api/orders/:id` không gắn middleware `authenticateToken`, cho phép truy cập không cần đăng nhập. | `TC-A2-24`, `TC-A2-26`, `TC-A2-38`, **`TC-A2-EXT-01`** |
| **BUG-07** | API 2 (`FR-11`) | **Critical** | Lỗ hổng **IDOR**: `GET /api/orders/:id` không kiểm tra `order.user_id === req.user.id`, cho phép User 2 đọc đơn hàng (`shipping_address`, `total_amount`) của User 1. | `TC-A2-27`, **`TC-A2-EXT-02`**, **`TC-A2-EXT-03`** |
| **BUG-08** | API 2 (`FR-11`) | **Low** | Thiếu kiểm tra định dạng `:id` (số âm `-1`, chữ `abc`, số thực `1.5`, ký tự đặc biệt) trả `404` thay vì `400`; token user đã bị xóa vẫn trả `200 []` trên `/my-orders`. | `TC-A2-06`, `TC-A2-08`, `TC-A2-09`, `TC-A2-12`, **`TC-A2-EXT-06`** |
| **BUG-09** | API 3 (`FR-16`) | **Critical** | Thiếu kiểm tra quyền Admin (`FR-12`, `SEC-03`): `POST /api/admin/import-products` chỉ gọi `authenticateToken`, cho phép User thường (`role="user"`) import sản phẩm. | `TC-A3-27`, `TC-A3-31` |
| **BUG-10** | API 3 (`FR-16`) | **High** | Không có giao dịch nguyên tử / rollback (All-or-nothing): khi dòng sau bị lỗi (thiếu `name` hoặc giá âm), các dòng hợp lệ trước đó vẫn bị insert vĩnh viễn vào SQLite! | `TC-A3-20`, `TC-A3-21`, `TC-A3-40`, **`TC-A3-EXT-01`**, **`TC-A3-EXT-06`** |
| **BUG-11** | API 3 (`FR-16`) | **High** | Thiếu validation `price > 0`, `name` khoảng trắng / `> 255` ký tự, `category_id` tồn tại, kiểu boolean `price: true`, và falsy coercion `category_id: 0 || 1`. | `TC-A3-03`, `TC-A3-10`, `TC-A3-12`..`18`, `TC-A3-37`, **`TC-A3-EXT-03`**, **`TC-A3-EXT-05`** |
| **BUG-12** | API 3 (`FR-16`) | **Medium** | Crash `500` với mảng chứa `[null]`, `multipart/form-data`, hoặc request không có body/Content-Type (`req.body === undefined`); trả HTTP `200` dù `inserted: 0`. | `TC-A3-04`, `TC-A3-35`, **`TC-A3-EXT-02`** |

---

## 2. Chi tiết các lỗi tiêu biểu & Bằng chứng Newman

### BUG-01 — Leo thang đặc quyền qua `PUT /api/users/me` (`SEC-06`)
- **Vị trí mã nguồn:** `backend/server.js` dòng 119–127:
  ```js
  const { name, shipping_address, phone, role } = req.body;
  if (role) {
    query += ", role = ?";
    params.push(role);
  }
  ```
- **Bước tái hiện:**
  1. Đăng nhập tài khoản user thường (`esc_hw6@eshop.com`, `role = "user"`).
  2. Gửi `PUT /api/users/me` với body `{"name":"Esc Tester","shipping_address":"HCM","phone":"0912345678","role":"admin"}`.
  3. Gửi `POST /api/login` đăng nhập lại và gọi `GET /api/admin/users`.
- **Kỳ vọng:** `PUT` phải từ chối (`400`/`403`) hoặc bỏ qua `role`; `role` sau khi đăng nhập lại vẫn phải là `"user"`.
- **Thực tế (Newman):** `TC-A1-30` nhận `200 OK`; `TC-A1-EXT-01a` nhận `d.user.role === "admin"` (`expected 'admin' to deeply equal 'user'`); `TC-A1-EXT-01b` gọi `/api/admin/users` thành công `200 OK`!

### BUG-02 — Lộ `password` plaintext và `reset_token` qua `GET /api/users/me` (`SEC-01`, `SEC-07`)
- **Vị trí mã nguồn:** `backend/server.js` dòng 113 (`SELECT * FROM users WHERE id = ?`).
- **Thực tế (Newman):** `TC-A1-32` & `TC-A1-EXT-03` fail: response JSON chứa cả `password` plaintext lẫn `reset_token` (mã OTP 4 số vừa tạo từ `/api/forgot-password`), đồng thời `TC-A1-36` fail JSON Schema validation (`additionalProperties: false`).

### BUG-06 & BUG-07 — Thiếu JWT Authentication & IDOR trên `GET /api/orders/:id` (`SEC-02`, `FR-11`)
- **Vị trí mã nguồn:** `backend/server.js` dòng 344–349 (`app.get("/api/orders/:id", ...)` không có `authenticateToken` và không kiểm tra `order.user_id === req.user.id`).
- **Thực tế (Newman):**
  - `TC-A2-24` & `TC-A2-EXT-01` (không gửi header `Authorization`): trả `200 OK` kèm toàn bộ `user_id`, `total_amount`, `shipping_address` thay vì `401 Unauthorized`.
  - `TC-A2-27` & `TC-A2-EXT-02` (User 2 đọc đơn của User 1): trả `200 OK` thay vì `403 Forbidden`.

### BUG-09 & BUG-10 — Thiếu RBAC Admin (`SEC-03`) và Thiếu Atomic Rollback (`FR-16`)
- **Vị trí mã nguồn:** `backend/server.js` dòng 199–241.
- **Thực tế (Newman):**
  - `TC-A3-27`: User thường (`test@eshop.com`) gọi `POST /api/admin/import-products` nhận `200 OK` thay vì `403 Forbidden`.
  - `TC-A3-EXT-01a/b` & `TC-A3-EXT-06a/b`: Gửi batch có 3 dòng đầu hợp lệ (`BatchLate_1..3`) và dòng 4 `price: -999`. Server trả `200 OK` và truy vấn `GET /api/products?search=BatchLate_` cho thấy cả 3 sản phẩm + dòng giá âm đều bị insert vào SQLite thay vì rollback toàn bộ!

---

## 3. Danh sách GitHub Issues Đã Tạo & Ảnh Chụp Minh Chứng

Tất cả 8 GitHub Issues cho 12 lỗi (`BUG-01` → `BUG-12`) đã được tạo trên `https://github.com/Long2108/HW06/issues` (ảnh chụp lưu tại `hw6/reports/screenshots/github-issues.png`):

1. **Issue #1** (`https://github.com/Long2108/HW06/issues/1`): `[BUG-01][Critical][FR-04/SEC-06] PUT /api/users/me allows privilege escalation via role field`
2. **Issue #2** (`https://github.com/Long2108/HW06/issues/2`): `[BUG-02][High][FR-04/SEC-01] GET /api/users/me exposes plaintext password and reset_token`
3. **Issue #3** (`https://github.com/Long2108/HW06/issues/3`): `[BUG-03/04][Medium][FR-04] PUT /api/users/me lacks phone/name validation and nulls omitted fields`
4. **Issue #4** (`https://github.com/Long2108/HW06/issues/4`): `[BUG-05][Medium][FR-04] PUT /api/users/me crashes 500 on empty body without Content-Type`
5. **Issue #5** (`https://github.com/Long2108/HW06/issues/5`): `[BUG-06/07][Critical][FR-11/SEC-02] GET /api/orders/:id lacks authentication and ownership check (IDOR)`
6. **Issue #6** (`https://github.com/Long2108/HW06/issues/6`): `[BUG-09][Critical][FR-16/SEC-03] POST /api/admin/import-products allows non-admin users`
7. **Issue #7** (`https://github.com/Long2108/HW06/issues/7`): `[BUG-10][High][FR-16] POST /api/admin/import-products lacks atomic transaction rollback`
8. **Issue #8** (`https://github.com/Long2108/HW06/issues/8`): `[BUG-11/12][High][FR-16] Import products lacks price/category/type validation and crashes 500 on null/empty body`

![GitHub Issues List](screenshots/github-issues.png)
