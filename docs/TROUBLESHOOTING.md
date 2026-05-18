# Troubleshooting

## `THREAD CONFLICT` dialog appears

Symptom:

```text
TouchDesigner objects cannot be referenced from separate threads.
```

Cause: an old raw TCP bridge is still running, or a script accessed TD objects
from a Python thread.

Fix:

1. Stop using ports `9988`, `9989`, and `9990` from the early TCP bridge.
2. Paste the current bootstrap:

```powershell
cli-anything-touchdesigner bootstrap --print
```

3. Verify:

```powershell
cli-anything-touchdesigner --json status
```

Expected bridge:

```json
"bridge": "td-web-mainthread-v1"
```

## `Cannot connect to TouchDesigner bridge`

Cause: TouchDesigner is closed, the bootstrap was not pasted, or the port is
different.

Fix:

```powershell
cli-anything-touchdesigner bootstrap --print
```

Paste the output into Textport, then:

```powershell
cli-anything-touchdesigner --json status
```

If you used a custom port, include it in every command.

## Textport did not show the success message

Make sure you pasted the whole one-line `exec(...)` output and pressed Enter.
If your terminal wrapped the line visually, that is fine. It is still one line.

Expected message:

```text
TouchDesigner main-thread Web API listening on http://127.0.0.1:9991
```

## I only see `out1`, not the heart output

`out1` is the default output at `/project1`. The heart example is inside:

```text
/project1/ai_heart_pulse/OUT
```

Double-click `ai_heart_pulse`, then turn on the viewer for `OUT`.

## `op create` says unknown operator class

Use TouchDesigner class-style names:

```powershell
NoiseTOP
LevelTOP
NullTOP
GLSLTOP
TextDAT
BaseCOMP
```

If the alias is missing, use `script run` and call TouchDesigner's Python API
directly.

## Port is already in use

Start another bridge port:

```powershell
cli-anything-touchdesigner --port 9992 bootstrap --print
cli-anything-touchdesigner --port 9992 --json status
```

## The bridge exists but commands behave like `script run`

You may still be using an older callback DAT from a development version. Re-run
the current bootstrap. It deletes and recreates `/project1/ai_cli_webserver` and
`/project1/ai_cli_callbacks`.
