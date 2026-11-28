import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from aqt import gui_hooks


@dataclass(frozen=True, kw_only=True)
class WebCommand:
    """Команда аддона, которую страница передаёт в Python через pycmd."""

    prefix: str
    screens: tuple[type, ...]
    handler: Callable[[str], None]

    def js_call(self, argument_expression: str = '""') -> str:
        return f"pycmd({json.dumps(self.prefix)} + {argument_expression})"


class WebCommands:
    """Команды аддона, которые принимают его экраны."""

    _NAMESPACE = "minimal_ui:"

    def __init__(self) -> None:
        self._commands: dict[str, WebCommand] = {}

    def install(self) -> None:
        gui_hooks.webview_did_receive_js_message.append(self._dispatch)

    def register(self, name: str, *, screens: tuple[type, ...], handler: Callable[[str], None]) -> WebCommand:
        command = WebCommand(prefix=f"{self._NAMESPACE}{name}:", screens=screens, handler=handler)
        self._commands[name] = command
        return command

    def _dispatch(self, handled: tuple[bool, Any], message: str, context: object | None) -> tuple[bool, Any]:
        if not message.startswith(self._NAMESPACE):
            return handled
        name, _, argument = message.removeprefix(self._NAMESPACE).partition(":")
        command = self._commands.get(name)
        # экран проверяется, чтобы команду не мог подать чужой HTML, например сама карточка
        if command is None or not isinstance(context, command.screens):
            return handled
        command.handler(argument)
        return True, None
