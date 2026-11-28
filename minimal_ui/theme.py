from collections.abc import Mapping, Sequence

from aqt.deckbrowser import DeckBrowser, DeckBrowserBottomBar
from aqt.overview import Overview, OverviewBottomBar
from aqt.reviewer import ReviewerBottomBar
from aqt.webview import AnkiWebViewKind

from .web_assets import WebAssets


class Theme:
    """Палитра и элементы аддона, перекраска экранов Anki."""

    _FILES_BY_SCREEN: Mapping[type, Sequence[str]] = {
        DeckBrowser: ("theme.css", "deck_browser.css"),
        DeckBrowserBottomBar: ("deck_browser_bottom.css",),
        Overview: ("theme.css",),
        OverviewBottomBar: ("theme.css",),
        ReviewerBottomBar: ("theme.css", "reviewer_bottom.css"),
    }
    _STYLESHEETS_BY_PAGE: Mapping[AnkiWebViewKind, Sequence[str]] = {
        AnkiWebViewKind.DECK_STATS: ("theme.css", "stats.css"),
    }

    def __init__(self, web_assets: WebAssets) -> None:
        self._web_assets = web_assets

    def install(self) -> None:
        for screen, file_names in self._FILES_BY_SCREEN.items():
            self._web_assets.attach_theme(screen, *file_names)
        for page, stylesheets in self._STYLESHEETS_BY_PAGE.items():
            self._web_assets.attach_to_page(page, *stylesheets)
