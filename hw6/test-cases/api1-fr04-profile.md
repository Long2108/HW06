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

---

## Phần 2. Rà soát của con người — Human Audit (40 test case)

Mỗi test case do AI sinh được đối chiếu trực tiếp với đặc tả chuẩn (`README.md` FR-04, SEC-01..SEC-06 và `api_specification.md` §2.1–2.2) để phân loại:
- **VALID:** Đúng đặc tả, đầu vào/kỳ vọng rõ ràng, có thể thực thi ngay.
- **INVALID:** Sai đặc tả hoặc giả định sai nghiệp vụ/oracle.
- **INCOMPLETE:** Ý tưởng đúng nhưng thiếu điều kiện biên, thiếu bước kiểm chứng (ví dụ thiếu `GET` đối chiếu sau `PUT`), oracle mơ hồ hoặc gộp nhiều kịch bản.

| ID | Đánh giá | Lý do rà soát | Hiệu chỉnh sau Audit |
|---|---|---|---|
| TC-A1-01 | **VALID** | Đúng spec §2.1 và FR-04. | Giữ nguyên; bổ sung assert không lộ `password`. |
| TC-A1-02 | **VALID** | Đúng spec §2.2 và format SĐT FR-04. | Giữ nguyên. |
| TC-A1-03 | **VALID** | Đúng biên dưới 10 chữ số bắt đầu bằng `0`. | Giữ nguyên. |
| TC-A1-04 | **VALID** | Đúng biên trên 11 chữ số bắt đầu bằng `0`. | Giữ nguyên. |
| TC-A1-05 | **VALID** | 9 chữ số vi phạm quy tắc 10–11 số FR-04. | Giữ nguyên (`400 Bad Request`). |
| TC-A1-06 | **VALID** | 12 chữ số vi phạm quy tắc 10–11 số FR-04. | Giữ nguyên (`400 Bad Request`). |
| TC-A1-07 | **VALID** | Không bắt đầu bằng `0` vi phạm FR-04. | Giữ nguyên (`400 Bad Request`). |
| TC-A1-08 | **VALID** | Chứa ký tự không phải số vi phạm FR-04. | Giữ nguyên (`400 Bad Request`). |
| TC-A1-09 | **INVALID** | AI tự suy đoán `+84` hợp lệ, nhưng đặc tả FR-04 quy định chặt: *"bắt đầu bằng số `0`, từ 10–11 chữ số"*. | Sửa kỳ vọng từ `200 OK` thành **`400 Bad Request`** (bị từ chối vì không bắt đầu bằng `0`). |
| TC-A1-10 | **VALID** | SĐT rỗng không hợp lệ nếu có gửi trường `phone` để cập nhật. | Giữ nguyên (`400 Bad Request`). |
| TC-A1-11 | **VALID** | Họ tên rỗng không hợp lệ. | Giữ nguyên (`400 Bad Request`). |
| TC-A1-12 | **VALID** | Họ tên toàn khoảng trắng không hợp lệ. | Giữ nguyên (`400 Bad Request`). |
| TC-A1-13 | **VALID** | Độ dài tối thiểu 1 ký tự hợp lệ cho `name`. | Giữ nguyên. |
| TC-A1-14 | **INCOMPLETE** | FR-04 không quy định giới hạn 255 ký tự (chỉ FR-15 có 255 ký tự cho sản phẩm); AI tự áp đặt và dùng chuỗi mẫu không rõ độ dài chính xác. | Chuẩn hóa chuỗi đúng 255 ký tự UTF-8, coi đây là kiểm thử robustness biên độ dài hợp lý (`200 OK`). |
| TC-A1-15 | **INCOMPLETE** | Tương tự TC-A1-14, spec không chốt ngưỡng 255 cho `name` của user; nếu server chấp nhận cần đảm bảo không 500, nếu giới hạn thì 400. | Sửa kỳ vọng: `400 Bad Request` (nếu có giới hạn) hoặc `200 OK` không lỗi `500`, ghi chú giới hạn không nêu trong FR-04. |
| TC-A1-16 | **VALID** | Kiểm thử Unicode tiếng Việt và ký tự địa chỉ phổ biến. | Giữ nguyên. |
| TC-A1-17 | **INCOMPLETE** | Spec FR-04 không quy định độ dài tối đa cho `shipping_address`. | Đánh dấu là robustness check (không crash `500`, chấp nhận `200` hoặc `400`). |
| TC-A1-18 | **VALID** | Kiểm thử sai kiểu dữ liệu (`number` thay cho `string`, dễ mất số `0` đầu). | Giữ nguyên (`400 Bad Request`). |
| TC-A1-19 | **VALID** | Luồng `PUT` -> `GET` kiểm tra persistence đúng nghiệp vụ. | Giữ nguyên (nhớ khôi phục dữ liệu sau test). |
| TC-A1-20 | **INCOMPLETE** | AI mặc định `PUT` giữ nguyên field cũ nhưng không thêm bước `GET /api/users/me` để kiểm chứng field bị bỏ qua không bị ghi đè thành `null`. | Bổ sung bước `GET /api/users/me` ngay sau `PUT` để assert `name` và `shipping_address` không bị `null`. |
| TC-A1-21 | **INCOMPLETE** | Oracle của AI mơ hồ (*"400 hoặc không đổi"*), thiếu kiểm chứng `GET /api/users/me` xem `email` có bị đổi không. | Sửa: kiểm tra hoặc trả về `400`, hoặc nếu `200` thì gọi `GET /api/users/me` bắt buộc `email` phải giữ nguyên giá trị ban đầu. |
| TC-A1-22 | **INVALID** | Đặc tả FR-02 chỉ khóa **đăng nhập** trong 30 giây khi sai mật khẩu 3 lần; không quy định thu hồi JWT đã cấp trước đó trên `GET /api/users/me`, và AI không nêu bước tạo trạng thái khóa trước khi test. | Loại khỏi bộ test yêu cầu `403` trên `GET /api/users/me`; chuyển thành test kiểm tra tài khoản hợp lệ vẫn đọc được hồ sơ hoặc ghi chú JWT stateless theo thiết kế. |
| TC-A1-23 | **VALID** | Kiểm tra tính idempotent của `PUT`. | Giữ nguyên. |
| TC-A1-24 | **VALID** | Admin vẫn có quyền dùng `/api/users/me` cho hồ sơ của mình. | Giữ nguyên. |
| TC-A1-25 | **VALID** | Đúng SEC-02 (`GET` thiếu token -> `401`). | Giữ nguyên. |
| TC-A1-26 | **VALID** | Đúng SEC-02 (`PUT` thiếu token -> `401`). | Giữ nguyên. |
| TC-A1-27 | **VALID** | Thiếu prefix `Bearer ` -> token rỗng -> `401`. | Giữ nguyên. |
| TC-A1-28 | **VALID** | JWT sai định dạng/chữ ký -> `403` (hoặc `401`). | Giữ nguyên. |
| TC-A1-29 | **VALID** | JWT bị sửa payload làm sai chữ ký -> `403`. | Giữ nguyên. |
| TC-A1-30 | **VALID** | Đúng SEC-06 (ngăn leo thang `role: "admin"`). *Lưu ý:* phải chạy trên user thử nghiệm riêng để không làm hỏng quyền của `test@eshop.com` cho các test sau nếu SUT dính bug. | Giữ nguyên, thêm ghi chú cô lập bằng tài khoản test riêng. |
| TC-A1-31 | **VALID** | Kiểm tra `role` giá trị lạ `"superadmin"`. | Giữ nguyên (chạy trên user riêng). |
| TC-A1-32 | **VALID** | Đúng SEC-01: response không được lộ `password` hay `reset_token`. | Giữ nguyên. |
| TC-A1-33 | **VALID** | Ngăn IDOR qua body parameter `"id": 1`. | Giữ nguyên + thêm `GET` kiểm tra hồ sơ user hiện tại mới đổi, user 1 không đổi. |
| TC-A1-34 | **INCOMPLETE** | AI chưa kiểm chứng bảng `users` vẫn nguyên vẹn và giá trị lưu chỉ là chuỗi literal sau SQLi. | Bổ sung bước `GET /api/users/me` và `GET /api/products` sau SQLi để xác nhận DB không bị phá hủy. |
| TC-A1-35 | **INCOMPLETE** | Ở tầng API JSON, server có thể trả `200` (vì SEC-04 yêu cầu escape khi hiển thị UI hoặc sanitize ở input). AI không nêu rõ kiểm tra ở API vs lưu trữ. | Chuẩn hóa: API trả `400` hoặc `200` nhưng không trả về HTML render trực tiếp (`Content-Type: application/json`). |
| TC-A1-36 | **INCOMPLETE** | Schema check quá sơ sài, bỏ sót `phone`, `shipping_address`, kiểm tra `additionalProperties` / trường cấm (`password`). | Viết JSON Schema đầy đủ bằng `tv4` trong Postman Test Script. |
| TC-A1-37 | **VALID** | Kiểm tra cấu trúc JSON trả về của `PUT /api/users/me`. | Giữ nguyên. |
| TC-A1-38 | **VALID** | Kiểm tra cấu trúc JSON báo lỗi có trường `error`. | Giữ nguyên. |
| TC-A1-39 | **INCOMPLETE** | Nếu server lỡ trả `200` với `{}`, AI chưa kiểm tra các trường cũ có bị ghi thành `null` hay không. | Bổ sung assert: kỳ vọng `400 Bad Request`; đồng thời kiểm chứng dữ liệu cũ không bị mất. |
| TC-A1-40 | **INCOMPLETE** | AI gộp chung 2 lỗi khác nhau (JSON sai cú pháp vs sai `Content-Type: text/plain`) vào 1 test case. | Tách thành 2 trường hợp rõ ràng: (a) Raw malformed JSON -> `400`, (b) `text/plain` / missing body -> tách sang test mở rộng `TC-A1-EXT-02`. |

