# API 3 — FR-16: Import sản phẩm từ CSV / JSON Array (`POST /api/admin/import-products`)

> **Pool:** Pool C — Web Admin  
> **Tính năng:** FR-16 (Import sản phẩm từ CSV — kèm quy tắc FR-12 Access Control & FR-15 Validation)  
> **Endpoint:** `POST /api/admin/import-products`  
> **Đặc tả tham chiếu:** `README.md` (FR-12, FR-15, FR-16, SEC-02, SEC-03, SEC-05) & `api_specification.md` (§6.3)

---

## Phần 1. Sinh test case từng bước bằng AI (Step-by-Step AI Generation)

Áp dụng 3 bước prompt có hướng dẫn:
1. **Prompt 3A — Phân vùng tương đương & Giá trị biên (Domain Partitions & BVA):** Mảng `products` (1 phần tử, nhiều phần tử, rỗng, thiếu, sai kiểu) và từng trường trong phần tử (`name`, `price`, `description`, `imageUrl`, `category_id`).
2. **Prompt 3B — Luồng nghiệp vụ & Giao dịch nguyên tử (Business Rules & Atomic Rollback):** Kịch bản toàn bộ hợp lệ, 1 dòng lỗi giữa nhiều dòng hợp lệ (rollback all-or-nothing), phản ánh trên `GET /api/products`, xử lý mô tả chứa dấu phẩy (RFC 4180 đã parse thành JSON).
3. **Prompt 3C — Bảo mật & Kiểm tra Schema (Security SEC-01..SEC-07 & Schema Validation):** Thiếu JWT, JWT không hợp lệ, User thường gọi API Admin (`SEC-03`), SQL Injection, XSS, JSON schema phản hồi.

### Danh sách 40 test case do AI sinh (`TC-A3-01` → `TC-A3-40`)

