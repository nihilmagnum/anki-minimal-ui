import json

from anki.cards import Card
from aqt import gui_hooks
from aqt.main import AnkiQt
from aqt.reviewer import Reviewer

from .web_commands import WebCommands


class CardBackground:
    """Красит нижнюю строку повторения в фон показанной карточки."""

    def __init__(self, mw: AnkiQt, *, web_commands: WebCommands) -> None:
        self._mw = mw
        self._web_commands = web_commands

    def install(self) -> None:
        background_command = self._web_commands.register(
            "card_background", screen=Reviewer, handler=self._paint_bottom_bar
        )
        # Перед каждой карточкой Anki очищает onShownHook, поэтому подписка живёт в HTML самой карточки
        self._report_script = (
            "<script>onShownHook.push(() => pycmd("
            f"'{background_command}' + getComputedStyle(document.body).backgroundColor));</script>"
        )
        gui_hooks.card_will_show.append(self._append_report)

    def _append_report(self, text: str, card: Card, kind: str) -> str:
        if kind.startswith("review"):
            return text + self._report_script
        return text

    def _paint_bottom_bar(self, color: str) -> None:
        self._mw.bottomWeb.eval(f"document.body.style.background = {json.dumps(color)};")
