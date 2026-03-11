from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List

from openai import OpenAI

from response_generator import ResponseGenerator
from stance_generator import StanceGenerator
from summary_generator import SummaryGenerator


@dataclass
class DebateTurn:
    round_index: int
    ai_a: str
    ai_b: str


StatusHandler = Callable[[str], None]


class DebateEngine:
    def __init__(
        self,
        client: OpenAI,
        model: str,
        rounds: int = 4,
        lang: str = "en",
        temperature: float | None = None,
        memory_mode: str = "dual",
    ) -> None:
        if memory_mode not in {"single", "dual"}:
            raise ValueError("memory_mode must be 'single' or 'dual'")
        self.client = client
        self.model = model
        self.rounds = rounds
        self.lang = lang
        self.memory_mode = memory_mode
        self.stance_generator = StanceGenerator(client=client, model=model, lang=lang)
        self.response_generator = ResponseGenerator(
            client=client,
            model=model,
            lang=lang,
            temperature=temperature,
        )
        self.summary_generator = SummaryGenerator(client=client, model=model, lang=lang)

    def run(
        self,
        question: str,
        *,
        include_summary: bool = True,
        status_handler: StatusHandler | None = None,
    ) -> Dict[str, object]:
        if status_handler:
            status_handler("Generating opposing stances...")
        stance_a, stance_b = self.stance_generator.generate_stances(question)

        turns: List[DebateTurn] = []
        transcript_lines: List[str] = []
        memory_a: List[str] = []
        memory_b: List[str] = []

        for round_index in range(1, self.rounds + 1):
            if status_handler:
                status_handler(f"Generating round {round_index}/{self.rounds}...")
            if self.memory_mode == "dual":
                history_for_a = "\n".join(memory_a) if memory_a else "No previous rounds."
            else:
                history_for_a = "\n".join(transcript_lines) if transcript_lines else "No previous rounds."
            ai_a = self.response_generator.generate_reply(
                speaker_name="AI-A",
                speaker_stance=stance_a,
                opponent_name="AI-B",
                opponent_stance=stance_b,
                question=question,
                history_text=history_for_a,
                round_index=round_index,
            )
            transcript_lines.append(f"Round {round_index} | AI-A: {ai_a}")
            if self.memory_mode == "dual":
                memory_a.append(f"Round {round_index} | You (AI-A): {ai_a}")
                memory_b.append(f"Round {round_index} | Opponent (AI-A): {ai_a}")

            if self.memory_mode == "dual":
                history_for_b = "\n".join(memory_b) if memory_b else "No previous rounds."
            else:
                history_for_b = "\n".join(transcript_lines)
            ai_b = self.response_generator.generate_reply(
                speaker_name="AI-B",
                speaker_stance=stance_b,
                opponent_name="AI-A",
                opponent_stance=stance_a,
                question=question,
                history_text=history_for_b,
                round_index=round_index,
            )
            transcript_lines.append(f"Round {round_index} | AI-B: {ai_b}")
            if self.memory_mode == "dual":
                memory_b.append(f"Round {round_index} | You (AI-B): {ai_b}")
                memory_a.append(f"Round {round_index} | Opponent (AI-B): {ai_b}")

            turns.append(DebateTurn(round_index=round_index, ai_a=ai_a, ai_b=ai_b))

        summary = ""
        if include_summary:
            if status_handler:
                status_handler("Generating summary...")
            summary = self.summary_generator.summarize(
                question=question,
                stance_a=stance_a,
                stance_b=stance_b,
                transcript_lines=transcript_lines,
            )

        return {
            "question": question,
            "stance_a": stance_a,
            "stance_b": stance_b,
            "memory_mode": self.memory_mode,
            "turns": turns,
            "transcript_lines": transcript_lines,
            "summary": summary,
        }
