class ReplSkin:
    def __init__(self, software: str, version: str = "0.1.0"):
        self.software = software
        self.version = version

    def print_banner(self) -> None:
        print(f"cli-anything · {self.software} v{self.version}")
        print("Type help for commands, quit to exit.")

    def prompt(self, context: str = "") -> str:
        suffix = f" [{context}]" if context else ""
        return f"{self.software}{suffix}> "

    def success(self, message: str) -> None:
        print(f"OK: {message}")

    def error(self, message: str) -> None:
        print(f"ERROR: {message}")

    def info(self, message: str) -> None:
        print(message)

    def help(self, commands: dict[str, str]) -> None:
        for command, description in commands.items():
            print(f"{command:<28} {description}")