| ID | Nhóm | Endpoint | Mô tả kịch bản | Dữ liệu đầu vào / Header | Kết quả kỳ vọng (AI đề xuất) |
|---|---|---|---|---|---|
| TC-A3-01 | Domain/Valid | `POST /api/admin/import-products` | Admin import 1 sản phẩm hợp lệ đầy đủ trường | `products: [{name:"Chuột Logitech",price:450000,description:"Không dây",imageUrl:"https://placehold.co/300",category_id:3}]` | `200 OK`, `inserted: 1`, `errors: []` |
| TC-A3-02 | Domain/Valid | `POST /api/admin/import-products` | Admin import nhiều sản phẩm (3 sản phẩm hợp lệ) | Mảng 3 object hợp lệ thuộc các `category_id` 1, 2, 3 | `200 OK`, `inserted: 3`, `errors: []` |
| TC-A3-03 | Domain/Valid | `POST /api/admin/import-products` | Import sản phẩm thiếu các trường tùy chọn (`description`, `imageUrl`, `category_id`) | `products: [{name:"Cáp USB-C",price:90000}]` | `200 OK`, `inserted: 1` (dùng mặc định `description=""`, `category_id=1`) |
| TC-A3-04 | Domain/Format | `POST /api/admin/import-products` | Gửi trực tiếp file `.csv` bằng `multipart/form-data` | `Content-Type: multipart/form-data`, file `products.csv` | `200 OK`, import thành công từ file CSV (AI giả định backend tự parse multipart) |
| TC-A3-05 | Domain/BVA | `POST /api/admin/import-products` | Mảng `products` rỗng `[]` | `{"products": []}` | `400 Bad Request`, `{"error": "Không có dữ liệu để import"}` |
| TC-A3-06 | Domain/Invalid | `POST /api/admin/import-products` | Thiếu khóa `products` trong JSON body | `{}` | `400 Bad Request` |
| TC-A3-07 | Domain/Type | `POST /api/admin/import-products` | `products` không phải mảng (truyền string hoặc object) | `{"products": "not-an-array"}` | `400 Bad Request` |
| TC-A3-08 | Domain/BVA | `POST /api/admin/import-products` | `name` 1 ký tự (biên dưới hợp lệ) | `products: [{name:"X",price:1000,category_id:1}]` | `200 OK`, `inserted: 1` |
| TC-A3-09 | Domain/BVA | `POST /api/admin/import-products` | `name` đúng 255 ký tự (biên trên hợp lệ FR-15) | `products: [{name:"A"*255,price:1000,category_id:1}]` | `200 OK`, `inserted: 1` |
| TC-A3-10 | Domain/BVA | `POST /api/admin/import-products` | Sản phẩm khuyến mãi có `price = 0` | `products: [{name:"Quà tặng 0đ",price:0,category_id:3}]` | `200 OK`, `inserted: 1` (AI giả định giá bằng 0 hợp lệ cho quà tặng) |
| TC-A3-11 | Domain/BVA | `POST /api/admin/import-products` | `price = 1` (biên dương nhỏ nhất) | `products: [{name:"Tem dán",price:1,category_id:3}]` | `200 OK`, `inserted: 1` |
| TC-A3-12 | Domain/BVA | `POST /api/admin/import-products` | `price < 0` (`price = -50000`) | `products: [{name:"SP âm",price:-50000,category_id:1}]` | `400 Bad Request`, rollback toàn bộ |
| TC-A3-13 | Domain/BVA | `POST /api/admin/import-products` | `name` vượt quá 255 ký tự (256 ký tự) | `products: [{name:"A"*256,price:10000,category_id:1}]` | `400 Bad Request`, rollback toàn bộ |
| TC-A3-14 | Domain/Invalid | `POST /api/admin/import-products` | `name` rỗng `""` | `products: [{name:"",price:10000,category_id:1}]` | `400 Bad Request` / báo lỗi thiếu tên |
| TC-A3-15 | Domain/Invalid | `POST /api/admin/import-products` | `name` chỉ chứa khoảng trắng `"   "` | `products: [{name:"   ",price:10000,category_id:1}]` | `400 Bad Request` |
| TC-A3-16 | Domain/Invalid | `POST /api/admin/import-products` | `price` là chuỗi chữ (`"muoi nghin"`) | `products: [{name:"SP Lỗi Giá",price:"muoi nghin",category_id:1}]` | `400 Bad Request` |
| TC-A3-17 | Domain/Invalid | `POST /api/admin/import-products` | Thiếu trường `price` (`undefined`/`null`) | `products: [{name:"SP Thiếu Giá",category_id:1}]` | `400 Bad Request` |
| TC-A3-18 | Domain/Invalid | `POST /api/admin/import-products` | `category_id` không tồn tại trong DB (`99999`) | `products: [{name:"SP Sai DM",price:50000,category_id:99999}]` | `400 Bad Request` |
| TC-A3-19 | Domain/Valid | `POST /api/admin/import-products` | Dữ liệu từ CSV RFC 4180 có dấu phẩy và nháy kép trong `name`/`description` | `products: [{name:"Laptop \"Pro\", Gen 2",price:20000000,description:"Mạnh mẽ, nhẹ, bền",category_id:2}]` | `200 OK`, `inserted: 1` |
| TC-A3-20 | State/Atomic | `POST /api/admin/import-products` | **Atomic Rollback:** Dòng 1 hợp lệ, dòng 2 thiếu `name` | `[{name:"SP Hợp Lệ",price:10000},{name:"",price:20000}]` | `400 Bad Request`, `inserted: 0`, dòng 1 không được lưu vào DB |
| TC-A3-21 | State/Partial | `POST /api/admin/import-products` | Dòng 1 hợp lệ, dòng 2 có `price < 0`, dòng 3 hợp lệ | 3 dòng (1 đúng, 2 sai, 3 đúng) | `207 Multi-Status` hoặc `200`, `inserted: 2`, `errors` có 1 dòng (AI nhầm partial success) |
| TC-A3-22 | Flow/Verify | `POST` -> `GET /api/products` | Sau khi import thành công, gọi `GET /api/products?search=...` kiểm tra có sản phẩm mới | Import `"Bàn phím Test HW6"` -> `GET /api/products` | Sản phẩm mới xuất hiện với đúng giá và mô tả |
| TC-A3-23 | State/Duplicate | `POST /api/admin/import-products` | Import 2 lần sản phẩm cùng `name` | Gọi import 2 lần với cùng tên | Cả 2 lần `200 OK` (nếu không cấm trùng tên) hoặc xử lý nhất quán |
| TC-A3-24 | Flow/LargeBatch | `POST /api/admin/import-products` | Import lô vừa phải 20 sản phẩm trong 1 request | Mảng 20 sản phẩm hợp lệ | `200 OK`, `inserted: 20` |
| TC-A3-25 | Security/SEC-02 | `POST /api/admin/import-products` | Không gửi header `Authorization` | Body hợp lệ, không có token | `401 Unauthorized` |
| TC-A3-26 | Security/SEC-02 | `POST /api/admin/import-products` | JWT sai chữ ký / giả mạo | `Authorization: Bearer fake.jwt.token` | `403 Forbidden` |
| TC-A3-27 | Security/SEC-03 | `POST /api/admin/import-products` | **Kiểm soát truy cập:** User thường (`role: "user"`) gọi API import của Admin | `Authorization: Bearer <normalUserToken>`, body hợp lệ | `403 Forbidden` (chỉ Admin mới được phép) |
| TC-A3-28 | Security/SEC-03 | `POST /api/admin/import-products` | Token hết hạn / sai scheme `Basic` | `Authorization: Basic YWRtaW46YWRtaW4=` | `401 Unauthorized` |
| TC-A3-29 | Security/SEC-05 | `POST /api/admin/import-products` | SQL Injection trong `name` và `description` | `[{name:"Test'; DROP TABLE products;--",price:10000,description:"' OR 1=1 --",category_id:1}]` | `200 OK` (lưu literal an toàn) hoặc `400`, bảng `products` không bị xóa |
| TC-A3-30 | Security/SEC-04 | `POST /api/admin/import-products` | XSS payload trong `name` / `description` / `imageUrl` | `[{name:"<script>alert(1)</script>",price:10000,imageUrl:"javascript:alert(1)",category_id:1}]` | Trả về JSON an toàn hoặc từ chối URL `javascript:` |
| TC-A3-31 | Security/SEC-03 | `POST /api/admin/import-products` | User thường kèm header giả `X-Role: admin` hoặc `"role":"admin"` trong body | Token `user` + header `X-Role: admin` | `403 Forbidden` |
| TC-A3-32 | Schema | `POST /api/admin/import-products` | Kiểm tra cấu trúc phản hồi thành công | Import 1 sản phẩm hợp lệ | JSON chứa `message (string)`, `inserted (number)`, `errors (array)` |
| TC-A3-33 | Schema/Negative | `POST /api/admin/import-products` | Kiểm tra cấu trúc phản hồi khi có lỗi (`products: []`) | `{"products": []}` | `400`, JSON chứa `error (string)` |
| TC-A3-34 | Schema/Headers | `POST /api/admin/import-products` | Kiểm tra `Content-Type: application/json` | Payload hợp lệ | Header `Content-Type` chứa `application/json` |
| TC-A3-35 | Domain/Type | `POST /api/admin/import-products` | Phần tử trong mảng `products` là `null` hoặc số (`[null]`) | `{"products": [null]}` | `400 Bad Request`, không `500` crash |
| TC-A3-36 | Domain/BVA | `POST /api/admin/import-products` | `price` là số thập phân (`10000.5`) | `products: [{name:"SP Thập phân",price:10000.5,category_id:1}]` | `200 OK` hoặc làm tròn/chấp nhận số dương |
| TC-A3-37 | Domain/Invalid | `POST /api/admin/import-products` | `category_id` là số âm (`-1`) hoặc chuỗi (`"abc"`) | `products: [{name:"SP DM Lỗi",price:10000,category_id:-1}]` | `400 Bad Request` |
| TC-A3-38 | Robustness | `POST /api/admin/import-products` | Payload JSON sai cú pháp | Raw text `{"products": [` | `400 Bad Request` |
| TC-A3-39 | Domain/Valid | `POST /api/admin/import-products` | Tên sản phẩm chứa Unicode tiếng Việt & emoji | `products: [{name:"Ốp lưng iPhone 15 ✨",price:150000,category_id:3}]` | `200 OK`, `inserted: 1` |
| TC-A3-40 | State/Atomic | `POST /api/admin/import-products` | Dòng 1 hợp lệ, dòng 2 có `price = -100` (kiểm tra lỗi cuối lô) | 2 dòng (dòng 1 đúng, dòng 2 giá âm) | `400 Bad Request`, `inserted: 0`, rollback dòng 1 |

