"""
Pseudocode / Reference Design for EShop AI-Driven API Test Generator (HW06 - Bloom G9.5)
Student: Vu Hoang Long (23120058)
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any


@dataclass
class EndpointSpec:
    fr_id: str
    method: str
    path: str
    auth_required: bool
    admin_only: bool
    parameters: List[Dict[str, Any]]
    business_rules: List[str]
    security_rules: List[str]
    response_schema: Dict[str, Any]


@dataclass
class TestCase:
    tc_id: str
    category: str  # Domain/BVA, State/Flow, Security, Schema
    method: str
    path: str
    headers: Dict[str, str]
    body: Any
    expected_status: List[int]
    assertions: List[str]
    follow_up_verify: str = ""
    audit_status: str = "PENDING_HUMAN_REVIEW"


class EShopApiTestGenerator:
    def __init__(self, llm_client, student_id: str = "23120058"):
        self.llm = llm_client
        self.student_id = student_id

    # Stage 1: Parse API Specification + SRS into structured EndpointSpec
    def parse_specification(self, api_spec_md: str, srs_md: str, target_fr: str) -> EndpointSpec:
        parsed_api = self._extract_endpoint_contract(api_spec_md, target_fr)
        rules = self._extract_fr_and_sec_rules(srs_md, target_fr)
        return EndpointSpec(
            fr_id=target_fr,
            method=parsed_api["method"],
            path=parsed_api["path"],
            auth_required=rules["auth_required"],
            admin_only=rules["admin_only"],
            parameters=parsed_api["parameters"],
            business_rules=rules["business_rules"],
            security_rules=rules["security_rules"],
            response_schema=parsed_api["response_schema"],
        )

    # Stage 2: Guided Multi-Pass Generation (never one generic prompt)
    def generate_test_cases(self, spec: EndpointSpec) -> List[TestCase]:
        cases: List[TestCase] = []

        # Pass A: Equivalence Partitioning & Boundary Value Analysis per parameter
        for param in spec.parameters:
            prompt_a = self._build_domain_prompt(spec, param)
            cases.extend(self.llm.generate_structured_cases(prompt_a, category="Domain/BVA"))

        # Pass B: State Transitions, Atomicity & Cross-Request Consistency
        prompt_b = self._build_state_flow_prompt(spec)
        cases.extend(self.llm.generate_structured_cases(prompt_b, category="State/Flow"))

        # Pass C: Security (SEC-01..SEC-07, IDOR, RBAC, SQLi, XSS) & JSON Schema
        prompt_c = self._build_security_schema_prompt(spec)
        cases.extend(self.llm.generate_structured_cases(prompt_c, category="Security/Schema"))

        return self._deduplicate(cases)

    # Stage 3: Automated Spec-Consistency Pre-Audit (flags likely hallucinations for human)
    def pre_audit_against_spec(self, cases: List[TestCase], spec: EndpointSpec) -> List[TestCase]:
        known_param_names = {p["name"] for p in spec.parameters}
        for tc in cases:
            flags = []
            # Flag hallucinated query/body fields not in spec (e.g. pagination, items[])
            if isinstance(tc.body, dict):
                unknown = set(tc.body.keys()) - known_param_names
                if unknown and "Security" not in tc.category:
                    flags.append(f"CHECK_UNKNOWN_FIELDS:{sorted(unknown)}")
            # Flag write/rollback tests missing a read-back verification step
            if tc.method in ("POST", "PUT", "DELETE") and "rollback" in tc.tc_id.lower() and not tc.follow_up_verify:
                flags.append("MISSING_DB_READBACK_PROBE")
            tc.audit_status = "NEEDS_REVIEW:" + ",".join(flags) if flags else "READY_FOR_HUMAN_AUDIT"
        return cases

    # Stage 4: Export Postman Collection v2.1 with mandatory X-Student-Id pre-request script
    def export_postman_collection(self, cases: List[TestCase], spec: EndpointSpec) -> Dict[str, Any]:
        pre_request_script = [
            f'pm.request.headers.upsert({{ key: "X-Student-Id", value: "{self.student_id}" }});',
            'console.log("X-Student-Id:", pm.request.headers.get("X-Student-Id"));',
        ]
        items = [self._to_postman_item(tc) for tc in cases]
        return {
            "info": {
                "name": f"EShop {spec.fr_id} Auto-Generated Suite",
                "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
            },
            "event": [{"listen": "prerequest", "script": {"type": "text/javascript", "exec": pre_request_script}}],
            "item": items,
        }

    # --- Helper stubs for pseudocode completeness ---
    def _extract_endpoint_contract(self, api_spec_md: str, target_fr: str) -> Dict[str, Any]: ...
    def _extract_fr_and_sec_rules(self, srs_md: str, target_fr: str) -> Dict[str, Any]: ...
    def _build_domain_prompt(self, spec: EndpointSpec, param: Dict[str, Any]) -> str: ...
    def _build_state_flow_prompt(self, spec: EndpointSpec) -> str: ...
    def _build_security_schema_prompt(self, spec: EndpointSpec) -> str: ...
    def _deduplicate(self, cases: List[TestCase]) -> List[TestCase]: ...
    def _to_postman_item(self, tc: TestCase) -> Dict[str, Any]: ...


# End-to-End Orchestration:
# spec = generator.parse_specification(api_spec_md, srs_md, "FR-16")
# raw_cases = generator.generate_test_cases(spec)            # >= 35 cases across 3 passes
# pre_audited = generator.pre_audit_against_spec(raw_cases, spec)
# final_cases = human_review_and_extend(pre_audited)         # Human adds >= 5 missed cases
# collection = generator.export_postman_collection(final_cases, spec)
# run_newman_and_file_bugs(collection)
