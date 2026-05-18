# Test Plan

## Inventory

- `test_core.py`: unit tests for value parsing, session history, and bootstrap loading.
- `test_full_e2e.py`: subprocess tests for CLI help/bootstrap plus a fake HTTP bridge test of the JSON protocol.

## Unit Plan

- Validate JSON-aware parameter parsing.
- Validate session undo/redo bookkeeping.
- Validate the TouchDesigner bootstrap script is packaged and contains the Web Server DAT bridge.

## E2E Plan

- Invoke the CLI as a subprocess through `python -m cli_anything.touchdesigner`.
- Verify `--help` works.
- Verify `bootstrap --print` emits executable bridge source.
- Start a local fake HTTP bridge and verify `--json status` parses the bridge response.

## Backend Coverage Gap

These tests validate the CLI protocol without requiring a live TouchDesigner GUI in CI.
The real acceptance test is manual: open TouchDesigner, paste the bootstrap script, then
run `cli-anything-touchdesigner --json status` and the example network commands.

## Test Results

Command:

```powershell
python -m pytest cli_anything\touchdesigner\tests -v
```

Result:

```text
cli_anything/touchdesigner/tests/test_core.py::test_parse_value_json_number PASSED
cli_anything/touchdesigner/tests/test_core.py::test_parse_value_plain_string PASSED
cli_anything/touchdesigner/tests/test_core.py::test_session_undo_redo PASSED
cli_anything/touchdesigner/tests/test_core.py::test_bootstrap_is_packaged PASSED
cli_anything/touchdesigner/tests/test_full_e2e.py::test_help_subprocess PASSED
cli_anything/touchdesigner/tests/test_full_e2e.py::test_bootstrap_print_subprocess PASSED
cli_anything/touchdesigner/tests/test_full_e2e.py::test_status_against_fake_bridge PASSED

7 passed in 2.52s
```
