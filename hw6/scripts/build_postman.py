import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POSTMAN_DIR = ROOT / "postman"
POSTMAN_DIR.mkdir(parents=True, exist_ok=True)


def make_header(key, value):
    return {"key": key, "value": value, "type": "text"}


def json_headers(token_var=None):
    headers = [make_header("Content-Type", "application/json")]
    if token_var:
        headers.append(make_header("Authorization", f"Bearer {{{{{token_var}}}}}"))
    return headers


def auth_header(token_var=None):
    if not token_var:
        return []
    return [make_header("Authorization", f"Bearer {{{{{token_var}}}}}")]


def make_test_event(lines):
    return {
        "listen": "test",
        "script": {
            "type": "text/javascript",
            "exec": lines if isinstance(lines, list) else lines.splitlines(),
        },
    }


def make_prerequest_event(lines):
    return {
        "listen": "prerequest",
        "script": {
            "type": "text/javascript",
            "exec": lines if isinstance(lines, list) else lines.splitlines(),
        },
    }


def make_item(name, method, path, headers=None, body=None, tests=None, prerequest=None, raw_body=False):
    raw_url = f"{{{{baseUrl}}}}{path}"
    path_parts = [p for p in path.split("?")[0].split("/") if p]
    query_list = []
    if "?" in path:
        q_str = path.split("?", 1)[1]
        for pair in q_str.split("&"):
            if "=" in pair:
                k, v = pair.split("=", 1)
                query_list.append({"key": k, "value": v})
            else:
                query_list.append({"key": pair, "value": ""})

    url_obj = {
        "raw": raw_url,
        "host": ["{{baseUrl}}"],
        "path": path_parts,
    }
    if query_list:
        url_obj["query"] = query_list

    req = {
        "method": method,
        "header": headers or [],
        "url": url_obj,
    }
    if body is not None:
        if isinstance(body, dict) and body.get("_mode") == "formdata":
            req["body"] = {"mode": "formdata", "formdata": body["formdata"]}
        elif raw_body:
            req["body"] = {"mode": "raw", "raw": body}
        else:
            req["body"] = {
                "mode": "raw",
                "raw": json.dumps(body, ensure_ascii=False),
                "options": {"raw": {"language": "json"}},
            }

    events = []
    if prerequest:
        events.append(make_prerequest_event(prerequest))
    if tests:
        events.append(make_test_event(tests))

    item = {"name": name, "request": req}
    if events:
        item["event"] = events
    return item


