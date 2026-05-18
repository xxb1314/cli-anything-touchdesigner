---
name: cli-anything-touchdesigner
description: Control a running TouchDesigner project through a local Web Server DAT bridge.
---

# cli-anything-touchdesigner

Use this skill when you need to operate TouchDesigner from an AI agent or terminal.

## Setup

1. Install the harness: `python -m pip install -e .`
2. Open TouchDesigner.
3. Run `cli-anything-touchdesigner bootstrap --print`.
4. Paste the full one-line `exec(...)` output into `Dialogs > Textport`.
5. Confirm with `cli-anything-touchdesigner --json status`.

The default bridge is `http://127.0.0.1:9991` and should report:

```json
{
  "ok": true,
  "bridge": "td-web-mainthread-v1"
}
```

## Commands

- `status`: check the local TouchDesigner bridge.
- `bootstrap --print`: print a one-line Textport bootstrap.
- `bootstrap --raw --output td_bridge.py`: write readable bridge source.
- `op info PATH`: inspect an operator.
- `op create OP_TYPE --parent PATH --name NAME`: create an operator using a TD class such as `NoiseTOP`, `LevelTOP`, `MovieFileInTOP`, `GLSLTOP`, or `TextDAT`.
- `op set-parm PATH PARM VALUE`: set a parameter. `VALUE` is parsed as JSON when possible.
- `op connect SOURCE TARGET --input N`: connect one operator to an input connector.
- `script eval EXPR`: evaluate a Python expression inside TouchDesigner.
- `script run CODE` or `script run --file file.py`: execute Python inside TouchDesigner.
- `project save --path file.toe`: save the project.
- `session history`, `session undo`, `session redo`: inspect local CLI command history.

Always use `--json` for agent automation.

## Beating Heart Case

```powershell
cli-anything-touchdesigner --json script run --file examples/make_heart_pulse.py
```

Open `/project1/ai_heart_pulse/OUT` in TouchDesigner.

## Safety

The bridge runs arbitrary Python inside TouchDesigner. Treat it as a trusted local
developer tool and do not expose it outside `127.0.0.1`.

## Threading Rule

Do not replace this with a raw Python `threading` or `socketserver` bridge.
TouchDesigner objects must be accessed from TouchDesigner's main thread. The Web
Server DAT callback is used specifically to avoid `THREAD CONFLICT`.
