from __future__ import annotations

import threading
from typing import Dict, Optional

from app.domain.session import LiveDebateSession
from .base import SessionRepository


class InMemorySessionRepository(SessionRepository):
    def __init__(self) -> None:
        self._sessions: Dict[str, LiveDebateSession] = {}
        self._lock = threading.Lock()

    def create(self, session: LiveDebateSession) -> None:
        with self._lock:
            self._sessions[session.session_id] = session

    def get(self, session_id: str) -> Optional[LiveDebateSession]:
        with self._lock:
            return self._sessions.get(session_id)

    def save(self, session: LiveDebateSession) -> None:
        with self._lock:
            self._sessions[session.session_id] = session

    def delete(self, session_id: str) -> None:
        with self._lock:
            self._sessions.pop(session_id, None)
