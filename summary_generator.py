from __future__ import annotations

from typing import List

from openai import OpenAI

from openai_utils import create_text_response


class SummaryGenerator:
    def __init__(self, client: OpenAI, model: str, lang: str = "en") -> None:
        self.client = client
        self.model = model
        self.lang = lang

    def summarize(
        self,
        question: str,
        stance_a: str,
        stance_b: str,
        transcript_lines: List[str],
    ) -> str:
        transcript = "\n".join(transcript_lines)
        output_lang = "Simplified Chinese" if self.lang == "zh" else "English"
        system_prompt = "Summarize debate controversy without picking a winner."
        user_prompt = (
            f"Question: {question}\n"
            f"Stance A: {stance_a}\n"
            f"Stance B: {stance_b}\n\n"
            "Debate transcript:\n"
            f"{transcript}\n\n"
            "Return markdown with four sections:\n"
            "1) Major Disputes\n"
            "2) Strongest Arguments From Each Side\n"
            "3) Open Questions\n"
            "4) Tension Score (1-10) with one-line rationale\n"
            f"Write in {output_lang}."
        )

        text = create_text_response(
            client=self.client,
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            retries=3,
            max_output_tokens=1200,
            min_chars=160 if self.lang == "zh" else 280,
            auto_continue=True,
        )
        return text or "No summary generated."
