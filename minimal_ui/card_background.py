import json
from typing import Any

from anki.cards import Card
from aqt import gui_hooks
from aqt.main import AnkiQt
from aqt.reviewer import Reviewer


class CardBackground:
    """Красит нижнюю строку повторения в фон показанной карточки."""

    _CARD_BACKGROUND_COMMAND = "minimal_ui:card_background:"
    # Перед каждой карточкой Anki очищает onShownHook, поэтому подписка живёт в HTML самой карточки
    _REPORT_SCRIPT = (
        "<script>onShownHook.push(() => pycmd("
        f"'{_CARD_BACKGROUND_COMMAND}' + getComputedStyle(document.body).backgroundColor));</script>"
    )

    def __init__(self, mw: AnkiQt) -> None:
        self._mw = mw

    def install(self) -> None:
        gui_hooks.card_will_show.append(self._append_report)
        gui_hooks.webview_did_receive_js_message.append(self._on_js_message)

    def _append_report(self, text: str, card: Card, kind: str) -> str:
        if kind.startswith("review"):
            return text + self._REPORT_SCRIPT
        return text

    def _on_js_message(
        self, handled: tuple[bool, Any], message: str, context: object | None
    ) -> tuple[bool, Any]:
        if not isinstance(context, Reviewer) or not message.startswith(self._CARD_BACKGROUND_COMMAND):
            return handled
        color = message.removeprefix(self._CARD_BACKGROUND_COMMAND)
        self._mw.bottomWeb.eval(f"document.body.style.background = {json.dumps(color)};")
        return True, None
