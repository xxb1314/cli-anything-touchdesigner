# TouchDesigner CLI-Anything Harness Architecture

This harness controls a running TouchDesigner process through TouchDesigner's
native Web Server DAT. TouchDesigner remains the backend. The CLI does not
reimplement operators, rendering, or project state; it sends structured commands
into the real TouchDesigner Python API.

## Why Web Server DAT

TouchDesigner objects cannot be safely referenced from arbitrary Python threads.
The early TCP bridge prototype triggered `THREAD CONFLICT` because `socketserver`
handled requests on background threads.

The published bridge creates:

- `/project1/ai_cli_webserver`
- `/project1/ai_cli_callbacks`

The callback handles HTTP POST requests and executes operator work in
TouchDesigner's own callback context.

## Backend Mapping

- Project state: the currently open `.toe` in TouchDesigner.
- Operator creation: `parent.create(...)` via the TD Python API.
- Parameter editing: `op(path).par.<name>.val = value`.
- Wiring: `target.inputConnectors[index].connect(source)`.
- Save: `project.save(path)`.
- Arbitrary project automation: `script run` executes Python inside TouchDesigner.

## Agent Workflow

1. Open TouchDesigner.
2. Run `cli-anything-touchdesigner bootstrap --print`.
3. Paste the one-line `exec(...)` output into TouchDesigner's Textport.
4. Verify with `cli-anything-touchdesigner --json status`.
5. Use command groups such as `op create`, `op set-parm`, `op connect`, and `project save`.

The bridge listens on `127.0.0.1:9991` by default and only accepts local clients.
