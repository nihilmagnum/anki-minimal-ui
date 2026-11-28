import html
import json
from collections.abc import Callable, Mapping

from anki.sync import SyncStatus
from aqt import gui_hooks
from aqt.deckbrowser import DeckBrowser, DeckBrowserContent
from aqt.main import AnkiQt
from aqt.sync import get_sync_status
from aqt.utils import tr

from .activity import DueCounts, StudyLog, TodayStudy
from .collection import open_collection
from .web_assets import WebAssets
from .web_commands import WebCommands


class HomeHeader:
    """Шапка главного экрана: итоги дня и основные действия Anki."""

    _SYNC_STATE_BY_STATUS: Mapping[int, str] = {
        SyncStatus.NORMAL_SYNC: "changes",
        SyncStatus.FULL_SYNC: "full",
    }

    def __init__(self, mw: AnkiQt, *, web_assets: WebAssets, web_commands: WebCommands, study_log: StudyLog) -> None:
        self._mw = mw
        self._web_assets = web_assets
        self._web_commands = web_commands
        self._study_log = study_log
        self._actions: Mapping[str, Callable[[], None]] = {
            "add": mw.onAddCard,
            "browse": mw.onBrowse,
            "stats": mw.onStats,
            "sync": mw.on_sync_button_clicked,
        }

    def install(self) -> None:
        self._web_assets.attach(DeckBrowser, "home_header.css")
        self._action_command = self._web_commands.register(
            "home_action", screens=(DeckBrowser,), handler=self._run_action
        )
        gui_hooks.deck_browser_will_render_content.append(self._append)
        gui_hooks.deck_browser_did_render.append(self._request_sync_status)

    def _append(self, deck_browser: DeckBrowser, content: DeckBrowserContent) -> None:
        content.stats += self._html(self._study_log.today_study())

    def _request_sync_status(self, deck_browser: DeckBrowser) -> None:
        get_sync_status(self._mw, self._show_sync_status)

    def _show_sync_status(self, status: SyncStatus) -> None:
        state = self._SYNC_STATE_BY_STATUS.get(status.required, "")
        # к приходу ответа на экране может быть уже не список колод
        self._mw.web.eval(
            f"document.getElementById('home-sync')?.setAttribute('data-sync', {json.dumps(state)});"
        )

    def _run_action(self, action: str) -> None:
        self._actions[action]()

    def _html(self, today: TodayStudy) -> str:
        studied = open_collection(self._mw).format_timespan(today.studied.total_seconds())
        return (
            '<header class="home-header">'
            '<div class="home-today">'
            f'<span class="home-today-title">{html.escape(tr.statistics_today_title())}</span>'
            f"<span>{html.escape(tr.statistics_reviews(reviews=today.reviews))}</span>"
            f"<span>{html.escape(studied)}</span>"
            f"{self._due_html(today.due)}"
            "</div>"
            '<nav class="home-actions">'
            f"{self._action_button('add', tr.actions_add(), 'A', primary=True)}"
            f"{self._action_button('browse', tr.qt_misc_browse(), 'B')}"
            f"{self._action_button('stats', tr.qt_misc_stats(), 'T')}"
            f"{self._action_button('sync', tr.qt_misc_sync(), 'Y')}"
            "</nav>"
            "</header>"
        )

    def _due_html(self, due: DueCounts) -> str:
        if due.nothing_left():
            return (
                '<span class="home-done"><span class="mui-icon mui-check"></span>'
                f"{html.escape(tr.scheduling_congratulations_finished())}</span>"
            )
        return (
            '<span class="home-due">'
            f"{self._due_chip('new-count', tr.actions_new(), due.new)}"
            f"{self._due_chip('learn-count', tr.decks_learn_header(), due.learn)}"
            f"{self._due_chip('review-count', tr.decks_review_header(), due.review)}"
            "</span>"
        )

    @staticmethod
    def _due_chip(count_class: str, title: str, count: int) -> str:
        css_class = count_class if count else "zero-count"
        return f'<span class="{css_class}" title="{html.escape(title)}">{count}</span>'

    def _action_button(self, action: str, label: str, shortcut: str, *, primary: bool = False) -> str:
        css_class = "mui-button mui-button-primary" if primary else "mui-button"
        return (
            f'<button type="button" id="home-{action}" class="{css_class}" '
            f'title="{html.escape(tr.actions_shortcut_key(val=shortcut))}" '
            f'onclick="{html.escape(self._action_command.js_call(json.dumps(action)))}">{html.escape(label)}</button>'
        )
