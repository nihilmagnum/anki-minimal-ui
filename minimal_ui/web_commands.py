from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from aqt import gui_hooks


@dataclass(frozen=True, kw_only=True)
class WebCommand:
    """Команда аддона, которую принимает один или несколько экранов."""

    screen: type | tuple[type, ...]
    handler: Callable[[str], None]


class WebCommands:
    """Команды, которые страницы аддона передают в Python через pycmd."""

    _NAMESPACE = "minimal_ui:"

    def __init__(self) -> None:
        self._commands: dict[str, WebCommand] = {}

    def install(self) -> None:
        gui_hooks.webview_did_receive_js_message.append(self._dispatch)

    def register(self, name: str, *, screen: type | tuple[type, ...], handler: Callable[[str], None]) -> str:
        """Возвращает префикс, к которому страница дописывает аргумент команды."""
        self._commands[name] = WebCommand(screen=screen, handler=handler)
        return f"{self._NAMESPACE}{name}:"

    def _dispatch(self, handled: tuple[bool, Any], message: str, context: object | None) -> tuple[bool, Any]:
        if not message.startswith(self._NAMESPACE):
            return handled
        name, _, argument = message.removeprefix(self._NAMESPACE).partition(":")
        command = self._commands.get(name)
        # экран проверяется, чтобы команду не мог подать чужой HTML, например сама карточка
        if command is None or not isinstance(context, command.screen):
            return handled
        command.handler(argument)
        return True, None
