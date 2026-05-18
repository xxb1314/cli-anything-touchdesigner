# GitHub Publishing Checklist

Use this checklist before pushing the harness to GitHub.

## Local Cleanup

```powershell
python -m pytest cli_anything\touchdesigner\tests -v
git status --short
```

Do not commit:

- `__pycache__/`
- `.pytest_cache/`
- `*.egg-info/`
- one-off Textport paste files
- autosave files

## Repository Shape

Recommended repository root:

```text
cli-anything-touchdesigner/
  README.md
  LICENSE
  setup.py
  requirements-dev.txt
  cli_anything/
  docs/
  examples/
```

## First Push

```powershell
git init
git add .
git commit -m "Initial TouchDesigner CLI-Anything harness"
git branch -M main
git remote add origin https://github.com/<user>/cli-anything-touchdesigner.git
git push -u origin main
```

If this project lives inside a larger monorepo, publish only
`touchdesigner/agent-harness` as the new repository root.

## Release Notes Template

```markdown
# cli-anything-touchdesigner v0.1.0

Initial release.

- TouchDesigner Web Server DAT bridge on `127.0.0.1:9991`
- JSON-first CLI commands for status, operator inspection, creation, connection, parameters, scripts, and saves
- One-line Textport bootstrap
- Beating-heart GLSL example project
- User guide, CLI reference, FAQ, and troubleshooting docs
```

## Important README Warning

Keep this warning visible:

> The bridge executes Python inside TouchDesigner. Use it only for trusted local
> automation and do not expose it to a public network.