---

## Phần 2. Rà soát của con người — Human Audit (40 test case)

| ID | Đánh giá | Lý do rà soát | Hiệu chỉnh sau Audit |
|---|---|---|---|
| TC-A3-01 | **VALID** | Đúng đặc tả §6.3 và FR-16. | Giữ nguyên. |
| TC-A3-02 | **VALID** | Đúng kịch bản import nhiều dòng hợp lệ. | Giữ nguyên. |
| TC-A3-03 | **INCOMPLETE** | FR-15 yêu cầu danh mục là **bắt buộc**; đặc tả §6.3 không quy định `category_id` mặc định = `1` khi thiếu, dù code `server.js` tự gán `|| 1`. | Giữ theo spec: thiếu `category_id` nên bị báo lỗi hoặc phải kiểm chứng rõ hành vi thực tế của endpoint. |
| TC-A3-04 | **INVALID** | `api_specification.md` §6.3 quy định rõ đây là API nhận **JSON Array** (`{"products": [...]}`), vì CSV được parse phía frontend trước khi gửi lên backend. Server không hỗ trợ `multipart/form-data`. | Sửa: đánh dấu `INVALID` theo đặc tả API §6.3; giữ kiểm thử từ chối `multipart/form-data` hoặc sai `Content-Type` ở mức `400/415`. |
| TC-A3-05 | **VALID** | Đúng kiểm tra mảng rỗng (`400 Bad Request`). | Giữ nguyên. |
| TC-A3-06 | **VALID** | Thiếu trường `products` -> `400 Bad Request`. | Giữ nguyên. |
| TC-A3-07 | **VALID** | `products` sai kiểu -> `400 Bad Request`. | Giữ nguyên. |
| TC-A3-08 | **VALID** | Biên dưới độ dài `name = 1`. | Giữ nguyên. |
| TC-A3-09 | **VALID** | Biên trên độ dài `name = 255` theo FR-15. | Giữ nguyên. |
| TC-A3-10 | **INVALID** | AI tự suy đoán `price = 0` hợp lệ cho "quà tặng 0đ", nhưng `README.md` FR-15 & FR-16 yêu cầu bắt buộc: *"`price` phải là số dương (`> 0`)"*. | Sửa kỳ vọng từ `200 OK` thành **`400 Bad Request`** (từ chối `price = 0`). |
| TC-A3-11 | **VALID** | Biên dương nhỏ nhất cho số nguyên (`price = 1`). | Giữ nguyên. |
| TC-A3-12 | **VALID** | Giá âm vi phạm FR-15/FR-16 (`400 Bad Request`). | Giữ nguyên. |
| TC-A3-13 | **VALID** | Vượt ngưỡng 255 ký tự của FR-15 (`400 Bad Request`). | Giữ nguyên. |
| TC-A3-14 | **VALID** | `name` rỗng vi phạm FR-16 (`400 Bad Request`). | Giữ nguyên. |
| TC-A3-15 | **VALID** | `name` toàn khoảng trắng là rỗng về mặt nghiệp vụ (`400 Bad Request`). | Giữ nguyên. |
| TC-A3-16 | **VALID** | `price` không phải số (`400 Bad Request`). | Giữ nguyên. |
| TC-A3-17 | **VALID** | Thiếu `price` (`400 Bad Request`). | Giữ nguyên. |
| TC-A3-18 | **VALID** | `category_id` không tồn tại vi phạm FR-15 (`400 Bad Request`). | Giữ nguyên. |
| TC-A3-19 | **VALID** | Kiểm thử chuỗi có dấu phẩy/nháy kép sau khi parse CSV RFC 4180. | Giữ nguyên. |
| TC-A3-20 | **INCOMPLETE** | AI mới kiểm tra `inserted: 0` trên JSON response của `POST`, chưa gọi `GET /api/products` để chứng minh dòng 1 thực sự không lọt vào database! | Bổ sung bước gọi `GET /api/products?search=...` sau `POST` để xác nhận rollback thực sự trong CSDL. |
| TC-A3-21 | **INVALID** | AI đề xuất `207 Multi-Status` / `inserted: 2` (partial success). Điều này **vi phạm trực tiếp** FR-16: *"Nếu có lỗi ở bất kỳ dòng nào, toàn bộ import phải được rollback (giao dịch nguyên tử — all-or-nothing)"*. | Sửa kỳ vọng thành **`400 Bad Request`, `inserted: 0`**, rollback cả dòng 1 và dòng 3. |
| TC-A3-22 | **VALID** | Luồng end-to-end `POST` -> `GET /api/products`. | Giữ nguyên. |
| TC-A3-23 | **INCOMPLETE** | Oracle mơ hồ (*"200 hoặc xử lý nhất quán"*). | Chuẩn hóa: spec không cấm trùng tên sản phẩm khi import nên kỳ vọng `200 OK`, `inserted: 1` mỗi lần, không 500. |
| TC-A3-24 | **VALID** | Kiểm tra batch 20 sản phẩm. | Giữ nguyên. |
| TC-A3-25 | **VALID** | Đúng SEC-02 (thiếu token -> `401`). | Giữ nguyên. |
| TC-A3-26 | **VALID** | Đúng SEC-02 (JWT sai -> `403`). | Giữ nguyên. |
| TC-A3-27 | **VALID** | Đúng SEC-03 & FR-12 (User thường bị chặn `403`). | Giữ nguyên. |
| TC-A3-28 | **VALID** | Sai auth scheme `Basic` -> `401`. | Giữ nguyên. |
| TC-A3-29 | **INCOMPLETE** | Thiếu bước kiểm chứng `GET /api/products` sau khi gửi SQLi payload để chắc chắn bảng `products` còn nguyên dữ liệu. | Bổ sung kiểm chứng bảng `products` sau payload SQLi. |
| TC-A3-30 | **INCOMPLETE** | Cần làm rõ kiểm tra `Content-Type: application/json` không render HTML và kiểm tra `imageUrl` scheme `javascript:`. | Chuẩn hóa assertion: reject `javascript:` hoặc không trả HTML. |
| TC-A3-31 | **VALID** | Ngăn giả mạo quyền admin qua custom header/body. | Giữ nguyên. |
| TC-A3-32 | **INCOMPLETE** | Schema check cần viết thành JSON Schema `tv4` đầy đủ (`additionalProperties`, kiểu phần tử trong `errors`). | Bổ sung `tv4` schema validation vào Postman script. |
| TC-A3-33 | **VALID** | Đúng error schema cho `products: []`. | Giữ nguyên. |
| TC-A3-34 | **VALID** | Kiểm tra response header `Content-Type`. | Giữ nguyên. |
| TC-A3-35 | **VALID** | Phần tử mảng là `null` không được gây `500` crash. | Giữ nguyên. |
| TC-A3-36 | **INCOMPLETE** | `database.js` khai báo `price INTEGER`, AI không xét việc giá thập phân bị lưu nguyên hoặc ép kiểu hay từ chối. | Chuẩn hóa: kiểm tra không crash `500` và giá lưu trữ là số dương hợp lệ. |
| TC-A3-37 | **VALID** | `category_id` âm (`-1`) phải bị từ chối `400`. | Giữ nguyên. |
| TC-A3-38 | **VALID** | JSON malformed -> `400 Bad Request`. | Giữ nguyên. |
| TC-A3-39 | **VALID** | Unicode & emoji trong tên sản phẩm. | Giữ nguyên. |
| TC-A3-40 | **INCOMPLETE** | Tương tự `TC-A3-20`, thiếu kiểm chứng `GET /api/products` xác nhận dòng 1 không lọt vào DB. | Bổ sung bước kiểm chứng DB qua `GET /api/products`. |

