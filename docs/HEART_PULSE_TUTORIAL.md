# Tutorial: Build the Beating Heart Effect

This tutorial reproduces the example created during the original harness test:
a real-time procedural heart animation in TouchDesigner.

## Goal

Build `/project1/ai_heart_pulse`, containing:

- A GLSL TOP that renders a glowing beating heart.
- Procedural veins, background particles, and scanlines.
- A bottom ECG line.
- A final `OUT` Null TOP for viewing or export.

## Prerequisites

Install the harness and start the bridge as described in
[User Guide](USER_GUIDE.md).

Confirm:

```powershell
cli-anything-touchdesigner --json status
```

## Run the Example Script

```powershell
cli-anything-touchdesigner --json script run --file examples/make_heart_pulse.py
```

Expected output:

```json
{
  "ok": true,
  "stdout": "Created realtime beating heart network: /project1/ai_heart_pulse/OUT\n"
}
```

## View the Result

In TouchDesigner:

1. Go to `/project1`.
2. Double-click `ai_heart_pulse`.
3. Find `OUT`.
4. Turn on the `OUT` node viewer.

If you only see `/project1/out1`, you are one level too high. The example output
is `/project1/ai_heart_pulse/OUT`.

## What the Script Creates

- `README`: notes for people opening the TouchDesigner file.
- `resolution_seed`: a Constant TOP used to give the GLSL TOP a stable render size.
- `heart_render`: the GLSL TOP.
- `heart_shader_pixel`: the pixel shader source.
- `OUT`: final Null TOP output.

The shader is driven by:

```text
heart_render.par.vec0valuex.expr = "absTime.seconds"
```

That means the pulse is live and tied to the TouchDesigner timeline.

## Reference Artifacts

- Preview image: `examples/artifacts/heart_pulse_preview.png`
- Saved project: `examples/artifacts/heart_pulse_project.toe`

TouchDesigner Non-Commercial may cap output at `1280x720`. That is expected.
