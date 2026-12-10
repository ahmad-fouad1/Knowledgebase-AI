from __future__ import annotations

import json
import os
from typing import Any


class LLMConfigurationError(RuntimeError):
    pass


class GroqClient:
    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.model = model or os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
        self._client = None

    @property
    def client(self):
        if not self.api_key:
            raise LLMConfigurationError("GROQ_API_KEY is not configured. Copy .env.example to .env and add your key.")
        if self._client is None:
            try:
                from groq import Groq
            except ImportError as exc:
                raise LLMConfigurationError("The groq package is not installed. Run: pip install -r requirements.txt") from exc
            self._client = Groq(api_key=self.api_key)
        return self._client

    def chat_text(self, messages: list[dict[str, str]], temperature: float = 0.1) -> tuple[str, dict[str, Any]]:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
        )
        usage = getattr(response, "usage", None)
        usage_dict = {
            "prompt_tokens": getattr(usage, "prompt_tokens", 0) if usage else 0,
            "completion_tokens": getattr(usage, "completion_tokens", 0) if usage else 0,
            "total_tokens": getattr(usage, "total_tokens", 0) if usage else 0,
        }
        return response.choices[0].message.content or "", usage_dict

    def chat_json(self, messages: list[dict[str, str]], schema: dict[str, Any], temperature: float = 0.0) -> tuple[dict[str, Any], dict[str, Any]]:
        last_error: Exception | None = None
        for attempt in range(3):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature,
                    response_format={
                        "type": "json_schema",
                        "json_schema": {
                            "name": "agent_output",
                            "strict": True,
                            "schema": schema,
                        },
                    },
                )
                content = response.choices[0].message.content or "{}"
                parsed = json.loads(content)
                usage = getattr(response, "usage", None)
                return parsed, {
                    "prompt_tokens": getattr(usage, "prompt_tokens", 0) if usage else 0,
                    "completion_tokens": getattr(usage, "completion_tokens", 0) if usage else 0,
                    "total_tokens": getattr(usage, "total_tokens", 0) if usage else 0,
                }
            except Exception as exc:
                last_error = exc
                if attempt == 2:
                    break
        raise RuntimeError(f"Groq structured response failed after 3 attempts: {last_error}")
