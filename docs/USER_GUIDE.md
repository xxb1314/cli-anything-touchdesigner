# User Guide

This guide shows how to install the harness, start the TouchDesigner bridge, and
send commands into a running TouchDesigner project.

## 1. Install the CLI

Clone the repository and install it in editable mode:

```powershell
git clone <your-repo-url>
cd cli-anything-touchdesigner
python -m pip install -e .
```

Check the command:

```powershell
cli-anything-touchdesigner --help
```

## 2. Start TouchDesigner

Open TouchDesigner and create or open a project. The default bridge uses:

- Host: `127.0.0.1`
- Port: `9991`
- TouchDesigner component: `/project1/ai_cli_webserver`
- Callback DAT: `/project1/ai_cli_callbacks`

## 3. Paste the Bootstrap Script

Print the one-line Textport bootstrap:

```powershell
cli-anything-touchdesigner bootstrap --print
```

Copy the full output, open `Dialogs > Textport` in TouchDesigner, paste it, and
press Enter.

Expected Textport output:

```text
TouchDesigner main-thread Web API listening on http://127.0.0.1:9991
```

## 4. Verify the Bridge

```powershell
cli-anything-touchdesigner --json status
```

Expected result shape:

```json
{
  "ok": true,
  "bridge": "td-web-mainthread-v1",
  "touchdesigner": true
}
```

## 5. Send Basic Commands

Create operators:

```powershell
cli-anything-touchdesigner --json op create NoiseTOP --parent /project1 --name agent_noise
cli-anything-touchdesigner --json op create LevelTOP --parent /project1 --name agent_level
```

Connect operators:

```powershell
cli-anything-touchdesigner --json op connect /project1/agent_noise /project1/agent_level
```

Set a parameter:

```powershell
cli-anything-touchdesigner --json op set-parm /project1/agent_level brightness 1.2
```

Run Python inside TouchDesigner:

```powershell
cli-anything-touchdesigner --json script eval "op('/project1').children"
cli-anything-touchdesigner --json script run --file examples/make_heart_pulse.py
```

Save the project:

```powershell
cli-anything-touchdesigner --json project save --path "C:\path\to\project.toe"
```

## 6. Use a Different Port

If `9991` is busy:

```powershell
cli-anything-touchdesigner --port 9992 bootstrap --print
cli-anything-touchdesigner --port 9992 --json status
```

The port used for `bootstrap` and later commands must match.
