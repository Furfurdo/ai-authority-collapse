from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from app.domain.session import LiveDebateSession


class SessionRepository(ABC):
    @abstractmethod
    def create(self, session: LiveDebateSession) -> None:
        raise NotImplementedError

    @abstractmethod
    def get(self, session_id: str) -> Optional[LiveDebateSession]:
        raise NotImplementedError

    @abstractmethod
    def save(self, session: LiveDebateSession) -> None:
        raise NotImplementedError

    @abstractmethod
    def delete(self, session_id: str) -> None:
        raise NotImplementedError
