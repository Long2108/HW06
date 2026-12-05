# API 2 — FR-11: Xem lịch sử & chi tiết đơn hàng của người dùng (`GET /api/orders/my-orders`, `GET /api/orders/:id`)

> **Pool:** Pool B — Shopping Cart and Checkout  
> **Tính năng:** FR-11 (Xem lịch sử đơn hàng — User) kết hợp kiểm chứng trạng thái FR-10  
> **Endpoints:** `GET /api/orders/my-orders`, `GET /api/orders/:id`  
> **Đặc tả tham chiếu:** `README.md` (FR-10, FR-11, SEC-02, SEC-05) & `api_specification.md` (§4.4, §4.5)

---

## Phần 1. Sinh test case từng bước bằng AI (Step-by-Step AI Generation)

Áp dụng 3 bước prompt tương ứng:
1. **Prompt 2A — Phân vùng tương đương & Giá trị biên (Domain Partitions & BVA):** Tham số đường dẫn `:id` (hợp lệ, `0`, âm, quá lớn, chữ, ký tự đặc biệt, số thực), tập kết quả rỗng vs nhiều đơn hàng.
2. **Prompt 2B — Luồng nghiệp vụ & Máy trạng thái (Business Flow & FR-10 State Visibility):** Hiển thị đơn hàng qua đủ 5 trạng thái (`pending`, `confirmed`, `shipping`, `delivered`, `canceled`), thứ tự sắp xếp mới nhất trước, tách biệt đơn hàng giữa các user, phản ánh đúng sau khi tạo đơn (`checkout`) hoặc hủy (`cancel`) / Admin chuyển trạng thái.
3. **Prompt 2C — Bảo mật & Kiểm tra Schema (Security SEC-01..SEC-07 & Schema Validation):** Thiếu JWT, JWT giả, IDOR chéo giữa User A và User B, SQL Injection trên `:id`, kiểm tra JSON schema.

### Danh sách 38 test case do AI sinh (`TC-A2-01` → `TC-A2-38`)

