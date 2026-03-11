from __future__ import annotations

import json
from typing import Tuple

from openai import OpenAI

from openai_utils import create_text_response


def _extract_json_blob(text: str) -> dict:
    text = text.strip()
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or start >= end:
        return {}
    try:
        return json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return {}


class StanceGenerator:
    def __init__(self, client: OpenAI, model: str, lang: str = "en") -> None:
        self.client = client
        self.model = model
        self.lang = lang

    def generate_stances(self, question: str) -> Tuple[str, str]:
        output_lang = "Simplified Chinese" if self.lang == "zh" else "English"
        system_prompt = (
            "You generate debate stances. "
            "Given one question, output exactly two strongly opposing stances. "
            "Return strict JSON with keys: stance_a, stance_b."
        )
        user_prompt = (
            f"Question: {question}\n"
            "Constraints:\n"
            "- stance_a and stance_b must directly conflict\n"
            "- each stance must be one sentence\n"
            "- avoid neutral wording\n"
            f"- write in {output_lang}"
        )

        output_text = create_text_response(
            client=self.client,
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_output_tokens=260,
            retries=3,
        )
        data = _extract_json_blob(output_text)

        stance_a = data.get("stance_a", "").strip()
        stance_b = data.get("stance_b", "").strip()

        if not stance_a:
            stance_a = f"\u652f\u6301\uff1a{question}" if self.lang == "zh" else f"Yes: {question}"
        if not stance_b:
            stance_b = f"\u53cd\u5bf9\uff1a{question}" if self.lang == "zh" else f"No: {question}"
        return stance_a, stance_b
