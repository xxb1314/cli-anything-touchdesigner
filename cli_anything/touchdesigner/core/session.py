import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_SESSION_PATH = Path.home() / ".cli-anything-touchdesigner" / "session.json"


@dataclass
class SessionState:
    host: str = "127.0.0.1"
    port: int = 9991
    last_project: str | None = None
    history: list[dict[str, Any]] = field(default_factory=list)
    undone: list[dict[str, Any]] = field(default_factory=list)

    def record(self, action: str, payload: dict[str, Any]) -> None:
        self.history.append(
            {
                "time": datetime.now(timezone.utc).isoformat(),
                "action": action,
                "payload": payload,
            }
        )
        self.undone.clear()


def load_session(path: Path = DEFAULT_SESSION_PATH) -> SessionState:
    if not path.exists():
        return SessionState()
    data = json.loads(path.read_text(encoding="utf-8"))
    return SessionState(
        host=data.get("host", "127.0.0.1"),
        port=int(data.get("port", 9991)),
        last_project=data.get("last_project"),
        history=list(data.get("history", [])),
        undone=list(data.get("undone", [])),
    )


def save_session(state: SessionState, path: Path = DEFAULT_SESSION_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "host": state.host,
        "port": state.port,
        "last_project": state.last_project,
        "history": state.history,
        "undone": state.undone,
    }
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def undo_last(state: SessionState) -> dict[str, Any] | None:
    if not state.history:
        return None
    item = state.history.pop()
    state.undone.append(item)
    return item


def redo_last(state: SessionState) -> dict[str, Any] | None:
    if not state.undone:
        return None
    item = state.undone.pop()
    state.history.append(item)
    return item
