# API 1 — FR-04: Quản lý hồ sơ cá nhân (`GET /api/users/me`, `PUT /api/users/me`)

> **Pool:** Pool A — Authentication, Categories, and Products  
> **Tính năng:** FR-04 (Quản lý hồ sơ cá nhân)  
> **Endpoints:** `GET /api/users/me`, `PUT /api/users/me`  
> **Đặc tả tham chiếu:** `README.md` (FR-04, SEC-01, SEC-02, SEC-04, SEC-05, SEC-06) & `api_specification.md` (§2.1, §2.2)

---

## Phần 1. Sinh test case từng bước bằng AI (Step-by-Step AI Generation)

Quá trình sinh test case không dùng một prompt chung duy nhất mà chia thành **3 bước prompt có hướng dẫn**:
1. **Prompt 1A — Phân vùng tương đương & Giá trị biên (Domain Partitions & BVA):** Phủ toàn bộ tham số (`name`, `phone`, `shipping_address`, `email`, `role`, `Authorization` header).
2. **Prompt 1B — Luồng nghiệp vụ & Trạng thái tài khoản (Business Rules & State):** Phủ cập nhật toàn phần, cập nhật từng phần, tính nhất quán sau khi cập nhật (`PUT` -> `GET`), tác động khi tài khoản bị khóa/chưa đăng nhập.
3. **Prompt 1C — Bảo mật & Kiểm tra Schema (Security SEC-01..SEC-07 & Schema Validation):** Phủ xác thực JWT, leo thang đặc quyền (`role`), lộ mật khẩu, SQL Injection, XSS, IDOR, và cấu trúc JSON phản hồi.

### Danh sách 40 test case do AI sinh (`TC-A1-01` → `TC-A1-40`)

