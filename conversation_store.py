import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class Turn:
    role: str
    content: str
    article_ids: List[str] = field(default_factory=list)


@dataclass
class Conversation:
    conversation_id: str
    turns: List[Turn] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    last_accessed: float = field(default_factory=time.time)

    def touch(self):
        self.last_accessed = time.time()


class ConversationStore:
    def __init__(self, ttl_seconds=1800, max_turns=20):
        self._store: Dict[str, Conversation] = {}
        self.ttl_seconds = ttl_seconds
        self.max_turns = max_turns

    def _expire(self):
        now = time.time()
        expired = [cid for cid, c in self._store.items() if now - c.last_accessed > self.ttl_seconds]
        for cid in expired:
            del self._store[cid]

    def create(self) -> Conversation:
        self._expire()
        cid = str(uuid.uuid4())
        conv = Conversation(conversation_id=cid)
        self._store[cid] = conv
        return conv

    def get(self, cid):
        self._expire()
        conv = self._store.get(cid)
        if conv:
            conv.touch()
        return conv

    def delete(self, cid):
        return self._store.pop(cid, None) is not None

    def add_turn(self, conv, turn):
        conv.turns.append(turn)
        if len(conv.turns) > self.max_turns:
            conv.turns = conv.turns[-self.max_turns:]
        conv.touch()

    def context_text(self, conv, current_message):
        parts = [t.content for t in conv.turns if t.role == "user"]
        parts.append(current_message)
        return " ".join(parts[-3:])
