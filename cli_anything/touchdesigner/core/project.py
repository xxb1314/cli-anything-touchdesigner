from typing import Any

from cli_anything.touchdesigner.utils.touchdesigner_backend import TouchDesignerClient


def status(client: TouchDesignerClient) -> dict[str, Any]:
    return client.ping()


def save_project(client: TouchDesignerClient, path: str | None = None) -> dict[str, Any]:
    return client.save(path)
