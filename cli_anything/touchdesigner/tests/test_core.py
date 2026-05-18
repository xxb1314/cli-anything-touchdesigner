from cli_anything.touchdesigner.core.session import SessionState, redo_last, undo_last
from cli_anything.touchdesigner.touchdesigner_cli import parse_value
from cli_anything.touchdesigner.utils.touchdesigner_backend import read_bootstrap


def test_parse_value_json_number():
    assert parse_value("1.25") == 1.25


def test_parse_value_plain_string():
    assert parse_value("NoiseTOP") == "NoiseTOP"


def test_session_undo_redo():
    state = SessionState()
    state.record("op.create", {"name": "noise1"})
    undone = undo_last(state)
    assert undone["action"] == "op.create"
    assert state.history == []
    redone = redo_last(state)
    assert redone["payload"]["name"] == "noise1"
    assert len(state.history) == 1


def test_bootstrap_is_packaged():
    script = read_bootstrap()
    assert script.startswith("exec(")
    assert "TouchDesigner main-thread Web API listening" in script
    assert "webserverDAT" in script
