# FAQ

## Why use Web Server DAT instead of a raw Python TCP server?

TouchDesigner objects must be accessed from TouchDesigner's main thread. A raw
Python `threading` or `socketserver` bridge can receive commands, but it will
trigger `THREAD CONFLICT` when it touches OPs, parameters, or project state.

This harness uses TouchDesigner's native Web Server DAT callback system so the
callback code runs in the correct TouchDesigner context.

## Is the bridge safe?

It is safe only as a trusted local developer tool. The bridge can execute Python
inside TouchDesigner. Keep it on `127.0.0.1` and do not expose the port to a
network you do not trust.

## Why does the bootstrap output start with `exec(...)`?

Textport multi-line paste behavior can be inconsistent. A single-line `exec(...)`
wrapper makes the paste more reliable. If you want readable source, run:

```powershell
cli-anything-touchdesigner bootstrap --raw --output td_bridge.py
```

## Can I run this on a different port?

Yes. Use the same port for bootstrap and commands:

```powershell
cli-anything-touchdesigner --port 9992 bootstrap --print
cli-anything-touchdesigner --port 9992 --json status
```

## Can an AI agent use this?

Yes. Prefer `--json` for every command so the agent can parse output reliably.
For complex project work, use `script run --file your_script.py` and keep scripts
in `examples/` or your project folder.

## Why is the heart example `1280x720` instead of `1920x1080`?

TouchDesigner Non-Commercial commonly caps output resolution at `1280x720`.
The script requests a larger render size, but the final output may be limited by
the installed TouchDesigner license.

## Does `session undo` undo TouchDesigner edits?

No. It only changes local CLI command history. TouchDesigner's own undo stack is
separate.
