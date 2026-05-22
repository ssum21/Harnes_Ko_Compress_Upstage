from __future__ import annotations

import json
import mimetypes
import uuid
from pathlib import Path
from typing import Any
from urllib import request
from urllib.error import HTTPError

from .config import UpstageConfig


class UpstageClient:
    def __init__(self, config: UpstageConfig | None = None) -> None:
        self.config = config or UpstageConfig.from_env()

    def chat(self, system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
        api_key = self.config.require_key()
        payload = {
            "model": self.config.chat_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "stream": False,
        }
        url = f"{self.config.base_url}/chat/completions"
        data = json.dumps(payload).encode("utf-8")
        req = request.Request(
            url,
            data=data,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        raw = _open_json(req)
        try:
            return raw["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(f"Unexpected Upstage chat response: {raw}") from exc

    def document_parse(self, file_path: str | Path, ocr: str = "auto") -> dict[str, Any]:
        api_key = self.config.require_key()
        path = Path(file_path)
        fields = {
            "ocr": ocr,
            "model": "document-parse",
            "base64_encoding": "[]",
        }
        body, content_type = _multipart_body(path, fields)
        req = request.Request(
            self.config.document_digitization_url,
            data=body,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": content_type,
            },
            method="POST",
        )
        return _open_json(req)


def _open_json(req: request.Request) -> dict[str, Any]:
    try:
        with request.urlopen(req, timeout=90) as resp:
            payload = resp.read().decode("utf-8")
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Upstage API error {exc.code}: {body}") from exc
    return json.loads(payload)


def _multipart_body(path: Path, fields: dict[str, str]) -> tuple[bytes, str]:
    boundary = f"----kobridge-{uuid.uuid4().hex}"
    chunks: list[bytes] = []

    for name, value in fields.items():
        chunks.extend(
            [
                f"--{boundary}\r\n".encode("utf-8"),
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8"),
                value.encode("utf-8"),
                b"\r\n",
            ]
        )

    mime_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    chunks.extend(
        [
            f"--{boundary}\r\n".encode("utf-8"),
            f'Content-Disposition: form-data; name="document"; filename="{path.name}"\r\n'.encode("utf-8"),
            f"Content-Type: {mime_type}\r\n\r\n".encode("utf-8"),
            path.read_bytes(),
            b"\r\n",
            f"--{boundary}--\r\n".encode("utf-8"),
        ]
    )
    return b"".join(chunks), f"multipart/form-data; boundary={boundary}"


def extract_document_text(response: dict[str, Any]) -> str:
    """Extract markdown/text from several known Document Parse response shapes."""

    preferred_keys = {"markdown", "text", "html", "content"}
    candidates: list[str] = []

    def walk(value: Any) -> None:
        if isinstance(value, dict):
            for key, item in value.items():
                if key in preferred_keys and isinstance(item, str):
                    candidates.append(item)
                else:
                    walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)

    walk(response)
    candidates = [candidate for candidate in candidates if candidate.strip()]
    if not candidates:
        return json.dumps(response, ensure_ascii=False, indent=2)
    return max(candidates, key=len)
