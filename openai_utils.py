from __future__ import annotations

import time
from typing import Any, Dict, List, Optional, Tuple

from openai import OpenAI


def _client_base_url(client: OpenAI) -> str:
    base_url = getattr(client, "base_url", "")
    return str(base_url).lower() if base_url else ""


def _should_use_chat_completions(client: OpenAI, model: str) -> bool:
    base_url = _client_base_url(client)
    if "generativelanguage.googleapis.com" in base_url:
        return True
    return model.lower().startswith("gemini-")


def _extract_chat_text(content: Any) -> str:
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        chunks: List[str] = []
        for item in content:
            # openai-python may return typed objects or plain dicts
            if hasattr(item, "type") and getattr(item, "type", None) == "text":
                text = getattr(item, "text", "")
                if isinstance(text, str) and text.strip():
                    chunks.append(text.strip())
                continue
            if isinstance(item, dict) and item.get("type") == "text":
                text = item.get("text", "")
                if isinstance(text, str) and text.strip():
                    chunks.append(text.strip())
        return "\n".join(chunks).strip()
    return ""


def _looks_incomplete(text: str) -> bool:
    if not text:
        return True
    tail = text.rstrip()
    if not tail:
        return True
    # If the answer ends with an opening quote/bracket or dangling punctuation,
    # it is likely cut off mid-sentence.
    incomplete_tail = {"(", "[", "{", "\"", "'", "“", "‘", "（", "【", "《", "：", ":"}
    return tail[-1] in incomplete_tail


def _create_once(
    client: OpenAI,
    model: str,
    messages: List[Dict[str, str]],
    *,
    use_chat: bool,
    temperature: Optional[float],
    max_output_tokens: Optional[int],
) -> Tuple[str, str]:
    if use_chat:
        payload: Dict[str, Any] = {"model": model, "messages": messages}
        if temperature is not None:
            payload["temperature"] = temperature
        base_url = _client_base_url(client)
        is_gemini_endpoint = "generativelanguage.googleapis.com" in base_url
        # Gemini's OpenAI-compatible endpoint may reject token-limit fields.
        if max_output_tokens is not None and not is_gemini_endpoint:
            payload["max_tokens"] = max_output_tokens
        response = client.chat.completions.create(**payload)
        choice = response.choices[0] if response.choices else None
        finish_reason = str(choice.finish_reason) if choice and choice.finish_reason else ""
        text = _extract_chat_text(choice.message.content) if choice else ""
        return text, finish_reason

    payload = {"model": model, "input": messages}
    if temperature is not None:
        payload["temperature"] = temperature
    if max_output_tokens is not None:
        payload["max_output_tokens"] = max_output_tokens
    response = client.responses.create(**payload)
    return (response.output_text or "").strip(), ""


def create_text_response(
    client: OpenAI,
    model: str,
    messages: List[Dict[str, str]],
    *,
    retries: int = 3,
    temperature: Optional[float] = None,
    max_output_tokens: Optional[int] = None,
    min_chars: int = 0,
    auto_continue: bool = False,
) -> str:
    last_error: Exception | None = None
    use_chat = _should_use_chat_completions(client, model)

    for attempt in range(retries):
        try:
            text, finish_reason = _create_once(
                client=client,
                model=model,
                messages=messages,
                use_chat=use_chat,
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            )

            if text:
                too_short = min_chars > 0 and len(text) < min_chars
                likely_cut = _looks_incomplete(text) or finish_reason == "length"
                if auto_continue and (too_short or likely_cut):
                    continuation_messages = [
                        *messages,
                        {"role": "assistant", "content": text},
                        {
                            "role": "user",
                            "content": (
                                "Continue from where you stopped. "
                                "Output only the continuation text."
                            ),
                        },
                    ]
                    cont_text, _ = _create_once(
                        client=client,
                        model=model,
                        messages=continuation_messages,
                        use_chat=use_chat,
                        temperature=temperature,
                        max_output_tokens=max_output_tokens,
                    )
                    if cont_text:
                        joiner = "" if text.endswith((" ", "\n")) else " "
                        text = f"{text}{joiner}{cont_text}".strip()
                return text
        except Exception as exc:  # noqa: BLE001
            last_error = exc
        if attempt < retries - 1:
            time.sleep(0.8 * (2**attempt))

    if last_error is not None:
        raise RuntimeError(f"OpenAI request failed after {retries} attempts: {last_error}") from last_error
    raise RuntimeError("OpenAI returned empty response text after retries.")
