import html
from typing import Any

from anki.decks import DeckId
from aqt import gui_hooks
from aqt.deckbrowser import DeckBrowser
from aqt.main import AnkiQt, MainWindowState
from aqt.operations.deck import set_current_deck
from aqt.overview import OverviewBottomBar
from aqt.reviewer import ReviewerBottomBar
from aqt.utils import tooltip, tr
from aqt.webview import WebContent

from .collection import open_collection
from .web_assets import WebAssets
from .web_commands import WebCommands


class StudyFlow:
    """Переходы между списком колод и повторением в обход обзора колоды."""

    # Команду шлёт сам список колод Anki при щелчке на колоду, поэтому она перехватывается прямо в хуке
    _OPEN_DECK_COMMAND = "open:"
    _BARS_WITH_BACK_TO_DECKS = (ReviewerBottomBar, OverviewBottomBar)

    def __init__(self, mw: AnkiQt, *, web_assets: WebAssets, web_commands: WebCommands) -> None:
        self._mw = mw
        self._web_assets = web_assets
        self._web_commands = web_commands
        self._show_overview = mw._overviewState

    def install(self) -> None:
        for bar in self._BARS_WITH_BACK_TO_DECKS:
            self._web_assets.attach(bar, "study_flow.css")
        self._back_to_decks_command = self._web_commands.register(
            "back_to_decks", screens=self._BARS_WITH_BACK_TO_DECKS, handler=lambda _: self._back_to_decks()
        )
        gui_hooks.webview_will_set_content.append(self._add_back_to_decks_button)
        gui_hooks.webview_did_receive_js_message.append(self._open_deck)
        # Хука, чтобы не показывать обзор после повторения, у Anki нет. moveToState находит
        # обработчик состояния по имени атрибута, поэтому обработчик подменяется на экземпляре.
        self._mw._overviewState = self._enter_overview  # pyright: ignore[reportAttributeAccessIssue]

    def _add_back_to_decks_button(self, web_content: WebContent, context: object | None) -> None:
        if isinstance(context, self._BARS_WITH_BACK_TO_DECKS):
            web_content.body += (
                f'<button id=back-to-decks class=mui-button onclick="{html.escape(self._back_to_decks_command.js_call())}">'
                '<span class="mui-icon mui-chevron-left"></span>'
                f"{html.escape(tr.actions_decks())}</button>"
            )

    def _open_deck(self, handled: tuple[bool, Any], message: str, context: object | None) -> tuple[bool, Any]:
        if not isinstance(context, DeckBrowser) or not message.startswith(self._OPEN_DECK_COMMAND):
            return handled
        deck_id = DeckId(int(message.removeprefix(self._OPEN_DECK_COMMAND)))
        set_current_deck(parent=self._mw, deck_id=deck_id).success(
            lambda _: self._study_current_deck()
        ).run_in_background(initiator=context)
        return True, None

    def _back_to_decks(self) -> None:
        self._mw.moveToState("deckBrowser")

    def _study_current_deck(self) -> None:
        open_collection(self._mw).startTimebox()
        self._mw.moveToState("review")
        if self._mw.state != "review":
            tooltip(tr.studying_no_cards_are_due_yet())

    def _enter_overview(self, old_state: MainWindowState) -> None:
        cards_ran_out = old_state == "review"
        if cards_ran_out:
            self._mw.moveToState("deckBrowser")
        else:
            self._show_overview(old_state)
