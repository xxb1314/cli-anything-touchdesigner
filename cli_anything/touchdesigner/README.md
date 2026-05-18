# cli-anything-touchdesigner

Control TouchDesigner from a terminal or AI coding agent.

This package uses a TouchDesigner Web Server DAT bridge on `127.0.0.1:9991`.
The Web Server DAT callback runs in TouchDesigner's normal event context, avoiding
the `THREAD CONFLICT` errors caused by raw threaded TCP bridges.

## Install

```powershell
python -m pip install -e .
```

## Start the TouchDesigner Bridge

Open TouchDesigner, then print the one-line Textport bootstrap:

```powershell
cli-anything-touchdesigner bootstrap --print
```

Paste the full `exec(...)` line into `Dialogs > Textport` and press Enter.

Expected output:

```text
TouchDesigner main-thread Web API listening on http://127.0.0.1:9991
```

Verify:

```powershell
cli-anything-touchdesigner --json status
```

## Common Commands

```powershell
cli-anything-touchdesigner --json op create NoiseTOP --parent /project1 --name noise1
cli-anything-touchdesigner --json op create LevelTOP --parent /project1 --name level1
cli-anything-touchdesigner --json op connect /project1/noise1 /project1/level1
cli-anything-touchdesigner --json op set-parm /project1/level1 brightness 1.2
cli-anything-touchdesigner --json project save --path "C:\Users\22423\Documents\td_project.toe"
```

Run the heart pulse case:

```powershell
cli-anything-touchdesigner --json script run --file examples/make_heart_pulse.py
```

With no subcommand, the CLI enters REPL mode:

```powershell
cli-anything-touchdesigner
```

## More Docs

See the repository `docs/` directory for the full user guide, CLI reference, FAQ,
troubleshooting notes, and beating-heart tutorial.
