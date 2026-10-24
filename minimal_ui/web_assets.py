from collections.abc import Mapping, Sequence

from aqt import gui_hooks
from aqt.deckbrowser import DeckBrowser, DeckBrowserBottomBar
from aqt.main import AnkiQt
from aqt.overview import OverviewBottomBar
from aqt.reviewer import ReviewerBottomBar
from aqt.webview import WebContent


class WebAssets:
    """Стили и скрипты аддона для экранов Anki."""

    _FILES_BY_SCREEN: Mapping[type, Sequence[str]] = {
        DeckBrowser: ("theme.css", "deck_browser.css", "home_header.css", "heatmap.css", "heatmap.js"),
        DeckBrowserBottomBar: ("deck_browser_bottom.css",),
        OverviewBottomBar: ("theme.css",),
        ReviewerBottomBar: ("theme.css", "reviewer_bottom.css"),
    }

    def __init__(self, mw: AnkiQt, addon_module: str) -> None:
        self._addon_manager = mw.addonManager
        self._addon_package = mw.addonManager.addon_from_module(addon_module)

    def install(self) -> None:
        self._addon_manager.setWebExports(self._addon_package, r"web/.+\.(css|js)")
        gui_hooks.webview_will_set_content.append(self._attach)

    def _attach(self, web_content: WebContent, context: object | None) -> None:
        for file_name in self._FILES_BY_SCREEN.get(type(context), ()):
            url = f"/_addons/{self._addon_package}/web/{file_name}"
            if file_name.endswith(".js"):
                web_content.js.append(url)
            else:
                web_content.css.append(url)
