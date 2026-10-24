import html
import json

from anki.decks import DeckId
from aqt import gui_hooks
from aqt.customstudy import CustomStudy
from aqt.deckbrowser import DeckBrowser, DeckBrowserContent
from aqt.main import AnkiQt
from aqt.operations.deck import set_current_deck
from aqt.operations.scheduling import empty_filtered_deck, rebuild_filtered_deck
from aqt.qt import QMenu, qconnect
from aqt.utils import tr


class DeckList:
    """Список колод: заголовок с действиями и подсказки к строкам."""

    def install(self) -> None:
        gui_hooks.deck_browser_will_render_content.append(self._decorate)

    def _decorate(self, deck_browser: DeckBrowser, content: DeckBrowserContent) -> None:
        content.tree = self._header_html() + content.tree
        count_titles = [tr.actions_new(), tr.decks_learn_header(), tr.decks_review_header()]
        content.stats += f"<script>DeckList.decorate({json.dumps(count_titles)});</script>"

    @staticmethod
    def _header_html() -> str:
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


class DeckOptionsMenu:
    """Действия экрана обзора колоды в меню шестерёнки."""

    def __init__(self, mw: AnkiQt) -> None:
        self._mw = mw

    def install(self) -> None:
        gui_hooks.deck_browser_will_show_options_menu.append(self._extend)

    def _extend(self, menu: QMenu, deck_id: int) -> None:
        deck = DeckId(deck_id)
        menu.addSeparator()
        if self._mw.col.decks.is_filtered(deck):
            rebuild = menu.addAction(tr.actions_rebuild())
            qconnect(rebuild.triggered, lambda: rebuild_filtered_deck(parent=self._mw, deck_id=deck).run_in_background())
            empty = menu.addAction(tr.studying_empty())
            qconnect(empty.triggered, lambda: empty_filtered_deck(parent=self._mw, deck_id=deck).run_in_background())
        else:
            custom_study = menu.addAction(tr.actions_custom_study())
            qconnect(custom_study.triggered, lambda: self._open_custom_study(deck))

    def _open_custom_study(self, deck: DeckId) -> None:
        # Custom Study работает с текущей колодой, поэтому сначала колода выбирается
        set_current_deck(parent=self._mw, deck_id=deck).success(
            lambda _: CustomStudy.fetch_data_and_show(self._mw)
        ).run_in_background()