**Tổng kết Audit API 1 (40 cases AI sinh):**
- **VALID:** 28 (70.0%)
- **INCOMPLETE:** 10 (25.0%)
- **INVALID:** 2 (5.0% — `TC-A1-09`, `TC-A1-22`)

---

## Phần 3. Mở rộng test case của sinh viên (+6 test case AI bỏ sót)

| ID | Nhóm | Endpoint | Mô tả kịch bản mở rộng | Dữ liệu / Cách thực hiện | Kết quả kỳ vọng | Lý do AI bỏ sót |
|---|---|---|---|---|---|---|
| **TC-A1-EXT-01** | Security / SEC-06 (State Persistence) | `PUT /api/users/me` → `POST /api/login` → `POST /api/admin/import-products` | **Leo thang đặc quyền xuyên phiên (Cross-request Escalation Chain):** User mới đăng ký gửi `PUT /api/users/me` với `{"role":"admin"}`, sau đó đăng nhập lại để lấy JWT mới và gọi endpoint Admin. | Đăng ký `esc_user@...`, gửi `PUT` kèm `"role":"admin"`, login lại, gọi `GET /api/admin/users`. | `PUT` phải từ chối/bỏ qua `role`; đăng nhập lại JWT vẫn phải là `role="user"` và bị chặn `403` ở API Admin. | AI chỉ kiểm tra status HTTP đơn lẻ của `PUT` mà không thiết kế chuỗi tấn công **Cập nhật → Re-login → Gọi API Admin** để phát hiện lỗ hổng sinh JWT admin thật sự. |
| **TC-A1-EXT-02** | Robustness / Express 5 Body | `PUT /api/users/me` | Gửi request `PUT` **không có body** và không có `Content-Type: application/json`. | Gửi `PUT /api/users/me` body rỗng hoàn toàn, bỏ header `Content-Type`. | `400 Bad Request` (JSON lỗi hợp lệ), **không** trả `500 Internal Server Error` HTML crash. | AI quen test `{}` (JSON rỗng) nên bỏ qua đặc thù Express 5 `body-parser`: khi thiếu body + Content-Type, `req.body` là `undefined`, gây lỗi `TypeError` khi destructuring. |
| **TC-A1-EXT-03** | Security / SEC-01 + SEC-07 | `POST /api/forgot-password` → `GET /api/users/me` | Kiểm tra **rò rỉ mã OTP (`reset_token`)** qua `GET /api/users/me` sau khi người dùng từng kích hoạt quên mật khẩu. | Gọi `POST /api/forgot-password` cho user, sau đó gọi `GET /api/users/me`. | Response `GET /api/users/me` tuyệt đối không được chứa `reset_token`, `password`, `login_attempts`, `locked_until`. | AI chỉ nghĩ tới trường `password`, không đối chiếu vòng đời dữ liệu từ FR-03 (`reset_token` ban đầu `null`, chỉ xuất hiện sau khi gọi forgot-password). |
| **TC-A1-EXT-04** | State / Data Integrity | `PUT /api/users/me` → `GET /api/users/me` | Cập nhật 1 trường (`phone`), sau đó kiểm tra toàn bộ các trường còn lại (`name`, `shipping_address`) có bị ghi đè `null` hay không. | `PUT` chỉ gửi `{"phone":"0909123456"}` rồi `GET /api/users/me`. | Nếu `200 OK`, `name` và `shipping_address` phải giữ nguyên giá trị trước đó (không thành `null`). | AI giả định backend dùng ORM partial update (chỉ update trường có mặt), không lường tới câu SQL cứng `SET name=?, shipping_address=?, phone=?`. |
| **TC-A1-EXT-05** | Security / SEC-02 (JWT `alg:none`) | `GET /api/users/me` | Tấn công JWT không chữ ký (`alg: "none"`). | Tạo token header `{"alg":"none","typ":"JWT"}` + payload `{"id":1,"role":"admin"}` + phần signature rỗng `header.payload.`. | `401` hoặc `403`, tuyệt đối không giải mã thành user 1. | AI chỉ sinh payload token giả chuỗi ngẫu nhiên (`invalid.jwt.token`), không kiểm thử vector tấn công chuẩn JWT `alg: none`. |
| **TC-A1-EXT-06** | State / Edge Case | `GET /api/users/me` | Token JWT còn chữ ký hợp lệ nhưng tài khoản tương ứng trong DB đã bị xóa bởi Admin. | Admin xóa user tạm → dùng token của user đó gọi `GET /api/users/me`. | `401`/`404` với JSON lỗi rõ ràng, không trả `200 OK` rỗng. | AI giả định user trong token hợp lệ luôn tồn tại trong DB, không xét trạng thái tài khoản bị xóa giữa phiên. |

> **Tổng số test case API 1 (FR-04) sau Audit & Extend:** 40 (AI sinh, giữ/sửa 39) + 6 (Mở rộng) = **46 test cases** (trong đó 45 test cases thực thi tự động trên Newman; `TC-A1-22` loại bỏ do sai đặc tả và ghi nhận rõ trong bảng Audit).
