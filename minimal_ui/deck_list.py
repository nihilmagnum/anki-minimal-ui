import html

from aqt import gui_hooks
from aqt.deckbrowser import DeckBrowser, DeckBrowserContent
from aqt.utils import tr


class DeckListHeader:
    """Заголовок списка колод с кнопками создания и импорта."""

    def install(self) -> None:
        gui_hooks.deck_browser_will_render_content.append(self._prepend)

    def _prepend(self, deck_browser: DeckBrowser, content: DeckBrowserContent) -> None:
        content.tree = self._html() + content.tree

    @staticmethod
    def _html() -> str:
        # Команды create и import обрабатывает сам экран колод Anki
        return (
            '<caption class="decks-header">'
            f'<h2 class="mui-title">{html.escape(tr.actions_decks())}</h2>'
            '<span class="decks-actions">'
            "<button type=\"button\" class=\"mui-button\" onclick=\"pycmd('create');\">"
            f"{html.escape(tr.decks_create_deck())}</button>"
            "<button type=\"button\" class=\"mui-button\" onclick=\"pycmd('import');\">"
            f"{html.escape(tr.actions_import())}</button>"
            "</span>"
            "</caption>"
        )