**Tổng kết Audit API 3 (40 cases AI sinh):**
- **VALID:** 29 (72.5%)
- **INCOMPLETE:** 8 (20.0%)
- **INVALID:** 3 (7.5% — `TC-A3-04`, `TC-A3-10`, `TC-A3-21`)

---

## Phần 3. Mở rộng test case của sinh viên (+6 test case AI bỏ sót)

| ID | Nhóm | Endpoint | Mô tả kịch bản mở rộng | Dữ liệu / Cách thực hiện | Kết quả kỳ vọng | Lý do AI bỏ sót |
|---|---|---|---|---|---|---|
| **TC-A3-EXT-01** | State / Atomic DB Probe | `POST /api/admin/import-products` → `GET /api/products?search=...` | **Kiểm chứng Rollback thực tế trong SQLite:** Gửi dòng 1 hợp lệ mang tên duy nhất (`"ProbeRollback_HW6"`) + dòng 2 lỗi (`name: ""`), sau đó truy vấn `GET /api/products` tìm `"ProbeRollback_HW6"`. | Batch 2 dòng (1 đúng, 2 rỗng `name`) → gọi `GET /api/products?search=ProbeRollback_HW6`. | `POST` phải trả `400`, `inserted: 0`, và **`GET /api/products` trả về `[]`** (thực tế phát hiện bug: dòng 1 vẫn bị insert vào DB!). | AI chỉ tin vào response `POST` mà không kiểm tra side-effect thật dưới DB bằng API đọc lại. |
| **TC-A3-EXT-02** | Robustness / Express 5 Body | `POST /api/admin/import-products` | Gửi request `POST` hoàn toàn không có body và không có `Content-Type: application/json`. | Token Admin, body rỗng, bỏ `Content-Type`. | `400 Bad Request` JSON lỗi (`"Không có dữ liệu..."`), không `500 TypeError` HTML crash. | AI chỉ thử `{}` (parsed JSON) nên bỏ sót bug `req.body === undefined` của Express 5. |
| **TC-A3-EXT-03** | Domain / JS Falsy Coercion | `POST /api/admin/import-products` | Truyền `category_id: 0` để phát hiện lỗi ép giá trị falsy (`row.category_id || 1` tự biến `0` thành `1`). | `[{name:"SP Category 0",price:25000,category_id:0}]` → kiểm tra lại `category_id` thực tế lưu trên sản phẩm. | `400 Bad Request` vì `category_id = 0` không tồn tại (không được âm thầm đổi thành `1`). | AI chỉ thử `-1` và `99999`, bỏ qua bẫy JavaScript falsy `0 || 1`. |
| **TC-A3-EXT-04** | Security / SEC-05 + Survival Check | `POST /api/admin/import-products` → `GET /api/products` | Sau khi gửi chuỗi SQLi phức tạp trong batch import, gọi lại `GET /api/products` đếm số sản phẩm gốc còn nguyên vẹn. | Batch chứa `name: "Test'); DELETE FROM products;--"` → `GET /api/products`. | Bảng `products` vẫn còn nguyên các sản phẩm ban đầu (>= 5 sản phẩm). | AI không gắn hậu kiểm trạng thái DB sau payload SQL injection. |
| **TC-A3-EXT-05** | Domain / JSON Type Confusion | `POST /api/admin/import-products` | Truyền `price: true` (kiểu boolean) hoặc `price: null` trong JSON. | `[{name:"SP Boolean Price",price:true,category_id:1}]` | `400 Bad Request` (boolean không phải số tiền hợp lệ). | AI chỉ nghĩ tới string `"abc"` và số âm cho `price`, bỏ qua JSON boolean bị SQLite ép thành `1`. |
| **TC-A3-EXT-06** | State / Multi-row Late Failure Rollback | `POST /api/admin/import-products` → `GET /api/products` | Lô 4 dòng: dòng 1, 2, 3 hợp lệ (`"BatchLate_1..3"`), dòng 4 lỗi giá âm (`price: -999`). | Import 4 dòng → kiểm tra `GET /api/products?search=BatchLate_`. | `400 Bad Request`, `inserted: 0`, không có bất kỳ dòng nào trong 3 dòng đầu lọt vào DB. | AI chỉ viết test 2 dòng đơn giản, không kiểm tra vòng lặp nhiều dòng khi lỗi nằm ở dòng cuối cùng. |

> **Tổng số test case API 3 (FR-16) sau Audit & Extend:** 40 (AI sinh, giữ/sửa 39; `TC-A3-04` sửa thành test từ chối multipart, `TC-A3-10` & `TC-A3-21` sửa theo spec) + 6 (Mở rộng) = **46 test cases**.
