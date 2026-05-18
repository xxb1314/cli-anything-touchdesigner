import json
from pathlib import Path
from typing import Any
from urllib.error import URLError
from urllib.request import Request, urlopen


DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 9991
DEFAULT_TIMEOUT = 20.0


class TouchDesignerError(RuntimeError):
    pass


def bootstrap_path() -> Path:
    return Path(__file__).with_name("td_remote_bootstrap.py")


def raw_bootstrap(port: int = DEFAULT_PORT) -> str:
    script = bootstrap_path().read_text(encoding="utf-8")
    return script.replace("PORT = 9991", f"PORT = {int(port)}")


def textport_bootstrap(port: int = DEFAULT_PORT) -> str:
    return "exec(" + repr(raw_bootstrap(port)) + ")"


def read_bootstrap(port: int = DEFAULT_PORT, raw: bool = False) -> str:
    return raw_bootstrap(port) if raw else textport_bootstrap(port)


class TouchDesignerClient:
    def __init__(
        self,
        host: str = DEFAULT_HOST,
        port: int = DEFAULT_PORT,
        timeout: float = DEFAULT_TIMEOUT,
    ):
        self.host = host
        self.port = int(port)
        self.timeout = float(timeout)

    def request(self, action: str, **payload: Any) -> dict[str, Any]:
        message = {"action": action, "mode": action, **payload}
        raw = json.dumps(message, ensure_ascii=False).encode("utf-8")
        url = f"http://{self.host}:{self.port}/"
        try:
            request = Request(url, data=raw, headers={"Content-Type": "application/json"})
            with urlopen(request, timeout=self.timeout) as response:
                body = response.read()
        except (OSError, URLError) as exc:
            raise TouchDesignerError(
                "Cannot connect to TouchDesigner bridge at "
                f"http://{self.host}:{self.port}. Open TouchDesigner and paste the output of "
                "`cli-anything-touchdesigner bootstrap --print` into the Textport first."
            ) from exc

        try:
            data = json.loads(body.decode("utf-8"))
        except json.JSONDecodeError as exc:
            raise TouchDesignerError(f"TouchDesigner bridge returned invalid JSON: {body!r}") from exc

        if not data.get("ok", False):
            raise TouchDesignerError(str(data.get("error", "Unknown TouchDesigner bridge error")))
        return data

    def ping(self) -> dict[str, Any]:
        return self.request("ping")

    def eval(self, expression: str) -> dict[str, Any]:
        return self.request("eval", code=expression)

    def exec(self, code: str) -> dict[str, Any]:
        return self.request("exec", code=code)

    def op_info(self, path: str) -> dict[str, Any]:
        return self.request("op_info", path=path)

    def create_op(self, parent: str, op_type: str, name: str | None = None) -> dict[str, Any]:
        return self.request("create_op", parent=parent, op_type=op_type, name=name)

    def set_parm(self, path: str, parm: str, value: Any) -> dict[str, Any]:
        return self.request("set_parm", path=path, parm=parm, value=value)

    def connect(self, source: str, target: str, input_index: int = 0) -> dict[str, Any]:
        return self.request("connect", source=source, target=target, input_index=int(input_index))

    def save(self, path: str | None = None) -> dict[str, Any]:
        return self.request("save", path=path)