| ID | Nhóm | Endpoint | Mô tả kịch bản | Dữ liệu đầu vào / Header | Kết quả kỳ vọng (AI đề xuất) |
|---|---|---|---|---|---|
| TC-A2-01 | Domain/Valid | `GET /api/orders/my-orders` | User có đơn hàng lấy danh sách đơn cá nhân | `Authorization: Bearer <user1Token>` | `200 OK`, trả về mảng đơn hàng của User 1 |
| TC-A2-02 | Domain/Empty | `GET /api/orders/my-orders` | User mới đăng ký chưa từng đặt hàng | `Authorization: Bearer <freshUserToken>` | `200 OK`, trả về mảng rỗng `[]` |
| TC-A2-03 | Domain/Valid | `GET /api/orders/:id` | Lấy chi tiết 1 đơn hàng thuộc sở hữu của User 1 | `:id = <user1OrderId>`, `Authorization: Bearer <user1Token>` | `200 OK`, object đơn hàng khớp `id` và `user_id` |
| TC-A2-04 | Domain/BVA | `GET /api/orders/:id` | `:id = 1` (biên dưới số nguyên dương) | `:id = 1` + token chủ sở hữu hoặc admin | `200 OK` hoặc `404` nếu chưa có đơn 1 |
| TC-A2-05 | Domain/BVA | `GET /api/orders/:id` | `:id = 0` (ngoài biên dương) | `:id = 0`, `Authorization: Bearer <user1Token>` | `400 Bad Request` hoặc `404 Not Found` |
| TC-A2-06 | Domain/BVA | `GET /api/orders/:id` | `:id = -1` (số âm) | `:id = -1`, `Authorization: Bearer <user1Token>` | `400 Bad Request` |
| TC-A2-07 | Domain/BVA | `GET /api/orders/:id` | `:id` không tồn tại (VD `999999`) | `:id = 999999`, `Authorization: Bearer <user1Token>` | `404 Not Found`, `{"error": "Order not found"}` |
| TC-A2-08 | Domain/Invalid | `GET /api/orders/:id` | `:id` là chuỗi chữ cái (`abc`) | `:id = abc`, `Authorization: Bearer <user1Token>` | `400 Bad Request` |
| TC-A2-09 | Domain/Invalid | `GET /api/orders/:id` | `:id` là số thực (`1.5`) | `:id = 1.5`, `Authorization: Bearer <user1Token>` | `400 Bad Request` |
| TC-A2-10 | Domain/Invalid | `GET /api/orders/:id` | `:id` cực lớn vượt `MAX_SAFE_INTEGER` (`99999999999999999999`) | `:id = 99999999999999999999` | `400 Bad Request` hoặc `404 Not Found`, không 500 |
| TC-A2-11 | Domain/Invalid | `GET /api/orders/my-orders?page=1&limit=5` | Kiểm tra phân trang danh sách đơn hàng | Query `?page=1&limit=5` | `200 OK`, trả về tối đa 5 đơn hàng (AI giả định có phân trang) |
| TC-A2-12 | Domain/Invalid | `GET /api/orders/:id` | `:id` chứa ký tự đặc biệt (`!@#`) | `:id = !@#` (URL encoded) | `400 Bad Request` |
| TC-A2-13 | Flow/Sort | `GET /api/orders/my-orders` | User tạo 2 đơn liên tiếp, kiểm tra thứ tự sắp xếp | User 1 có `order1`, `order2` (`id2 > id1`) | `200 OK`, đơn mới nhất (`order2`) đứng trước `order1` |
| TC-A2-14 | State/FR-10 | `GET /api/orders/:id` | Xem đơn hàng ở trạng thái `pending` | Đơn vừa tạo qua `POST /api/checkout` | `200 OK`, `status === "pending"` |
| TC-A2-15 | State/FR-10 | `GET /api/orders/:id` | Xem đơn hàng sau khi Admin chuyển sang `confirmed` | Admin cập nhật `confirmed`, user gọi `GET` | `200 OK`, `status === "confirmed"` |
| TC-A2-16 | State/FR-10 | `GET /api/orders/:id` | Xem đơn hàng sau khi Admin chuyển sang `shipping` | Admin cập nhật `shipping`, user gọi `GET` | `200 OK`, `status === "shipping"` |
| TC-A2-17 | State/FR-10 | `GET /api/orders/:id` | Xem đơn hàng sau khi Admin chuyển sang `delivered` | Admin cập nhật `delivered`, user gọi `GET` | `200 OK`, `status === "delivered"` |
| TC-A2-18 | State/FR-10 | `GET /api/orders/:id` | Xem đơn hàng đã hủy (`canceled`) trong lịch sử | User gọi `PUT /api/orders/:id/cancel` rồi `GET` | `200 OK`, vẫn hiển thị trong `my-orders` với `status === "canceled"` |
| TC-A2-19 | Business Rule | `GET /api/orders/my-orders` | Cô lập dữ liệu: `my-orders` của User 1 không chứa đơn của User 2 | User 1 và User 2 đều có đơn | Mọi phần tử trả về của User 1 đều có `user_id === user1Id` |
| TC-A2-20 | Flow/Consistency | `GET /api/orders/my-orders` vs `GET /api/orders/:id` | Dữ liệu đơn hàng ở 2 endpoint khớp nhau (`total_amount`, `status`, `shipping_address`) | So sánh phần tử trong `my-orders` với `/orders/:id` | Toàn bộ giá trị trường trùng khớp |
| TC-A2-21 | State/Business | `GET /api/orders/:id` | Xem đơn hàng đã bị hủy thì không còn xuất hiện trong danh sách | User hủy đơn rồi gọi `my-orders` | Đơn biến mất khỏi `my-orders` (AI nhầm với xóa mềm) |
| TC-A2-22 | Flow/Admin | `GET /api/orders/my-orders` | Admin gọi `my-orders` | `Authorization: Bearer <adminToken>` | `200 OK`, chỉ trả về đơn của chính admin (nếu có) |
| TC-A2-23 | Security/SEC-02 | `GET /api/orders/my-orders` | Không gửi header `Authorization` | Không có token | `401 Unauthorized` |
| TC-A2-24 | Security/SEC-02 | `GET /api/orders/:id` | Không gửi header `Authorization` | `:id = <user1OrderId>`, không có token | `401 Unauthorized` |
| TC-A2-25 | Security/SEC-02 | `GET /api/orders/my-orders` | Token JWT sai chữ ký / hết hạn / sai định dạng | `Authorization: Bearer wrong.token.sig` | `403 Forbidden` |
| TC-A2-26 | Security/SEC-02 | `GET /api/orders/:id` | Token JWT sai chữ ký | `:id = <user1OrderId>`, `Authorization: Bearer wrong.token.sig` | `403 Forbidden` |
| TC-A2-27 | Security/IDOR | `GET /api/orders/:id` | User 2 cố đọc chi tiết đơn hàng của User 1 | `:id = <user1OrderId>`, `Authorization: Bearer <user2Token>` | `403 Forbidden` (hoặc `404`), tuyệt đối không trả `200` |
| TC-A2-28 | Security/IDOR | `GET /api/orders/my-orders` | Truyền thêm query `?user_id=1` để cố xem đơn của User khác | `?user_id=1`, `Authorization: Bearer <user2Token>` | Bỏ qua query param, chỉ trả về đơn của User 2 |
| TC-A2-29 | Security/SEC-05 | `GET /api/orders/:id` | SQL Injection qua path parameter `:id` (`1 OR 1=1`) | `:id = 1%20OR%201=1`, `Authorization: Bearer <user1Token>` | `400` hoặc `404`, không lộ toàn bộ bảng `orders` và không `500` |
| TC-A2-30 | Security/SEC-05 | `GET /api/orders/:id` | SQL Injection UNION SELECT (`1 UNION SELECT ...`) | `:id = 1%20UNION%20SELECT%201,2,3,4,5,6` | `400` hoặc `404`, không `500` |
| TC-A2-31 | Security/SEC-04 | `GET /api/orders/:id` | Đơn có `shipping_address` chứa XSS payload | Checkout với `<script>alert(1)</script>`, gọi `GET` | Trả về JSON (`application/json`), không render HTML |
| TC-A2-32 | Schema | `GET /api/orders/my-orders` | Kiểm tra response là JSON Array đúng kiểu dữ liệu từng field | Token User 1 | Array of objects: `id (int), user_id (int), total_amount (number), status (enum), shipping_address (string), created_at (string)` |
| TC-A2-33 | Schema | `GET /api/orders/:id` | Kiểm tra chi tiết đơn có mảng `items` sản phẩm | `:id = <user1OrderId>` | Object chứa trường `items` là Array (AI suy đoán giống thực tế TMĐT) |
| TC-A2-34 | Schema/Enum | `GET /api/orders/:id` | Giá trị `status` phải nằm trong 5 trạng thái chuẩn FR-10 | `:id = <user1OrderId>` | `status` thuộc `["pending","confirmed","shipping","delivered","canceled"]` |
| TC-A2-35 | Schema/Negative | `GET /api/orders/:id` | Kiểm tra cấu trúc phản hồi `404` | `:id = 999999` | JSON chứa khóa `error` kiểu string |
| TC-A2-36 | Schema/Headers | `GET /api/orders/my-orders` | Kiểm tra header `Content-Type: application/json` và thời gian phản hồi | Token User 1 | `Content-Type` chứa `application/json`, `responseTime < 1000ms` |
| TC-A2-37 | Robustness | `GET /api/orders/` | Gọi thiếu `:id` | `GET /api/orders/` | `404 Not Found` |
| TC-A2-38 | Robustness | `GET /api/orders/:id` | Prefix header không phải `Bearer` (`Basic abc`) | `Authorization: Basic abc` | `401 Unauthorized` |

