import json
from collections.abc import Mapping, Sequence

from aqt import gui_hooks
from aqt.deckbrowser import DeckBrowser, DeckBrowserBottomBar
from aqt.main import AnkiQt
from aqt.overview import Overview, OverviewBottomBar
from aqt.reviewer import ReviewerBottomBar
from aqt.webview import AnkiWebView, AnkiWebViewKind, WebContent


class WebAssets:
    """Стили и скрипты аддона для экранов Anki."""

    _FILES_BY_SCREEN: Mapping[type, Sequence[str]] = {
        DeckBrowser: (
            "theme.css",
            "deck_browser.css",
            "deck_list.js",
            "home_header.css",
            "heatmap.css",
            "heatmap.js",
        ),
        DeckBrowserBottomBar: ("deck_browser_bottom.css",),
        Overview: ("theme.css",),
        OverviewBottomBar: ("theme.css",),
        ReviewerBottomBar: ("theme.css", "reviewer_bottom.css"),
    }
    # Страницы Svelte собираются без webview_will_set_content, им стили добавляются после загрузки
    _STYLESHEETS_BY_PAGE: Mapping[AnkiWebViewKind, Sequence[str]] = {
        AnkiWebViewKind.DECK_STATS: ("theme.css", "stats.css"),
    }

    def __init__(self, mw: AnkiQt, addon_module: str) -> None:
        self._addon_manager = mw.addonManager
        self._addon_package = mw.addonManager.addon_from_module(addon_module)

    def install(self) -> None:
        self._addon_manager.setWebExports(self._addon_package, r"web/.+\.(css|js)")
        gui_hooks.webview_will_set_content.append(self._attach)
        gui_hooks.webview_did_inject_style_into_page.append(self._attach_to_page)

    def _attach(self, web_content: WebContent, context: object | None) -> None:
        for file_name in self._FILES_BY_SCREEN.get(type(context), ()):
            if file_name.endswith(".js"):
                web_content.js.append(self._url(file_name))
            else:
                web_content.css.append(self._url(file_name))

    def _attach_to_page(self, webview: AnkiWebView) -> None:
        links = "".join(
            f'<link rel="stylesheet" href="{self._url(file_name)}">'
            for file_name in self._STYLESHEETS_BY_PAGE.get(webview.kind, ())
        )
        if links:
            webview.eval(f"document.head.insertAdjacentHTML('beforeend', {json.dumps(links)});")

    def _url(self, file_name: str) -> str:
        return f"/_addons/{self._addon_package}/web/{file_name}"
