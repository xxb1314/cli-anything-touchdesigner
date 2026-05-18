# CLI Reference

Global options:

```text
--host TEXT       default: 127.0.0.1
--port INTEGER    default: 9991
--timeout FLOAT   default: 20.0
--json            emit machine-readable JSON
```

## `bootstrap`

Print or write the TouchDesigner-side bridge script.

```powershell
cli-anything-touchdesigner bootstrap --print
cli-anything-touchdesigner --port 9992 bootstrap --print
cli-anything-touchdesigner bootstrap --raw --output td_bridge.py
```

Default output is a one-line `exec(...)` wrapper for safer Textport pasting.
Use `--raw` when you want the multi-line Python source.

## `status`

Check the bridge:

```powershell
cli-anything-touchdesigner --json status
```

## `op info`

Inspect an operator:

```powershell
cli-anything-touchdesigner --json op info /project1/ai_heart_pulse/OUT
```

## `op create`

Create an operator:

```powershell
cli-anything-touchdesigner --json op create NoiseTOP --parent /project1 --name agent_noise
```

Operator class aliases include common TOP, CHOP, DAT, and COMP names such as
`NoiseTOP`, `LevelTOP`, `NullTOP`, `GLSLTOP`, `TextDAT`, `ConstantCHOP`, and
`BaseCOMP`.

## `op set-parm`

Set a parameter. Values are parsed as JSON when possible:

```powershell
cli-anything-touchdesigner --json op set-parm /project1/agent_level brightness 1.2
cli-anything-touchdesigner --json op set-parm /project1/text1 text "\"Hello\""
```

## `op connect`

Connect a source operator to a target input:

```powershell
cli-anything-touchdesigner --json op connect /project1/agent_noise /project1/agent_level --input 0
```

## `script eval`

Evaluate a Python expression inside TouchDesigner:

```powershell
cli-anything-touchdesigner --json script eval "op('/project1').children"
```

## `script run`

Execute Python inside TouchDesigner:

```powershell
cli-anything-touchdesigner --json script run "print(op('/project1'))"
cli-anything-touchdesigner --json script run --file examples/make_heart_pulse.py
```

## `project save`

Save the current TouchDesigner project:

```powershell
cli-anything-touchdesigner --json project save --path "C:\path\project.toe"
```

## `session`

Inspect local CLI history:

```powershell
cli-anything-touchdesigner --json session history
cli-anything-touchdesigner --json session undo
cli-anything-touchdesigner --json session redo
```

`session undo` and `session redo` only manage local command history. They do not
undo TouchDesigner project edits.
