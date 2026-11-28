from anki.cards import Card
from aqt import gui_hooks
from aqt.main import AnkiQt, MainWindowState
from aqt.reviewer import Reviewer, ReviewerBottomBar
from aqt.webview import WebContent

from .collection import open_collection
from .web_assets import WebAssets


class SessionProgress:
    """Полоска прогресса текущей сессии повторения."""

    def __init__(self, mw: AnkiQt, *, web_assets: WebAssets) -> None:
        self._mw = mw
        self._web_assets = web_assets
        self._answered = 0

    def install(self) -> None:
        self._web_assets.attach(ReviewerBottomBar, "session_progress.css")
        gui_hooks.webview_will_set_content.append(self._add_bar)
        # первая карточка показывается раньше, чем срабатывает state_did_change
        gui_hooks.state_will_change.append(self._start_session)
        gui_hooks.reviewer_did_answer_card.append(self._count_answer)
        gui_hooks.reviewer_did_show_question.append(self._show)

    def _add_bar(self, web_content: WebContent, context: object | None) -> None:
        if isinstance(context, ReviewerBottomBar):
            web_content.body += '<div id="session-progress"></div>'

    def _start_session(self, new_state: MainWindowState, old_state: MainWindowState) -> None:
        if new_state == "review" and old_state not in ("review", "resetRequired"):
            self._answered = 0

    def _count_answer(self, reviewer: Reviewer, card: Card, ease: int) -> None:
        self._answered += 1

    def _show(self, card: Card) -> None:
        # в остаток входит и показанная сейчас карточка, поэтому сумма не бывает нулевой
        remaining = sum(open_collection(self._mw).sched.counts())
        progress = self._answered / (self._answered + remaining)
        self._mw.bottomWeb.eval(
            f"document.getElementById('session-progress')?.style.setProperty('--progress', '{progress:.4f}');"
        )
