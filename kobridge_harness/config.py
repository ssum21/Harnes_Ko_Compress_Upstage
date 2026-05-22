from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class UpstageConfig:
    api_key: str | None
    base_url: str
    chat_model: str
    document_digitization_url: str

    @classmethod
    def from_env(cls) -> "UpstageConfig":
        return cls(
            api_key=os.getenv("UPSTAGE_API_KEY"),
            base_url=os.getenv("UPSTAGE_BASE_URL", "https://api.upstage.ai/v1").rstrip("/"),
            chat_model=os.getenv("UPSTAGE_CHAT_MODEL", "solar-pro3"),
            document_digitization_url=os.getenv(
                "UPSTAGE_DOCUMENT_DIGITIZATION_URL",
                "https://api.upstage.ai/v1/document-digitization",
            ),
        )

    def require_key(self) -> str:
        if not self.api_key:
            raise RuntimeError(
                "UPSTAGE_API_KEY is not set. Set it in your shell or run the command with --offline."
            )
        return self.api_key
