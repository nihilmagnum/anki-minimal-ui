import json
from collections import defaultdict

from aqt import gui_hooks
from aqt.main import AnkiQt
from aqt.webview import AnkiWebView, AnkiWebViewKind, WebContent


class WebAssets:
    """Стили и скрипты аддона для экранов Anki."""

    def __init__(self, mw: AnkiQt, addon_module: str) -> None:
        self._addon_manager = mw.addonManager
        self._addon_package = mw.addonManager.addon_from_module(addon_module)
        self._theme_files_by_screen: defaultdict[type, list[str]] = defaultdict(list)
        self._files_by_screen: defaultdict[type, list[str]] = defaultdict(list)
        self._stylesheets_by_page: defaultdict[AnkiWebViewKind, list[str]] = defaultdict(list)

    def install(self) -> None:
        self._addon_manager.setWebExports(self._addon_package, r"web/.+\.(css|js)")
        gui_hooks.webview_will_set_content.append(self._attach_to_content)
        gui_hooks.webview_did_inject_style_into_page.append(self._attach_to_loaded_page)

    def attach_theme(self, screen: type, *file_names: str) -> None:
        """Подключает стили темы раньше стилей фич, чтобы фичи могли переопределять её правила."""
        self._theme_files_by_screen[screen].extend(file_names)

    def attach(self, screen: type, *file_names: str) -> None:
        self._files_by_screen[screen].extend(file_names)

    def attach_to_page(self, page: AnkiWebViewKind, *stylesheets: str) -> None:
        """Подключает стили к странице Svelte: такие страницы собираются без webview_will_set_content."""
        self._stylesheets_by_page[page].extend(stylesheets)

    def _attach_to_content(self, web_content: WebContent, context: object | None) -> None:
        screen = type(context)
        for file_name in (*self._theme_files_by_screen.get(screen, ()), *self._files_by_screen.get(screen, ())):
            if file_name.endswith(".js"):
                web_content.js.append(self._url(file_name))
            else:
                web_content.css.append(self._url(file_name))

    def _attach_to_loaded_page(self, webview: AnkiWebView) -> None:
        links = "".join(
            f'<link rel="stylesheet" href="{self._url(file_name)}">'
            for file_name in self._stylesheets_by_page.get(webview.kind, ())
        )
        if links:
            webview.eval(f"document.head.insertAdjacentHTML('beforeend', {json.dumps(links)});")

    def _url(self, file_name: str) -> str:
        return f"/_addons/{self._addon_package}/web/{file_name}"
