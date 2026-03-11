from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from openai import OpenAI

from response_generator import ResponseGenerator
from stance_generator import StanceGenerator
from summary_generator import SummaryGenerator
from .errors import InvalidSessionTransitionError

MAX_GENERATION_HISTORY_LINES = 24
MAX_SUMMARY_TRANSCRIPT_LINES = 120


def _tail_history(lines: List[str], max_lines: int) -> str:
    if not lines:
        return "No previous rounds."
    if len(lines) <= max_lines:
        return "\n".join(lines)
    hidden = len(lines) - max_lines
    tail = "\n".join(lines[-max_lines:])
    return f"[{hidden} earlier lines omitted]\n{tail}"


def message_count(turns: List[Dict[str, Any]]) -> int:
    count = 0
    for turn in turns:
        if turn.get("ai_a", "").strip():
            count += 1
        if turn.get("ai_b", "").strip():
            count += 1
    return count


@dataclass
class LiveDebateSession:
    session_id: str
    question: str
    lang: str
    memory_mode: str
    model: str
    resolved: Dict[str, str]
    client: OpenAI
    temperature: float | None = None
    stance_a: str = ""
    stance_b: str = ""
    transcript_lines: List[str] = field(default_factory=list)
    memory_a: List[str] = field(default_factory=list)
    memory_b: List[str] = field(default_factory=list)
    turns: List[Dict[str, Any]] = field(default_factory=list)
    current_round: int = 1
    next_speaker: str = "A"
    ended: bool = False
    summary: str = ""

    def __post_init__(self) -> None:
        self.stance_generator = StanceGenerator(client=self.client, model=self.model, lang=self.lang)
        self.response_generator = ResponseGenerator(
            client=self.client,
            model=self.model,
            lang=self.lang,
            temperature=self.temperature,
        )
        self.summary_generator = SummaryGenerator(client=self.client, model=self.model, lang=self.lang)

    def initialize(self, status: List[str]) -> None:
        status.append("Generating opposing stances...")
        self.stance_a, self.stance_b = self.stance_generator.generate_stances(self.question)

    def _get_or_create_turn(self, round_index: int) -> Dict[str, Any]:
        if len(self.turns) < round_index:
            self.turns.append({"round_index": round_index, "ai_a": "", "ai_b": ""})
        return self.turns[round_index - 1]

    def _history_for_a(self) -> str:
        if self.memory_mode == "dual":
            return _tail_history(self.memory_a, MAX_GENERATION_HISTORY_LINES)
        return _tail_history(self.transcript_lines, MAX_GENERATION_HISTORY_LINES)

    def _history_for_b(self) -> str:
        if self.memory_mode == "dual":
            return _tail_history(self.memory_b, MAX_GENERATION_HISTORY_LINES)
        return _tail_history(self.transcript_lines, MAX_GENERATION_HISTORY_LINES)

    def step(self, status: List[str]) -> Optional[Dict[str, str]]:
        if self.ended:
            raise InvalidSessionTransitionError("Debate has ended. Start a new debate or generate summary.")

        round_index = self.current_round
        turn = self._get_or_create_turn(round_index)

        if self.next_speaker == "A":
            status.append(f"Generating round {round_index} - AI-A...")
            ai_a = self.response_generator.generate_reply(
                speaker_name="AI-A",
                speaker_stance=self.stance_a,
                opponent_name="AI-B",
                opponent_stance=self.stance_b,
                question=self.question,
                history_text=self._history_for_a(),
                round_index=round_index,
            )
            turn["ai_a"] = ai_a
            self.transcript_lines.append(f"Round {round_index} | AI-A: {ai_a}")
            if self.memory_mode == "dual":
                self.memory_a.append(f"Round {round_index} | You (AI-A): {ai_a}")
                self.memory_b.append(f"Round {round_index} | Opponent (AI-A): {ai_a}")
            self.next_speaker = "B"
            return {"round_index": round_index, "speaker": "AI-A", "text": ai_a}

        status.append(f"Generating round {round_index} - AI-B...")
        ai_b = self.response_generator.generate_reply(
            speaker_name="AI-B",
            speaker_stance=self.stance_b,
            opponent_name="AI-A",
            opponent_stance=self.stance_a,
            question=self.question,
            history_text=self._history_for_b(),
            round_index=round_index,
        )
        turn["ai_b"] = ai_b
        self.transcript_lines.append(f"Round {round_index} | AI-B: {ai_b}")
        if self.memory_mode == "dual":
            self.memory_b.append(f"Round {round_index} | You (AI-B): {ai_b}")
            self.memory_a.append(f"Round {round_index} | Opponent (AI-B): {ai_b}")
        self.current_round += 1
        self.next_speaker = "A"
        return {"round_index": round_index, "speaker": "AI-B", "text": ai_b}

    def end(self, status: List[str]) -> None:
        if self.ended:
            return
        self.ended = True
        status.append("Debate ended by user.")

    def generate_summary(self, status: List[str]) -> str:
        if not self.ended:
            raise InvalidSessionTransitionError("End debate first, then generate summary.")
        if self.summary:
            return self.summary

        status.append("Generating summary...")
        transcript_for_summary = _tail_history(self.transcript_lines, MAX_SUMMARY_TRANSCRIPT_LINES)
        self.summary = self.summary_generator.summarize(
            question=self.question,
            stance_a=self.stance_a,
            stance_b=self.stance_b,
            transcript_lines=transcript_for_summary.split("\n"),
        )
        return self.summary

    def to_result(self) -> Dict[str, object]:
        turns: List[Dict[str, str]] = []
        for turn in self.turns:
            turns.append(
                {
                    "round_index": int(turn.get("round_index", 0)),
                    "ai_a": turn.get("ai_a", ""),
                    "ai_b": turn.get("ai_b", ""),
                }
            )

        return {
            "question": self.question,
            "stance_a": self.stance_a,
            "stance_b": self.stance_b,
            "memory_mode": self.memory_mode,
            "turns": turns,
            "transcript_lines": self.transcript_lines,
            "summary": self.summary,
            "done": self.ended,
            "ended": self.ended,
            "next_speaker": f"AI-{self.next_speaker}",
            "total_rounds": len(turns),
            "message_count": message_count(turns),
        }