def build_main_collection():
    collection_prereq = [
        'const sid = pm.environment.get("studentId") || pm.collectionVariables.get("studentId") || "23120058";',
        'pm.request.headers.upsert({ key: "X-Student-Id", value: sid });',
        'console.log("[HW06 Pre-request] X-Student-Id=" + sid + " | " + pm.request.method + " " + pm.request.url.toString());',
    ]

    # -------------------------
    # FOLDER 0: SETUP & AUTH
    # -------------------------
    setup_items = [
        make_item(
            "Setup-01 Login Admin",
            "POST",
            "/api/login",
            headers=json_headers(),
            body={"email": "{{adminEmail}}", "password": "{{adminPassword}}"},
            tests=[
                'pm.test("Setup Admin login 200", () => pm.response.to.have.status(200));',
                'const d = pm.response.json();',
                'pm.collectionVariables.set("adminToken", d.token);',
                'pm.collectionVariables.set("adminId", String(d.user.id));',
            ],
        ),
        make_item(
            "Setup-02 Login User 1 (test@eshop.com)",
            "POST",
            "/api/login",
            headers=json_headers(),
            body={"email": "{{userEmail}}", "password": "{{userPassword}}"},
            tests=[
                'pm.test("Setup User 1 login 200", () => pm.response.to.have.status(200));',
                'const d = pm.response.json();',
                'pm.collectionVariables.set("user1Token", d.token);',
                'pm.collectionVariables.set("user1Id", String(d.user.id));',
            ],
        ),
        make_item(
            "Setup-03a Register User 2 (buyer2)",
            "POST",
            "/api/register",
            headers=json_headers(),
            body={"name": "Buyer Two", "email": "buyer2_hw6@eshop.com", "password": "Buyer123!"},
            tests=[
                'pm.test("Setup Register User 2", () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));',
            ],
        ),
        make_item(
            "Setup-03b Login User 2 (buyer2)",
            "POST",
            "/api/login",
            headers=json_headers(),
            body={"email": "buyer2_hw6@eshop.com", "password": "Buyer123!"},
            tests=[
                'pm.test("Setup User 2 login 200", () => pm.response.to.have.status(200));',
                'const d = pm.response.json();',
                'pm.collectionVariables.set("user2Token", d.token);',
                'pm.collectionVariables.set("user2Id", String(d.user.id));',
            ],
        ),
        make_item(
            "Setup-04a Register Escalation Disposable User",
            "POST",
            "/api/register",
            headers=json_headers(),
            body={"name": "Esc Tester", "email": "esc_hw6@eshop.com", "password": "Esc1234!"},
            tests=['pm.test("Setup Register Esc User", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "Setup-04b Login Escalation Disposable User",
            "POST",
            "/api/login",
            headers=json_headers(),
            body={"email": "esc_hw6@eshop.com", "password": "Esc1234!"},
            tests=[
                'pm.test("Setup Esc User login 200", () => pm.response.to.have.status(200));',
                'const d = pm.response.json();',
                'pm.collectionVariables.set("escUserToken", d.token);',
                'pm.collectionVariables.set("escUserId", String(d.user.id));',
            ],
        ),
        make_item(
            "Setup-05a Register Fresh Empty-Order User",
            "POST",
            "/api/register",
            headers=json_headers(),
            body={"name": "Fresh User", "email": "fresh_hw6@eshop.com", "password": "Fresh123!"},
            tests=['pm.test("Setup Register Fresh User", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "Setup-05b Login Fresh Empty-Order User",
            "POST",
            "/api/login",
            headers=json_headers(),
            body={"email": "fresh_hw6@eshop.com", "password": "Fresh123!"},
            tests=[
                'pm.test("Setup Fresh User login 200", () => pm.response.to.have.status(200));',
                'pm.collectionVariables.set("freshUserToken", pm.response.json().token);',
            ],
        ),
        make_item(
            "Setup-06a Register Deletable User",
            "POST",
            "/api/register",
            headers=json_headers(),
            body={"name": "Deletable User", "email": "del_hw6@eshop.com", "password": "Del1234!"},
            tests=[
                'pm.test("Setup Register Deletable User", () => pm.response.to.have.status(200));',
                'pm.collectionVariables.set("delUserId", String(pm.response.json().id));',
            ],
        ),
        make_item(
            "Setup-06b Login Deletable User",
            "POST",
            "/api/login",
            headers=json_headers(),
            body={"email": "del_hw6@eshop.com", "password": "Del1234!"},
            tests=[
                'pm.test("Setup Deletable User login 200", () => pm.response.to.have.status(200));',
                'pm.collectionVariables.set("delUserToken", pm.response.json().token);',
            ],
        ),
        make_item(
            "Setup-07 Trigger Forgot Password for esc_hw6 (populates reset_token)",
            "POST",
            "/api/forgot-password",
            headers=json_headers(),
            body={"email": "esc_hw6@eshop.com"},
            tests=['pm.test("Setup Forgot Password 200", () => pm.response.to.have.status(200));'],
        ),
    ]

    # Create 5 orders for User 1 across all 5 states + 1 order for User 2
    state_configs = [
        ("Order1_Canceled", "canceled"),
        ("Order2_Delivered", "delivered"),
        ("Order3_Shipping", "shipping"),
        ("Order4_Confirmed", "confirmed"),
        ("Order5_Pending", "pending"),
    ]
    for idx, (label, target_state) in enumerate(state_configs, start=1):
        var_name = f"u1Order{idx}Id"
        setup_items.append(
            make_item(
                f"Setup-08.{idx}a Checkout User 1 ({label})",
                "POST",
                "/api/checkout",
                headers=json_headers("user1Token"),
                body={"total_amount": 100000 * idx, "shipping_address": f"{idx}00 Le Loi, Q1, TP.HCM"},
                tests=[
                    'pm.test("Checkout 200", () => pm.response.to.have.status(200));',
                    f'pm.collectionVariables.set("{var_name}", String(pm.response.json().orderId));',
                ],
            )
        )
        if target_state == "canceled":
            setup_items.append(
                make_item(
                    f"Setup-08.{idx}b Cancel {label}",
                    "PUT",
                    f"/api/orders/{{{{{var_name}}}}}/cancel",
                    headers=json_headers("user1Token"),
                    body={},
                    tests=['pm.test("Order canceled", () => pm.response.to.have.status(200));'],
                )
            )
        else:
            transitions = {
                "confirmed": ["confirmed"],
                "shipping": ["confirmed", "shipping"],
                "delivered": ["confirmed", "shipping", "delivered"],
                "pending": [],
            }[target_state]
            for step_i, st in enumerate(transitions, start=1):
                setup_items.append(
                    make_item(
                        f"Setup-08.{idx}b.{step_i} Transition {label} -> {st}",
                        "PUT",
                        f"/api/admin/orders/{{{{{var_name}}}}}/status",
                        headers=json_headers("adminToken"),
                        body={"status": st},
                        tests=[f'pm.test("Order -> {st}", () => pm.response.to.have.status(200));'],
                    )
                )

    setup_items.append(
        make_item(
            "Setup-09 Checkout Order for User 2 (for IDOR test)",
            "POST",
            "/api/checkout",
            headers=json_headers("user2Token"),
            body={"total_amount": 750000, "shipping_address": "999 Secret St, User 2 Home"},
            tests=[
                'pm.test("Checkout User 2 200", () => pm.response.to.have.status(200));',
                'pm.collectionVariables.set("user2OrderId", String(pm.response.json().orderId));',
            ],
        )
    )

    # -------------------------
    # FOLDER 1: API 1 — FR-04 PROFILE
    # -------------------------
    profile_schema_js = """
const profileSchema = {
  type: "object",
  required: ["id", "name", "email", "role"],
  additionalProperties: false,
  properties: {
    id: { type: "integer" },
    name: { type: "string" },
    email: { type: "string" },
    role: { type: "string", enum: ["user", "admin"] },
    shipping_address: { type: ["string", "null"] },
    phone: { type: ["string", "null"] }
  }
};
"""

    api1_items = [
        make_item(
            "TC-A1-01 GET /api/users/me valid JWT",
            "GET",
            "/api/users/me",
            headers=auth_header("user1Token"),
            tests=[
                'pm.test("[TC-A1-01] Status 200", () => pm.response.to.have.status(200));',
                'const d = pm.response.json();',
                'pm.test("[TC-A1-01] Email matches user1", () => pm.expect(d.email).to.eql("test@eshop.com"));',
                'pm.test("[TC-A1-01] SEC-01 No plaintext password exposed", () => pm.expect(d).to.not.have.property("password"));',
            ],
        ),
        make_item(
            "TC-A1-02 PUT /api/users/me valid full update (10-digit phone)",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Nguyen Van B", "shipping_address": "456 Tran Hung Dao, Q1", "phone": "0912345678"},
            tests=[
                'pm.test("[TC-A1-02] Status 200", () => pm.response.to.have.status(200));',
                'pm.test("[TC-A1-02] Message returned", () => pm.expect(pm.response.json().message).to.be.a("string"));',
            ],
        ),
        make_item(
            "TC-A1-03 PUT phone lower boundary 10 digits",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "shipping_address": "HCM", "phone": "0900000000"},
            tests=['pm.test("[TC-A1-03] 10-digit phone accepted (200)", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A1-04 PUT phone upper boundary 11 digits",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "shipping_address": "HCM", "phone": "01234567890"},
            tests=['pm.test("[TC-A1-04] 11-digit phone accepted (200)", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A1-05 PUT phone below boundary 9 digits (expect 400)",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "shipping_address": "HCM", "phone": "091234567"},
            tests=['pm.test("[TC-A1-05] 9-digit phone rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A1-06 PUT phone above boundary 12 digits (expect 400)",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "shipping_address": "HCM", "phone": "091234567890"},
            tests=['pm.test("[TC-A1-06] 12-digit phone rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A1-07 PUT phone not starting with 0 (expect 400)",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "shipping_address": "HCM", "phone": "1912345678"},
            tests=['pm.test("[TC-A1-07] Non-zero-prefix phone rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A1-08 PUT phone containing letters (expect 400)",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "shipping_address": "HCM", "phone": "09123abc78"},
            tests=['pm.test("[TC-A1-08] Alphanumeric phone rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A1-09 [Audited] PUT phone +84 prefix (expect 400 per FR-04)",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "shipping_address": "HCM", "phone": "+84912345678"},
            tests=['pm.test("[TC-A1-09] +84 phone rejected per FR-04 (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A1-10 PUT phone empty string (expect 400)",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "shipping_address": "HCM", "phone": ""},
            tests=['pm.test("[TC-A1-10] Empty phone rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A1-11 PUT name empty string (expect 400)",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "", "shipping_address": "HCM", "phone": "0912345678"},
            tests=['pm.test("[TC-A1-11] Empty name rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A1-12 PUT name whitespace only (expect 400)",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "   ", "shipping_address": "HCM", "phone": "0912345678"},
            tests=['pm.test("[TC-A1-12] Whitespace name rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A1-13 PUT name 1 char",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "A", "shipping_address": "HCM", "phone": "0912345678"},
            tests=['pm.test("[TC-A1-13] 1-char name accepted (200)", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A1-14 [Audited] PUT name 255 chars Unicode",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": ("Nguyễn " * 36) + "An!", "shipping_address": "HCM", "phone": "0912345678"},
            tests=['pm.test("[TC-A1-14] 255-char name handled (200)", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A1-15 [Audited] PUT name 300 chars robustness",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "A" * 300, "shipping_address": "HCM", "phone": "0912345678"},
            tests=['pm.test("[TC-A1-15] 300-char name no 500 error", () => pm.expect(pm.response.code).to.be.oneOf([200, 400]));'],
        ),
        make_item(
            "TC-A1-16 PUT shipping_address with Vietnamese & symbols",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "shipping_address": "12/3A Nguyễn Huệ, P.Bến Nghé, Q.1", "phone": "0912345678"},
            tests=['pm.test("[TC-A1-16] Unicode address accepted (200)", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A1-17 [Audited] PUT shipping_address 600 chars robustness",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "shipping_address": "X" * 600, "phone": "0912345678"},
            tests=['pm.test("[TC-A1-17] Long address no 500 error", () => pm.expect(pm.response.code).to.be.oneOf([200, 400]));'],
        ),
        make_item(
            "TC-A1-18 PUT phone numeric type instead of string (expect 400)",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "shipping_address": "HCM", "phone": 912345678},
            tests=['pm.test("[TC-A1-18] Numeric phone type rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A1-19a Persistence PUT profile",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Persistent User", "shipping_address": "789 Vo Van Tan, Q3", "phone": "0988776655"},
            tests=['pm.test("[TC-A1-19a] PUT 200", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A1-19b Persistence verify via GET",
            "GET",
            "/api/users/me",
            headers=auth_header("user1Token"),
            tests=[
                'pm.test("[TC-A1-19b] GET 200", () => pm.response.to.have.status(200));',
                'const d = pm.response.json();',
                'pm.test("[TC-A1-19b] Updated fields persisted", () => {',
                '  pm.expect(d.name).to.eql("Persistent User");',
                '  pm.expect(d.shipping_address).to.eql("789 Vo Van Tan, Q3");',
                '  pm.expect(d.phone).to.eql("0988776655");',
                '});',
            ],
        ),
        make_item(
            "TC-A1-20a [Audited] Partial PUT phone only",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"phone": "0987654321"},
            tests=['pm.test("[TC-A1-20a] Partial PUT 200 or 400", () => pm.expect(pm.response.code).to.be.oneOf([200, 400]));'],
        ),
        make_item(
            "TC-A1-20b [Audited] Verify partial PUT did not wipe name/address",
            "GET",
            "/api/users/me",
            headers=auth_header("user1Token"),
            tests=[
                'const d = pm.response.json();',
                'pm.test("[TC-A1-20b] Existing name not overwritten with null", () => pm.expect(d.name).to.be.a("string").and.not.empty);',
                'pm.test("[TC-A1-20b] Existing shipping_address not overwritten with null", () => pm.expect(d.shipping_address).to.be.a("string").and.not.empty);',
            ],
        ),
        make_item(
            "TC-A1-21a [Audited] Attempt to change email via PUT",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "email": "hacked@eshop.com", "shipping_address": "123 Le Loi", "phone": "0912345678"},
            tests=['pm.test("[TC-A1-21a] PUT handled", () => pm.expect(pm.response.code).to.be.oneOf([200, 400]));'],
        ),
        make_item(
            "TC-A1-21b [Audited] Verify email remained unchanged",
            "GET",
            "/api/users/me",
            headers=auth_header("user1Token"),
            tests=[
                'pm.test("[TC-A1-21b] Email immutable per FR-04", () => pm.expect(pm.response.json().email).to.eql("test@eshop.com"));',
            ],
        ),
        make_item(
            "TC-A1-23 Idempotent PUT (call 1)",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "shipping_address": "123 Le Loi, Q1", "phone": "0912345678"},
            tests=['pm.test("[TC-A1-23] Idempotent call 1 -> 200", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A1-23b Idempotent PUT (call 2)",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "shipping_address": "123 Le Loi, Q1", "phone": "0912345678"},
            tests=['pm.test("[TC-A1-23b] Idempotent call 2 -> 200", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A1-24 Admin updates own profile",
            "PUT",
            "/api/users/me",
            headers=json_headers("adminToken"),
            body={"name": "Admin User", "shipping_address": "Admin HQ", "phone": "0901112223"},
            tests=['pm.test("[TC-A1-24] Admin self-update 200", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A1-25 GET /api/users/me missing Authorization (SEC-02)",
            "GET",
            "/api/users/me",
            headers=[],
            tests=['pm.test("[TC-A1-25] Missing token -> 401", () => pm.response.to.have.status(401));'],
        ),
        make_item(
            "TC-A1-26 PUT /api/users/me missing Authorization (SEC-02)",
            "PUT",
            "/api/users/me",
            headers=json_headers(),
            body={"name": "No Auth", "shipping_address": "HCM", "phone": "0912345678"},
            tests=['pm.test("[TC-A1-26] Missing token -> 401", () => pm.response.to.have.status(401));'],
        ),
        make_item(
            "TC-A1-27 GET /api/users/me Authorization without Bearer prefix",
            "GET",
            "/api/users/me",
            headers=[make_header("Authorization", "{{user1Token}}")],
            tests=['pm.test("[TC-A1-27] Missing Bearer prefix -> 401", () => pm.response.to.have.status(401));'],
        ),
        make_item(
            "TC-A1-28 PUT /api/users/me invalid JWT",
            "PUT",
            "/api/users/me",
            headers=[make_header("Content-Type", "application/json"), make_header("Authorization", "Bearer invalid.jwt.token")],
            body={"name": "Bad JWT", "shipping_address": "HCM", "phone": "0912345678"},
            tests=['pm.test("[TC-A1-28] Invalid JWT -> 403", () => pm.response.to.have.status(403));'],
        ),
        make_item(
            "TC-A1-29 GET /api/users/me tampered JWT signature",
            "GET",
            "/api/users/me",
            headers=[make_header("Authorization", "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6MSwicm9sZSI6ImFkbWluIn0.tamperedSignatureXYZ")],
            tests=['pm.test("[TC-A1-29] Tampered JWT -> 403", () => pm.response.to.have.status(403));'],
        ),
        make_item(
            "TC-A1-30 Role escalation role=admin on disposable user (SEC-06)",
            "PUT",
            "/api/users/me",
            headers=json_headers("escUserToken"),
            body={"name": "Esc Tester", "shipping_address": "HCM", "phone": "0912345678", "role": "admin"},
            tests=['pm.test("[TC-A1-30] SEC-06 Must reject role=admin (400/403)", () => pm.expect(pm.response.code).to.be.oneOf([400, 403]));'],
        ),
        make_item(
            "TC-A1-EXT-01a [Extend] Role escalation persistence -> Re-login escUser",
            "POST",
            "/api/login",
            headers=json_headers(),
            body={"email": "esc_hw6@eshop.com", "password": "Esc1234!"},
            tests=[
                'pm.test("[TC-A1-EXT-01a] Re-login 200", () => pm.response.to.have.status(200));',
                'const d = pm.response.json();',
                'pm.collectionVariables.set("escNewToken", d.token);',
                'pm.test("[TC-A1-EXT-01a] SEC-06 Re-issued JWT role must remain user", () => pm.expect(d.user.role).to.eql("user"));',
            ],
        ),
        make_item(
            "TC-A1-EXT-01b [Extend] Verify escalated user blocked from admin users list",
            "GET",
            "/api/admin/users",
            headers=auth_header("escNewToken"),
            tests=['pm.test("[TC-A1-EXT-01b] SEC-03/SEC-06 Must be 403 Forbidden", () => pm.response.to.have.status(403));'],
        ),
        make_item(
            "TC-A1-31 Role escalation role=superadmin on disposable user (SEC-06)",
            "PUT",
            "/api/users/me",
            headers=json_headers("escUserToken"),
            body={"name": "Esc Tester", "shipping_address": "HCM", "phone": "0912345678", "role": "superadmin"},
            tests=['pm.test("[TC-A1-31] SEC-06 Must reject role=superadmin (400/403)", () => pm.expect(pm.response.code).to.be.oneOf([400, 403]));'],
        ),
        make_item(
            "TC-A1-32 GET /api/users/me must NOT leak password/reset_token (SEC-01)",
            "GET",
            "/api/users/me",
            headers=auth_header("user1Token"),
            tests=[
                'const d = pm.response.json();',
                'pm.test("[TC-A1-32] SEC-01 No password field", () => pm.expect(d).to.not.have.property("password"));',
                'pm.test("[TC-A1-32] SEC-01 No reset_token field", () => pm.expect(d).to.not.have.property("reset_token"));',
            ],
        ),
        make_item(
            "TC-A1-33a IDOR attempt with id=1 in PUT body",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"id": 1, "name": "IDOR Check User1", "shipping_address": "User1 Addr", "phone": "0912345678"},
            tests=['pm.test("[TC-A1-33a] PUT 200", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A1-33b Verify Admin profile was NOT modified by User 1",
            "GET",
            "/api/users/me",
            headers=auth_header("adminToken"),
            tests=['pm.test("[TC-A1-33b] Admin name untouched", () => pm.expect(pm.response.json().name).to.eql("Admin User"));'],
        ),
        make_item(
            "TC-A1-34a SQL Injection in name/shipping_address (SEC-05)",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "\'; DROP TABLE users;--", "shipping_address": "\' OR \'1\'=\'1", "phone": "0912345678"},
            tests=['pm.test("[TC-A1-34a] Parameterized query no 500", () => pm.expect(pm.response.code).to.be.oneOf([200, 400]));'],
        ),
        make_item(
            "TC-A1-34b Verify users table survived SQLi",
            "GET",
            "/api/users/me",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A1-34b] Profile still readable (200)", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A1-35 [Audited] XSS payload in name/shipping_address (SEC-04)",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "<script>alert(1)</script>", "shipping_address": "<img src=x onerror=alert(1)>", "phone": "0912345678"},
            tests=[
                'pm.test("[TC-A1-35] Response is JSON, not HTML", () => pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json"));',
                'pm.test("[TC-A1-35] No 500 error", () => pm.expect(pm.response.code).to.be.oneOf([200, 400]));',
            ],
        ),
        make_item(
            "TC-A1-36 [Audited] JSON Schema validation on GET /api/users/me",
            "GET",
            "/api/users/me",
            headers=auth_header("user1Token"),
            tests=[
                profile_schema_js.strip(),
                'pm.test("[TC-A1-36] Status 200", () => pm.response.to.have.status(200));',
                'pm.test("[TC-A1-36] Matches Profile JSON Schema", () => pm.expect(tv4.validate(pm.response.json(), profileSchema)).to.be.true);',
            ],
        ),
        make_item(
            "TC-A1-37 Schema validation on PUT /api/users/me success",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "shipping_address": "123 Le Loi", "phone": "0912345678"},
            tests=[
                'pm.test("[TC-A1-37] Status 200 & JSON Content-Type", () => {',
                '  pm.response.to.have.status(200);',
                '  pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json");',
                '});',
                'pm.test("[TC-A1-37] Has string message", () => pm.expect(pm.response.json().message).to.be.a("string"));',
            ],
        ),
        make_item(
            "TC-A1-38 Error schema validation on missing token",
            "GET",
            "/api/users/me",
            headers=[],
            tests=[
                'pm.test("[TC-A1-38] Status 401 with error string", () => {',
                '  pm.response.to.have.status(401);',
                '  pm.expect(pm.response.json().error).to.be.a("string");',
                '});',
            ],
        ),
        make_item(
            "TC-A1-39 [Audited] Empty JSON object {} on PUT /api/users/me",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={},
            tests=['pm.test("[TC-A1-39] Empty object {} rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A1-40 [Audited] Malformed raw JSON on PUT /api/users/me",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body="{name: bad_json",
            raw_body=True,
            tests=['pm.test("[TC-A1-40] Malformed JSON -> 400", () => pm.response.to.have.status(400));'],
        ),
        # Extensions API 1 (remaining)
        make_item(
            "TC-A1-EXT-02 [Extend] PUT /api/users/me empty body & no Content-Type (Express 5 crash)",
            "PUT",
            "/api/users/me",
            headers=auth_header("user1Token"),
            body="",
            raw_body=True,
            tests=[
                'pm.test("[TC-A1-EXT-02] Must return 400 JSON, not 500 TypeError", () => {',
                '  pm.expect(pm.response.code).to.eql(400);',
                '  pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json");',
                '});',
            ],
        ),
        make_item(
            "TC-A1-EXT-03 [Extend] GET /api/users/me after forgot-password leaks reset_token (SEC-01/SEC-07)",
            "GET",
            "/api/users/me",
            headers=auth_header("escUserToken"),
            tests=[
                'const d = pm.response.json();',
                'pm.test("[TC-A1-EXT-03] SEC-01/07 Must not leak active OTP reset_token", () => pm.expect(d).to.not.have.property("reset_token"));',
                'pm.test("[TC-A1-EXT-03] SEC-01 Must not leak password", () => pm.expect(d).to.not.have.property("password"));',
            ],
        ),
        make_item(
            "TC-A1-EXT-04 [Extend] Partial PUT then GET verify no null overwrite",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"phone": "0909123456"},
            tests=['pm.test("[TC-A1-EXT-04a] Partial update 200 or 400", () => pm.expect(pm.response.code).to.be.oneOf([200, 400]));'],
        ),
        make_item(
            "TC-A1-EXT-04b [Extend] Verify name/address not nulled by partial PUT",
            "GET",
            "/api/users/me",
            headers=auth_header("user1Token"),
            tests=[
                'const d = pm.response.json();',
                'pm.test("[TC-A1-EXT-04b] name must not be null", () => pm.expect(d.name).to.not.be.null);',
                'pm.test("[TC-A1-EXT-04b] shipping_address must not be null", () => pm.expect(d.shipping_address).to.not.be.null);',
            ],
        ),
        make_item(
            "TC-A1-EXT-05 [Extend] JWT alg:none unsigned token attack",
            "GET",
            "/api/users/me",
            headers=[make_header("Authorization", "Bearer eyJhbGciOiJub25lIiwidHlwIjoiSldUIn0.eyJpZCI6MSwicm9sZSI6ImFkbWluIn0.")],
            tests=['pm.test("[TC-A1-EXT-05] Unsigned alg:none JWT rejected (401/403)", () => pm.expect(pm.response.code).to.be.oneOf([401, 403]));'],
        ),
        make_item(
            "TC-A1-EXT-06a [Extend] Admin deletes delUser",
            "DELETE",
            "/api/admin/users/{{delUserId}}",
            headers=auth_header("adminToken"),
            tests=['pm.test("[TC-A1-EXT-06a] Admin delete user 200", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A1-EXT-06b [Extend] Deleted user calls GET /api/users/me with old JWT",
            "GET",
            "/api/users/me",
            headers=auth_header("delUserToken"),
            tests=[
                'pm.test("[TC-A1-EXT-06b] Deleted user must get 401/404, not empty 200", () => pm.expect(pm.response.code).to.be.oneOf([401, 404]));',
            ],
        ),
        # Restore User 1 clean profile before API 2
        make_item(
            "Cleanup-A1 Restore User 1 clean profile",
            "PUT",
            "/api/users/me",
            headers=json_headers("user1Token"),
            body={"name": "Test User", "shipping_address": "123 Le Loi, Q1, TP.HCM", "phone": "0912345678"},
            tests=['pm.test("Cleanup User 1 profile 200", () => pm.response.to.have.status(200));'],
        ),
    ]

    # -------------------------
    # FOLDER 2: API 2 — FR-11 ORDER HISTORY
    # -------------------------
    order_schema_js = """
const orderSchema = {
  type: "object",
  required: ["id", "user_id", "total_amount", "status", "shipping_address", "created_at"],
  properties: {
    id: { type: "integer" },
    user_id: { type: "integer" },
    total_amount: { type: "number", minimum: 0 },
    status: { type: "string", enum: ["pending", "confirmed", "shipping", "delivered", "canceled"] },
    shipping_address: { type: "string" },
    created_at: { type: "string" }
  }
};
"""

    api2_items = [
        make_item(
            "TC-A2-01 GET /api/orders/my-orders for User 1",
            "GET",
            "/api/orders/my-orders",
            headers=auth_header("user1Token"),
            tests=[
                'pm.test("[TC-A2-01] Status 200", () => pm.response.to.have.status(200));',
                'const arr = pm.response.json();',
                'pm.test("[TC-A2-01] Returns non-empty array", () => pm.expect(arr).to.be.an("array").and.have.lengthOf.at.least(5));',
            ],
        ),
        make_item(
            "TC-A2-02 GET /api/orders/my-orders for fresh user (empty array)",
            "GET",
            "/api/orders/my-orders",
            headers=auth_header("freshUserToken"),
            tests=[
                'pm.test("[TC-A2-02] Status 200", () => pm.response.to.have.status(200));',
                'pm.test("[TC-A2-02] Returns []", () => pm.expect(pm.response.json()).to.eql([]));',
            ],
        ),
        make_item(
            "TC-A2-03 GET /api/orders/:id own order",
            "GET",
            "/api/orders/{{u1Order5Id}}",
            headers=auth_header("user1Token"),
            tests=[
                'pm.test("[TC-A2-03] Status 200", () => pm.response.to.have.status(200));',
                'const d = pm.response.json();',
                'pm.test("[TC-A2-03] Matches requested order ID & user_id", () => {',
                '  pm.expect(String(d.id)).to.eql(pm.collectionVariables.get("u1Order5Id"));',
                '  pm.expect(String(d.user_id)).to.eql(pm.collectionVariables.get("user1Id"));',
                '});',
            ],
        ),
        make_item(
            "TC-A2-04 [Audited] GET /api/orders/1 (first created order)",
            "GET",
            "/api/orders/{{u1Order1Id}}",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-04] Order 1 readable (200)", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A2-05 [Audited] GET /api/orders/0 (below lower boundary)",
            "GET",
            "/api/orders/0",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-05] id=0 rejected (400/404)", () => pm.expect(pm.response.code).to.be.oneOf([400, 404]));'],
        ),
        make_item(
            "TC-A2-06 GET /api/orders/-1 (negative ID)",
            "GET",
            "/api/orders/-1",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-06] Negative id -> 400", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A2-07 GET /api/orders/999999 (non-existent)",
            "GET",
            "/api/orders/999999",
            headers=auth_header("user1Token"),
            tests=[
                'pm.test("[TC-A2-07] Status 404", () => pm.response.to.have.status(404));',
                'pm.test("[TC-A2-07] Error message", () => pm.expect(pm.response.json().error).to.eql("Order not found"));',
            ],
        ),
        make_item(
            "TC-A2-08 GET /api/orders/abc (non-numeric ID)",
            "GET",
            "/api/orders/abc",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-08] Alpha id -> 400", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A2-09 GET /api/orders/1.5 (float ID)",
            "GET",
            "/api/orders/1.5",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-09] Float id -> 400", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A2-10 [Audited] GET /api/orders/99999999999999999999 (integer overflow)",
            "GET",
            "/api/orders/99999999999999999999",
            headers=auth_header("user1Token"),
            tests=[
                'pm.test("[TC-A2-10] Overflow id no 500", () => pm.expect(pm.response.code).to.be.oneOf([400, 404]));',
                'pm.test("[TC-A2-10] JSON error", () => pm.expect(pm.response.json().error).to.be.a("string"));',
            ],
        ),
        make_item(
            "TC-A2-11 [Audited] GET /api/orders/my-orders?page=1&limit=2 (unsupported query ignored)",
            "GET",
            "/api/orders/my-orders?page=1&limit=2",
            headers=auth_header("user1Token"),
            tests=[
                'pm.test("[TC-A2-11] Status 200", () => pm.response.to.have.status(200));',
                'pm.test("[TC-A2-11] Returns all user1 orders (no hallucinated pagination)", () => pm.expect(pm.response.json().length).to.be.at.least(5));',
            ],
        ),
        make_item(
            "TC-A2-12 GET /api/orders/%21%40%23 (special chars)",
            "GET",
            "/api/orders/%21%40%23",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-12] Special chars id -> 400", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A2-13 Sort order newest first (ORDER BY id DESC)",
            "GET",
            "/api/orders/my-orders",
            headers=auth_header("user1Token"),
            tests=[
                'const arr = pm.response.json();',
                'pm.test("[TC-A2-13] Sorted by id descending", () => {',
                '  for (let i = 1; i < arr.length; i++) pm.expect(arr[i-1].id).to.be.above(arr[i].id);',
                '});',
            ],
        ),
        make_item(
            "TC-A2-14 View order in pending state",
            "GET",
            "/api/orders/{{u1Order5Id}}",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-14] status === pending", () => pm.expect(pm.response.json().status).to.eql("pending"));'],
        ),
        make_item(
            "TC-A2-15 View order in confirmed state",
            "GET",
            "/api/orders/{{u1Order4Id}}",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-15] status === confirmed", () => pm.expect(pm.response.json().status).to.eql("confirmed"));'],
        ),
        make_item(
            "TC-A2-16 View order in shipping state",
            "GET",
            "/api/orders/{{u1Order3Id}}",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-16] status === shipping", () => pm.expect(pm.response.json().status).to.eql("shipping"));'],
        ),
        make_item(
            "TC-A2-17 View order in delivered state",
            "GET",
            "/api/orders/{{u1Order2Id}}",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-17] status === delivered", () => pm.expect(pm.response.json().status).to.eql("delivered"));'],
        ),
        make_item(
            "TC-A2-18 View order in canceled state",
            "GET",
            "/api/orders/{{u1Order1Id}}",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-18] status === canceled", () => pm.expect(pm.response.json().status).to.eql("canceled"));'],
        ),
        make_item(
            "TC-A2-19 Isolation: User 1 my-orders has only User 1 orders",
            "GET",
            "/api/orders/my-orders",
            headers=auth_header("user1Token"),
            tests=[
                'const arr = pm.response.json();',
                'const uid = Number(pm.collectionVariables.get("user1Id"));',
                'pm.test("[TC-A2-19] Every order belongs to User 1", () => arr.forEach(o => pm.expect(o.user_id).to.eql(uid)));',
            ],
        ),
        make_item(
            "TC-A2-20 Consistency between my-orders and GET /api/orders/:id",
            "GET",
            "/api/orders/{{u1Order5Id}}",
            headers=auth_header("user1Token"),
            tests=[
                'const d = pm.response.json();',
                'pm.test("[TC-A2-20] Fields consistent", () => {',
                '  pm.expect(d.total_amount).to.eql(500000);',
                '  pm.expect(d.status).to.eql("pending");',
                '});',
            ],
        ),
        make_item(
            "TC-A2-22 [Audited] Admin my-orders only shows Admin orders",
            "GET",
            "/api/orders/my-orders",
            headers=auth_header("adminToken"),
            tests=[
                'pm.test("[TC-A2-22] Status 200", () => pm.response.to.have.status(200));',
                'const aid = Number(pm.collectionVariables.get("adminId"));',
                'pm.test("[TC-A2-22] Only admin own orders returned", () => pm.response.json().forEach(o => pm.expect(o.user_id).to.eql(aid)));',
            ],
        ),
        make_item(
            "TC-A2-23 GET /api/orders/my-orders missing Authorization (SEC-02)",
            "GET",
            "/api/orders/my-orders",
            headers=[],
            tests=['pm.test("[TC-A2-23] Missing token -> 401", () => pm.response.to.have.status(401));'],
        ),
        make_item(
            "TC-A2-24 GET /api/orders/:id missing Authorization (SEC-02)",
            "GET",
            "/api/orders/{{u1Order5Id}}",
            headers=[],
            tests=['pm.test("[TC-A2-24] SEC-02 Missing token on /orders/:id must be 401", () => pm.response.to.have.status(401));'],
        ),
        make_item(
            "TC-A2-25 GET /api/orders/my-orders invalid JWT",
            "GET",
            "/api/orders/my-orders",
            headers=[make_header("Authorization", "Bearer wrong.token.sig")],
            tests=['pm.test("[TC-A2-25] Invalid JWT -> 403", () => pm.response.to.have.status(403));'],
        ),
        make_item(
            "TC-A2-26 GET /api/orders/:id invalid JWT",
            "GET",
            "/api/orders/{{u1Order5Id}}",
            headers=[make_header("Authorization", "Bearer wrong.token.sig")],
            tests=['pm.test("[TC-A2-26] Invalid JWT on /orders/:id -> 403", () => pm.response.to.have.status(403));'],
        ),
        make_item(
            "TC-A2-27 [Audited] IDOR User 2 reads User 1 order (expect 403)",
            "GET",
            "/api/orders/{{u1Order5Id}}",
            headers=auth_header("user2Token"),
            tests=['pm.test("[TC-A2-27] IDOR blocked -> 403 Forbidden", () => pm.response.to.have.status(403));'],
        ),
        make_item(
            "TC-A2-28 Query pollution ?user_id=2 on my-orders with User 2 token",
            "GET",
            "/api/orders/my-orders?user_id={{user1Id}}",
            headers=auth_header("user2Token"),
            tests=[
                'const u2 = Number(pm.collectionVariables.get("user2Id"));',
                'pm.test("[TC-A2-28] Ignores query user_id, returns only User 2 orders", () => pm.response.json().forEach(o => pm.expect(o.user_id).to.eql(u2)));',
            ],
        ),
        make_item(
            "TC-A2-29 SQL Injection 1 OR 1=1 on /api/orders/:id (SEC-05)",
            "GET",
            "/api/orders/1%20OR%201=1",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-29] SQLi safely rejected (400/404), no 500", () => pm.expect(pm.response.code).to.be.oneOf([400, 404]));'],
        ),
        make_item(
            "TC-A2-30 SQL Injection UNION SELECT on /api/orders/:id (SEC-05)",
            "GET",
            "/api/orders/1%20UNION%20SELECT%201,2,3,4,5,6",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-30] UNION SQLi safely rejected (400/404)", () => pm.expect(pm.response.code).to.be.oneOf([400, 404]));'],
        ),
        make_item(
            "TC-A2-31a Checkout with XSS shipping_address",
            "POST",
            "/api/checkout",
            headers=json_headers("user1Token"),
            body={"total_amount": 120000, "shipping_address": "<script>alert(1)</script>"},
            tests=[
                'pm.test("[TC-A2-31a] Checkout 200", () => pm.response.to.have.status(200));',
                'pm.collectionVariables.set("xssOrderId", String(pm.response.json().orderId));',
            ],
        ),
        make_item(
            "TC-A2-31b GET XSS order returns safe JSON Content-Type (SEC-04)",
            "GET",
            "/api/orders/{{xssOrderId}}",
            headers=auth_header("user1Token"),
            tests=[
                'pm.test("[TC-A2-31b] Status 200 JSON", () => {',
                '  pm.response.to.have.status(200);',
                '  pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json");',
                '});',
            ],
        ),
        make_item(
            "TC-A2-32 [Audited] JSON Schema validation for /api/orders/my-orders",
            "GET",
            "/api/orders/my-orders",
            headers=auth_header("user1Token"),
            tests=[
                order_schema_js.strip(),
                'const arr = pm.response.json();',
                'pm.test("[TC-A2-32] Every item matches Order JSON Schema", () => {',
                '  pm.expect(arr).to.be.an("array");',
                '  arr.forEach(item => pm.expect(tv4.validate(item, orderSchema)).to.be.true);',
                '});',
            ],
        ),
        make_item(
            "TC-A2-33 [Audited] JSON Schema validation for GET /api/orders/:id",
            "GET",
            "/api/orders/{{u1Order5Id}}",
            headers=auth_header("user1Token"),
            tests=[
                order_schema_js.strip(),
                'pm.test("[TC-A2-33] Detail matches EShop Order schema (no hallucinated items)", () => pm.expect(tv4.validate(pm.response.json(), orderSchema)).to.be.true);',
            ],
        ),
        make_item(
            "TC-A2-34 Order status enum validation (FR-10)",
            "GET",
            "/api/orders/{{u1Order2Id}}",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-34] Status in FR-10 enum", () => pm.expect(pm.response.json().status).to.be.oneOf(["pending","confirmed","shipping","delivered","canceled"]));'],
        ),
        make_item(
            "TC-A2-35 Error schema on 404",
            "GET",
            "/api/orders/987654",
            headers=auth_header("user1Token"),
            tests=[
                'pm.test("[TC-A2-35] 404 with string error", () => {',
                '  pm.response.to.have.status(404);',
                '  pm.expect(pm.response.json().error).to.be.a("string");',
                '});',
            ],
        ),
        make_item(
            "TC-A2-36 Response Content-Type & SLA < 1000ms",
            "GET",
            "/api/orders/my-orders",
            headers=auth_header("user1Token"),
            tests=[
                'pm.test("[TC-A2-36] JSON Content-Type & fast response", () => {',
                '  pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json");',
                '  pm.expect(pm.response.responseTime).to.be.below(1000);',
                '});',
            ],
        ),
        make_item(
            "TC-A2-37 Trailing slash /api/orders/ missing id",
            "GET",
            "/api/orders/",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-37] Missing id -> 404", () => pm.response.to.have.status(404));'],
        ),
        make_item(
            "TC-A2-38 Wrong auth scheme Basic on /api/orders/:id",
            "GET",
            "/api/orders/{{u1Order5Id}}",
            headers=[make_header("Authorization", "Basic dGVzdDp0ZXN0")],
            tests=['pm.test("[TC-A2-38] Basic auth rejected -> 401/403", () => pm.expect(pm.response.code).to.be.oneOf([401, 403]));'],
        ),
        # Extensions API 2
        make_item(
            "TC-A2-EXT-01 [Extend] Unauthenticated sequential scraping of User 2 order",
            "GET",
            "/api/orders/{{user2OrderId}}",
            headers=[],
            tests=['pm.test("[TC-A2-EXT-01] Unauthenticated scraping blocked (401)", () => pm.response.to.have.status(401));'],
        ),
        make_item(
            "TC-A2-EXT-02 [Extend] Cross-state IDOR User 2 reads User 1 delivered order",
            "GET",
            "/api/orders/{{u1Order2Id}}",
            headers=auth_header("user2Token"),
            tests=['pm.test("[TC-A2-EXT-02] Delivered order IDOR blocked (403)", () => pm.response.to.have.status(403));'],
        ),
        make_item(
            "TC-A2-EXT-03 [Extend] Header/Query spoofing X-User-Id on /api/orders/:id",
            "GET",
            "/api/orders/{{u1Order5Id}}?user_id={{user1Id}}",
            headers=[make_header("Authorization", "Bearer {{user2Token}}"), make_header("X-User-Id", "{{user1Id}}")],
            tests=['pm.test("[TC-A2-EXT-03] Header/query user_id spoofing blocked (403)", () => pm.response.to.have.status(403));'],
        ),
        make_item(
            "TC-A2-EXT-04a [Extend] Attempt invalid transition canceled -> delivered",
            "PUT",
            "/api/admin/orders/{{u1Order1Id}}/status",
            headers=json_headers("adminToken"),
            body={"status": "delivered"},
            tests=['pm.test("[TC-A2-EXT-04a] FR-10 Final state transition rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A2-EXT-04b [Extend] Verify FR-11 history did not corrupt canceled order",
            "GET",
            "/api/orders/{{u1Order1Id}}",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-EXT-04b] Order status must remain canceled", () => pm.expect(pm.response.json().status).to.eql("canceled"));'],
        ),
        make_item(
            "TC-A2-EXT-05 [Extend] URL-encoded path traversal in :id",
            "GET",
            "/api/orders/1%2F..%2Fmy-orders",
            headers=auth_header("user1Token"),
            tests=['pm.test("[TC-A2-EXT-05] Path traversal rejected cleanly (400/404)", () => pm.expect(pm.response.code).to.be.oneOf([400, 404]));'],
        ),
        make_item(
            "TC-A2-EXT-06 [Extend] Deleted user calls my-orders with old JWT",
            "GET",
            "/api/orders/my-orders",
            headers=auth_header("delUserToken"),
            tests=['pm.test("[TC-A2-EXT-06] Deleted user token returns 401 or empty array", () => pm.expect(pm.response.code).to.be.oneOf([401, 404]));'],
        ),
    ]

    # -------------------------
    # FOLDER 3: API 3 — FR-16 IMPORT PRODUCTS
    # -------------------------
    import_schema_js = """
const importSuccessSchema = {
  type: "object",
  required: ["message", "inserted", "errors"],
  properties: {
    message: { type: "string" },
    inserted: { type: "integer" },
    errors: { type: "array", items: { type: "string" } }
  }
};
"""

    api3_items = [
        make_item(
            "TC-A3-01 Import 1 valid product",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "Chuột Logitech HW6", "price": 450000, "description": "Không dây", "imageUrl": "https://placehold.co/300", "category_id": 3}]},
            tests=[
                'pm.test("[TC-A3-01] Status 200 & inserted=1", () => {',
                '  pm.response.to.have.status(200);',
                '  const d = pm.response.json();',
                '  pm.expect(d.inserted).to.eql(1);',
                '  pm.expect(d.errors).to.eql([]);',
                '});',
            ],
        ),
        make_item(
            "TC-A3-02 Import 3 valid products across categories",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [
                {"name": "Batch SP 1", "price": 100000, "description": "D1", "imageUrl": "", "category_id": 1},
                {"name": "Batch SP 2", "price": 200000, "description": "D2", "imageUrl": "", "category_id": 2},
                {"name": "Batch SP 3", "price": 300000, "description": "D3", "imageUrl": "", "category_id": 3},
            ]},
            tests=['pm.test("[TC-A3-02] Status 200 & inserted=3", () => { pm.response.to.have.status(200); pm.expect(pm.response.json().inserted).to.eql(3); });'],
        ),
        make_item(
            "TC-A3-03 [Audited] Import product missing category_id (FR-15 requires category)",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "Cáp USB-C NoCat", "price": 90000}]},
            tests=['pm.test("[TC-A3-03] Missing required category_id -> 400", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-04 [Audited] Multipart form-data rejected (API expects JSON Array)",
            "POST",
            "/api/admin/import-products",
            headers=auth_header("adminToken"),
            body={"_mode": "formdata", "formdata": [{"key": "file", "value": "name,price\nTest,1000", "type": "text"}]},
            tests=['pm.test("[TC-A3-04] Multipart rejected (400/415), not 500", () => pm.expect(pm.response.code).to.be.oneOf([400, 415]));'],
        ),
        make_item(
            "TC-A3-05 Empty products array []",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": []},
            tests=[
                'pm.test("[TC-A3-05] Empty array -> 400", () => pm.response.to.have.status(400));',
                'pm.test("[TC-A3-05] Error string", () => pm.expect(pm.response.json().error).to.be.a("string"));',
            ],
        ),
        make_item(
            "TC-A3-06 Missing products key {}",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={},
            tests=['pm.test("[TC-A3-06] Missing products key -> 400", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-07 products is string instead of array",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": "not-an-array"},
            tests=['pm.test("[TC-A3-07] Non-array products -> 400", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-08 Lower boundary name length = 1",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "X", "price": 1000, "category_id": 1}]},
            tests=['pm.test("[TC-A3-08] 1-char name accepted (200)", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A3-09 Upper boundary name length = 255",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "A" * 255, "price": 1000, "category_id": 1}]},
            tests=['pm.test("[TC-A3-09] 255-char name accepted (200)", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A3-10 [Audited] Boundary price = 0 (must fail per FR-15/16 > 0)",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "Quà tặng 0đ", "price": 0, "category_id": 3}]},
            tests=['pm.test("[TC-A3-10] price=0 rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-11 Lower positive boundary price = 1",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "Tem dán 1đ", "price": 1, "category_id": 3}]},
            tests=['pm.test("[TC-A3-11] price=1 accepted (200)", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A3-12 Negative price = -50000 (must fail)",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "SP Giá Âm", "price": -50000, "category_id": 1}]},
            tests=['pm.test("[TC-A3-12] Negative price rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-13 Name > 255 chars (256 chars, must fail)",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "B" * 256, "price": 10000, "category_id": 1}]},
            tests=['pm.test("[TC-A3-13] 256-char name rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-14 Empty product name",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "", "price": 10000, "category_id": 1}]},
            tests=[
                'pm.test("[TC-A3-14] Empty name rejected (400)", () => pm.response.to.have.status(400));',
                'pm.test("[TC-A3-14] inserted === 0", () => pm.expect(pm.response.json().inserted).to.eql(0));',
            ],
        ),
        make_item(
            "TC-A3-15 Whitespace-only product name",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "   ", "price": 10000, "category_id": 1}]},
            tests=['pm.test("[TC-A3-15] Whitespace name rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-16 Non-numeric price string",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "SP Lỗi Giá", "price": "muoi nghin", "category_id": 1}]},
            tests=['pm.test("[TC-A3-16] Non-numeric price rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-17 Missing price field",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "SP Thiếu Giá", "category_id": 1}]},
            tests=['pm.test("[TC-A3-17] Missing price rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-18 Non-existent category_id = 99999",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "SP Sai Danh Mục", "price": 50000, "category_id": 99999}]},
            tests=['pm.test("[TC-A3-18] Invalid category_id rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-19 RFC 4180 parsed commas and quotes in name/description",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "Laptop \"Pro\", Gen 2", "price": 20000000, "description": "Mạnh mẽ, nhẹ, bền", "category_id": 2}]},
            tests=['pm.test("[TC-A3-19] Quoted/comma product imported (200)", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A3-20a [Audited] Atomic rollback: Row 1 valid, Row 2 empty name",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "RollbackCheck_TC20", "price": 10000, "category_id": 1}, {"name": "", "price": 20000, "category_id": 1}]},
            tests=[
                'pm.test("[TC-A3-20a] Must return 400 and inserted=0", () => {',
                '  pm.response.to.have.status(400);',
                '  pm.expect(pm.response.json().inserted).to.eql(0);',
                '});',
            ],
        ),
        make_item(
            "TC-A3-20b [Audited] Verify Row 1 rolled back in DB via GET /api/products",
            "GET",
            "/api/products?search=RollbackCheck_TC20",
            headers=[],
            tests=['pm.test("[TC-A3-20b] Row 1 must NOT exist in DB", () => pm.expect(pm.response.json()).to.eql([]));'],
        ),
        make_item(
            "TC-A3-21 [Audited] All-or-nothing rollback (Row 1 valid, Row 2 price<0, Row 3 valid)",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [
                {"name": "Rollback21_Row1", "price": 10000, "category_id": 1},
                {"name": "Rollback21_Row2", "price": -100, "category_id": 1},
                {"name": "Rollback21_Row3", "price": 30000, "category_id": 1},
            ]},
            tests=[
                'pm.test("[TC-A3-21] Must rollback entire batch (400, inserted=0)", () => {',
                '  pm.response.to.have.status(400);',
                '  pm.expect(pm.response.json().inserted).to.eql(0);',
                '});',
            ],
        ),
        make_item(
            "TC-A3-22a E2E Import product then verify via GET /api/products",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "E2E_Keychron_HW6", "price": 3500000, "description": "E2E verified", "category_id": 3}]},
            tests=['pm.test("[TC-A3-22a] Import 200", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A3-22b E2E Search imported product",
            "GET",
            "/api/products?search=E2E_Keychron_HW6",
            headers=[],
            tests=[
                'pm.test("[TC-A3-22b] Imported product appears in GET", () => {',
                '  const rows = pm.response.json();',
                '  pm.expect(rows.length).to.eql(1);',
                '  pm.expect(rows[0].price).to.eql(3500000);',
                '});',
            ],
        ),
        make_item(
            "TC-A3-23 [Audited] Duplicate name import allowed consistently",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "DupName_HW6", "price": 50000, "category_id": 1}, {"name": "DupName_HW6", "price": 50000, "category_id": 1}]},
            tests=['pm.test("[TC-A3-23] 200 OK inserted=2", () => { pm.response.to.have.status(200); pm.expect(pm.response.json().inserted).to.eql(2); });'],
        ),
        make_item(
            "TC-A3-24 Batch of 20 valid products",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": f"Batch20_Item_{i}", "price": 10000 + i * 1000, "category_id": (i % 3) + 1} for i in range(1, 21)]},
            tests=['pm.test("[TC-A3-24] 200 OK inserted=20", () => { pm.response.to.have.status(200); pm.expect(pm.response.json().inserted).to.eql(20); });'],
        ),
        make_item(
            "TC-A3-25 Missing Authorization header (SEC-02)",
            "POST",
            "/api/admin/import-products",
            headers=json_headers(),
            body={"products": [{"name": "NoAuth SP", "price": 10000, "category_id": 1}]},
            tests=['pm.test("[TC-A3-25] Missing token -> 401", () => pm.response.to.have.status(401));'],
        ),
        make_item(
            "TC-A3-26 Invalid JWT token (SEC-02)",
            "POST",
            "/api/admin/import-products",
            headers=[make_header("Content-Type", "application/json"), make_header("Authorization", "Bearer fake.jwt.token")],
            body={"products": [{"name": "FakeJWT SP", "price": 10000, "category_id": 1}]},
            tests=['pm.test("[TC-A3-26] Invalid JWT -> 403", () => pm.response.to.have.status(403));'],
        ),
        make_item(
            "TC-A3-27 Normal user role=user blocked from Admin import (SEC-03)",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("user1Token"),
            body={"products": [{"name": "UserRBAC_Bypass_SP", "price": 10000, "category_id": 1}]},
            tests=['pm.test("[TC-A3-27] SEC-03 Non-admin must be 403 Forbidden", () => pm.response.to.have.status(403));'],
        ),
        make_item(
            "TC-A3-28 Wrong auth scheme Basic",
            "POST",
            "/api/admin/import-products",
            headers=[make_header("Content-Type", "application/json"), make_header("Authorization", "Basic YWRtaW46YWRtaW4=")],
            body={"products": [{"name": "BasicAuth SP", "price": 10000, "category_id": 1}]},
            tests=['pm.test("[TC-A3-28] Basic auth rejected (401/403)", () => pm.expect(pm.response.code).to.be.oneOf([401, 403]));'],
        ),
        make_item(
            "TC-A3-29a [Audited] SQL Injection in product name/description (SEC-05)",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "SQLi'; DROP TABLE products;--", "price": 10000, "description": "' OR 1=1 --", "category_id": 1}]},
            tests=['pm.test("[TC-A3-29a] Parameterized insert no 500", () => pm.expect(pm.response.code).to.be.oneOf([200, 400]));'],
        ),
        make_item(
            "TC-A3-29b [Audited] Verify products table survived SQLi",
            "GET",
            "/api/products",
            headers=[],
            tests=['pm.test("[TC-A3-29b] Products table intact (>= 5 items)", () => pm.expect(pm.response.json().length).to.be.at.least(5));'],
        ),
        make_item(
            "TC-A3-30 [Audited] XSS & javascript: imageUrl",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "<script>alert(1)</script>", "price": 10000, "imageUrl": "javascript:alert(1)", "category_id": 1}]},
            tests=[
                'pm.test("[TC-A3-30] Returns JSON, not HTML", () => pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json"));',
                'pm.test("[TC-A3-30] No 500 error", () => pm.expect(pm.response.code).to.be.oneOf([200, 400]));',
            ],
        ),
        make_item(
            "TC-A3-31 Normal user + forged X-Role: admin header",
            "POST",
            "/api/admin/import-products",
            headers=[make_header("Content-Type", "application/json"), make_header("Authorization", "Bearer {{user1Token}}"), make_header("X-Role", "admin")],
            body={"products": [{"name": "ForgedHeader SP", "price": 10000, "category_id": 1}]},
            tests=['pm.test("[TC-A3-31] SEC-03 Forged header still 403 Forbidden", () => pm.response.to.have.status(403));'],
        ),
        make_item(
            "TC-A3-32 [Audited] JSON Schema validation on import success",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "SchemaValid_SP", "price": 99000, "category_id": 1}]},
            tests=[
                import_schema_js.strip(),
                'pm.test("[TC-A3-32] Status 200", () => pm.response.to.have.status(200));',
                'pm.test("[TC-A3-32] Matches ImportSuccess JSON Schema", () => pm.expect(tv4.validate(pm.response.json(), importSuccessSchema)).to.be.true);',
            ],
        ),
        make_item(
            "TC-A3-33 Error schema on empty products []",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": []},
            tests=['pm.test("[TC-A3-33] 400 with error string", () => { pm.response.to.have.status(400); pm.expect(pm.response.json().error).to.be.a("string"); });'],
        ),
        make_item(
            "TC-A3-34 Content-Type header validation",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "HeaderCheck_SP", "price": 50000, "category_id": 1}]},
            tests=['pm.test("[TC-A3-34] Content-Type is application/json", () => pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json"));'],
        ),
        make_item(
            "TC-A3-35 Array containing null element [null]",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [None]},
            tests=['pm.test("[TC-A3-35] Null row rejected (400), no 500", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-36 [Audited] Decimal positive price 10000.5",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "DecimalPrice_SP", "price": 10000.5, "category_id": 1}]},
            tests=['pm.test("[TC-A3-36] Decimal positive price no 500", () => pm.expect(pm.response.code).to.be.oneOf([200, 400]));'],
        ),
        make_item(
            "TC-A3-37 Negative category_id = -1",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "NegCat_SP", "price": 10000, "category_id": -1}]},
            tests=['pm.test("[TC-A3-37] Negative category_id rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-38 Malformed JSON payload",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body='{"products": [',
            raw_body=True,
            tests=['pm.test("[TC-A3-38] Malformed JSON -> 400", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-39 Unicode & emoji in product name",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "Ốp lưng iPhone 15 ✨", "price": 150000, "category_id": 3}]},
            tests=['pm.test("[TC-A3-39] Unicode emoji imported (200)", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "TC-A3-40a [Audited] Atomic rollback: Row 1 valid, Row 2 negative price",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "RollbackCheck_TC40", "price": 10000, "category_id": 1}, {"name": "BadPrice40", "price": -100, "category_id": 1}]},
            tests=['pm.test("[TC-A3-40a] Must return 400 & inserted=0", () => { pm.response.to.have.status(400); pm.expect(pm.response.json().inserted).to.eql(0); });'],
        ),
        make_item(
            "TC-A3-40b [Audited] Verify Row 1 rolled back in DB",
            "GET",
            "/api/products?search=RollbackCheck_TC40",
            headers=[],
            tests=['pm.test("[TC-A3-40b] Row 1 must NOT exist in DB", () => pm.expect(pm.response.json()).to.eql([]));'],
        ),
        # Extensions API 3
        make_item(
            "TC-A3-EXT-01a [Extend] Probe atomic rollback in SQLite (Row 1 valid, Row 2 missing name)",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "ProbeRollback_HW6", "price": 120000, "category_id": 1}, {"name": "", "price": 50000, "category_id": 1}]},
            tests=['pm.test("[TC-A3-EXT-01a] Mixed batch rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-EXT-01b [Extend] Verify ProbeRollback_HW6 was rolled back from DB",
            "GET",
            "/api/products?search=ProbeRollback_HW6",
            headers=[],
            tests=['pm.test("[TC-A3-EXT-01b] ProbeRollback_HW6 must NOT persist in DB", () => pm.expect(pm.response.json()).to.eql([]));'],
        ),
        make_item(
            "TC-A3-EXT-02 [Extend] Empty body & no Content-Type (Express 5 crash)",
            "POST",
            "/api/admin/import-products",
            headers=auth_header("adminToken"),
            body="",
            raw_body=True,
            tests=[
                'pm.test("[TC-A3-EXT-02] Must return 400 JSON, not 500 TypeError", () => {',
                '  pm.expect(pm.response.code).to.eql(400);',
                '  pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json");',
                '});',
            ],
        ),
        make_item(
            "TC-A3-EXT-03 [Extend] JS falsy category_id=0 must be rejected, not coerced to 1",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "CatZero_HW6", "price": 25000, "category_id": 0}]},
            tests=['pm.test("[TC-A3-EXT-03] category_id=0 rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-EXT-04a [Extend] SQLi DELETE FROM products in import",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "Test\'); DELETE FROM products;--", "price": 10000, "category_id": 1}]},
            tests=['pm.test("[TC-A3-EXT-04a] No 500 error", () => pm.expect(pm.response.code).to.be.oneOf([200, 400]));'],
        ),
        make_item(
            "TC-A3-EXT-04b [Extend] Verify products table survived DELETE SQLi",
            "GET",
            "/api/products",
            headers=[],
            tests=['pm.test("[TC-A3-EXT-04b] Products survived (>= 5 rows)", () => pm.expect(pm.response.json().length).to.be.at.least(5));'],
        ),
        make_item(
            "TC-A3-EXT-05 [Extend] Boolean price=true type confusion",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [{"name": "BoolPrice_HW6", "price": True, "category_id": 1}]},
            tests=['pm.test("[TC-A3-EXT-05] Boolean price rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-EXT-06a [Extend] Multi-row late failure (Rows 1-3 valid, Row 4 price=-999)",
            "POST",
            "/api/admin/import-products",
            headers=json_headers("adminToken"),
            body={"products": [
                {"name": "BatchLate_1", "price": 10000, "category_id": 1},
                {"name": "BatchLate_2", "price": 20000, "category_id": 2},
                {"name": "BatchLate_3", "price": 30000, "category_id": 3},
                {"name": "BatchLate_4_Bad", "price": -999, "category_id": 1},
            ]},
            tests=['pm.test("[TC-A3-EXT-06a] Late failure batch rejected (400)", () => pm.response.to.have.status(400));'],
        ),
        make_item(
            "TC-A3-EXT-06b [Extend] Verify none of BatchLate_1..3 persisted",
            "GET",
            "/api/products?search=BatchLate_",
            headers=[],
            tests=['pm.test("[TC-A3-EXT-06b] All 3 earlier rows rolled back", () => pm.expect(pm.response.json()).to.eql([]));'],
        ),
    ]

    collection = {
        "info": {
            "_postman_id": "a1b2c3d4-0000-4444-8888-231200580000",
            "name": "EShop HW06 API Testing Suite (FR-04, FR-11, FR-16)",
            "description": "Comprehensive Postman collection for HW06 covering Setup, API 1 (FR-04), API 2 (FR-11), and API 3 (FR-16). Pre-request script injects X-Student-Id: 23120058 on every request.",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "variable": [
            {"key": "studentId", "value": "23120058"},
            {"key": "baseUrl", "value": "http://localhost:3000"},
        ],
        "event": [make_prerequest_event(collection_prereq)],
        "item": [
            {"name": "0. Setup & Test Fixtures", "item": setup_items},
            {"name": "1. API 1 — FR-04 Personal Profile (/api/users/me)", "item": api1_items},
            {"name": "2. API 2 — FR-11 Order History (/api/orders/*)", "item": api2_items},
            {"name": "3. API 3 — FR-16 Import Products (/api/admin/import-products)", "item": api3_items},
        ],
    }
    return collection


def build_data_driven_collection():
    collection_prereq = [
        'const sid = pm.environment.get("studentId") || "23120058";',
        'pm.request.headers.upsert({ key: "X-Student-Id", value: sid });',
    ]
    login_item = make_item(
        "DD-00 Admin Login (once per iteration if needed)",
        "POST",
        "/api/login",
        headers=json_headers(),
        body={"email": "{{adminEmail}}", "password": "{{adminPassword}}"},
        tests=[
            'pm.test("Admin login 200", () => pm.response.to.have.status(200));',
            'pm.collectionVariables.set("adminToken", pm.response.json().token);',
        ],
    )
    import_dd_item = make_item(
        "DD-01 Import Product Row from CSV",
        "POST",
        "/api/admin/import-products",
        headers=json_headers("adminToken"),
        prerequest=[
            'const rawPrice = pm.iterationData.get("price");',
            'const parsedPrice = rawPrice === "" ? null : Number(rawPrice);',
            'const parsedCat = Number(pm.iterationData.get("category_id"));',
            'const payload = { products: [{ name: pm.iterationData.get("name"), price: parsedPrice, description: pm.iterationData.get("description"), imageUrl: pm.iterationData.get("imageUrl"), category_id: parsedCat }] };',
            'pm.variables.set("ddPayload", JSON.stringify(payload));',
        ],
        body="{{ddPayload}}",
        raw_body=True,
        tests=[
            'const cid = pm.iterationData.get("caseId");',
            'const expected = Number(pm.iterationData.get("expectedStatus"));',
            'pm.test(`[${cid}] Expected HTTP ${expected}`, () => pm.response.to.have.status(expected));',
        ],
    )
    return {
        "info": {
            "_postman_id": "a1b2c3d4-0001-4444-8888-231200580001",
            "name": "EShop HW06 Data-Driven Suite (CSV)",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "variable": [{"key": "studentId", "value": "23120058"}],
        "event": [make_prerequest_event(collection_prereq)],
        "item": [login_item, import_dd_item],
    }


def build_mock_collection():
    return {
        "info": {
            "_postman_id": "a1b2c3d4-0002-4444-8888-231200580002",
            "name": "EShop HW06 Mock Server Collection",
            "description": "Saved request/response examples for Postman Mock Server simulation of spec-compliant FR-04, FR-11, and FR-16.",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "item": [
            {
                "name": "Mock GET /api/users/me (Spec-Compliant SEC-01)",
                "request": {
                    "method": "GET",
                    "header": [make_header("Authorization", "Bearer {{userToken}}"), make_header("X-Student-Id", "23120058")],
                    "url": {"raw": "{{mockUrl}}/api/users/me", "host": ["{{mockUrl}}"], "path": ["api", "users", "me"]},
                },
                "response": [
                    {
                        "name": "200 OK Spec Profile",
                        "status": "OK",
                        "code": 200,
                        "header": [make_header("Content-Type", "application/json")],
                        "body": json.dumps({"id": 2, "name": "Test User", "email": "test@eshop.com", "role": "user", "shipping_address": "123 Le Loi", "phone": "0912345678"}, indent=2),
                    }
                ],
            },
            {
                "name": "Mock GET /api/orders/1 (IDOR 403 Example)",
                "request": {
                    "method": "GET",
                    "header": [make_header("Authorization", "Bearer {{user2Token}}"), make_header("X-Student-Id", "23120058")],
                    "url": {"raw": "{{mockUrl}}/api/orders/1", "host": ["{{mockUrl}}"], "path": ["api", "orders", "1"]},
                },
                "response": [
                    {
                        "name": "403 Forbidden IDOR",
                        "status": "Forbidden",
                        "code": 403,
                        "header": [make_header("Content-Type", "application/json")],
                        "body": json.dumps({"error": "Forbidden: You can only view your own orders"}, indent=2),
                    }
                ],
            },
            {
                "name": "Mock POST /api/admin/import-products (Atomic Rollback 400)",
                "request": {
                    "method": "POST",
                    "header": [make_header("Authorization", "Bearer {{adminToken}}"), make_header("X-Student-Id", "23120058")],
                    "url": {"raw": "{{mockUrl}}/api/admin/import-products", "host": ["{{mockUrl}}"], "path": ["api", "admin", "import-products"]},
                },
                "response": [
                    {
                        "name": "400 Atomic Rollback",
                        "status": "Bad Request",
                        "code": 400,
                        "header": [make_header("Content-Type", "application/json")],
                        "body": json.dumps({"message": "Import thất bại — đã rollback toàn bộ 2 dòng", "inserted": 0, "errors": ["Hàng 3: Giá phải là số dương (> 0)"]}, indent=2),
                    }
                ],
            },
        ],
    }


def main():
    (POSTMAN_DIR / "eshop-hw06-api-tests.postman_collection.json").write_text(
        json.dumps(build_main_collection(), indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (POSTMAN_DIR / "eshop-data-driven.postman_collection.json").write_text(
        json.dumps(build_data_driven_collection(), indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (POSTMAN_DIR / "eshop-mock.postman_collection.json").write_text(
        json.dumps(build_mock_collection(), indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("Generated Postman collections successfully.")


if __name__ == "__main__":
    main()
