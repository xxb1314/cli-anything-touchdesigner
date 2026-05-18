# CLI-Anything TouchDesigner Harness

Control a running TouchDesigner project from a terminal or AI coding agent.

This project exposes TouchDesigner through a small `cli-anything-touchdesigner`
command. The bridge runs inside TouchDesigner as a native Web Server DAT, so
operator creation, parameter edits, wiring, project saves, and Python scripts
execute on TouchDesigner's main thread.

![Heart pulse preview](examples/artifacts/heart_pulse_preview.png)

## What You Can Do

- Start a local bridge from TouchDesigner's Textport.
- Inspect and create operators with JSON output.
- Set parameters and connect nodes from scripts or an agent.
- Run trusted Python inside TouchDesigner.
- Reproduce the included beating-heart GLSL case study.

## Requirements

- TouchDesigner installed and open.
- Python 3.10 or newer.
- Windows, macOS, or Linux. The examples here use PowerShell syntax where paths
  are shown from this workspace.

## Install

```powershell
git clone <your-repo-url>
cd cli-anything-touchdesigner
python -m pip install -e .
```

Verify the command is installed:

```powershell
cli-anything-touchdesigner --help
```

## Start the TouchDesigner Bridge

1. Open TouchDesigner.
2. Open `Dialogs > Textport`.
3. In a terminal, run:

```powershell
cli-anything-touchdesigner bootstrap --print
```

4. Copy the full one-line `exec(...)` output.
5. Paste it into the TouchDesigner Textport and press Enter.

You should see:

```text
TouchDesigner main-thread Web API listening on http://127.0.0.1:9991
```

Check the connection:

```powershell
cli-anything-touchdesigner --json status
```

## Run the Beating Heart Example

With the bridge running:

```powershell
cli-anything-touchdesigner --json script run --file examples/make_heart_pulse.py
```

Then in TouchDesigner:

1. Go to `/project1`.
2. Double-click `ai_heart_pulse`.
3. Open the viewer on `/project1/ai_heart_pulse/OUT`.

The example builds a real-time GLSL heart with glow, veins, particles, and an ECG
line. A saved reference project is included at
`examples/artifacts/heart_pulse_project.toe`.

## Documentation

- [User Guide](docs/USER_GUIDE.md)
- [Heart Pulse Tutorial](docs/HEART_PULSE_TUTORIAL.md)
- [CLI Reference](docs/CLI_REFERENCE.md)
- [FAQ](docs/FAQ.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [GitHub Publishing Checklist](docs/GITHUB_PUBLISHING.md)

## Test

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest cli_anything\touchdesigner\tests -v
```

Current local result: `7 passed`.

## Security

The bridge executes Python inside TouchDesigner. It is intended for trusted local
automation only. Keep it bound to `127.0.0.1` and do not expose the port to a
public network.
