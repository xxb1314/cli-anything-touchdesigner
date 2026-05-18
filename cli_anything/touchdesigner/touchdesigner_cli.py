import json
import shlex
import sys
from pathlib import Path
from typing import Any

import click

from cli_anything.touchdesigner import __version__
from cli_anything.touchdesigner.core.project import save_project, status as project_status
from cli_anything.touchdesigner.core.session import (
    load_session,
    redo_last,
    save_session,
    undo_last,
)
from cli_anything.touchdesigner.utils.repl_skin import ReplSkin
from cli_anything.touchdesigner.utils.touchdesigner_backend import (
    DEFAULT_HOST,
    DEFAULT_PORT,
    TouchDesignerClient,
    TouchDesignerError,
    read_bootstrap,
)


def emit(data: dict[str, Any], as_json: bool) -> None:
    if as_json:
        click.echo(json.dumps(data, ensure_ascii=False, indent=2))
        return
    if "message" in data:
        click.echo(data["message"])
    else:
        click.echo(json.dumps(data, ensure_ascii=False, indent=2))


def parse_value(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw


def make_client(ctx: click.Context) -> TouchDesignerClient:
    return TouchDesignerClient(
        host=ctx.obj["host"],
        port=ctx.obj["port"],
        timeout=ctx.obj["timeout"],
    )


def call_td(ctx: click.Context, action: str, func, *args, **kwargs) -> dict[str, Any]:
    state = load_session()
    try:
        result = func(*args, **kwargs)
    except TouchDesignerError as exc:
        raise click.ClickException(str(exc)) from exc
    state.host = ctx.obj["host"]
    state.port = ctx.obj["port"]
    state.record(
        action,
        {
            "target": f"{ctx.obj['host']}:{ctx.obj['port']}",
            "args": [repr(arg) for arg in args],
            "kwargs": {key: repr(value) for key, value in kwargs.items()},
            "result": result,
        },
    )
    save_session(state)
    return result


@click.group(invoke_without_command=True)
@click.option("--host", default=DEFAULT_HOST, show_default=True)
@click.option("--port", default=DEFAULT_PORT, show_default=True, type=int)
@click.option("--timeout", default=20.0, show_default=True, type=float)
@click.option("--json", "as_json", is_flag=True, help="Emit machine-readable JSON.")
@click.pass_context
def cli(ctx: click.Context, host: str, port: int, timeout: float, as_json: bool) -> None:
    """Control TouchDesigner through a local Web Server DAT bridge."""
    ctx.ensure_object(dict)
    ctx.obj.update({"host": host, "port": port, "timeout": timeout, "json": as_json})
    if ctx.invoked_subcommand is None:
        ctx.invoke(repl)


@cli.command()
@click.option("--print", "print_script", is_flag=True, help="Print bootstrap Python for the TD Textport.")
@click.option("--output", "-o", type=click.Path(path_type=Path), help="Write bootstrap Python to a file.")
@click.option("--raw", is_flag=True, help="Emit multi-line source instead of the safer one-line Textport wrapper.")
@click.pass_context
def bootstrap(ctx: click.Context, print_script: bool, output: Path | None, raw: bool) -> None:
    """Show or write the TouchDesigner-side bridge script."""
    script = read_bootstrap(port=ctx.obj["port"], raw=raw)
    if output:
        output.write_text(script, encoding="utf-8")
        emit({"ok": True, "path": str(output), "message": f"Wrote bootstrap script: {output}"}, ctx.obj["json"])
        return
    if print_script or not ctx.obj["json"]:
        click.echo(script)
    else:
        emit({"ok": True, "script": script}, True)


@cli.command()
@click.pass_context
def status(ctx: click.Context) -> None:
    """Check whether the TouchDesigner bridge is reachable."""
    client = make_client(ctx)
    result = call_td(ctx, "status", project_status, client)
    emit(result, ctx.obj["json"])


@cli.group()
def project() -> None:
    """Project-level operations."""


@project.command("save")
@click.option("--path", "-p", help="Optional .toe path. Without this, saves the current project.")
@click.pass_context
def project_save(ctx: click.Context, path: str | None) -> None:
    client = make_client(ctx)
    result = call_td(ctx, "project.save", save_project, client, path)
    emit(result, ctx.obj["json"])


@cli.group()
def op() -> None:
    """Create, inspect, parameterize, and connect operators."""


@op.command("info")
@click.argument("path")
@click.pass_context
def op_info(ctx: click.Context, path: str) -> None:
    client = make_client(ctx)
    result = call_td(ctx, "op.info", client.op_info, path)
    emit(result, ctx.obj["json"])


@op.command("create")
@click.argument("op_type")
@click.option("--parent", "-p", default="/project1", show_default=True)
@click.option("--name", "-n", help="Operator name.")
@click.pass_context
def op_create(ctx: click.Context, op_type: str, parent: str, name: str | None) -> None:
    client = make_client(ctx)
    result = call_td(ctx, "op.create", client.create_op, parent, op_type, name)
    emit(result, ctx.obj["json"])


@op.command("set-parm")
@click.argument("path")
@click.argument("parm")
@click.argument("value")
@click.pass_context
def op_set_parm(ctx: click.Context, path: str, parm: str, value: str) -> None:
    client = make_client(ctx)
    result = call_td(ctx, "op.set_parm", client.set_parm, path, parm, parse_value(value))
    emit(result, ctx.obj["json"])


@op.command("connect")
@click.argument("source")
@click.argument("target")
@click.option("--input", "input_index", default=0, show_default=True, type=int)
@click.pass_context
def op_connect(ctx: click.Context, source: str, target: str, input_index: int) -> None:
    client = make_client(ctx)
    result = call_td(ctx, "op.connect", client.connect, source, target, input_index)
    emit(result, ctx.obj["json"])


@cli.group()
def script() -> None:
    """Run Python inside TouchDesigner."""


@script.command("eval")
@click.argument("expression")
@click.pass_context
def script_eval(ctx: click.Context, expression: str) -> None:
    client = make_client(ctx)
    result = call_td(ctx, "script.eval", client.eval, expression)
    emit(result, ctx.obj["json"])


@script.command("run")
@click.option("--file", "file_path", type=click.Path(path_type=Path), help="Python file to execute in TouchDesigner.")
@click.argument("code", required=False)
@click.pass_context
def script_run(ctx: click.Context, file_path: Path | None, code: str | None) -> None:
    if file_path:
        code_text = file_path.read_text(encoding="utf-8")
    elif code:
        code_text = code
    else:
        code_text = sys.stdin.read()
    client = make_client(ctx)
    result = call_td(ctx, "script.run", client.exec, code_text)
    emit(result, ctx.obj["json"])


@cli.group()
def session() -> None:
    """Local CLI session history."""


@session.command("history")
@click.pass_context
def session_history(ctx: click.Context) -> None:
    state = load_session()
    emit({"ok": True, "history": state.history, "undone": state.undone}, ctx.obj["json"])


@session.command("undo")
@click.pass_context
def session_undo(ctx: click.Context) -> None:
    state = load_session()
    item = undo_last(state)
    save_session(state)
    emit({"ok": True, "undone": item}, ctx.obj["json"])


@session.command("redo")
@click.pass_context
def session_redo(ctx: click.Context) -> None:
    state = load_session()
    item = redo_last(state)
    save_session(state)
    emit({"ok": True, "redone": item}, ctx.obj["json"])


@cli.command()
@click.pass_context
def repl(ctx: click.Context) -> None:
    """Start an interactive command loop."""
    skin = ReplSkin("touchdesigner", __version__)
    skin.print_banner()
    commands = {
        "status": "check bridge status",
        "op create <type>": "create an operator",
        "op set-parm <path> <parm> <value>": "set an operator parameter",
        "op connect <source> <target>": "connect operators",
        "script run <python>": "execute Python in TouchDesigner",
        "project save [--path file.toe]": "save the project",
    }
    while True:
        try:
            line = input(skin.prompt(f"{ctx.obj['host']}:{ctx.obj['port']}")).strip()
        except (EOFError, KeyboardInterrupt):
            click.echo()
            return
        if not line:
            continue
        if line in {"quit", "exit"}:
            return
        if line == "help":
            skin.help(commands)
            continue
        try:
            cli.main(
                args=[
                    "--host",
                    ctx.obj["host"],
                    "--port",
                    str(ctx.obj["port"]),
                    "--timeout",
                    str(ctx.obj["timeout"]),
                    *shlex.split(line),
                ],
                prog_name="cli-anything-touchdesigner",
                standalone_mode=False,
            )
        except Exception as exc:
            skin.error(str(exc))
