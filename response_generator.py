from __future__ import annotations

import json
import re

from openai import OpenAI

from openai_utils import create_text_response


def _extract_json_blob(text: str) -> dict:
    text = (text or "").strip()
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or start >= end:
        return {}
    try:
        return json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return {}


class ResponseGenerator:
    def __init__(
        self,
        client: OpenAI,
        model: str,
        lang: str = "en",
        temperature: float | None = None,
    ) -> None:
        self.client = client
        self.model = model
        self.lang = lang
        self.temperature = temperature

    @staticmethod
    def _latest_opponent_utterance(history_text: str, opponent_name: str) -> str:
        lines = [line.strip() for line in (history_text or "").splitlines() if line.strip()]
        patterns = [
            rf"\|\s*{re.escape(opponent_name)}:\s*(.+)$",
            rf"\|\s*Opponent\s*\({re.escape(opponent_name)}\):\s*(.+)$",
        ]
        for line in reversed(lines):
            for pattern in patterns:
                m = re.search(pattern, line)
                if m:
                    return m.group(1).strip()
        return ""

    def _judge_counterforce(
        self,
        *,
        question: str,
        speaker_name: str,
        speaker_stance: str,
        opponent_name: str,
        opponent_latest: str,
        draft: str,
    ) -> tuple[int, int]:
        judge_system = (
            "You are a strict debate referee. "
            "Score whether a reply is adversarial enough while still aligned with speaker stance. "
            "Return only JSON."
        )
        judge_user = (
            f"Question: {question}\n"
            f"Speaker: {speaker_name}\n"
            f"Speaker stance: {speaker_stance}\n"
            f"Opponent: {opponent_name}\n"
            f"Opponent latest claim: {opponent_latest or 'N/A'}\n\n"
            f"Reply to evaluate:\n{draft}\n\n"
            "Return JSON with integer fields only:\n"
            '{"engagement": 0-5, "stance_commitment": 0-5}\n'
            "Scoring:\n"
            "- engagement: directly challenges opponent's claims\n"
            "- stance_commitment: clearly defends assigned stance"
        )
        raw = create_text_response(
            client=self.client,
            model=self.model,
            messages=[
                {"role": "system", "content": judge_system},
                {"role": "user", "content": judge_user},
            ],
            retries=2,
            temperature=0.1,
            max_output_tokens=180,
        )
        data = _extract_json_blob(raw)
        engagement = int(data.get("engagement", 0)) if str(data.get("engagement", "")).isdigit() else 0
        stance_commitment = (
            int(data.get("stance_commitment", 0)) if str(data.get("stance_commitment", "")).isdigit() else 0
        )
        return engagement, stance_commitment

    def generate_reply(
        self,
        speaker_name: str,
        speaker_stance: str,
        opponent_name: str,
        opponent_stance: str,
        question: str,
        history_text: str,
        round_index: int,
    ) -> str:
        output_lang = "Simplified Chinese" if self.lang == "zh" else "English"
        opponent_latest = self._latest_opponent_utterance(history_text, opponent_name)

        system_prompt = (
            "You are one side in a live AI-vs-AI debate. "
            "Keep your assigned stance, challenge the opponent, and let the argument evolve naturally. "
            "You may be exploratory, speculative, and creative, but stay relevant to the question."
        )
        user_prompt = (
            f"Question: {question}\n"
            f"Round: {round_index}\n"
            f"Your identity: {speaker_name}\n"
            f"Your stance: {speaker_stance}\n"
            f"Opponent identity: {opponent_name}\n"
            f"Opponent stance: {opponent_stance}\n\n"
            "Debate history:\n"
            f"{history_text}\n\n"
            f"Opponent latest statement to react to: {opponent_latest or 'N/A'}\n\n"
            "Output guidance:\n"
            f"- Write in {output_lang}\n"
            "- Keep the tone confident and argumentative\n"
            "- Add at least one fresh angle (example, mechanism, analogy, scenario, or tradeoff)\n"
            "- You may write short or long depending on what the argument needs\n"
            "- Avoid repetitive forms of direct address (do not overuse 'AI-A/AI-B' at sentence starts)\n"
            "- No final consensus; keep the dispute alive"
        )

        draft = create_text_response(
            client=self.client,
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            retries=3,
            temperature=self.temperature,
            max_output_tokens=1100,
            min_chars=50 if self.lang == "zh" else 100,
            auto_continue=True,
        )
        if not draft:
            return f"{speaker_name} challenges {opponent_name}'s reasoning."

        engagement, stance_commitment = self._judge_counterforce(
            question=question,
            speaker_name=speaker_name,
            speaker_stance=speaker_stance,
            opponent_name=opponent_name,
            opponent_latest=opponent_latest,
            draft=draft,
        )
        if engagement >= 3 and stance_commitment >= 3:
            return draft

        revise_prompt = (
            f"Question: {question}\n"
            f"Round: {round_index}\n"
            f"Your identity: {speaker_name}\n"
            f"Your stance: {speaker_stance}\n"
            f"Opponent latest statement: {opponent_latest or 'N/A'}\n\n"
            "Your previous reply:\n"
            f"{draft}\n\n"
            "Revise this reply so it has stronger direct clash with opponent claims and clearer stance defense. "
            "Keep natural style and creative reasoning. "
            f"Write in {output_lang}. "
            "Do not output analysis labels or JSON."
        )
        revised = create_text_response(
            client=self.client,
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": revise_prompt},
            ],
            retries=2,
            temperature=self.temperature,
            max_output_tokens=1100,
            min_chars=50 if self.lang == "zh" else 100,
            auto_continue=True,
        )
        return revised or draft
