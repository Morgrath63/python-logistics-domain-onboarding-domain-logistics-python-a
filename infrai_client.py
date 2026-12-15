import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    # The copied call idiom is infrai.email.send; this class keeps that boundary typed.
    def __init__(self, key: str | None = None, opener: Any = urllib.request.urlopen):
        self.key = key or os.environ.get("INFRAI_API_KEY")
        if not self.key:
            raise ValueError("INFRAI_API_KEY is required")
        self.base_url = "https://api.infrai.cc"
        self.opener = opener

    def request(self, method: str, path: str, payload: dict[str, Any] | None = None,
                query: dict[str, str] | None = None, request_key: str | None = None) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        if query:
            url += "?" + urllib.parse.urlencode(query)
        headers = {"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"}
        if request_key:
            headers["Idempotency-Key"] = request_key
        body = json.dumps(payload).encode() if payload is not None else None
        for attempt in range(4):
            response_headers: Any = {}
            try:
                response = self.opener(urllib.request.Request(url, data=body, headers=headers, method=method))
                status = getattr(response, "status", 200)
                response_headers = getattr(response, "headers", {})
                raw = response.read()
            except urllib.error.HTTPError as error:
                status = error.code
                response_headers = error.headers
                raw = error.read()
            except urllib.error.URLError as error:
                raise RuntimeError(f"transport error: {error.reason}") from error
            envelope = json.loads(raw.decode())
            if status == 429 and attempt < 3:
                delay = float(response_headers.get("Retry-After", 2 ** attempt))
                time.sleep(delay)
                continue
            if not envelope.get("ok"):
                error = envelope.get("error") or {"code": "REQUEST_REJECTED"}
                raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, status)
            if status >= 500:
                raise RuntimeError(f"service response: HTTP {status}")
            if status == 429 and attempt < 3:
                delay = float(response_headers.get("Retry-After", 2 ** attempt))
                time.sleep(delay)
                continue
            return envelope
        raise RuntimeError("request retry budget exhausted")

    def send(self, to: str, subject: str, body: str, request_key: str) -> dict[str, Any]:
        return self.request("POST", "/v1/email/send", {"to": to, "subject": subject, "body": body}, request_key=request_key)

    def verify_domain(self, domain: str) -> dict[str, Any]:
        return self.request("POST", "/v1/dns/domain/verify", {"domain": domain})

    def upsert_record(self, zone_id: str, record_type: str, name: str, content: str, request_key: str) -> dict[str, Any]:
        return self.request("PUT", "/v1/dns/record/upsert", {
            "zone_id": zone_id, "record_type": record_type, "name": name, "content": content
        }, request_key=request_key)

    def verify_email_domain(self, domain: str) -> dict[str, Any]:
        return self.request("POST", "/v1/email/domain/verify", {"domain": domain})
