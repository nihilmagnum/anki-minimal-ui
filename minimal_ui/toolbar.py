from aqt.main import AnkiQt


class HiddenToolbar:
    """Верхняя панель главного окна, скрытая аддоном."""

    def __init__(self, mw: AnkiQt) -> None:
        self._mw = mw

    def install(self) -> None:
        # show() и hide() верхней панели в Anki переключают только её CSS-классы,
        # поэтому скрытый средствами Qt виджет остаётся скрытым
        self._mw.toolbarWeb.setVisible(False)
