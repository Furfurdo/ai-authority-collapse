from __future__ import annotations

import uuid
from typing import Any, Dict, List

from openai import OpenAI

from app.domain.errors import SessionNotFoundError
from app.domain.session import LiveDebateSession
from app.infra.repo.base import SessionRepository


def result_to_markdown(result: Dict[str, Any], lang: str) -> str:
    is_zh = lang == "zh"
    q_label = "问题" if is_zh else "Question"
    stances_label = "自动生成立场" if is_zh else "Generated stances"
    summary_label = "辩论总结" if is_zh else "Debate Summary"
    memory_label = "记忆模式" if is_zh else "Memory mode"

    lines: List[str] = []
    lines.append(f"# {q_label}: {result['question']}")
    lines.append("")
    lines.append(f"- {memory_label}: `{result.get('memory_mode', 'dual')}`")
    lines.append("")
    lines.append(f"## {stances_label}")
    lines.append(f"- AI-A: {result['stance_a']}")
    lines.append(f"- AI-B: {result['stance_b']}")
    lines.append("")
    for turn in result.get("turns", []):
        lines.append(f"## Round {turn['round_index']}")
        if turn.get("ai_a"):
            lines.append(f"**AI-A**: {turn['ai_a']}")
            lines.append("")
        if turn.get("ai_b"):
            lines.append(f"**AI-B**: {turn['ai_b']}")
            lines.append("")
    if result.get("summary"):
        lines.append(f"## {summary_label}")
        lines.append(result["summary"])
        lines.append("")
    return "\n".join(lines)


class SessionService:
    def __init__(self, repository: SessionRepository) -> None:
        self.repository = repository

    def _create_client(self, api_key: str, base_url: str) -> OpenAI:
        kwargs: Dict[str, Any] = {"api_key": api_key}
        if base_url:
            kwargs["base_url"] = base_url
        return OpenAI(**kwargs)

    def start_session(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        status: List[str] = []
        client = self._create_client(api_key=payload["api_key"], base_url=payload["base_url"])
        session_id = uuid.uuid4().hex

        session = LiveDebateSession(
            session_id=session_id,
            question=payload["question"],
            lang=payload["lang"],
            memory_mode=payload["memory_mode"],
            model=payload["model"],
            resolved=payload["resolved"],
            client=client,
            temperature=payload["temperature"],
        )
        session.initialize(status)
        latest_event = session.step(status)
        self.repository.create(session)

        result = session.to_result()
        return {
            "session_id": session_id,
            "result": result,
            "latest_event": latest_event,
            "markdown": result_to_markdown(result, lang=session.lang),
            "status": status,
            "resolved": session.resolved,
        }

    def step_session(self, session_id: str) -> Dict[str, Any]:
        session = self.repository.get(session_id)
        if session is None:
            raise SessionNotFoundError("session not found or expired")

        status: List[str] = []
        latest_event = session.step(status)
        self.repository.save(session)
        result = session.to_result()
        return {
            "session_id": session_id,
            "result": result,
            "latest_event": latest_event,
            "markdown": result_to_markdown(result, lang=session.lang),
            "status": status,
            "resolved": session.resolved,
        }

    def end_session(self, session_id: str) -> Dict[str, Any]:
        session = self.repository.get(session_id)
        if session is None:
            raise SessionNotFoundError("session not found or expired")

        status: List[str] = []
        session.end(status)
        self.repository.save(session)
        result = session.to_result()
        return {
            "session_id": session_id,
            "result": result,
            "latest_event": None,
            "markdown": result_to_markdown(result, lang=session.lang),
            "status": status,
            "resolved": session.resolved,
        }

    def generate_summary(self, session_id: str) -> Dict[str, Any]:
        session = self.repository.get(session_id)
        if session is None:
            raise SessionNotFoundError("session not found or expired")

        status: List[str] = []
        session.generate_summary(status)
        self.repository.save(session)
        result = session.to_result()
        return {
            "session_id": session_id,
            "result": result,
            "latest_event": None,
            "markdown": result_to_markdown(result, lang=session.lang),
            "status": status,
            "resolved": session.resolved,
        }

    def reset_session(self, session_id: str) -> None:
        self.repository.delete(session_id)