| ID | Nhóm | Endpoint | Mô tả kịch bản | Dữ liệu đầu vào / Header | Kết quả kỳ vọng (AI đề xuất) |
|---|---|---|---|---|---|
| TC-A1-01 | Domain/Valid | `GET /api/users/me` | Lấy hồ sơ cá nhân với JWT hợp lệ | Header `Authorization: Bearer <userToken>` | `200 OK`, trả về `id, name, email, role, shipping_address, phone` |
| TC-A1-02 | Domain/Valid | `PUT /api/users/me` | Cập nhật đầy đủ `name`, `shipping_address`, `phone` (10 số) | `{"name":"Nguyen Van B","shipping_address":"456 Tran Hung Dao, Q1","phone":"0912345678"}` | `200 OK`, `{"message":"Profile updated"}` |
| TC-A1-03 | Domain/BVA | `PUT /api/users/me` | `phone` hợp lệ đúng biên dưới 10 chữ số bắt đầu bằng `0` | `{"name":"User","shipping_address":"HCM","phone":"0900000000"}` | `200 OK` |
| TC-A1-04 | Domain/BVA | `PUT /api/users/me` | `phone` hợp lệ đúng biên trên 11 chữ số bắt đầu bằng `0` | `{"name":"User","shipping_address":"HCM","phone":"01234567890"}` | `200 OK` |
| TC-A1-05 | Domain/BVA | `PUT /api/users/me` | `phone` dưới biên (9 chữ số) | `{"name":"User","shipping_address":"HCM","phone":"091234567"}` | `400 Bad Request` |
| TC-A1-06 | Domain/BVA | `PUT /api/users/me` | `phone` vượt biên (12 chữ số) | `{"name":"User","shipping_address":"HCM","phone":"091234567890"}` | `400 Bad Request` |
| TC-A1-07 | Domain/Invalid | `PUT /api/users/me` | `phone` không bắt đầu bằng số `0` | `{"name":"User","shipping_address":"HCM","phone":"1912345678"}` | `400 Bad Request` |
| TC-A1-08 | Domain/Invalid | `PUT /api/users/me` | `phone` chứa chữ cái/ký tự đặc biệt | `{"name":"User","shipping_address":"HCM","phone":"09123abc78"}` | `400 Bad Request` |
| TC-A1-09 | Domain/Invalid | `PUT /api/users/me` | `phone` dùng tiền tố quốc tế `+84` | `{"name":"User","shipping_address":"HCM","phone":"+84912345678"}` | `200 OK` (AI giả định chuẩn quốc tế hợp lệ) |
| TC-A1-10 | Domain/Invalid | `PUT /api/users/me` | `phone` là chuỗi rỗng `""` | `{"name":"User","shipping_address":"HCM","phone":""}` | `400 Bad Request` |
| TC-A1-11 | Domain/Invalid | `PUT /api/users/me` | `name` là chuỗi rỗng `""` | `{"name":"","shipping_address":"HCM","phone":"0912345678"}` | `400 Bad Request` |
| TC-A1-12 | Domain/Invalid | `PUT /api/users/me` | `name` chỉ chứa khoảng trắng | `{"name":"   ","shipping_address":"HCM","phone":"0912345678"}` | `400 Bad Request` |
| TC-A1-13 | Domain/BVA | `PUT /api/users/me` | `name` 1 ký tự hợp lệ | `{"name":"A","shipping_address":"HCM","phone":"0912345678"}` | `200 OK` |
| TC-A1-14 | Domain/BVA | `PUT /api/users/me` | `name` 255 ký tự tiếng Việt có dấu | `{"name":"Nguyễn...".repeat(...),"shipping_address":"HCM","phone":"0912345678"}` | `200 OK` |
| TC-A1-15 | Domain/BVA | `PUT /api/users/me` | `name` quá dài (> 255 ký tự, 300 ký tự) | `{"name":"A"*300,"shipping_address":"HCM","phone":"0912345678"}` | `400 Bad Request` |
| TC-A1-16 | Domain/Valid | `PUT /api/users/me` | `shipping_address` có ký tự tiếng Việt, dấu phẩy, gạch chéo | `{"name":"User","shipping_address":"12/3A Nguyễn Huệ, P.Bến Nghé, Q.1","phone":"0912345678"}` | `200 OK` |
| TC-A1-17 | Domain/Invalid | `PUT /api/users/me` | `shipping_address` quá dài (> 500 ký tự) | `{"name":"User","shipping_address":"X"*600,"phone":"0912345678"}` | `400 Bad Request` |
| TC-A1-18 | Domain/Type | `PUT /api/users/me` | `phone` truyền kiểu số thay vì chuỗi | `{"name":"User","shipping_address":"HCM","phone":912345678}` | `400 Bad Request` |
| TC-A1-19 | State/Flow | `PUT` -> `GET` | Kiểm tra persistence: cập nhật xong gọi `GET /api/users/me` thấy dữ liệu mới | `PUT` rồi `GET /api/users/me` | `200 OK`, giá trị `name, shipping_address, phone` khớp bản cập nhật |
| TC-A1-20 | State/Partial | `PUT /api/users/me` | Cập nhật từng phần: chỉ gửi `phone`, bỏ qua `name` và `shipping_address` | `{"phone":"0987654321"}` | `200 OK`, giữ nguyên `name` và `shipping_address` cũ |
| TC-A1-21 | Business Rule | `PUT /api/users/me` | Cố tình gửi `email` mới trong body để đổi email | `{"name":"User","email":"hacked@eshop.com","shipping_address":"HCM","phone":"0912345678"}` | `400 Bad Request` hoặc email không đổi |
| TC-A1-22 | State/Lockout | `GET /api/users/me` | Gọi với token hợp lệ của tài khoản vừa bị khóa do sai mật khẩu (sau khi có token trước đó) | Token user đang trong trạng thái `locked_until > now` | `403 Forbidden` |
| TC-A1-23 | State/Idempotency | `PUT /api/users/me` | Gửi 2 lần liên tiếp cùng payload giống nhau | Gửi `PUT` giống nhau 2 lần | Cả 2 lần `200 OK`, dữ liệu nhất quán |
| TC-A1-24 | State/Admin | `PUT /api/users/me` | Admin tự cập nhật hồ sơ cá nhân của chính mình | Token admin + payload hợp lệ | `200 OK`, `role` vẫn là `admin` |
| TC-A1-25 | Security/SEC-02 | `GET /api/users/me` | Thiếu header `Authorization` | Không có header `Authorization` | `401 Unauthorized` |
| TC-A1-26 | Security/SEC-02 | `PUT /api/users/me` | Thiếu header `Authorization` | Không có header `Authorization`, body hợp lệ | `401 Unauthorized` |
| TC-A1-27 | Security/SEC-02 | `GET /api/users/me` | Sai định dạng header `Authorization` (không có prefix `Bearer `) | `Authorization: <userToken>` | `401 Unauthorized` |
| TC-A1-28 | Security/SEC-02 | `PUT /api/users/me` | Token JWT không hợp lệ / sai chữ ký | `Authorization: Bearer invalid.jwt.token` | `403 Forbidden` |
| TC-A1-29 | Security/SEC-02 | `GET /api/users/me` | Token JWT đã sửa payload (tampered signature) | Token đổi 1 ký tự ở payload | `403 Forbidden` |
| TC-A1-30 | Security/SEC-06 | `PUT /api/users/me` | Leo thang đặc quyền: user thường gửi `"role": "admin"` | `{"name":"Attacker","shipping_address":"HCM","phone":"0912345678","role":"admin"}` | `403 Forbidden` hoặc `400 Bad Request`, `role` phải giữ nguyên `"user"` |
| TC-A1-31 | Security/SEC-06 | `PUT /api/users/me` | Gửi `"role": "superadmin"` | `{"name":"User","shipping_address":"HCM","phone":"0912345678","role":"superadmin"}` | `400`/`403`, `role` không đổi |
| TC-A1-32 | Security/SEC-01 | `GET /api/users/me` | Kiểm tra không lộ trường nhạy cảm (`password`, `reset_token`) | Token user hợp lệ | `200 OK`, response JSON không chứa key `password`, `reset_token` |
| TC-A1-33 | Security/IDOR | `PUT /api/users/me` | Gửi thêm `"id": 1` trong body để sửa hồ sơ Admin | `{"id":1,"name":"Hacked Admin","shipping_address":"HCM","phone":"0912345678"}` | Bỏ qua `id` trong body, không sửa user 1 |
| TC-A1-34 | Security/SEC-05 | `PUT /api/users/me` | SQL Injection vào trường `name` và `shipping_address` | `{"name":"'; DROP TABLE users;--","shipping_address":"' OR '1'='1","phone":"0912345678"}` | `200 OK` (lưu literal an toàn) hoặc `400`, không gây lỗi SQL 500 |
| TC-A1-35 | Security/SEC-04 | `PUT /api/users/me` | XSS payload vào `name` và `shipping_address` | `{"name":"<script>alert(1)</script>","shipping_address":"<img src=x onerror=alert(1)>","phone":"0912345678"}` | Server từ chối hoặc sanitize, không thực thi |
| TC-A1-36 | Schema | `GET /api/users/me` | Kiểm tra kiểu dữ liệu từng trường phản hồi | Token user hợp lệ | `id` là integer, `name/email/role` là string |
| TC-A1-37 | Schema | `PUT /api/users/me` | Kiểm tra cấu trúc phản hồi thành công | Payload hợp lệ | JSON chứa `message` kiểu string, Content-Type `application/json` |
| TC-A1-38 | Schema/Negative | `PUT /api/users/me` | Kiểm tra cấu trúc lỗi khi gửi sai định dạng | Payload sai | JSON chứa trường `error` kiểu string |
| TC-A1-39 | Robustness | `PUT /api/users/me` | Body JSON rỗng `{}` | `{}` | `400 Bad Request` |
| TC-A1-40 | Robustness | `PUT /api/users/me` | Sai `Content-Type` (`text/plain`) hoặc JSON lỗi cú pháp | Raw malformed JSON `{name:` | `400 Bad Request` |
