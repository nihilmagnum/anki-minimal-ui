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


class StudyFlow:
    """Переходы между списком колод и повторением в обход обзора колоды."""

    _OPEN_DECK_COMMAND = "open:"
    _BACK_TO_DECKS_COMMAND = "minimal_ui:back_to_decks"
    _BARS_WITH_BACK_TO_DECKS = (ReviewerBottomBar, OverviewBottomBar)

    def __init__(self, mw: AnkiQt) -> None:
        self._mw = mw
        self._show_overview = mw._overviewState

    def install(self) -> None:
        gui_hooks.webview_will_set_content.append(self._add_back_to_decks_button)
        gui_hooks.webview_did_receive_js_message.append(self._on_js_message)
        # Хука, чтобы не показывать обзор после повторения, у Anki нет. moveToState находит
        # обработчик состояния по имени атрибута, поэтому обработчик подменяется на экземпляре.
        self._mw._overviewState = self._enter_overview

    def _add_back_to_decks_button(self, web_content: WebContent, context: object | None) -> None:
        if isinstance(context, self._BARS_WITH_BACK_TO_DECKS):
            web_content.body += (
                f"<button id=back-to-decks class=mui-button onclick=\"pycmd('{self._BACK_TO_DECKS_COMMAND}');\">"
                '<span class="mui-icon mui-chevron-left"></span>'
                f"{html.escape(tr.actions_decks())}</button>"
            )

    def _on_js_message(
        self, handled: tuple[bool, Any], message: str, context: object | None
    ) -> tuple[bool, Any]:
        if isinstance(context, DeckBrowser) and message.startswith(self._OPEN_DECK_COMMAND):
            deck_id = DeckId(int(message.removeprefix(self._OPEN_DECK_COMMAND)))
            set_current_deck(parent=self._mw, deck_id=deck_id).success(
                lambda _: self._study_current_deck()
            ).run_in_background(initiator=context)
            return True, None
        if isinstance(context, self._BARS_WITH_BACK_TO_DECKS) and message == self._BACK_TO_DECKS_COMMAND:
            self._mw.moveToState("deckBrowser")
            return True, None
        return handled

    def _study_current_deck(self) -> None:
        self._mw.col.startTimebox()
        self._mw.moveToState("review")
        if self._mw.state != "review":
            tooltip(tr.studying_no_cards_are_due_yet())

    def _enter_overview(self, old_state: MainWindowState) -> None:
        cards_ran_out = old_state == "review"
        if cards_ran_out:
            self._mw.moveToState("deckBrowser")
        else:
            self._show_overview(old_state)
