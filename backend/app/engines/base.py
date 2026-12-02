from __future__ import annotations

from typing import AsyncIterator, Protocol


class ChatEngine(Protocol):
    """Provider-neutral streaming contract. Implementations must not own ASHA state."""

    engine_id: str

    async def stream(self, messages: list[dict[str, str]], *, deep_think: bool = False) -> AsyncIterator[str]:
        ...

    def public_status(self) -> dict:
        ...