---

## Phần 2. Rà soát của con người — Human Audit (38 test case)

| ID | Đánh giá | Lý do rà soát | Hiệu chỉnh sau Audit |
|---|---|---|---|
| TC-A2-01 | **VALID** | Đúng spec §4.4 và FR-11. | Giữ nguyên (cần tạo đơn mẫu trong Setup trước). |
| TC-A2-02 | **VALID** | Hợp lệ cho user mới chưa đặt đơn. | Giữ nguyên. |
| TC-A2-03 | **VALID** | Đúng spec §4.5 và FR-11. | Giữ nguyên. |
| TC-A2-04 | **INCOMPLETE** | AI giả định đơn `id = 1` luôn tồn tại sẵn, nhưng `database.js` khởi tạo bảng `orders` hoàn toàn rỗng! | Bổ sung điều kiện tiên quyết: Setup phải tạo đơn đầu tiên (`id = 1`) thuộc User 1 trước khi test. |
| TC-A2-05 | **INCOMPLETE** | Oracle mơ hồ (`400` hoặc `404`), chưa cố định thứ tự kiểm tra auth trước validate `:id`. | Chuẩn hóa: có JWT hợp lệ + `:id = 0` phải trả `400 Bad Request` (ID không hợp lệ) hoặc `404`, không `500`. |
| TC-A2-06 | **VALID** | Số âm không phải ID hợp lệ -> kỳ vọng `400 Bad Request`. | Giữ nguyên. |
| TC-A2-07 | **VALID** | Đúng hành vi không tìm thấy đơn hàng (`404 Not Found`). | Giữ nguyên. |
| TC-A2-08 | **VALID** | Chuỗi chữ không phải integer ID -> kỳ vọng `400 Bad Request`. | Giữ nguyên. |
| TC-A2-09 | **VALID** | Số thực không phải integer ID -> kỳ vọng `400 Bad Request`. | Giữ nguyên. |
| TC-A2-10 | **INCOMPLETE** | Chưa nêu rõ xử lý tràn số nguyên SQLite 64-bit và thiếu kiểm tra schema lỗi. | Bổ sung: kỳ vọng `400`/`404` kèm JSON `error`, không `500`. |
| TC-A2-11 | **INVALID** | Đặc tả `api_specification.md` §4.4 và `README.md` FR-11 **không** định nghĩa phân trang (`page`, `limit`). AI tự bịa yêu cầu trả tối đa 5 đơn. | Sửa kỳ vọng: query param không dùng phải bị bỏ qua an toàn (`200 OK` trả toàn bộ đơn của user), không kiểm tra giới hạn 5 đơn. |
| TC-A2-12 | **VALID** | Ký tự đặc biệt URL-encoded -> kỳ vọng `400 Bad Request`. | Giữ nguyên. |
| TC-A2-13 | **VALID** | Kiểm tra thứ tự giảm dần (mới nhất trước) rất cần thiết cho lịch sử đơn. | Giữ nguyên. |
| TC-A2-14 | **VALID** | Đúng vòng đời FR-10 (`pending`). | Giữ nguyên. |
| TC-A2-15 | **VALID** | Đúng vòng đời FR-10 (`confirmed`). | Giữ nguyên. |
| TC-A2-16 | **VALID** | Đúng vòng đời FR-10 (`shipping`). | Giữ nguyên. |
| TC-A2-17 | **VALID** | Đúng vòng đời FR-10 (`delivered`). | Giữ nguyên. |
| TC-A2-18 | **VALID** | Đúng vòng đời FR-10 (`canceled` vẫn xem được trong lịch sử). | Giữ nguyên. |
| TC-A2-19 | **VALID** | Cô lập dữ liệu giữa các user là yêu cầu cốt lõi của FR-11. | Giữ nguyên. |
| TC-A2-20 | **VALID** | Kiểm tra nhất quán dữ liệu giữa list API và detail API. | Giữ nguyên. |
| TC-A2-21 | **INVALID** | Mâu thuẫn trực tiếp với `TC-A2-18` và đặc tả FR-10/FR-11: hủy đơn chỉ đổi `status = 'canceled'`, không xóa khỏi lịch sử đơn hàng. | Loại bỏ kỳ vọng *"biến mất khỏi danh sách"*; giữ kiểm tra hiển thị với `status = "canceled"` ở `TC-A2-18`. |
| TC-A2-22 | **INCOMPLETE** | Chưa kiểm tra rõ rằng `/api/orders/my-orders` khi gọi bằng Admin chỉ trả về đơn của chính Admin (`user_id = 1`), không trộn đơn của User 2/User 3. | Bổ sung assert mọi item (nếu có) đều có `user_id === adminId`. |
| TC-A2-23 | **VALID** | Đúng SEC-02 (`my-orders` thiếu token -> `401`). | Giữ nguyên. |
| TC-A2-24 | **VALID** | Đúng SEC-02 (`api_specification.md` §4 yêu cầu `Authorization: Bearer <token>` cho toàn bộ nhóm §4.1–4.6). | Giữ nguyên. |
| TC-A2-25 | **VALID** | Đúng SEC-02 (`403` cho JWT giả/hỏng). | Giữ nguyên. |
| TC-A2-26 | **VALID** | Đúng SEC-02 (`403` cho JWT giả/hỏng trên `:id`). | Giữ nguyên. |
| TC-A2-27 | **INCOMPLETE** | Chưa nêu rõ bước tạo đơn của User 1 trước và chưa khẳng định dứt khoát status mong muốn (`403 Forbidden`) kèm assert không lộ `shipping_address`/`total_amount`. | Chuẩn hóa precondition tạo đơn cho User 1, User 2 gọi `GET /api/orders/:id` kỳ vọng `403 Forbidden` (không lộ dữ liệu đơn). |
| TC-A2-28 | **VALID** | Kiểm tra parameter pollution `?user_id=1` rất tốt. | Giữ nguyên. |
| TC-A2-29 | **VALID** | Đúng SEC-05 (SQLi `1 OR 1=1`). | Giữ nguyên. |
| TC-A2-30 | **VALID** | Đúng SEC-05 (SQLi `UNION SELECT`). | Giữ nguyên. |
| TC-A2-31 | **VALID** | Đúng SEC-04 (trả JSON an toàn không render HTML). | Giữ nguyên. |
| TC-A2-32 | **INCOMPLETE** | Kiểm tra schema chưa ràng buộc `total_amount >= 0`, `status` enum và định dạng `created_at`. | Bổ sung JSON Schema đầy đủ bằng `tv4` trong Postman test script. |
| TC-A2-33 | **INVALID** | AI tự bịa trường `items` theo kinh nghiệm chung, nhưng cả `api_specification.md` (§4.3–4.5) lẫn `database.js` (`orders` table) đều không có bảng/trường `items` trên đơn hàng. | Sửa: kiểm tra đúng schema đơn hàng theo EShop (`id, user_id, total_amount, status, shipping_address, created_at`). |
| TC-A2-34 | **VALID** | Đúng tập enum 5 trạng thái FR-10. | Giữ nguyên. |
| TC-A2-35 | **VALID** | Kiểm tra error schema `404`. | Giữ nguyên. |
| TC-A2-36 | **VALID** | Kiểm tra Content-Type và SLA phản hồi cơ bản. | Giữ nguyên. |
| TC-A2-37 | **VALID** | Thiếu param `:id` -> `404`. | Giữ nguyên. |
| TC-A2-38 | **VALID** | Sai auth scheme `Basic` -> `401`. | Giữ nguyên. |

