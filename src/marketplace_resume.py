"""Parse a seller document and index the resulting fields for order handoff."""

from __future__ import annotations

import hashlib
import json
import os
import time
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"Infrai request rejected: {code}")
        self.code = code
        self.detail = detail
        self.status = status


@dataclass(frozen=True)
class SellerDocument:
    seller_id: str
    pdf: str


@dataclass(frozen=True)
class ParsedSeller:
    seller_id: str
    fields: dict[str, Any]
    indexed: bool


class InfraiClient:
    def __init__(self, api_key: str, base_url: str = "https://api.infrai.cc/v1"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    def _request(self, method: str, path: str, body: dict[str, Any]) -> dict[str, Any]:
        payload = json.dumps(body).encode("utf-8")
        for attempt in range(4):
            request = Request(
                self.base_url + path.removeprefix("/v1"),
                data=payload,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                method=method,
            )
            try:
                with urlopen(request, timeout=30) as response:
                    status = response.status
                    raw = response.read()
            except HTTPError as error:
                status = error.code
                raw = error.read()
            except URLError as error:
                if attempt == 3:
                    raise RuntimeError(f"transport error: {error.reason}") from error
                time.sleep(2**attempt)
                continue

            envelope = json.loads(raw.decode("utf-8"))
            if status == 429:
                time.sleep(2**attempt)
                continue
            if not envelope.get("ok"):
                detail = envelope.get("error", {})
                raise InfraiError(detail.get("code", "REQUEST_REJECTED"), detail, status)
            return envelope
        raise RuntimeError("request retry budget exhausted")

    def parse_pdf(self, pdf: str) -> dict[str, Any]:
        return self._request("POST", "/v1/pdf/parse", {"pdf": pdf})["data"]

    def index_fields(self, collection: str, fields: dict[str, Any]) -> None:
        text = json.dumps(fields, sort_keys=True, separators=(",", ":"))
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        embedding = [round((byte / 255) * 2 - 1, 6) for byte in digest[:16]]
        vector = {"id": hashlib.sha256(text.encode("utf-8")).hexdigest(), "embedding": embedding, "metadata": fields}
        self._request("POST", "/v1/vector/upsert", {"collection": collection, "vectors": [vector]})


def parse_and_index(document: SellerDocument, client: InfraiClient, collection: str = "marketplace-sellers") -> ParsedSeller:
    fields = client.parse_pdf(document.pdf)
    client.index_fields(collection, fields)
    return ParsedSeller(document.seller_id, fields, True)


def client_from_environment() -> InfraiClient:
    key = os.environ.get("INFRAI_API_KEY")
    if not key:
        raise RuntimeError("Set INFRAI_API_KEY before calling Infrai.")
    return InfraiClient(key)
