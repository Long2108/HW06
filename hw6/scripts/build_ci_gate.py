import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "postman" / "eshop-ci-gate.postman_collection.json"


def make_item(name, method, path, headers, body=None, tests=None):
    url_parts = [p for p in path.split("?")[0].split("/") if p]
    url_obj = {"raw": f"{{{{baseUrl}}}}{path}", "host": ["{{baseUrl}}"], "path": url_parts}
    if "?" in path:
        k, v = path.split("?", 1)[1].split("=", 1)
        url_obj["query"] = [{"key": k, "value": v}]
    req = {"method": method, "header": headers, "url": url_obj}
    if body is not None:
        req["body"] = {"mode": "raw", "raw": json.dumps(body, ensure_ascii=False), "options": {"raw": {"language": "json"}}}
    return {
        "name": name,
        "request": req,
        "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": tests or []}}],
    }


def build_gate(include_failing_case: bool):
    h_json = [{"key": "Content-Type", "value": "application/json", "type": "text"}]
    h_user = [{"key": "Content-Type", "value": "application/json", "type": "text"}, {"key": "Authorization", "value": "Bearer {{userToken}}", "type": "text"}]
    h_admin = [{"key": "Content-Type", "value": "application/json", "type": "text"}, {"key": "Authorization", "value": "Bearer {{adminToken}}", "type": "text"}]

    items = [
        make_item(
            "CI-01 Login Admin", "POST", "/api/login", h_json,
            {"email": "{{adminEmail}}", "password": "{{adminPassword}}"},
            ['pm.test("Admin login 200", () => pm.response.to.have.status(200));', 'pm.collectionVariables.set("adminToken", pm.response.json().token);'],
        ),
        make_item(
            "CI-02 Login User", "POST", "/api/login", h_json,
            {"email": "{{userEmail}}", "password": "{{userPassword}}"},
            ['pm.test("User login 200", () => pm.response.to.have.status(200));', 'pm.collectionVariables.set("userToken", pm.response.json().token);'],
        ),
        make_item(
            "CI-03 [FR-04] GET /api/users/me valid token", "GET", "/api/users/me", h_user, None,
            ['pm.test("FR-04 GET profile 200", () => pm.response.to.have.status(200));', 'pm.test("Email matches", () => pm.expect(pm.response.json().email).to.eql("test@eshop.com"));'],
        ),
        make_item(
            "CI-04 [FR-04] PUT /api/users/me valid 10-digit phone", "PUT", "/api/users/me", h_user,
            {"name": "Test User", "shipping_address": "123 Le Loi, Q1", "phone": "0912345678"},
            ['pm.test("FR-04 PUT profile 200", () => pm.response.to.have.status(200));'],
        ),
        make_item(
            "CI-05 [FR-04] GET /api/users/me missing token -> 401", "GET", "/api/users/me", [], None,
            ['pm.test("FR-04 Missing token 401", () => pm.response.to.have.status(401));'],
        ),
        make_item(
            "CI-06 [FR-11] Create sample order via checkout", "POST", "/api/checkout", h_user,
            {"total_amount": 250000, "shipping_address": "CI Test Addr"},
            ['pm.test("Checkout 200", () => pm.response.to.have.status(200));', 'pm.collectionVariables.set("ciOrderId", String(pm.response.json().orderId));'],
        ),
        make_item(
            "CI-07 [FR-11] GET /api/orders/my-orders returns own order", "GET", "/api/orders/my-orders", h_user, None,
            ['pm.test("FR-11 my-orders 200", () => pm.response.to.have.status(200));', 'pm.test("Has >=1 order", () => pm.expect(pm.response.json().length).to.be.at.least(1));'],
        ),
        make_item(
            "CI-08 [FR-11] GET /api/orders/999999 -> 404", "GET", "/api/orders/999999", h_user, None,
            ['pm.test("FR-11 Non-existent order 404", () => pm.response.to.have.status(404));'],
        ),
        make_item(
            "CI-09 [FR-16] POST /api/admin/import-products valid batch", "POST", "/api/admin/import-products", h_admin,
            {"products": [{"name": "CI_Verified_Product", "price": 150000, "description": "CI", "imageUrl": "", "category_id": 1}]},
            ['pm.test("FR-16 Valid import 200 & inserted=1", () => { pm.response.to.have.status(200); pm.expect(pm.response.json().inserted).to.eql(1); });'],
        ),
        make_item(
            "CI-10 [FR-16] GET /api/products verifies imported item", "GET", "/api/products?search=CI_Verified_Product", [], None,
            ['pm.test("Imported item visible in GET /api/products", () => pm.expect(pm.response.json().length).to.eql(1));'],
        ),
        make_item(
            "CI-11 [FR-16] Empty products array -> 400", "POST", "/api/admin/import-products", h_admin,
            {"products": []},
            ['pm.test("FR-16 Empty array 400", () => pm.response.to.have.status(400));'],
        ),
    ]

    if include_failing_case:
        items.append(
            make_item(
                "CI-12 [FR-04 / SEC-06] Reject role=admin escalation in PUT /api/users/me",
                "PUT", "/api/users/me", h_user,
                {"name": "Test User", "shipping_address": "123 Le Loi", "phone": "0912345678", "role": "admin"},
                ['pm.test("[SEC-06] Must reject role=admin with 400 or 403", () => pm.expect(pm.response.code).to.be.oneOf([400, 403]));'],
            )
        )

    col = {
        "info": {
            "_postman_id": "a1b2c3d4-9999-4444-8888-231200589999",
            "name": "EShop HW06 CI Regression Gate",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "variable": [{"key": "studentId", "value": "23120058"}],
        "event": [
            {
                "listen": "prerequest",
                "script": {
                    "type": "text/javascript",
                    "exec": ['pm.request.headers.upsert({ key: "X-Student-Id", value: pm.environment.get("studentId") || "23120058" });'],
                },
            }
        ],
        "item": items,
    }
    OUT.write_text(json.dumps(col, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "pass"
    build_gate(include_failing_case=(mode == "fail"))
    print(f"Generated CI gate collection in mode={mode}")