**Tổng kết Audit API 2 (38 cases AI sinh):**
- **VALID:** 29 (76.3%)
- **INCOMPLETE:** 6 (15.8%)
- **INVALID:** 3 (7.9% — `TC-A2-11`, `TC-A2-21`, `TC-A2-33`)

---

## Phần 3. Mở rộng test case của sinh viên (+6 test case AI bỏ sót)

| ID | Nhóm | Endpoint | Mô tả kịch bản mở rộng | Dữ liệu / Cách thực hiện | Kết quả kỳ vọng | Lý do AI bỏ sót |
|---|---|---|---|---|---|---|
| **TC-A2-EXT-01** | Security / SEC-02 + IDOR Scraping | `GET /api/orders/1`, `/2`, `/3` | **Quét tuần tự toàn bộ đơn hàng không cần đăng nhập:** Kẻ tấn công không có JWT gọi lặp `:id = 1..N` để thu thập `shipping_address`, `user_id`, `total_amount`. | Gọi không có `Authorization` cho nhiều ID liên tiếp thuộc các user khác nhau. | Tất cả đều phải trả `401 Unauthorized`, không lộ bất kỳ thông tin đơn hàng nào. | AI chỉ kiểm tra 1 request thiếu token đơn lẻ (`TC-A2-24`), chưa đánh giá rủi ro scraping hàng loạt theo ID tự tăng (`AUTOINCREMENT`). |
| **TC-A2-EXT-02** | Security / IDOR Cross-State | `GET /api/orders/:id` | **IDOR trên đơn hàng ở trạng thái kết thúc (`delivered` / `canceled`):** User 2 đọc đơn đã giao hoặc đã hủy của User 1. | User 2 dùng JWT hợp lệ gọi `GET /api/orders/<user1DeliveredOrderId>`. | `403 Forbidden` (kiểm soát truy cập không được nới lỏng ở trạng thái kết thúc). | AI chỉ thử IDOR trên 1 đơn `pending`, bỏ sót trường hợp logic phân quyền rẽ nhánh theo trạng thái. |
| **TC-A2-EXT-03** | Security / Header & Query Spoofing | `GET /api/orders/:id` | Giả mạo `user_id` qua query (`?user_id=<user1Id>`) và header (`X-User-Id: <user1Id>`) khi User 2 đọc đơn của User 1. | Token User 2 + `?user_id=2` + `X-User-Id: 2` gọi vào đơn của User 1. | `403 Forbidden` (server chỉ được tin `req.user.id` từ JWT). | AI chỉ thử `?user_id=` trên `/my-orders`, bỏ qua endpoint chi tiết `/api/orders/:id`. |
| **TC-A2-EXT-04** | State Integrity (FR-10 → FR-11) | `PUT /api/admin/orders/:id/status` → `GET /api/orders/:id` | **Kiểm tra tính toàn vẹn lịch sử sau chuyển đổi trạng thái trái phép:** Admin (hoặc attacker) thử chuyển đơn `canceled` → `delivered`, sau đó user gọi `GET /api/orders/:id` kiểm tra trạng thái. | Đơn đang `canceled` → gọi `PUT .../status {"status":"delivered"}` → gọi `GET /api/orders/:id`. | Chuyển đổi bị từ chối `400`; `GET /api/orders/:id` vẫn phải trả `status === "canceled"` (thực tế phát hiện bug chuyển được `canceled -> delivered`!). | AI test FR-11 tách rời khỏi các chuyển đổi lỗi của FR-10 nên không phát hiện lịch sử hiển thị cho user bị bóp méo từ `canceled` thành `delivered`. |
| **TC-A2-EXT-05** | Security / Routing Confusion | `GET /api/orders/1%2F..%2Fmy-orders` | Path traversal / URL-encoded slash trong tham số `:id`. | `:id = 1%2F..%2Fmy-orders` với token User 1. | `400` hoặc `404` chuẩn JSON, không match nhầm route khác và không `500`. | AI chỉ thử ký tự đặc biệt `!@#` và SQLi, bỏ qua vector URL-encoded path traversal. |
| **TC-A2-EXT-06** | Edge Case / Token User Không Tồn Tại | `GET /api/orders/my-orders` | User đã bị Admin xóa gọi `GET /api/orders/my-orders` với JWT cũ còn hiệu lực chữ ký. | Tạo user tạm + tạo đơn → Admin xóa user → user gọi `my-orders`. | `401`/`404` (hoặc `[]` nếu chỉ lọc theo `user_id`), không bao giờ trả `null` hay đơn của user khác. | AI không kiểm thử trạng thái bất đồng bộ giữa JWT stateless và bảng `users`/`orders` sau khi user bị xóa. |

> **Tổng số test case API 2 (FR-11) sau Audit & Extend:** 38 (AI sinh, giữ/sửa 37; loại bỏ `TC-A2-21` trùng/sai spec) + 6 (Mở rộng) = **43 test cases** (43 request/kiểm thử thực thi tự động trên Newman).
